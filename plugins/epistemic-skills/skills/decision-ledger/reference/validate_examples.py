#!/usr/bin/env python3
"""Stdlib validator for ledger-entry@1 examples and durable JSONL stores.

The implementation checks the closed ``ledger-entry.schema.json`` contract
without a general JSON Schema dependency. The ledger also requires nonblank
text, correctly shaped supersedes IDs and unambiguous JSON object keys.
It checks the store-level invariants the schema cannot express:
unique ids, durable-only committed entries, non-dangling supersedes links,
acyclic supersession, and one head per connected supersession component.

This is structural validation only.  It makes no truth, authorization, or
freshness claim about a well-formed entry.
"""
from __future__ import annotations

import argparse
from graphlib import CycleError, TopologicalSorter
import json
import re
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[4]
DEFAULT_LEDGER = REPO_ROOT / ".ledger" / "entries.jsonl"

REQUIRED = {
    "entry",
    "id",
    "at",
    "type",
    "statement",
    "because",
    "supersedes",
    "revisit_when",
    "durability",
}
OPTIONAL = {"synthetic", "session", "recurrence_risk", "failure_chain"}
ALLOWED = REQUIRED | OPTIONAL
CHAIN_REQUIRED = {
    "prompting_event",
    "vulnerabilities",
    "links",
    "target_failure",
    "consequences",
    "earliest_interruptible_link",
    "replacement_behavior",
    "rehearsal_fixture",
}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*-[0-9]{8}-[0-9]+$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")


