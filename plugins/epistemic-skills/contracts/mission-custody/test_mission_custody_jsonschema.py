#!/usr/bin/env python3
"""Execute the manifest boundary through both validation authorities.

`verify_mission_custody.py` is normative.  The checked-in JSON Schema is a
secondary consumer contract, so this suite uses a real Draft 2020-12 engine and
fails on any accept/reject divergence at the eight envelope-list positions.

Both authorities here state the WRITE contract -- `validate_record`'s default.
The READ path is deliberately more permissive (es#217): applying a newly-added
declaration rule to an already-persisted record makes the Stage-C gate skip an
armed mission and answer `allow`.  That asymmetry is pinned in
`test_custody_gate.py`, not here, and is documented in SECURITY.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    from jsonschema import Draft202012Validator
except ImportError as exc:  # fail closed: missing oracle is not a clean result
    raise SystemExit(
        "ERROR: jsonschema is required for the Draft 2020-12 parity oracle"
    ) from exc

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from verify_mission_custody import (  # noqa: E402
    DECLARATION_CONTENT_PATTERN,
    validate_record,
)


FIELDS = (
    ("authority", "permissions"),
    ("authority", "protected_state"),
    ("authority", "acceptable_costs"),
    ("scope", "in"),
    ("scope", "out"),
    ("stop_rules", "hold_if"),
    ("stop_rules", "stop_if"),
    ("stop_rules", "escalate_if"),
)


def load(name: str) -> dict:
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def manifest() -> dict:
    return json.loads(
        (ROOT / "examples" / "valid-manifest-minimal.json").read_text(
            encoding="utf-8"))


def schema_pattern(schema: dict, section: str, field: str) -> str:
    return schema["properties"][section]["properties"][field]["items"]["pattern"]


def accepted_by_stdlib(record: dict) -> bool:
    return validate_record(record) == []


def check_resume_reports() -> None:
    """Both readers must understand the report and reject a false clean summary."""
    item = {"path": "agenda.txt", "receipt": "a", "state": "matched"}
    clean = {
        "record": "resume-check@1", "read_only": True, "mission_id": "agenda",
        "revision": 3, "checkpoint_sha256": "c" * 64, "status": "active",
        "artifacts": [item], "checkpoint_pending": False, "unresolved_verdicts": [],
        "result": "consistent", "uncommitted_receipts": [],
    }
    older = {k: v for k, v in clean.items() if k != "uncommitted_receipts"}
    if not accepted_by_stdlib(clean) or not accepted_by_stdlib(older):
        raise AssertionError("cannot validate the current or earlier read-only report")
    schema = load("resume-check.schema.json")
    Draft202012Validator.check_schema(schema)
    reader = Draft202012Validator(schema)
    checked = 0

    def compare(record, expected):
        nonlocal checked
        actual = accepted_by_stdlib(record), reader.is_valid(record)
        if actual != (expected, expected):
            raise AssertionError(f"report {record}: expected {expected}, observed {actual}")
        checked += 1

    def results(expected, **changes):
        for result in ("consistent", "uncovered", "attention"):
            compare(dict(clean, result=result, **changes), result == expected)

    compare(older, True)
    results("uncovered", artifacts=[])
    results("attention", checkpoint_pending=True)
    results("attention", unresolved_verdicts=["FAIL: heading"])
    results("attention", uncommitted_receipts=["new.json"])
    results("attention", uncommitted_receipts=None)
    for state in ("matched", "retired-absent", "acknowledged-sibling"):
        results("consistent", artifacts=[dict(item, state=state)])
    for state in ("mismatch", "retired-present", "sibling-change", "receipt-missing-or-invalid",
                  "receipt-unreadable", "receipt-newer-epoch"):
        changed = dict(item, state=state)
        results("attention", artifacts=[item, changed])
        results("attention" if state.startswith("receipt-") else None,
                artifacts=[dict(changed, path=None)])
    for name in older:
        compare({k: v for k, v in clean.items() if k != name}, False)
    for update in (dict(result=[]), dict(read_only=1), dict(mission_id="a\n"),
                   dict(checkpoint_pending=0), dict(revision=True), dict(revision=0),
                   dict(status="completed"), dict(unresolved_verdicts="ok"),
                   dict(uncommitted_receipts=[{}]), dict(artifacts=[[]]), dict(accepted=True),
                   dict(checkpoint_sha256="b" * 64 + "\n")):
        compare(dict(clean, **update), False)
    for field in (dict(state=[]), dict(path=[]), dict(receipt=""), dict(extra=1)):
        compare(dict(clean, artifacts=[dict(item, **field)]), False)
    print(f"{checked} resume report checks with both validators")


def check_chain_audits() -> None:
    earlier = {"record": "chain-audit@1", "read_only": True, "checkpoints": 3,
               "latest_revision": 3, "chain_ok": True, "breaks": []}
    current = dict(earlier, mission_id="agenda", latest_checkpoint_sha256="d" * 64)
    if not accepted_by_stdlib(current) or not accepted_by_stdlib(earlier):
        raise AssertionError("cannot validate current or earlier checkpoint audit")
    schema = load("chain-audit.schema.json")
    Draft202012Validator.check_schema(schema)
    reader = Draft202012Validator(schema)
    broken = dict(current, chain_ok=False, latest_checkpoint_sha256=None,
                  latest_revision=None, breaks=[{"checkpoint": "r00000001.json", "error": "bad"}])
    link = {"checkpoint": "r00000002.json", "expected_prev": "c" * 64, "observed_prev": None}
    good = [earlier, current, broken, dict(broken, latest_revision=3, breaks=[link]),
            dict(earlier, chain_ok=False, breaks=[link])]
    bad = [dict(earlier, mission_id="agenda"), dict(earlier, latest_checkpoint_sha256="d" * 64),
           dict(current, chain_ok=1), dict(current, checkpoints=True),
           dict(current, latest_revision=None), dict(current, breaks=[link]),
           dict(current, latest_checkpoint_sha256=None), dict(current, latest_checkpoint_sha256=""),
           dict(current, extra=True), dict(current, read_only=False),
           dict(broken, latest_checkpoint_sha256="d" * 64), dict(broken, breaks=[]),
           dict(broken, breaks=[{}]), dict(broken, breaks=[dict(link, error="bad")]),
           dict(broken, breaks=[dict(link, expected_prev="")])]
    # Dict equality can make chain_ok=1 appear in a list containing True.
    for records, expected in ((good, True), (bad, False)):
        for record in records:
            actual = accepted_by_stdlib(record), reader.is_valid(record)
            if actual != (expected, expected):
                raise AssertionError(f"audit {record}: expected {expected}, observed {actual}")
    print(f"{len(good) + len(bad)} chain audit checks with both validators")


def main() -> int:
    check_resume_reports()
    check_chain_audits()
    schema = load("mission-manifest.schema.json")
    Draft202012Validator.check_schema(schema)
    draft202012 = Draft202012Validator(schema)

    for section, field in FIELDS:
        actual = schema_pattern(schema, section, field)
        if actual != DECLARATION_CONTENT_PATTERN:
            raise AssertionError(
                f"{section}.{field}: schema pattern drifted from stdlib")

    # Enumerate the complete Python whitespace set rather than a hand-picked
    # sample.  The explicit shared pattern makes the result independent of the
    # host regex engine's meaning of `\s`/`\S`.
    whitespace = [chr(cp) for cp in range(sys.maxunicode + 1)
                  if chr(cp).isspace()]
    cases: list[tuple[str, list[str], bool]] = [
        ("empty-list", [], True),
        ("substantive-edge-whitespace", ["  declared boundary  "], True),
        ("mixed-substantive-and-blank", ["declared", " \t\u00a0 "], False),
        ("all-whitespace-codepoints", ["".join(whitespace)], False),
    ]
    cases.extend(
        (f"blank-u+{ord(char):04x}", [char], False)
        for char in whitespace
    )

    for section, field in FIELDS:
        for label, value, expected in cases:
            record = manifest()
            record[section][field] = value
            stdlib = accepted_by_stdlib(record)
            schema_ok = not list(draft202012.iter_errors(record))
            if stdlib != schema_ok:
                raise AssertionError(
                    f"{section}.{field}/{label}: stdlib={stdlib} "
                    f"draft202012={schema_ok}")
            if stdlib != expected:
                raise AssertionError(
                    f"{section}.{field}/{label}: expected {expected}, "
                    f"both validators returned {stdlib}")

    compound = manifest()
    for section, field in FIELDS:
        compound[section][field] = [" \t\u00a0 "]
    if accepted_by_stdlib(compound) or not list(
            draft202012.iter_errors(compound)):
        raise AssertionError("compound blank envelope was accepted")

    print(
        f"all green: {len(FIELDS)} fields x {len(cases)} parity cases "
        "+ compound control")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
