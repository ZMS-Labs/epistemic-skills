#!/usr/bin/env python3
"""Public trigger and scope controls for resolve/derivation."""
from pathlib import Path
from runpy import run_path

selection = run_path(str(Path(__file__).resolve().parents[5] / "evals/selection.py"))
parse_responses = selection["parse_responses"]
RULES = {
    level: {"implication": ("follows", "counterexample", "insufficient-premises")}
    for level in ("focused", "standard", "high-assurance")
}


def score(fixtures, responses):
    return selection["score"](fixtures, responses, RULES)


if __name__ == "__main__":
    raise SystemExit(selection["main"](__file__, RULES))
