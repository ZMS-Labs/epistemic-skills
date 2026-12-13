#!/usr/bin/env python3
"""Read one unambiguous ruling set and derive the consequences of its declared facts.

A current review has explicit findings, open or resolved status and actionable
conditions. Historical scans check identity and preservation of overruled kernels
only. No mechanical check can establish that a ruling is justified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "example-run" / "arbitration.md"
FENCED_JSON_RE = re.compile(r"^\s*(`{3,}|~{3,})[ \t]*json\b(.*?)^\s*\1[ \t]*$", re.I | re.S | re.M)
RULINGS = ("UPHELD", "UPHELD-WITH-QUALIFICATIONS", "OVERRULED", "SPLIT",
           "STRUCK-UNSUPPORTED", "STRUCK-FALSE-HIGH")


class RulingSetError(ValueError):
    pass


def strict_json(text: str) -> Any:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise RulingSetError(f"DUPLICATE-KEY: {key}")
            result[key] = value
        return result

    def invalid(value):
        raise RulingSetError(f"INVALID-JSON: {value}")

    try:
        return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)
    except json.JSONDecodeError as exc:
        raise RulingSetError(f"INVALID-JSON: {exc}") from exc


def extract_ruling_set(text: str) -> dict[str, Any]:
    blocks = FENCED_JSON_RE.findall(text)
    if len(blocks) != len(re.findall(r"^[ \t]*(?:`{3,}|~{3,})[ \t]*json\b", text, re.I | re.M)):
        raise RulingSetError("INVALID-JSON: unclosed fence")
    docs = [strict_json(block) for _, block in blocks]
    sets = [d for d in docs if isinstance(d, dict) and ("ruling_set" in d or "rulings" in d)]
    if not sets:
        raise RulingSetError("RULING-SET-MISSING: no fenced ruling-set@1 JSON block")
    if len(sets) != 1 or sets[0].get("ruling_set") != "ruling-set@1":
        raise RulingSetError("RULING-SET-AMBIGUOUS: expected exactly one ruling-set@1")
    return sets[0]


def words(value: Any) -> bool:
    return isinstance(value, str) and any(ch.isalnum() for ch in value)


def valid_criterion(item: Any) -> bool:
    return (isinstance(item, dict) and words(item.get("condition")) and words(item.get("owner"))
            and isinstance(item.get("falsifier"), dict)
            and all(words(item["falsifier"].get(k)) for k in ("method", "threshold", "timeframe")))


def status(row: dict) -> str:
    value = row.get("status")
    return value.lower() if isinstance(value, str) else ""


def valid_gate(row: Any) -> bool:
    return (isinstance(row, dict) and words(row.get("gate"))
            and row.get("result") in ("PASS", "PASS-WITH-NOTES", "BLOCK")
            and isinstance(row.get("findings", []), list)
            and all(words(item) for item in row.get("findings", [])))


def saved_gates(run: Path, selected: list[str], ruling_set: dict) -> tuple[list, list]:
    """Derive from the original replies. An optional copy must agree in full."""
    if not isinstance(selected, list) or not all(words(name) for name in selected):
        raise RulingSetError("GATE-COVERAGE: expected a list of selected gate IDs")
    directory = run / "gates"
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        raise RulingSetError("GATE-INVALID: expected a local gates directory")
    paths = sorted(directory.glob("*.json"), key=lambda p: p.stem)
    if sorted(selected) != [p.stem for p in paths]:
        raise RulingSetError("GATE-COVERAGE: save one gates/<id>.json per selected gate")
    replies, refs = [], []
    for path in paths:
        if path.is_symlink() or not path.is_file():
            raise RulingSetError(f"GATE-INVALID: expected a local gate file {path.name}")
        raw = path.read_bytes()
        reply = strict_json(raw.decode("utf-8"))
        if not valid_gate(reply):
            raise RulingSetError(f"GATE-INVALID: incomplete or malformed response {path.name}")
        if reply["gate"] != path.stem:
            raise RulingSetError(f"GATE-IDENTITY: response differs from {path.name}")
        replies.append(reply)
        refs.append({"path": path.relative_to(run).as_posix(), "sha256": hashlib.sha256(raw).hexdigest()})
    if "gates" in ruling_set:
        # validate_ruling_set has already checked unique IDs and response shape.
        copies = sorted(ruling_set["gates"], key=lambda g: g["gate"])
        if [g["gate"] for g in copies] != sorted(selected):
            raise RulingSetError("GATE-COVERAGE: omit gates or include every selected response")
        # Ignore field order without treating JSON true and 1 as interchangeable.
        if json.dumps(copies, sort_keys=True, allow_nan=False) != json.dumps(
                replies, sort_keys=True, allow_nan=False):
            raise RulingSetError("GATE-MISMATCH: arbitration changed a saved response")
    return replies, refs


def validate_ruling_set(value: Any, *, historical: bool = False) -> list[str]:
    errors: list[str] = []
    if not isinstance(value, dict):
        return ["RULING-SET-TYPE: root must be an object"]
    if value.get("ruling_set") != "ruling-set@1":
        errors.append("RULING-SET-KIND: ruling_set must equal ruling-set@1")
    rulings = value.get("rulings")
    if not isinstance(rulings, list):
        return [*errors, "RULINGS-TYPE: rulings must be an array"]

    seen_ids: set[str] = set()
    for index, ruling in enumerate(rulings):
        prefix = f"rulings[{index}]"
        if not isinstance(ruling, dict):
            errors.append(f"{prefix}: ruling must be an object")
            continue
        ruling_id = ruling.get("id")
        if not isinstance(ruling_id, str) or not ruling_id.strip():
            errors.append(f"{prefix}: id must be a non-empty string")
            ruling_id = f"index-{index}"
        elif ruling_id in seen_ids:
            errors.append(f"{prefix}: duplicate ruling id {ruling_id}")
        seen_ids.add(ruling_id)

        if ruling.get("ruling") == "OVERRULED":
            kernel = ruling.get("validation_kernel")
            if not isinstance(kernel, str) or not kernel.strip() or (not historical and not words(kernel)):
                errors.append(f"VALIDATION-KERNEL-MISSING:{ruling_id}")
        if historical:
            continue
        if ruling.get("priority") not in ("P1", "P2", "P3", "P4"):
            errors.append(f"PRIORITY-INVALID:{ruling_id}")
        if not words(ruling.get("lens")):
            errors.append(f"LENS-MISSING:{ruling_id}")
        if ruling.get("ruling") not in RULINGS:
            errors.append(f"RULING-INVALID:{ruling_id}")
        if status(ruling) not in ("open", "resolved"):
            errors.append(f"STATUS-INVALID:{ruling_id}")
        if ruling.get("ruling") == "OVERRULED" and status(ruling) != "resolved":
            errors.append(f"DISMISSAL-OPEN:{ruling_id}")
        criteria = ruling.get("acceptance_criteria", [])
        needs_condition = ruling.get("priority") == "P2" and status(ruling) == "open"
        if (not isinstance(criteria, list) or (needs_condition and not criteria)
                or not all(valid_criterion(item) for item in criteria)):
            errors.append(f"CRITERIA-INVALID:{ruling_id}")
    if not historical:
        gates = value.get("gates", [])
        if (not isinstance(gates, list) or not all(valid_gate(g) for g in gates)
                or len({g["gate"] for g in gates}) != len(gates)):
            errors.append("GATE-INVALID: expected unique named results")
    return errors


def derive_verdict(rulings: list, gates=None) -> str:
    # An explicit blocker also settles the negative direction on older
    # mixed records. Only complete, recognized rows can permit advancement.
    if isinstance(rulings, list) and any(
        isinstance(row, dict) and row.get("priority") == "P1" and status(row) == "open"
        for row in rulings
    ):
        return "NO-GO"
    gates = [] if gates is None else gates
    errors = validate_ruling_set({"ruling_set": "ruling-set@1", "rulings": rulings, "gates": gates})
    if errors:
        raise RulingSetError(", ".join(errors))
    if any(g["result"] == "BLOCK" for g in gates):
        return "NO-GO"
    if any(row["priority"] == "P2" and status(row) == "open" for row in rulings):
        return "CONDITIONAL"
    return "GO"


def derive_conditions(rulings: list) -> list:
    errors = validate_ruling_set({"ruling_set": "ruling-set@1", "rulings": rulings})
    if errors:
        raise RulingSetError(", ".join(errors))
    return [criterion for row in rulings if row["priority"] == "P2" and status(row) == "open"
            for criterion in row["acceptance_criteria"]]


def validate_path(path: Path) -> list[str]:
    try:
        ruling_set = extract_ruling_set(path.read_text(encoding="utf-8"))
        errors = validate_ruling_set(ruling_set)
        if errors:
            return errors
        selection = path.parent / "prompts" / "selection.json"
        selected = []
        if selection.is_file():
            selected = strict_json(selection.read_text(encoding="utf-8"))["selection"]["gates"]
        gates, _ = saved_gates(path.parent, selected, ruling_set)
        if ruling_set.get("computed_verdict") != derive_verdict(ruling_set["rulings"], gates):
            errors.append("VERDICT-MISMATCH: check computed_verdict")
    except (OSError, ValueError, KeyError, TypeError) as error:
        return [str(error)]
    return errors


def scan(root: Path) -> int:
    """Validate every arbitration.md under root that carries a ruling-set@1 block.

    Files without the fenced block are pre-contract artifacts (the contract
    postdates the earliest committed runs); they are skipped LOUDLY, never
    silently. Check past structure only. This does not clear a current review.
    """
    if not root.is_dir():
        print(f"[FAIL] SCAN-ROOT-MISSING: {root}", file=sys.stderr)
        return 1
    failures = 0
    validated = 0
    skipped: list[Path] = []
    for path in sorted(root.rglob("arbitration.md")):
        try:
            text = path.read_text(encoding="utf-8")
            if (not any(k in text for k in ("ruling_set", "ruling-set@", '"rulings"'))
                    and not FENCED_JSON_RE.search(text)):
                skipped.append(path)
                continue
            ruling_set = extract_ruling_set(text)
        except (OSError, ValueError) as error:
            print(f"[FAIL] {path}: {error}", file=sys.stderr)
            failures += 1
            continue
        errors = validate_ruling_set(ruling_set, historical=True)
        if errors:
            failures += 1
            for error in errors:
                print(f"[FAIL] {path}: {error}", file=sys.stderr)
        else:
            validated += 1
            print(f"[PASS] {path}")
    for path in skipped:
        print(f"[SKIP] {path}: no ruling-set@1 block (pre-contract artifact)")
    print(f"Historical structure only. ruling-set scan: {validated} validated, {len(skipped)} pre-contract skipped, "
          f"{failures} failed under {root}")
    return 1 if failures else 0


def self_test() -> int:
    failures = 0
    positive = validate_path(EXAMPLE)
    if positive:
        failures += 1
        print(f"[FAIL] shipped example: {positive}")
    else:
        print("[PASS] shipped example preserves validation kernels")

    value = extract_ruling_set(EXAMPLE.read_text(encoding="utf-8"))
    planted = json.loads(json.dumps(value))
    for ruling in planted["rulings"]:
        if ruling.get("ruling") == "OVERRULED":
            ruling.pop("validation_kernel", None)
    negative = validate_ruling_set(planted)
    if not any(error.startswith("VALIDATION-KERNEL-MISSING:") for error in negative):
        failures += 1
        print(f"[FAIL] planted missing kernel was not rejected: {negative}")
    else:
        print("[PASS] planted missing kernel fails closed")

    print(f"validate_ruling_set self-test: {'PASS' if failures == 0 else 'FAIL'}")
    return 0 if failures == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arbitration", type=Path)
    parser.add_argument("--scan", type=Path, metavar="DIR")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        return self_test()
    if args.scan is not None:
        return scan(args.scan)
    if args.arbitration is None:
        print("ERROR: --arbitration, --scan, or --self-test is required", file=sys.stderr)
        return 2

    errors = validate_path(args.arbitration)
    for error in errors:
        print(f"[FAIL] {error}", file=sys.stderr)
    if errors:
        return 1
    print(f"[PASS] {args.arbitration}: current ruling structure and verdict agree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