def parse_json(text: str) -> Any:
    """Decode each key before checking uniqueness, including in nested objects."""
    def unique_fields(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate key {key!r}")
            obj[key] = value
        return obj

    def invalid_constant(token):
        raise ValueError(f"invalid JSON constant {token}")

    return json.loads(text, object_pairs_hook=unique_fields, parse_constant=invalid_constant)


def nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def nonempty_list(value: Any) -> bool:
    return isinstance(value, list) and bool(value) and all(nonempty(item) for item in value)


def validate(entry: Any) -> list[str]:
    """Check one entry, including the cycle visible without a target store."""

    errors: list[str] = []
    if not isinstance(entry, dict):
        return ["root must be an object"]
    if any(not isinstance(key, str) for key in entry):
        return ["entry property names must be strings"]

    missing = sorted(REQUIRED - entry.keys())
    unknown = sorted(entry.keys() - ALLOWED)
    if missing:
        errors.append(f"missing required fields: {', '.join(missing)}")
    if unknown:
        errors.append(f"additional properties are forbidden: {', '.join(unknown)}")

    if entry.get("entry") != "ledger-entry@1":
        errors.append("entry must equal ledger-entry@1")

    identifier = entry.get("id")
    if not isinstance(identifier, str) or ID_RE.fullmatch(identifier) is None:
        errors.append("id must match <slug>-<YYYYMMDD>-<seq>")

    at = entry.get("at")
    if not isinstance(at, str) or DATE_RE.fullmatch(at) is None:
        errors.append("at must match YYYY-MM-DD")

    if "synthetic" in entry and not isinstance(entry.get("synthetic"), bool):
        errors.append("synthetic must be boolean")
    if "session" in entry and not nonempty(entry.get("session")):
        errors.append("session must be a non-empty string")

    if entry.get("type") not in ("decision", "assumption", "correction"):
        errors.append("invalid type")
    for field in ("statement", "because", "revisit_when"):
        if not nonempty(entry.get(field)):
            errors.append(f"{field} must be a non-empty string")

    supersedes = entry.get("supersedes")
    if not isinstance(supersedes, list) or not all(
        isinstance(item, str) and ID_RE.fullmatch(item) is not None for item in supersedes
    ):
        errors.append("supersedes must be an array of ledger-entry ids")
    elif identifier in supersedes:
        errors.append("supersedes cycle: an entry cannot supersede itself")

    if entry.get("durability") not in ("durable", "session-only"):
        errors.append("invalid durability")

    recurrence = entry.get("recurrence_risk")
    chain = entry.get("failure_chain")
    if "recurrence_risk" in entry and not isinstance(recurrence, bool):
        errors.append("recurrence_risk must be boolean")
    if "recurrence_risk" in entry and entry.get("type") != "correction":
        errors.append("recurrence_risk is correction-only")
    if "failure_chain" in entry and entry.get("type") != "correction":
        errors.append("failure_chain is correction-only")
    if recurrence is True and "failure_chain" not in entry:
        errors.append("recurrent correction requires failure_chain")

    if "failure_chain" in entry:
        if not isinstance(chain, dict):
            errors.append("failure_chain must be an object")
        elif any(not isinstance(key, str) for key in chain):
            errors.append("failure_chain property names must be strings")
        else:
            missing_chain = sorted(CHAIN_REQUIRED - chain.keys())
            unknown_chain = sorted(chain.keys() - CHAIN_REQUIRED)
            if missing_chain:
                errors.append(f"failure_chain missing: {', '.join(missing_chain)}")
            if unknown_chain:
                errors.append(
                    "failure_chain additional properties are forbidden: "
                    + ", ".join(unknown_chain)
                )
            for field in sorted(CHAIN_REQUIRED):
                value = chain.get(field)
                if field in {"vulnerabilities", "links"}:
                    if not nonempty_list(value):
                        errors.append(
                            f"failure_chain.{field} must be a non-empty string array"
                        )
                elif not nonempty(value):
                    errors.append(f"failure_chain.{field} must be a non-empty string")
    return errors


def validate_store(entries: list[dict[str, Any]]) -> list[str]:
    """Check both individual records and their durable-store invariants."""
    if not isinstance(entries, list):
        return ["store must be a list of entries"]
    return _validate_rows(enumerate(entries, 1))[1]


def _validate_rows(rows: Iterable[tuple[int, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    """Keep original line coordinates even when earlier records are malformed."""
    entries = []
    errors: list[str] = []
    by_id: dict[str, dict[str, Any]] = {}
    for index, entry in rows:
        problems = validate(entry)
        if problems:
            errors.extend(f"line {index}: {problem}" for problem in problems)
            continue
        entries.append(entry)
        identifier = entry["id"]
        if identifier in by_id:
            errors.append(f"line {index}: duplicate id {identifier}")
        else:
            by_id[identifier] = entry
        if entry.get("durability") == "session-only":
            errors.append(
                f"line {index}: session-only entry {identifier} may not be committed to the durable store"
            )

    graph: dict[str, list[str]] = {}
    undirected: dict[str, set[str]] = {identifier: set() for identifier in by_id}
    for identifier, entry in by_id.items():
        parents = entry["supersedes"]
        graph[identifier] = parents
        for parent in parents:
            if parent not in by_id:
                errors.append(f"{identifier}: dangling supersedes id {parent}")
                continue
            undirected[identifier].add(parent)
            undirected[parent].add(identifier)

    # A valid history can exceed Python's recursion limit. graphlib checks
    # cycles iteratively and reports them in predecessor-to-successor order.
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        errors.append("supersedes cycle: " + " -> ".join(reversed(error.args[1])))

    superseded = {
        parent
        for parents in graph.values()
        for parent in parents
        if parent in by_id
    }
    component_seen: set[str] = set()
    for start in sorted(by_id):
        if start in component_seen:
            continue
        stack = [start]
        component: set[str] = set()
        while stack:
            current = stack.pop()
            if current in component:
                continue
            component.add(current)
            stack.extend(undirected.get(current, set()) - component)
        component_seen |= component
        heads = sorted(component - superseded)
        if len(heads) != 1:
            errors.append(
                f"supersedes component {sorted(component)} must have exactly one head; got {heads}"
            )
    return entries, errors


def _read_lines(lines: Iterable[bytes]) -> tuple[list[dict[str, Any]], list[str]]:
    rows = []
    errors: list[str] = []
    for line_number, raw_line in enumerate(lines, 1):
        if not raw_line.strip():
            continue
        try:
            rows.append((line_number, parse_json(raw_line.decode("utf-8"))))
        except (ValueError, RecursionError) as error:
            errors.append(f"line {line_number}: malformed JSON: {error}")
    entries, store_errors = _validate_rows(rows)
    return entries, errors + store_errors


def read_jsonl(path: Path) -> tuple[list[dict[str, Any]], list[str]]:
    # Split only on physical lines. Unicode line separators are valid string data.
    try:
        with path.open("rb") as stream:
            return _read_lines(stream)
    except OSError as error:
        return [], [f"cannot read ledger: {error}"]


def regression_errors(base: dict[str, Any]) -> list[str]:
    """Exercise the real decoder, record checks and graph without writing a ledger."""
    failed = []
    plain = {k: v for k, v in base.items() if k not in ("recurrence_risk", "failure_chain")}
    for key, value in (("recurrence_risk", None), ("failure_chain", None),
                       ("session", None), ("synthetic", None), ("recurrence_risk", 1),
                       ("type", []), ("durability", {}), ("supersedes", None),
                       ("supersedes", [[]]), ("failure_chain", [])):
        malformed = {**plain, key: value}
        if not validate(malformed) or not validate_store([malformed]):
            failed.append(f"accepted {key}={value!r}")
    if validate(plain) or validate({**plain, "recurrence_risk": False}):
        failed.append("optional correction fields cannot be omitted")

    # Every last occurrence is valid. Ordinary json.loads would silently
    # discard the first occurrence and accept these conflicting records.
    raw = json.dumps(base, separators=(",", ":"))
    for duplicate in (
        '{"durability":"session-only",' + raw[1:],
        r'{"supe\u0072sedes":["missing-20260722-001"],' + raw[1:],
        raw.replace('"failure_chain":{', r'"failure_chain":{"li\u006eks":[],'),
    ):
        accepted, errors = _read_lines([duplicate.encode()])
        if accepted or not any("duplicate key" in error for error in errors):
            failed.append("duplicate key was not reported")
    line = json.dumps({**plain, "statement": "before\u2028after"}, ensure_ascii=False).encode()
    accepted, errors = _read_lines([b"\xff", line, line])
    if len(accepted) != 2 or not any(e.startswith("line 3: duplicate id") for e in errors):
        failed.append("lost original source line numbers")
    if not any(e.startswith("line 1: malformed JSON") for e in errors):
        failed.append("invalid UTF-8 was not reported")

    left = {**plain, "id": "a-20260722-001", "supersedes": [base["id"]]}
    right = {**left, "id": "b-20260722-001"}
    merged = {**plain, "id": "c-20260722-001", "supersedes": [left["id"], right["id"]]}
    if validate_store([base, left, right, merged]):
        failed.append("valid merged history rejected")
    for reason, rows in (
        ("root must be an object", [[]]),
        ("session-only", [{**plain, "durability": "session-only"}]),
        ("dangling", [left]),
        ("one head", [base, left, right]),
        ("cycle", [{**plain, "supersedes": [left["id"]]}, left]),
    ):
        if not any(reason in error for error in validate_store(rows)):
            failed.append(f"store did not flag {reason}")
    return failed


def check_examples() -> int:
    failures = 0
    base = None
    for path in sorted(ROOT.glob("example-*.json")):
        try:
            entry = parse_json(path.read_text(encoding="utf-8"))
            errors = validate(entry)
            if not errors and path.name == "example-correction-with-chain.json":
                base = entry
        except (OSError, ValueError, RecursionError) as error:
            errors = [str(error)]
        print(
            f"[{'PASS' if not errors else 'FAIL'}] {path.name}: "
            f"{'; '.join(errors) if errors else 'valid'}"
        )
        failures += bool(errors)

    if base is None or "failure_chain" not in base:
        print("[FAIL] valid correction example with failure_chain required for regression checks")
        return failures + 1
    planted = {
        "recurrent correction without chain": {
            key: value for key, value in base.items() if key != "failure_chain"
        },
        "chain on decision": {**base, "type": "decision"},
        "unknown property": {**base, "verdict": "GO"},
        "bad id": {**base, "id": "not-an-entry-id"},
    }
    for name, payload in planted.items():
        errors = validate(payload)
        passed = bool(errors)
        print(
            f"[{'PASS' if passed else 'FAIL'}] planted {name}: "
            f"{'; '.join(errors) if errors else 'unexpectedly valid'}"
        )
        failures += not passed
    regressions = regression_errors(base)
    print(f"[{'FAIL' if regressions else 'PASS'}] JSON, record and store regression checks")
    for failure in regressions:
        print(f"  - {failure}")
    return failures + len(regressions)


def check_ledger(path: Path) -> int:
    if not path.is_file():
        # Portability note (gauntlet R12): a copied plugin tree outside the
        # repository has no durable store at the derived default path. Failing
        # is still correct (store validation is the default on purpose), but
        # the message must say how to proceed, not just that a file is absent.
        print(
            f"[FAIL] durable ledger: no store at {path} — this checkout has no "
            "durable ledger at the default location; pass --ledger <path> to "
            "validate a store elsewhere, or --examples-only to validate only "
            "the shipped examples"
        )
        return 1
    entries, errors = read_jsonl(path)
    print(
        f"[{'PASS' if not errors else 'FAIL'}] durable ledger {path}: "
        f"{len(entries)} valid entries"
    )
    for error in errors:
        print(f"  - {error}")
    return bool(errors)


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--ledger",
        type=Path,
        default=DEFAULT_LEDGER,
        help="durable JSONL store to validate (default: repository .ledger/entries.jsonl)",
    )
    parser.add_argument(
        "--examples-only",
        action="store_true",
        help="run fixture checks without validating a durable store",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    failures = check_examples()
    if not args.examples_only:
        failures += check_ledger(args.ledger)
    print(f"\nRESULT: {'PASS' if failures == 0 else 'FAIL'}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
