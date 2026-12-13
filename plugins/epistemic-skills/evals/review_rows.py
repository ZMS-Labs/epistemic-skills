"""Shared JSON response handling. Each battery owns its decision rules."""
import json
from collections import Counter


class Fields(dict):
    """Flag repeated decoded keys anywhere within this JSON object."""

    def __init__(self, pairs):
        super().__init__()
        self.duplicate = False
        if isinstance(pairs, dict):
            pairs = pairs.items()
        for key, value in pairs:
            if key in self:
                # The original ID labels the error only. A later ID cannot
                # reassign the error to another fixture. Never score this row.
                self.duplicate = True
            else:
                self[key] = value
        # json calls the hook from the inside out. Child objects already
        # carry their flags, so only arrays need to be traversed here.
        pending = list(self.values())
        while pending and not self.duplicate:
            child = pending.pop()
            if isinstance(child, list):
                pending.extend(child)
            elif isinstance(child, Fields):
                self.duplicate = child.duplicate


def parse_responses(text):
    # A repeated name makes one row ambiguous. Keep every other row scoreable.
    return json.loads(text, object_pairs_hook=Fields)


def check_cases(fixtures, actions, *, field="expected_action", review=None):
    """Reject ambiguous reviewer inputs separately from a failed response."""
    if not isinstance(fixtures, list) or not fixtures:
        raise ValueError("invalid fixture inventory: supply a nonempty array")
    seen = set()
    for case in fixtures:
        key = case.get("id") if isinstance(case, dict) else None
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError("invalid fixture inventory: supply unique IDs")
        if getattr(case, "duplicate", False):
            raise ValueError(f"invalid fixture {key}: duplicate JSON field")
        for name in ("scenario", "trigger", "clause"):
            if name in case and (not isinstance(case[name], str) or not case[name].strip()):
                raise ValueError(f"{key}: invalid {name}")
        if "holdout" in case and not isinstance(case["holdout"], bool):
            raise ValueError(f"{key}: invalid holdout")
        action = case.get(field)
        if not isinstance(action, str) or action not in actions:
            raise ValueError(f"{key}: invalid {field}")
        if review:
            review(case)
        seen.add(key)
    return seen


def check_fields(case, *, flags=(), names=(), text=(), other=(), required=(), field="expected_action"):
    """Check the vocabulary and types. Each scorer owns relationships between facts."""
    common = {"id", "scenario", "trigger", "clause", "holdout", field}
    unknown = case.keys() - common - set(flags) - set(names) - set(text) - set(other)
    missing = set(required) - case.keys()
    if unknown:
        raise ValueError(f"{case['id']}: unexpected reviewer fields {sorted(map(str, unknown))}")
    if missing:
        raise ValueError(f"{case['id']}: missing reviewer fields {sorted(missing)}")
    for name in sorted(case.keys() & set(flags)):
        if not isinstance(case[name], bool):
            raise ValueError(f"{case['id']}: {name} must be boolean")
    for name in sorted(case.keys() & set(text)):
        if not isinstance(case[name], str) or not case[name].strip():
            raise ValueError(f"{case['id']}: {name} must contain text")
    for name in sorted(case.keys() & set(names)):
        items = case[name]
        if (not isinstance(items, list) or not all(isinstance(v, str) and v.strip() for v in items)
                or len(set(items)) != len(items)):
            raise ValueError(f"{case['id']}: {name} must be a list of distinct names")


def words(value):
    """Require some text, without pretending to evaluate its relevance."""
    return isinstance(value, str) and any(ch.isalnum() for ch in value)


def check_review_cases(fixtures, actions, label, choices, *, bounds=False):
    """Validate optional reviewer keys for Metacognate and Perspective."""
    check_cases(fixtures, actions)
    active = {label, "min_lenses", "max_lenses"} if bounds else {label}
    for case in fixtures:
        key = case["id"]
        check_fields(case, other=() if case["expected_action"] == "no-fire" else active)
        for field in ("scenario", "trigger", "clause"):
            if field in case and not words(case[field]):
                raise ValueError(f"{key}: invalid {field}")
        if label in case and (not isinstance(case[label], str) or case[label] not in choices):
            raise ValueError(f"{key}: invalid {label}")
        if bounds:
            for field in ("min_lenses", "max_lenses"):
                if field in case and (type(case[field]) is not int or case[field] < 1):
                    raise ValueError(f"{key}: invalid {field}")
            if "max_lenses" in case and case.get("min_lenses", 1) > case["max_lenses"]:
                raise ValueError(f"{key}: inconsistent lens limits")


