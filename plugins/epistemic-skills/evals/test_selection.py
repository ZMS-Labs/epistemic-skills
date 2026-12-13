"""Shared mutation checks, run from each selection battery's tests/run_tests.py."""
from runpy import run_path


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def check(battery):
    module = run_path(str(battery / "score.py"))
    parse, score, rules = (module[name] for name in ("parse_responses", "score", "RULES"))
    fixtures = parse((battery / "fixtures.json").read_text(encoding="utf-8"))
    replies = parse((battery / "examples/balanced.json").read_text(encoding="utf-8"))
    contract = (battery / "README.md").read_text(encoding="utf-8").split(
        "## Live-epoch response contract\n")[1].split("\n## ")[0]

    def rejects(rows):
        require(not score(fixtures, rows)["pass"], rows)

    def invalid(cases):
        try:
            score(cases, replies)
        except ValueError:
            return
        raise AssertionError(cases)

    valid = score(fixtures, replies[::-1])
    require(valid["pass"], valid)
    require(set(valid["actions"]) == {"no-fire", *rules}, valid)
    require(len({case["scenario"] for case in fixtures}) == len(fixtures), "duplicate scenario")
    for action, fields in rules.items():
        effects = {tuple(row[k] for k in fields) for row in replies if row["action"] == action}
        require(len(effects) >= 2, f"{action} has no contrast")
        for choices in fields.values():
            for choice in choices:
                literal = str(choice).lower() if isinstance(choice, bool) else choice
                require(f"`{literal}`" in contract, literal)
    for key in {"id", "action", "no-fire", *rules, *next(iter(rules.values()))}:
        require(f"`{key}`" in contract, key)

    rejects(replies[1:])
    rejects(replies + replies[:1])
    rejects([dict(id=r["id"], action="no-fire") for r in replies])
    rejects([dict(id=r["id"], action=r["action"]) for r in replies])
    invalid([])
    invalid(fixtures + fixtures[:1])
    invalid(parse('[{"id":"x","scenario":"x","expected_action":"no-fire",'
                  '"expected_action":"no-fire","expected":{}}]'))
    for i, row in enumerate(replies):
        def replace(**fields):
            return replies[:i] + [dict(row, **fields)] + replies[i+1:]

        rejects(replace(explanation="unrequested"))
        if row["action"] == "no-fire":
            continue
        for name, choices in rules[row["action"]].items():
            rejects(replace(**{name: next(value for value in choices if value != row[name])}))
            rejects(replace(**{name: int(row[name]) if isinstance(row[name], bool) else []}))
            rejects(replies[:i] + [{k: v for k, v in row.items() if k != name}] + replies[i+1:])

    for case in fixtures:
        invalid([dict(case, expected_action="unknown")])
        invalid([dict(case, expected=dict(case["expected"], extra=False))])
        for key, value in case["expected"].items():
            bad = int(value) if isinstance(value, bool) else "invalid"
            invalid([dict(case, expected=dict(case["expected"], **{key: bad}))])
    print(f"{battery.parents[1].name} selection checks: PASS")
