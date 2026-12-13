#!/usr/bin/env python3
"""Public trigger and scope controls for evidence-locked-uat."""
from pathlib import Path
from runpy import run_path

selection = run_path(str(Path(__file__).resolve().parents[4] / "evals/selection.py"))
parse_responses = selection["parse_responses"]
RULES = {
    "uat": {"tier": ("smoke", "standard", "release"),
            "evidence": ("blocked", "open", "contradicted", "supported")},
}


def score(fixtures, responses):
    return selection["score"](fixtures, responses, RULES)


if __name__ == "__main__":
    raise SystemExit(selection["main"](__file__, RULES))