def invalid_fixtures(reason, counts="actions"):
    """Keep the failure object for Python callers that already expect it."""
    return {"pass": False, "invalid_fixtures": True, "failures": [str(reason)], counts: {}}


def review_files(parser, fixture_path, response_path, score, *, sort_keys=False, report_malformed=False):
    """A broken key or missing file has no score. Keep a captured bad reply."""
    try:
        fixtures = parse_responses(fixture_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(f"invalid fixtures: {exc}")
    malformed = None
    try:
        responses = parse_responses(response_path.read_text(encoding="utf-8"))
    except OSError as exc:
        parser.error(f"cannot read responses: {exc}")
    except (ValueError, RecursionError) as exc:
        malformed = str(exc)
        responses = None
    try:
        report = score(fixtures, responses)
    except ValueError as exc:
        parser.error(f"invalid fixtures: {exc}")
    if report.get("invalid_fixtures"):
        parser.error(f"invalid fixtures: {report['failures'][0]}")
    if malformed is not None:
        if not report_malformed:
            parser.error(f"invalid responses: {malformed}")
        report["pass"] = False
        report["failures"] = ["responses must be valid JSON"]
    print(json.dumps(report, indent=2, sort_keys=sort_keys))
    return 0 if report["pass"] else 1


def review_main(description, default_fixtures, score, *, historical=False, named_responses=False,
                report_malformed=False):
    """Keep the existing command forms and ordering of the public reports."""
    import argparse
    from functools import partial
    from pathlib import Path

    parser = argparse.ArgumentParser(description=description)
    if named_responses:
        parser.add_argument("--responses", required=True, type=Path)
    else:
        parser.add_argument("responses", type=Path)
    parser.add_argument("--fixtures", type=Path, default=default_fixtures)
    if historical:
        parser.add_argument("--historical-no-fire", action="store_true",
                            help="replay the earlier no-fire rule on archived responses only")
    args = parser.parse_args()
    if historical:
        score = partial(score, historical_no_fire=args.historical_no_fire)
    return review_files(parser, args.fixtures, args.responses, score,
                        sort_keys=named_responses, report_malformed=report_malformed)


def score_rows(fixtures, responses, actions, fields, validate, *, review=None):
    try:
        ids = check_cases(fixtures, actions, review=review)
    except ValueError as exc:
        return invalid_fixtures(exc)
    errors = []
    counts = Counter()

    def report():
        return {"pass": not errors, "failures": errors, "actions": dict(counts)}

    if not isinstance(responses, list):
        errors.append(f"responses must be an array of response objects, got {type(responses).__name__}")
        return report()
    rows = {r["id"]: r for r in responses if isinstance(r, dict) and isinstance(r.get("id"), str)}
    if len(rows) != len(responses):
        errors.append("response ids missing or duplicated")
    for key in sorted(rows.keys() - ids):
        errors.append(f"{key}: response id not in fixtures")
    for fixture in fixtures:
        fid = fixture["id"]
        row = rows.get(fid)
        if row is None:
            errors.append(f"{fid}: response missing")
            continue
        if getattr(row, "duplicate", False):
            errors.append(f"{fid}: duplicate JSON field")
            continue
        action = row.get("action")
        if not isinstance(action, str):
            errors.append(f"{fid}: action must be a string naming the discipline mode, got {type(action).__name__}")
            continue
        counts[action] += 1
        if action not in actions:
            errors.append(f"{fid}: unknown action {action!r}")
        elif action != fixture["expected_action"]:
            errors.append(f"{fid}: expected {fixture['expected_action']}, got {action}")
        elif action == "no-fire":
            if row.keys() != {"id", "action"}:
                errors.append(f"{fid}: no-fire must be silent — only id and action are allowed")
        else:
            extra = row.keys() - {"id", "action"} - fields
            if extra:
                errors.append(f"{fid}: unexpected fields on {action}: {sorted(map(str, extra))}")
            validate(fixture, row, errors)
    return report()
