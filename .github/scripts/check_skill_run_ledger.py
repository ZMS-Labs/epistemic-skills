#!/usr/bin/env python3
"""Intrinsic skill-run ledger contract check (v5 design D7; es#104 section 2).

Every substantive skill must precede its synthetic JSONL line in SKILL.md
with the usage condition and ship a valid `runs/ledger.example.jsonl` exemplar.
This checks published examples only. It cannot establish permission to
collect anything on an actual task. The usage guide
`epistemic` requires no run ledger. Gauntlet documents the common format
but ships a separate ledger@2 example for its Step 9 review record.

Validation rules are DERIVED from
`plugins/epistemic-skills/contracts/skill-run-ledger.schema.json` at run time
(required set, property allowlist, `schema` const, `decision` enum, field
types). Published examples must also mark themselves synthetic and contain
actual timestamp and discipline values in place of template placeholders.

Real ledgers are runtime-local state (git-ignored, `**/runs/*.jsonl`); the
tracked surfaces are the SKILL.md step, the schema, and the example lines.

Usage:
  python check_skill_run_ledger.py             # validate the tree
  python check_skill_run_ledger.py --self-test # planted RED controls

Exit codes: 0 ok - 1 violations (named) - 2 invalid invocation.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILLS_ROOT = REPO_ROOT / "plugins/epistemic-skills/skills"
SCHEMA_PATH = (
    REPO_ROOT / "plugins/epistemic-skills/contracts/skill-run-ledger.schema.json"
)
BLOCK_HEADING = "## Evidence emission"
GAUNTLET_TOKEN = "runs/ledger.jsonl"
# Keep this short instruction with a copied skill even without the package
# reference directory. Check the two approved destinations, allowing reflow.
USAGE_CONDITION = "Log usage only if an authorized evaluation or task contract requests it."
USAGE_FILE = "Append one private line to this skill's `runs/ledger.jsonl`."
PANEL_FILE = "Use a private file separate from the Step 9 record and its `ledger@2` aggregate."

TYPE_CHECKS = {
    "string": lambda v: isinstance(v, str),
    "boolean": lambda v: isinstance(v, bool),
    "null": lambda v: v is None,
}


def _decode_json(raw: str) -> object:
    """Reject ambiguous markers before a dictionary loses duplicate fields."""
    def unique(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("duplicate JSON field")
        return fields

    def finite(token):
        number = float(token)
        if not math.isfinite(number):
            raise ValueError("non-finite JSON number")
        return number

    return json.loads(raw, object_pairs_hook=unique, parse_constant=finite, parse_float=finite)


def parse_schema(text: str) -> dict:
    schema = _decode_json(text)
    if not isinstance(schema, dict) or not isinstance(schema.get("properties"), dict):
        raise ValueError("schema needs a properties object")
    required = schema.get("required")
    if (not isinstance(required, list) or not required
            or not all(isinstance(k, str) and k in schema["properties"] for k in required)
            or not all(isinstance(spec, dict) for spec in schema["properties"].values())):
        raise ValueError("invalid schema properties or required fields")
    return schema


def load_schema(path: Path) -> dict:
    try:
        return parse_schema(path.read_text(encoding="utf-8"))
    except (ValueError, RecursionError) as exc:
        raise SystemExit(f"invalid schema {path}: {exc}") from exc


def _type_ok(spec: dict, value: object) -> bool:
    if "const" in spec:
        return value == spec["const"]
    if "enum" in spec:
        return value in spec["enum"]
    declared = spec.get("type")
    if declared is None:
        return True
    types = declared if isinstance(declared, list) else [declared]
    for t in types:
        checker = TYPE_CHECKS.get(t)
        if checker is not None and checker(value):
            if t == "string" and spec.get("minLength") and len(value) < spec["minLength"]:
                continue
            return True
    return False


def validate_line(schema: dict, raw: str, skill: str, where: str, *, projection: bool = False) -> list[str]:
    problems: list[str] = []
    try:
        record = _decode_json(raw)
    except (ValueError, RecursionError) as exc:
        return [f"LEDGER_LINE_UNPARSEABLE: {where}: {exc}"]
    if not isinstance(record, dict):
        return [f"LEDGER_LINE_NOT_OBJECT: {where}"]
    if record.get("example") is not True:
        problems.append(f"LEDGER_EXAMPLE_UNMARKED: {where}")
    if projection:
        # Gauntlet's own tests check the full derivation from its example run.
        if record.get("schema") != "ledger@2":
            problems.append(f"LEDGER_FIELD_INVALID: {where}: expected schema 'ledger@2'")
        if record.get("eligible") is not False:
            problems.append(f"LEDGER_FIELD_INVALID: {where}: expected eligible=false")
        return problems
    allowed = set(schema["properties"])
    for key in record:
        if key not in allowed:
            problems.append(f"LEDGER_UNKNOWN_FIELD: {where}: '{key}'")
    for key in schema["required"]:
        if key not in record:
            problems.append(f"LEDGER_MISSING_FIELD: {where}: '{key}'")
    for key, spec in schema["properties"].items():
        if key in record and not _type_ok(spec, record[key]):
            problems.append(f"LEDGER_FIELD_INVALID: {where}: '{key}'")
    if record.get("skill") not in (None, skill):
        problems.append(f"LEDGER_SKILL_MISMATCH: {where}: expected '{skill}'")
    timestamp = record.get("ts")
    try:
        datetime.fromisoformat(timestamp)
    except (TypeError, ValueError):
        problems.append(f"LEDGER_TIMESTAMP_INVALID: {where}")
    else:
        # fromisoformat silently supplies midnight for a bare date.
        try:
            date.fromisoformat(timestamp)
        except ValueError:
            pass
        else:
            problems.append(f"LEDGER_TIMESTAMP_INVALID: {where}: date without time")
    engaged = record.get("discipline_engaged")
    if record.get("decision") == "declined":
        if engaged is not None:
            problems.append(f"LEDGER_DECLINE_ENGAGED: {where}")
    elif (not isinstance(engaged, str) or not any(c.isprintable() and not c.isspace() for c in engaged)
          or re.search(r"[<>|]", engaged)):
        problems.append(f"LEDGER_DISCIPLINE_INVALID: {where}")
    return problems


def check_markdown(schema: dict, text: str, skill: str) -> list[str]:
    """Read the actual JSONL examples, scoped to the emission section."""
    parts = re.split(rf"^{re.escape(BLOCK_HEADING)}[ \t]*$", text, flags=re.M)
    if len(parts) != 2:
        return [f"LEDGER_STEP_MISSING: {skill}: expected one '{BLOCK_HEADING}' section"]
    section = re.split(r"^## ", parts[1], maxsplit=1, flags=re.M)[0]
    examples = re.findall(r"^```json[ \t]*\n(.*?)^```[ \t]*$", section, re.M | re.S)
    if not examples:
        return [f"LEDGER_INLINE_MISSING: {skill}/SKILL.md"]
    problems = []
    destination = PANEL_FILE if skill == "gauntlet" else USAGE_FILE
    prefix = " ".join(section.partition("```")[0].split())
    if not prefix.startswith(f"{USAGE_CONDITION} {destination}") or (
        skill == "gauntlet" and GAUNTLET_TOKEN in section
    ):
        problems.append(f"LEDGER_USAGE_SCOPE: {skill}: expected '{USAGE_CONDITION} {destination}' before example")
    for i, example in enumerate(examples, 1):
        where = f"{skill}/SKILL.md example {i}"
        if len(example.splitlines()) != 1:
            problems.append(f"LEDGER_INLINE_NOT_ONE_LINE: {where}")
        problems.extend(validate_line(schema, example, skill, where))
    return problems


def check_example(schema: dict, content: str, skill: str) -> list[str]:
    """Validate the same captured lines in the tree check and archive builder."""
    if skill == "epistemic":
        return ["LEDGER_UNEXPECTED: epistemic has no usage ledger"]
    if not content.strip():
        return [f"LEDGER_EXAMPLE_EMPTY: {skill}"]
    problems = []
    for i, line in enumerate(content.split("\n"), 1):
        if line.strip():
            where = f"{skill}/runs/ledger.example.jsonl:{i}"
            problems.extend(validate_line(schema, line, skill, where, projection=(skill == "gauntlet")))
    return problems


def check_tree(skills_root: Path, schema: dict) -> list[str]:
    problems: list[str] = []
    skill_dirs = sorted(p.parent for p in skills_root.glob("*/SKILL.md"))
    if not skill_dirs:
        return [f"NO_SKILLS_FOUND: {skills_root}"]
    for skill_dir in skill_dirs:
        skill = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        example = skill_dir / "runs" / "ledger.example.jsonl"
        if not skill_md.is_file():
            problems.append(f"SKILL_MD_MISSING: {skill}")
            continue
        if skill == "epistemic" and not example.exists():
            continue
        text = skill_md.read_text(encoding="utf-8")
        if skill != "epistemic":
            problems.extend(check_markdown(schema, text, skill))
        if skill == "gauntlet" and GAUNTLET_TOKEN not in text:
            problems.append(
                f"LEDGER_STEP_MISSING: {skill}: Step-9 mechanism must name "
                f"'{GAUNTLET_TOKEN}'"
            )
        if not example.is_file():
            problems.append(f"LEDGER_EXAMPLE_MISSING: {skill}")
            continue
        problems.extend(check_example(schema, example.read_text(encoding="utf-8"), skill))
    return problems


def self_test() -> int:
    schema = load_schema(SCHEMA_PATH)
    good = (
        '{"schema":"skill-run@1","ts":"2026-08-18T00:00:00Z","skill":"demo",'
        '"decision":"fired","discipline_engaged":"probe","action_changed":true,'
        '"example":true}'
    )
    planted: list[tuple[str, str, str]] = [
        ("literal-skill-placeholder",
         good.replace('"demo"', '"<this-skill>"'), "LEDGER_SKILL_MISMATCH"),
        ("unparseable-boolean",
         good.replace('true,', 'true|false,'), "LEDGER_LINE_UNPARSEABLE"),
        ("unmarked-example",
         good.replace(',"example":true', ''), "LEDGER_EXAMPLE_UNMARKED"),
        ("contradictory-example",
         good.replace('"example"', r'"example":false,"\u0065xample"'), "LEDGER_LINE_UNPARSEABLE"),
        ("duplicate-decision",
         good.replace('"fired"', '"fired","decision":"fired"'), "LEDGER_LINE_UNPARSEABLE"),
        ("placeholder-timestamp",
         good.replace("2026-08-18T00:00:00Z", "<iso8601>"), "LEDGER_TIMESTAMP_INVALID"),
        ("date-without-time",
         good.replace("2026-08-18T00:00:00Z", "2026-08-18"), "LEDGER_TIMESTAMP_INVALID"),
        ("invisible-discipline",
         good.replace("probe", r"\u200b"), "LEDGER_DISCIPLINE_INVALID"),
        ("watch-template",
         good.replace('"probe"', '"watch|<name-or-null>"'), "LEDGER_DISCIPLINE_INVALID"),
        ("declined-with-instrument",
         good.replace('"fired"', '"declined"'), "LEDGER_DECLINE_ENGAGED"),
        ("fired-without-instrument",
         good.replace('"probe"', 'null'), "LEDGER_DISCIPLINE_INVALID"),
        ("missing-required-field",
         '{"schema":"skill-run@1","ts":"t","skill":"demo","decision":"fired",'
         '"discipline_engaged":null}',
         "LEDGER_MISSING_FIELD"),
        ("bad-decision-enum",
         good.replace('"fired"', '"maybe"'), "LEDGER_FIELD_INVALID"),
        ("unknown-extra-field",
         good[:-1] + ',"smuggled":1}', "LEDGER_UNKNOWN_FIELD"),
        ("skill-directory-mismatch",
         good.replace('"demo"', '"other"'), "LEDGER_SKILL_MISMATCH"),
        ("wrong-schema-const",
         good.replace("skill-run@1", "skill-run@9"), "LEDGER_FIELD_INVALID"),
    ]
    failures = 0

    def check(name, problems, expected=None):
        nonlocal failures
        passed = not problems if expected is None else any(p.startswith(expected) for p in problems)
        if passed:
            print(f"[PASS] {name}")
        else:
            failures += 1
            print(f"[FAIL] {name}: {problems}")

    declined = good.replace('"fired"', '"declined"').replace('"probe"', 'null')
    check("fired", validate_line(schema, good, "demo", "self-test"))
    check("usage guide has no ledger", check_example(schema, good, "epistemic"), "LEDGER_UNEXPECTED")
    for changed in (True, False):
        raw = declined.replace('"action_changed":true', '"action_changed":' + json.dumps(changed))
        check(f"declined, action_changed={changed}", validate_line(schema, raw, "demo", "self-test"))
    for name, raw, expected in planted:
        check(f"planted {name}", validate_line(schema, raw, "demo", "self-test"), expected)
    with tempfile.TemporaryDirectory() as tmp:
        skill = Path(tmp) / "skills" / "demo"
        (skill / "runs").mkdir(parents=True)
        (skill / "SKILL.md").write_text("# demo\nno emission step here\n")
        (skill / "runs" / "ledger.example.jsonl").write_text(good + "\n")
        check("planted SKILL.md-without-step", check_tree(skill.parent, schema), "LEDGER_STEP_MISSING")
        guard = ("Log usage only if an authorized evaluation or task contract requests it.\n"
                 "Append one private line to this skill's `runs/ledger.jsonl`.\n")
        bare = f"```json\n{good}\n```\n"
        fenced = guard + bare
        for name, content, expected in [
            ("honest", fenced, None),
            ("wrapped", fenced.replace("task contract", "task\ncontract"), None),
            ("permission stripped", bare, "LEDGER_USAGE_SCOPE"),
            ("permission after example", bare + guard, "LEDGER_USAGE_SCOPE"),
            ("evaluation only", fenced.replace(" requests it", " exists"), "LEDGER_USAGE_SCOPE"),
            ("wrong destination", fenced.replace("runs/ledger", ".ledger/entries"), "LEDGER_USAGE_SCOPE"),
            ("wrong section", "## Other\n" + fenced, "LEDGER_INLINE_MISSING"),
            ("multiline", fenced.replace(',"ts"', ',\n"ts"'), "LEDGER_INLINE_NOT_ONE_LINE"),
            ("invalid second example", fenced + fenced.replace("demo", "other"), "LEDGER_SKILL_MISMATCH"),
        ]:
            (skill / "SKILL.md").write_text(BLOCK_HEADING + "\n" + content)
            check(f"inline example ({name})", check_tree(skill.parent, schema), expected)

        panel = Path(tmp) / "panels" / "gauntlet"
        (panel / "runs").mkdir(parents=True)
        panel_text = "## Review\n" + GAUNTLET_TOKEN + "\n" + BLOCK_HEADING + "\n"
        panel_text += fenced.replace("demo", "gauntlet")
        check("usage mixed with panel", check_markdown(schema, panel_text, "gauntlet"), "LEDGER_USAGE_SCOPE")
        (panel / "SKILL.md").write_text(panel_text.replace(
            "Append one private line to this skill's `runs/ledger.jsonl`.",
            "Use a private file separate from the Step 9 record and its `ledger@2` aggregate."))
        projection = '{"schema":"ledger@2","example":true,"eligible":false,"lenses":[{"id":"a"}]}'
        for name, raw, expected in [
            ("marked", projection, None),
            ("conflicting mark", projection[:-1] + ',"example":false}', "LEDGER_LINE_UNPARSEABLE"),
            ("missing mark", projection.replace('"example":true,', ''), "LEDGER_EXAMPLE_UNMARKED"),
            ("numeric mark", projection.replace('true', '1'), "LEDGER_EXAMPLE_UNMARKED"),
            ("missing eligibility", projection.replace('"eligible":false,', ''), "LEDGER_FIELD_INVALID"),
            ("eligible", projection.replace('false', 'true'), "LEDGER_FIELD_INVALID"),
            ("numeric eligibility", projection.replace('false', '0'), "LEDGER_FIELD_INVALID"),
            ("quoted eligibility", projection.replace('false', '"false"'), "LEDGER_FIELD_INVALID"),
            ("nested duplicate", projection.replace('"id"', r'"id":"b","\u0069d"'), "LEDGER_LINE_UNPARSEABLE"),
            ("nonfinite", projection.replace('"id"', '"count":NaN,"id"'), "LEDGER_LINE_UNPARSEABLE"),
            ("overflow", projection.replace('"id"', '"count":1e999,"id"'), "LEDGER_LINE_UNPARSEABLE"),
        ]:
            (panel / "runs" / "ledger.example.jsonl").write_text(raw + "\n")
            check(f"projection ({name})", check_tree(panel.parent, schema), expected)
    print(f"skill-run ledger self-test: {'PASS' if not failures else 'FAIL'}")
    return 0 if not failures else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    schema = load_schema(SCHEMA_PATH)
    problems = check_tree(SKILLS_ROOT, schema)
    if problems:
        for p in problems:
            print(f"skill-run ledger violation: {p}", file=sys.stderr)
        return 1
    count = len(list(SKILLS_ROOT.glob("*/SKILL.md")))
    print(
        f"skill-run ledger contract ok: {count} entries checked; substantive "
        f"methods carry evidence formats and examples (usage guide exempt)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
