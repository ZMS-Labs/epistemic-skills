#!/usr/bin/env python3
"""Compare the package's discovery descriptions with a supplied host listing.

Supply JSON rows with name and description, optionally wrapped in a skills
object, or one tab- or pipe-separated pair per line. Keep the host, version
and capture procedure with the receipt. For --codex-plugin supply only
the selected plugin's JSON rows with name, description, enabled and pluginId.
Check their installed paths before removing private paths from the capture.
For --codex-prompt pass the absolute installed package path. Pipe the CLI's
local debug prompt-input JSON on stdin. Keep the raw input private.
The comparison rejects recognizable build indexes. It cannot authenticate
plain rows or establish model use, trigger quality or remaining host capacity.

With no capture this check is informational unless --require-capture is set.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path
from runpy import run_path

# Use the trusted sibling even when Python excludes the script directory (-I).
parse_skill_frontmatter = run_path(str(Path(__file__).resolve().with_name("build_openai_bundles.py")))[
    "parse_skill_frontmatter"
]

REPO = Path(__file__).resolve().parents[2]
SKILLS = REPO / "plugins" / "epistemic-skills" / "skills"
INDEX_ERROR = "PACKAGE_INDEX: supply a host listing instead of generated bundle metadata"


def normalize_description(value: str) -> str:
    """Ignore ASCII layout whitespace only; preserve words and punctuation."""
    return re.sub(r"[ \t\r\n]+", " ", value).strip(" ")


def packaged_descriptions() -> dict[str, str]:
    """Use the bundle parser so a malformed source cannot silently drop out."""
    out: dict[str, str] = {}
    for path in sorted(SKILLS.glob("*/SKILL.md")):
        name, description = parse_skill_frontmatter(path)
        if name != path.parent.name:
            raise ValueError(f"{path} declares {name!r}, expected {path.parent.name!r}")
        out[name] = description
    if not out:
        raise ValueError(f"no direct SKILL.md sources under {SKILLS}")
    return out


def add_capture_entry(loaded: dict[str, str], name: object, description: object) -> None:
    if not isinstance(name, str) or not name.strip():
        raise ValueError("capture entry requires a nonempty string name")
    name = name.strip()
    if description is None:
        description = ""
    if not isinstance(description, str):
        raise ValueError(f"capture description for {name!r} must be a string or null")
    if name in loaded and normalize_description(loaded[name]) != normalize_description(description):
        raise ValueError(f"conflicting duplicate capture identity: {name!r}")
    loaded[name] = description


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"duplicate JSON field {key!r}")
        fields[key] = value
    return fields


def load_capture(path: Path, *, codex_plugin: bool = False) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        blob = json.loads(text, object_pairs_hook=unique_fields)
        if isinstance(blob, dict):
            schema = blob.get("schema")
            source = blob.get("source")
            if (isinstance(schema, str) and schema.startswith("openai-epistemic-bundle-index@")
                    or isinstance(source, dict) and {"canonical_package", "inventory_rule"} <= source.keys()):
                raise ValueError(INDEX_ERROR)
            if "errors" in blob and blob["errors"] != []:
                raise ValueError("host listing reported errors or an invalid error list")
            blob = blob.get("skills")
        if not isinstance(blob, list):
            raise ValueError("JSON capture must be a list or {skills: [...]}")
        loaded: dict[str, str] = {}
        for row in blob:
            if not isinstance(row, dict):
                raise ValueError("each JSON capture entry must be an object")
            # Extracting the skills array removes the envelope, but its file
            # and subtree hashes still identify the generated source records.
            if {"skill_md_sha256", "tree_sha256"} <= row.keys():
                raise ValueError(INDEX_ERROR)
            name = row.get("name")
            if "enabled" in row and row["enabled"] is not True:
                raise ValueError(f"inactive or invalid capture entry: {name!r}")
            if codex_plugin:
                prefix = "epistemic-skills:"
                if (row.get("pluginId") != "epistemic-skills@epistemic-skills"
                        or row.get("enabled") is not True
                        or not isinstance(name, str) or not name.startswith(prefix)):
                    raise ValueError(f"expected an enabled Epistemic Skills plugin row: {name!r}")
                name = name.removeprefix(prefix)
                if name != name.strip() or name in loaded:
                    raise ValueError(f"invalid or repeated plugin name: {name!r}")
            add_capture_entry(loaded, name, row.get("description"))
        return loaded
    if codex_plugin:
        raise ValueError("--codex-plugin requires a .json capture")
    loaded = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if "\t" in line:
            name, desc = line.split("\t", 1)
        elif "|" in line:
            name, desc = line.split("|", 1)
        else:
            raise ValueError(f"unrecognized capture line: {line!r}")
        add_capture_entry(loaded, name, desc)
    return loaded


def compare(packaged: dict[str, str], loaded: dict[str, str]) -> list[str]:
    if not packaged:
        return ["PACKAGE_INVALID: no descriptions to compare"]
    failures: list[str] = []
    for name, desc in packaged.items():
        if name not in loaded:
            failures.append(f"MISSING_LOADED: packaged skill {name!r} absent from harness listing")
            continue
        got = loaded[name]
        if not got.strip():
            failures.append(f"DROPPED_DESCRIPTION: {name!r} is listed but description is empty")
        elif normalize_description(got) != normalize_description(desc):
            failures.append(
                f"DESCRIPTION_MISMATCH: {name!r} loaded text differs from packaged description"
            )
    return failures


def codex_prompt(data: bytes, package: Path) -> dict[str, str]:
    """Read the local CLI 0.172.0-alpha.2 catalog, excluding user text and other plugins."""
    messages = json.loads(data, object_pairs_hook=unique_fields)
    if not isinstance(messages, list) or not package.is_absolute():
        raise ValueError("expected messages and an absolute package path")
    catalogs = []
    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("expected message")
        if message.get("type") != "message" or message.get("role") != "developer":
            continue
        parts = message.get("content")
        if not isinstance(parts, list):
            raise ValueError("expected message parts")
        for part in parts:
            if not isinstance(part, dict) or part.get("type") != "input_text":
                continue
            text = part.get("text")
            if isinstance(text, str) and text.startswith("<skills_instructions>"):
                catalogs.append(text.splitlines())
    if len(catalogs) != 1:
        raise ValueError("ambiguous or missing skill catalog")
    lines = catalogs[0]
    if (lines[:2] != ["<skills_instructions>", "## Skills"]
            or lines[-1:] != ["</skills_instructions>"]
            or lines.count("### Skill roots") != 1 or lines.count("### Available skills") != 1):
        raise ValueError("unsupported catalog format")

    start = lines.index("### Skill roots")
    end = lines.index("### Available skills")
    roots = {}
    for line in lines[start+1:end]:
        match = re.fullmatch(r"- `(r[0-9]+)` = `([^`]+)`", line)
        if not match or match[1] in roots:
            raise ValueError("unrecognized or repeated root")
        roots[match[1]] = match[2]
    selected = [key for key, path in roots.items() if path == str(package / "skills")]
    if len(selected) != 1:
        raise ValueError("ambiguous or missing installed root")

    loaded = {}
    for line in lines[end+1:-1]:
        if not line.startswith("- epistemic-skills:"):
            continue
        match = re.fullmatch(r"- epistemic-skills:([a-z0-9-]+): (.*) \(file: (r[0-9]+)/\1/SKILL\.md\)", line)
        if not match or match[3] != selected[0] or match[1] in loaded:
            raise ValueError("misdirected, repeated or unsupported entry")
        loaded[match[1]] = match[2]
    return loaded


def check_codex_prompt(package: Path) -> int:
    """Do not echo raw prompts, unexpected names, private paths or parser errors."""
    try:
        packaged = packaged_descriptions()
        rendered = codex_prompt(sys.stdin.buffer.read(), package)
    except (OSError, ValueError, RecursionError):
        print("PROMPT_UNVERIFIED: check the CLI format, package path and source.", file=sys.stderr)
        return 1
    failures = compare(packaged, rendered)
    if rendered.keys() - packaged.keys():
        failures.append("UNEXPECTED_PLUGIN_NAMES: extra qualified entries")
    for failure in failures:
        print(f"VIOLATION {failure}", file=sys.stderr)
    if failures:
        return 1
    print(f"Rendered descriptions match for {len(packaged)} entries. "
          "Listing, activation and actual use require separate evidence.")
    return 0


def regression_checks() -> list[str]:
    errors: list[str] = []
    description = "Use when investigating a reproducible failure. Do not run for a lookup."
    expected = {"sample": description}
    cases = [
        ("prefix truncation", "Use", True),
        ("interior fragment", "reproducible failure", True),
        ("missing exclusion", description.split(" Do not")[0], True),
        ("changed condition", description.replace("failure", "success"), True),
        ("intact description", description, False),
        ("line wrapping", description.replace("reproducible ", "reproducible\n  "), False),
    ]
    for label, captured, reject in cases:
        failed = bool(compare(expected, {"sample": captured}))
        if failed != reject:
            errors.append(f"{label}: expected {'rejection' if reject else 'acceptance'}")
    unicode_text = "Use when checking caf\u00e9 output \u2014 preserve Unicode."
    source = f"---\nname: sample\ndescription: {json.dumps(unicode_text, ensure_ascii=False)}\n---\n"
    if parse_skill_frontmatter(Path("SKILL.md"), source.encode())[1] != unicode_text:
        errors.append("quoted Unicode description was corrupted")
    with tempfile.TemporaryDirectory() as directory:
        capture = Path(directory) / "capture.json"
        cases = [
            ("conflicting duplicate", [{"name": "sample", "description": "Use"},
                                       {"name": "sample", "description": description}], True),
            ("identical duplicate", [{"name": "sample", "description": description},
                                     {"name": "sample", "description": description}], False),
            ("non-object row", ["sample"], True),
            ("missing name", [{"description": description}], True),
            ("non-string description", [{"name": "sample", "description": [description]}], True),
        ]
        for label, rows, reject in cases:
            capture.write_text(json.dumps(rows), encoding="utf-8")
            try:
                load_capture(capture)
                failed = False
            except ValueError:
                failed = True
            except (KeyError, TypeError, AttributeError) as error:
                errors.append(f"{label}: malformed capture escaped as {type(error).__name__}")
                continue
            if failed != reject:
                errors.append(f"{label}: expected {'rejection' if reject else 'acceptance'}")
        capture = Path(directory) / "capture.tsv"
        capture.write_text("sample\tUse\nsample\t" + description + "\n", encoding="utf-8")
        try:
            load_capture(capture)
            errors.append("conflicting text duplicate was silently overwritten")
        except ValueError:
            pass
    return errors


def run_self_test() -> int:
    regressions = regression_checks()
    if regressions:
        for failure in regressions:
            print(f"SELF-TEST FAILURE: {failure}", file=sys.stderr)
        return 1
    packaged = {"alpha": "hello world", "beta": "second"}
    failures = compare(packaged, {"alpha": "", "beta": "second"})
    if not any(item.startswith("DROPPED_DESCRIPTION") for item in failures):
        print("SELF-TEST FAILURE: empty description not detected", file=sys.stderr)
        return 1
    failures = compare(packaged, {"beta": "second"})
    if not any(item.startswith("MISSING_LOADED") for item in failures):
        print("SELF-TEST FAILURE: missing skill not detected", file=sys.stderr)
        return 1
    if compare(packaged, packaged):
        print("SELF-TEST FAILURE: aligned capture must pass", file=sys.stderr)
        return 1
    # Only an explicit request for a capture makes its absence a failure.
    if main(["--require-capture"]) != 1:
        print(
            "SELF-TEST FAILURE: --require-capture without a capture must fail",
            file=sys.stderr,
        )
        return 1
    if main([]) != 0:
        print(
            "SELF-TEST FAILURE: default tier without a capture must stay exit 0",
            file=sys.stderr,
        )
        return 1
    print("loaded-description self-test ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--codex-prompt", type=Path, metavar="PACKAGE",
                        help="Check local CLI rendered descriptions on stdin against the absolute package location.")
    parser.add_argument("--codex-plugin", action="store_true",
                        help="Compare a scoped Codex plugin listing including enabled state and plugin identity.")
    parser.add_argument(
        "--capture",
        type=Path,
        help="harness listing file (tsv/| or JSON). Omit for LIVE_BLOCKED note.",
    )
    parser.add_argument(
        "--require-capture",
        action="store_true",
        help="Fail if no listing was supplied for this comparison.",
    )
    args = parser.parse_args(argv)
    if args.codex_prompt is not None:
        if args.self_test or args.require_capture or args.codex_plugin or args.capture is not None:
            parser.error("run --codex-prompt separately from other checks")
        return check_codex_prompt(args.codex_prompt)
    if args.self_test:
        if args.require_capture or args.codex_plugin or args.capture is not None:
            parser.error("run --self-test separately from a listing comparison")
        return run_self_test()
    if args.capture is None:
        if args.require_capture or args.codex_plugin:
            print(
                "CAPTURE_REQUIRED: supply the host listing with --capture <file>.",
                file=sys.stderr,
            )
            return 1
        print(
            "loaded-description check LIVE_BLOCKED: no host listing supplied. "
            "Pass --capture <file> to compare descriptions."
        )
        return 0
    try:
        packaged = packaged_descriptions()
    except (OSError, ValueError) as error:
        print(f"PACKAGE_INVALID: {error}", file=sys.stderr)
        return 1
    try:
        loaded = load_capture(args.capture, codex_plugin=args.codex_plugin)
    except (OSError, ValueError) as error:
        print(f"CAPTURE_UNREADABLE: {error}", file=sys.stderr)
        return 1
    failures = compare(packaged, loaded)
    if args.codex_plugin and loaded.keys() - packaged.keys():
        failures.append(f"UNEXPECTED_PLUGIN_NAMES: {sorted(loaded.keys() - packaged.keys())}")
    if failures:
        for failure in failures:
            print(f"VIOLATION {failure}", file=sys.stderr)
        return 1
    print(
        f"Description match for {len(packaged)} packaged skills in {args.capture}. "
        "Listing origin, model use and remaining host capacity are unverified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
