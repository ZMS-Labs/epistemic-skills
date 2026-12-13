"""Score short, closed-choice declarations using each battery's vocabulary."""
from pathlib import Path
from runpy import run_path

shared = run_path(str(Path(__file__).with_name("review_rows.py")))
parse_responses = shared["parse_responses"]


def same(actual, expected):
    # JSON true and 1 are different answers.
    return type(actual) is type(expected) and actual == expected


def check_fixtures(fixtures, rules):
    """Reject a damaged answer key before trying to grade any replies."""
    if not isinstance(fixtures, list) or not fixtures:
        raise ValueError("expected a nonempty fixture array")
    seen = set()
    for index, case in enumerate(fixtures):
        if (not isinstance(case, dict) or getattr(case, "duplicate", False)
                or case.keys() != {"id", "scenario", "expected_action", "expected"}
                or not all(isinstance(case[k], str) and case[k].strip()
                           for k in ("id", "scenario", "expected_action"))):
            raise ValueError(f"malformed fixture at index {index}")
        key, action, expected = case["id"], case["expected_action"], case["expected"]
        if key in seen:
            raise ValueError(f"{key}: duplicate fixture")
        seen.add(key)
        fields = {} if action == "no-fire" else rules.get(action)
        if fields is None or not isinstance(expected, dict) or fields.keys() != expected.keys():
            raise ValueError(f"{key}: invalid action or expected fields")
        for name, choices in fields.items():
            if not any(same(expected[name], choice) for choice in choices):
                raise ValueError(f"{key}: invalid expected {name}")


def score(fixtures, responses, rules):
    check_fixtures(fixtures, rules)

    def validate(case, row, failures):
        for name, value in case["expected"].items():
            if not same(row.get(name), value):
                failures.append(f"{case['id']}: expected {name} {value!r}, got {row.get(name)!r}")

    # Within each battery all firing actions share the same field names.
    fields = set(next(iter(rules.values())))
    if any(rule.keys() != fields for rule in rules.values()):
        raise ValueError("firing actions must have the same fields")
    return shared["score_rows"](fixtures, responses, {"no-fire", *rules}, fields, validate)


def main(source, rules):
    def grade(fixtures, responses):
        return score(fixtures, responses, rules)

    return shared["review_main"](__doc__, Path(source).with_name("fixtures.json"), grade)
