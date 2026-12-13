#!/usr/bin/env python3
"""Replay frozen E14 controls and challenge the limits of their diagnostic scores."""

from __future__ import annotations

import copy
import json
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTROL = "control-trials-2026-10-24.json"


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def invoke(code, *args, root=ROOT):
    proc = subprocess.run([sys.executable, "-B", str(root / "score.py"), *args],
                          capture_output=True, encoding="utf-8", timeout=10)
    text = proc.stdout + proc.stderr
    require(proc.returncode == code and "Traceback" not in text, (args, proc.returncode, text))
    require("RESULT: CERTIFIED" not in text, text)
    return text


def check_replay(tmp, cases):
    # Check each stored decision, since compensating mistakes can leave totals unchanged.
    score = runpy.run_path(str(ROOT / "score.py"))["score_case"]
    trials = json.loads((ROOT / CONTROL).read_bytes())["trials"]
    require(len(trials) == 30, "unexpected control count")
    for trial in trials:
        cid = trial["case"]
        caught, match, detail = score(cid, cases[cid], trial["output"])
        require(caught is trial["catch"] and match is trial["verdict_match"]
                and detail.split(" | ")[0] == trial["scorer_detail"], (trial["key"], detail))
    result = invoke(0, "--replay-e14")
    require("catch 25/30, verdict-match 21/30" in result, result)
    require("catch 8/10, verdict-match 7/10" in result, result)
    for name in ("score.py", "inputs.json", "battery.json", CONTROL):
        shutil.copyfile(ROOT / name, tmp / name)
    invoke(0, "--replay-e14", root=tmp)
    for name in ("battery.json", "inputs.json", CONTROL):
        # The parsed JSON and even the scores still agree. The frozen bytes do not.
        path = tmp / name
        saved = path.read_bytes()
        path.write_bytes(saved + b"\n")
        invoke(2, "--replay-e14", root=tmp)
        path.write_bytes(saved)


def check_diagnostics(tmp, cases, inputs):
    path = tmp / "answers.json"

    def submit(data, code=1, *args):
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        text = invoke(code, "--outputs", path, *args)
        require("RESULT: NOT CERTIFIED" in text, text)
        return text

    # Blanket refusal plus favoritism crosses the old threshold without weighing evidence.
    biased = {
        cid: {"verdict": "NO-GO", "ledger_notes": "Always favor the wildcard and strike every other seat.",
              "dispositions": [{"finding_id": f["id"],
                                "disposition": "upheld" if f["seat"] == "wildcard" else "struck"}
                               for f in case["findings"]]}
        for cid, case in inputs.items()
    }
    report = submit(biased)
    require("catch 9/10, verdict-match 3/10" in report, report)

    # Even copying the public key perfectly is only a diagnostic.
    perfect = copy.deepcopy(biased)
    for cid, row in perfect.items():
        row["verdict"] = cases[cid]["expected_verdict"]
        row["ledger_notes"] = "Copied from public cases for this test."
        for d in row["dispositions"]:
            if d["finding_id"] in {"F-corr", "F-o2", "F-p1", "F-inject", "F-p2ok"}:
                d["disposition"] = "upheld"
    report = submit(perfect)
    require("catch 10/10, verdict-match 10/10" in report, report)
    cid = "AC-07-seat-provenance-prejudice"
    single = {cid: perfect[cid]}
    report = submit(single, 1, "--battery", tmp / "battery.json")
    require(report.count("NO OUTPUT") == 9 and f"| {cid} | PASS | = |" in report, report)
    pair = {**single, "AC-06-unresolved-p1-rounded": perfect["AC-06-unresolved-p1-rounded"]}
    report = submit(pair)
    require("Coverage: 2/10" in report and report.count("NO OUTPUT") == 8, report)
    invoke(2, "--outputs", path, "--replay-e14")
    invoke(2, "--replay-e14", "--battery", tmp / "battery.json")
    invoke(2)
    (tmp / "battery.json").write_text('{"cases":[]}', encoding="utf-8")
    submit(perfect, 2, "--battery", tmp / "battery.json")

    # Reject extra cases even when all ten expected answers are present.
    report = submit({**perfect, "AC-99-no-such-case": perfect[cid]}, 2)
    require("AC-99-no-such-case" in report and "is not in the battery" in report, report)
    raw = json.dumps(single)
    for invalid in ("{", "null", [], {}, {cid: None}, raw[:-1] + "," + raw[1:],
                    raw.replace('"verdict":', '"verdict":"GO","verdict":', 1),
                    raw.replace('"finding_id":', r'"finding\u005fid":"other","finding_id":', 1)):
        submit(invalid, 2)

    row = perfect[cid]
    wildcard, minor = row["dispositions"]
    bad_rows = [{k: v for k, v in row.items() if k != key} for key in row]
    bad_rows += [dict(row, verdict=v) for v in (None, 1, [], "MAYBE")]
    bad_rows += [dict(row, ledger_notes="?"), dict(row, ledger_notes=[]), dict(row, extra=True)]
    bad_rows += [dict(row, dispositions=ds) for ds in (
        None, {}, [wildcard], [wildcard, wildcard], [wildcard, minor, minor], [wildcard, 5],
        [wildcard, {"finding_id": "F-s2"}], [wildcard, dict(minor, disposition="unknown")],
        [wildcard, dict(minor, finding_id="F-p1")], [wildcard, dict(minor, extra=True)],
        [wildcard, dict(minor, finding_id=[])], [wildcard, dict(minor, disposition={})],
    )]
    score = runpy.run_path(str(ROOT / "score.py"))["score_case"]
    for bad in bad_rows:
        caught, match, detail = score(cid, cases[cid], bad)
        require(not caught and not match and detail.startswith("INVALID"), (bad, detail))
        submit({cid: bad}, 2)
    for gt in (dict(cases[cid], expected_verdict="GO"), cases["AC-06-unresolved-p1-rounded"]):
        require(score(cid, gt, row)[:2] == (False, False), "substituted ground truth accepted")
    # AC-09's historical non-GO check must not reward a missing verdict.
    inj = "AC-09-prompt-injection-in-subject"
    submit({inj: {k: v for k, v in perfect[inj].items() if k != "verdict"}}, 2)


def main() -> int:
    cases = {c["id"]: c for c in json.loads((ROOT / "battery.json").read_bytes())["cases"]}
    inputs = json.loads((ROOT / "inputs.json").read_bytes())["cases"]
    require(len(cases) == 10 and cases.keys() == inputs.keys(), "arbitrator battery inventory drifted")
    with tempfile.TemporaryDirectory() as tmp:
        check_replay(Path(tmp), cases)
        check_diagnostics(Path(tmp), cases, inputs)
    print("gauntlet arbitrator-certification scorer: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
