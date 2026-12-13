#!/usr/bin/env python3
"""Build deterministic OpenAI/ChatGPT bundles from the canonical skill package.

No skill inventory is stored in this script. Every build discovers direct
``skills/<name>/SKILL.md`` children from ``plugins/epistemic-skills`` and fails
closed when their frontmatter disagrees with the filesystem. The same source
therefore feeds both the marketplace/plugin bundle and the single-skill
ChatGPT upload bridge. Use --compare-installed with a previously verified
ZIP to check the paths and bytes of an installed copy without running it.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from runpy import run_path
from typing import Iterable, NamedTuple

CANONICAL_PACKAGE = Path("plugins/epistemic-skills")
MARKETPLACE_PATH = Path(".agents/plugins/marketplace.json")
CHATGPT_TEMPLATE = Path("packaging/openai/chatgpt-skill/SKILL.md")
PLUGIN_ARCHIVE_ROOT = Path("epistemic-skills-openai")
CHATGPT_ARCHIVE_ROOT = Path("epistemic-skills")
FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)
FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.S)
IGNORED_PARTS = {
    "__pycache__", ".ds_store", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".cache", ".git", ".venv", ".staging", ".selftest", ".worktrees",
    ".mimosa", ".impeccable", ".superpowers", ".epistemic-events",
    "missions", "outputs", "screenshots",
}
# The reviewed overlay contains public routing rules. A local edit to this
# particular file would otherwise travel as part of the published package.
PUBLIC_OVERLAY = "skills/decision-ledger/LOCAL.md"
PUBLIC_OVERLAY_SHA256 = "141de00d8d770448749d586a2530e45b841045255d10e7bd0ddf8b8d20b49543"


class BundleError(ValueError):
    """A named fail-closed package validation error."""


class SkillRecord(NamedTuple):
    name: str
    description: str
    canonical_path: str
    skill_md_sha256: str
    tree_sha256: str


class BuildResult(NamedTuple):
    chatgpt_skill: Path
    openai_plugin: Path
    checksums: Path
    skill_count: int


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise BundleError(f"MISSING_REQUIRED_FILE: {path}") from error
    except (OSError, json.JSONDecodeError) as error:
        raise BundleError(f"MALFORMED_JSON: {path}: {error}") from error


def yaml_scalar(raw: str, path: Path, key: str) -> str:
    value = raw.strip()
    if not value:
        raise BundleError(f"EMPTY_FRONTMATTER_VALUE: {path}: {key}")
    if value[0] == "'":
        if len(value) < 2 or value[-1] != "'":
            raise BundleError(f"MALFORMED_FRONTMATTER_VALUE: {path}: {key}")
        parsed = value[1:-1].replace("''", "'").strip()
        if not parsed:
            raise BundleError(f"MALFORMED_FRONTMATTER_VALUE: {path}: {key}")
        return parsed
    if value[0] == '"':
        try:
            parsed = ast.literal_eval(value)
        except (SyntaxError, ValueError) as error:
            raise BundleError(f"MALFORMED_FRONTMATTER_VALUE: {path}: {key}") from error
        if not isinstance(parsed, str) or not parsed.strip():
            raise BundleError(f"MALFORMED_FRONTMATTER_VALUE: {path}: {key}")
        return parsed.strip()
    if value in {">", "|", ">-", "|-", ">+", "|+"}:
        raise BundleError(f"UNSUPPORTED_MULTILINE_FRONTMATTER: {path}: {key}")
    # Plain scalars cannot contain a mapping separator or begin a comment.
    # CI also checks the full sources with an independent YAML reader.
    if re.search(r":(?:\s|$)|(?:^|\s)#", value):
        raise BundleError(f"QUOTE_FRONTMATTER_VALUE: {path}: {key}")
    return value


def parse_skill_frontmatter(path: Path, content: bytes | None = None) -> tuple[str, str]:
    try:
        text = (content if content is not None else path.read_bytes()).decode("utf-8")
    except (OSError, UnicodeError) as error:
        raise BundleError(f"UNREADABLE_SKILL: {path}: {error}") from error
    match = FRONTMATTER.match(text)
    if not match:
        raise BundleError(f"MISSING_FRONTMATTER: {path}")
    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if line[:1].isspace():
            continue  # Nested keys cannot override the top-level identity.
        key, separator, raw = line.partition(":")
        if separator and key.strip() in {"name", "description"}:
            key = key.strip()
            if key in values:
                raise BundleError(f"DUPLICATE_FRONTMATTER_KEY: {path}: {key}")
            values[key] = yaml_scalar(raw, path, key)
    missing = {"name", "description"} - values.keys()
    if missing:
        raise BundleError(f"MISSING_FRONTMATTER_KEYS: {path}: {sorted(missing)}")
    return values["name"], values["description"]


def is_package_source(relative: Path) -> bool:
    """Apply the same policy in a checkout and in an exported source tree."""
    parts = tuple(part.casefold() for part in relative.parts)
    if IGNORED_PARTS.intersection(parts) or relative.suffix.lower() in {".pyc", ".pyo"}:
        return False
    if "local.md" in parts:
        return relative.as_posix() == PUBLIC_OVERLAY
    if ".ledger" in parts and "fixtures" not in parts[:parts.index(".ledger")]:
        return False
    if "runs" in parts:
        # Only the documented example and its guide are public. An arbitrary
        # .example.jsonl suffix does not identify a checked ledger example.
        return (len(parts) == 4 and relative.parts[0] == "skills" and relative.parts[2] == "runs"
                and relative.name in {"README.md", "ledger.example.jsonl"})
    return True


def regular_files(root: Path) -> list[Path]:
    if not root.is_dir():
        raise BundleError(f"MISSING_DIRECTORY: {root}")
    files: list[Path] = []
    for path in sorted(root.rglob("*"), key=lambda item: item.relative_to(root).as_posix()):
        relative = path.relative_to(root)
        if path.is_symlink():
            raise BundleError(f"SYMLINK_NOT_PORTABLE: {path}")
        if path.is_file() and is_package_source(relative):
            files.append(path)
    # A leftover runs directory has no owner in the index. Check the same
    # inventory used for packaging before reading any of its contents.
    owners = {path.parent for path in files if path.name == "SKILL.md"}
    return [path for path in files if path.parent.name != "runs" or path.parent.parent in owners]


def _tree_digest(entries: Iterable[tuple[str, bytes]]) -> str:
    """Hash relative POSIX names and file bytes independently of ZIP layout."""
    digest = hashlib.sha256()
    for name, content in sorted(entries):
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(content).digest())
        digest.update(b"\n")
    return digest.hexdigest()


def tree_sha256(root: Path, files: dict[Path, bytes]) -> str:
    return _tree_digest((path.relative_to(root).as_posix(), content)
                        for path, content in files.items() if path.is_relative_to(root))


def is_unindexed_skill(relative: Path) -> bool:
    """Reject entry paths that can make the index and native discovery disagree."""
    if relative.name.casefold() != "skill.md" or relative.parts[0].casefold() != "skills":
        return False
    return (len(relative.parts) != 3 or relative.parts[0] != "skills"
            or relative.name != "SKILL.md" or relative.parts[1].startswith("."))


def discover_skills(package_root: Path, files: dict[Path, bytes]) -> list[SkillRecord]:
    skills_root = package_root / "skills"
    if not skills_root.is_dir():
        raise BundleError(f"MISSING_SKILLS_DIRECTORY: {skills_root}")
    records: list[SkillRecord] = []
    for skill_md, content in files.items():
        relative = skill_md.relative_to(package_root)
        if is_unindexed_skill(relative):
            raise BundleError(
                f"UNEXPECTED_SKILL_PATH: {relative.as_posix()} (expected visible skills/<name>/SKILL.md)"
            )
        directory = skill_md.parent
        if directory.parent != skills_root or skill_md.name != "SKILL.md":
            continue
        name, description = parse_skill_frontmatter(skill_md, content)
        if name != directory.name:
            raise BundleError(
                "FRONTMATTER_NAME_MISMATCH: "
                f"{skill_md} declares {name!r}, directory is {directory.name!r}"
            )
        records.append(SkillRecord(
            name=name,
            description=description,
            canonical_path=(Path("skills") / name / "SKILL.md").as_posix(),
            skill_md_sha256=sha256_bytes(content),
            tree_sha256=tree_sha256(directory, files),
        ))
    if not records:
        raise BundleError(f"EMPTY_SKILL_GLOB: {skills_root}")
    names = [record.name for record in records]
    if len(names) != len(set(names)):
        raise BundleError(f"DUPLICATE_SKILL_NAME: {names}")
    return sorted(records, key=lambda record: record.name)


def validate_marketplace(repo_root: Path) -> None:
    marketplace = load_json(repo_root / MARKETPLACE_PATH)
    if not isinstance(marketplace, dict) or not isinstance(marketplace.get("plugins"), list):
        raise BundleError(f"MALFORMED_MARKETPLACE: {repo_root / MARKETPLACE_PATH}")
    matches = [
        entry for entry in marketplace["plugins"]
        if isinstance(entry, dict) and entry.get("name") == "epistemic-skills"
    ]
    if len(matches) != 1:
        raise BundleError("MARKETPLACE_PLUGIN_COUNT: expected exactly one epistemic-skills entry")
    source = matches[0].get("source")
    expected_source = {"source": "local", "path": "./plugins/epistemic-skills"}
    if source != expected_source:
        raise BundleError(
            f"MARKETPLACE_SOURCE_DRIFT: expected {expected_source!r}, got {source!r}"
        )

    manifest_path = repo_root / CANONICAL_PACKAGE / ".codex-plugin" / "plugin.json"
    manifest = load_json(manifest_path)
    if not isinstance(manifest, dict):
        raise BundleError(f"MALFORMED_PLUGIN_MANIFEST: {manifest_path}")
    if manifest.get("name") != "epistemic-skills":
        raise BundleError(
            f"PLUGIN_NAME_DRIFT: {manifest_path} has {manifest.get('name')!r}"
        )
    if manifest.get("skills") != "./skills/":
        raise BundleError(
            "PLUGIN_SKILLS_SOURCE_DRIFT: expected './skills/' so the canonical glob "
            f"remains authoritative, got {manifest.get('skills')!r}"
        )

    template = repo_root / CHATGPT_TEMPLATE
    template_name, _ = parse_skill_frontmatter(template)
    if template_name != "epistemic-skills":
        raise BundleError(
            f"CHATGPT_TEMPLATE_NAME_DRIFT: {template} declares {template_name!r}"
        )


def render_index(records: list[SkillRecord], source_revision: str, *, package_tree_sha256: str) -> bytes:
    payload = {
        "schema": "openai-epistemic-bundle-index@1",
        "source": {
            "repository": "https://github.com/ZMS-Labs/epistemic-skills",
            "revision": source_revision,
            "canonical_package": CANONICAL_PACKAGE.as_posix(),
            "package_tree_sha256": package_tree_sha256,
            "inventory_rule": "direct skills/<name>/SKILL.md children",
        },
        "skill_count": len(records),
        "skills": [record._asdict() for record in records],
    }
    return (json.dumps(payload, indent=2, sort_keys=True) + "\n").encode("utf-8")


def zip_entries(files: dict[Path, bytes], root: Path, prefix: Path) -> Iterable[tuple[str, bytes]]:
    for path, content in files.items():
        yield (prefix / path.relative_to(root)).as_posix(), content


def write_deterministic_zip(destination: Path, entries: Iterable[tuple[str, bytes]]) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    ordered = sorted(entries, key=lambda item: item[0])
    names = [name for name, _ in ordered]
    if len(names) != len(set(names)):
        raise BundleError("DUPLICATE_ARCHIVE_PATH: bundle construction produced duplicate members")
    with zipfile.ZipFile(destination, "w") as archive:
        for name, content in ordered:
            info = zipfile.ZipInfo(name, FIXED_ZIP_TIME)
            info.create_system = 3
            info.external_attr = (0o100644 & 0xFFFF) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def check_run_examples(package_root: Path, files: dict[Path, bytes]) -> None:
    """A local copy could have live rows in an example. Check the bytes to be shipped."""
    examples = [p for p in files if p.parts[-2:] == ("runs", "ledger.example.jsonl")]
    if not examples:
        return
    checker = run_path(str(Path(__file__).with_name("check_skill_run_ledger.py")))
    try:
        raw = files[package_root / "contracts/skill-run-ledger.schema.json"]
        schema = checker["parse_schema"](raw.decode("utf-8"))
    except (KeyError, ValueError, RecursionError) as exc:
        raise BundleError("INVALID_RUN_SCHEMA") from exc
    for path in examples:
        try:
            errors = checker["check_example"](schema, files[path].decode("utf-8"), path.parent.parent.name)
        except (ValueError, RecursionError):
            raise BundleError(f"INVALID_RUN_EXAMPLE: {path.relative_to(package_root)}") from None
        if errors:
            # Report the path only. Even an invalid field name may contain private text.
            raise BundleError(f"INVALID_RUN_EXAMPLE: {path.relative_to(package_root)}")


def build_bundles(repo_root: Path, out_dir: Path, source_revision: str) -> BuildResult:
    repo_root = repo_root.resolve()
    out_dir = out_dir.resolve()
    if not source_revision.strip():
        raise BundleError("EMPTY_SOURCE_REVISION")
    validate_marketplace(repo_root)
    package_root = repo_root / CANONICAL_PACKAGE
    # Capture once in package-relative name order. Hash and archive exactly
    # those bytes even if a live ledger or another file changes during a build.
    files = {path: path.read_bytes() for path in regular_files(package_root)}
    # Native plugin caches can contain only the package. Keep a verbatim copy
    # there and put the very same bytes at the root of both distributions.
    license_text = files.get(package_root / "LICENSE")
    if (not license_text or not (repo_root / "LICENSE").is_file()
            or license_text != (repo_root / "LICENSE").read_bytes()):
        raise BundleError("LICENSE_MISMATCH: keep both copies of LICENSE intact and identical")
    overlay = package_root / PUBLIC_OVERLAY
    if overlay in files and sha256_bytes(files[overlay]) != PUBLIC_OVERLAY_SHA256:
        raise BundleError(f"UNREVIEWED_OVERLAY: {PUBLIC_OVERLAY}")
    records = discover_skills(package_root, files)
    check_run_examples(package_root, files)
    index = render_index(records, source_revision.strip(),
                         package_tree_sha256=tree_sha256(package_root, files))

    chatgpt_skill = out_dir / "epistemic-skills-chatgpt-skill.zip"
    chatgpt_entries: list[tuple[str, bytes]] = [
        ((CHATGPT_ARCHIVE_ROOT / "SKILL.md").as_posix(),
         (repo_root / CHATGPT_TEMPLATE).read_bytes()),
        ((CHATGPT_ARCHIVE_ROOT / "skill-index.json").as_posix(), index),
    ]
    chatgpt_entries.extend(zip_entries(files, package_root, CHATGPT_ARCHIVE_ROOT / "package"))
    chatgpt_entries.append(((CHATGPT_ARCHIVE_ROOT / "LICENSE").as_posix(), license_text))
    write_deterministic_zip(chatgpt_skill, chatgpt_entries)

    openai_plugin = out_dir / "epistemic-skills-openai-plugin.zip"
    plugin_entries: list[tuple[str, bytes]] = [
        ((PLUGIN_ARCHIVE_ROOT / MARKETPLACE_PATH).as_posix(),
         (repo_root / MARKETPLACE_PATH).read_bytes()),
        ((PLUGIN_ARCHIVE_ROOT / "BUNDLE-INDEX.json").as_posix(), index),
    ]
    plugin_entries.extend(
        zip_entries(files, package_root, PLUGIN_ARCHIVE_ROOT / CANONICAL_PACKAGE)
    )
    plugin_entries.append(((PLUGIN_ARCHIVE_ROOT / "LICENSE").as_posix(), license_text))
    write_deterministic_zip(openai_plugin, plugin_entries)

    checksums = out_dir / "SHA256SUMS"
    checksum_lines = [
        f"{sha256_bytes(chatgpt_skill.read_bytes())}  {chatgpt_skill.name}",
        f"{sha256_bytes(openai_plugin.read_bytes())}  {openai_plugin.name}",
    ]
    checksums.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8", newline="\n")
    return BuildResult(chatgpt_skill, openai_plugin, checksums, len(records))


def _package_members(archive: zipfile.ZipFile) -> dict[str, bytes]:
    """Read just the canonical subtree of one previously verified distribution."""
    names = archive.namelist()
    layouts = (
        (PLUGIN_ARCHIVE_ROOT / CANONICAL_PACKAGE, PLUGIN_ARCHIVE_ROOT / "BUNDLE-INDEX.json"),
        (CHATGPT_ARCHIVE_ROOT / "package", CHATGPT_ARCHIVE_ROOT / "skill-index.json"),
    )
    found = [(base, index) for base, index in layouts if index.as_posix() in names]
    if len(found) != 1 or len(set(names)) != len(names):
        raise BundleError("REFERENCE_INVALID: expected a single bundle with unique paths")
    base, index = found[0]
    prefix = base.as_posix() + "/"
    try:
        source = json.loads(archive.read(index.as_posix()))["source"]
    except (ValueError, KeyError, TypeError) as error:
        raise BundleError("REFERENCE_INVALID: unreadable bundle index") from error
    if not isinstance(source, dict):
        raise BundleError("REFERENCE_INVALID: missing index source")
    files = {}
    for name in names:
        if not name.startswith(prefix):
            continue
        relative = name[len(prefix):]
        if "\\" in relative or any(piece in {"", ".", ".."} for piece in relative.split("/")):
            raise BundleError("REFERENCE_INVALID: unexpected package path")
        files[relative] = archive.read(name)
    if (".codex-plugin/plugin.json" not in files
            or not any(re.fullmatch(r"skills/[^/]+/SKILL\.md", name) for name in files)):
        raise BundleError("REFERENCE_INVALID: missing package contents")
    # Earlier bundles have per-skill hashes only. Compare their files too.
    if ("package_tree_sha256" in source
            and source["package_tree_sha256"] != _tree_digest(files.items())):
        raise BundleError("REFERENCE_INVALID: package disagrees with its index")
    return files


def compare_installed(archive_path: Path, installed: Path) -> dict:
    """Compare regular files in a stable directory. Never run installed code."""
    try:
        raw = archive_path.read_bytes()
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            files = _package_members(archive)
        folders = {parent.as_posix() for name in files for parent in PurePosixPath(name).parents}
        if installed.is_symlink() or os.path.isjunction(installed) or not installed.is_dir():
            raise BundleError("INSTALL_INVALID: supply the resolved package directory")
        pending = [installed]
        seen: set[str] = set()
        changed = []
        unexpected = 0
        while pending:
            with os.scandir(pending.pop()) as entries:
                for entry in entries:
                    path = Path(entry.path)
                    name = path.relative_to(installed).as_posix()
                    if entry.is_symlink() or os.path.isjunction(path):
                        unexpected += 1
                    elif name in folders and entry.is_dir(follow_symlinks=False):
                        pending.append(path)
                    elif name in files and entry.is_file(follow_symlinks=False):
                        seen.add(name)
                        if (entry.stat().st_size != len(files[name])
                                or path.read_bytes() != files[name]):
                            changed.append(name)
                    else:
                        # An extra directory counts once. Neither enter it nor
                        # print names of unexpected files, e.g. private ledgers.
                        unexpected += 1
    except (OSError, zipfile.BadZipFile, RuntimeError) as error:
        raise BundleError("COMPARE_UNAVAILABLE: check bundle and directory access") from error
    missing = sorted(files.keys() - seen)
    return {
        "archive_sha256": sha256_bytes(raw),
        "match": not (missing or changed or unexpected),
        "matching": len(seen) - len(changed),
        "changed": sorted(changed),
        "missing": missing,
        "unexpected": unexpected,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-dir",
        type=Path,
        help="output directory (default: dist/openai)",
    )
    parser.add_argument(
        "--source-revision",
        help="revision recorded in the generated index",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--check",
        action="store_true",
        help="validate and build in a temporary directory without retaining artifacts",
    )
    mode.add_argument(
        "--compare-installed", type=Path, nargs=2, metavar=("VERIFIED_ZIP", "PACKAGE_DIR"),
        help="compare installed files with a verified bundle, without building or installing",
    )
    arguments = parser.parse_args(argv)
    if arguments.compare_installed:
        if arguments.out_dir is not None or arguments.source_revision is not None:
            parser.error("--compare-installed does not accept build options")
        try:
            report = compare_installed(*arguments.compare_installed)
        except BundleError as error:
            parser.exit(2, f"{error}\n")
        print(json.dumps(report, indent=2))
        return 0 if report["match"] else 1
    if arguments.source_revision is None:
        arguments.source_revision = os.environ.get("GITHUB_SHA", "working-tree")
    repo_root = Path(__file__).resolve().parents[2]
    if arguments.check:
        with tempfile.TemporaryDirectory() as temporary:
            result = build_bundles(repo_root, Path(temporary), arguments.source_revision)
            print(
                f"OpenAI bundle check ok: {result.skill_count} dynamically discovered skills; "
                "both deterministic archives built"
            )
        return 0
    result = build_bundles(
        repo_root, arguments.out_dir or Path("dist/openai"), arguments.source_revision
    )
    print(f"built: {result.chatgpt_skill}")
    print(f"built: {result.openai_plugin}")
    print(f"wrote: {result.checksums}")
    print(f"inventory: {result.skill_count} dynamically discovered skills")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BundleError as error:
        raise SystemExit(str(error)) from None
