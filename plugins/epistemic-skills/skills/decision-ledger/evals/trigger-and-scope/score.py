#!/usr/bin/env python3
"""Public trigger and scope controls for decision-ledger."""
from pathlib import Path
from runpy import run_path

selection = run_path(str(Path(__file__).resolve().parents[4] / "evals/selection.py"))
parse_responses = selection["parse_responses"]
RULES = {
    "persist": {"disposition": ("complete-record", "append-entry", "session-only"),
                "independent_work": (False, True)},
    "resume": {"disposition": ("proceed", "hold"), "independent_work": (False, True)},
    "outcome-review": {"disposition": ("confirmed", "contradicted", "unresolved"),
                       "independent_work": (False, True)},
}


def score(fixtures, responses):
    return selection["score"](fixtures, responses, RULES)


if __name__ == "__main__":
    raise SystemExit(selection["main"](__file__, RULES))
