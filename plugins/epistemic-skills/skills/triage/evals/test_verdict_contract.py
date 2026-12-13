"""Check the same verdict mutations against both batteries' public score calls."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path


def check_candidate_keys(scorer, *, trigger):
    """Hold the verdict constant and vary which candidate the observation supports."""
    case = {"id": "receipt", "expected_verdict": "CAUSE", "expected_eliminated": []}
    answer = {"id": "receipt", "verdict": "CAUSE", "eliminated": []}
    if trigger:
        case["expected_action"] = "investigate"
        answer.update(action="investigate", provider="standalone-debugging")

    def grade(fixture, row, expected):
        result = scorer.score([fixture], [row])
        if result["pass"] is not expected:
            raise AssertionError((fixture, row, result))

    for writer, rival in (("index", "batch"), ("batch", "index")):
        prompt = (f"The receipt was blocked. Only {writer} held the write slot during "
                  f"the failed attempt. Use labels {writer} and {rival}.")
        fixture = dict(case, scenario=prompt, expected_cause=writer)
        row = dict(answer, named_cause=writer,
                   discriminating_observation=f"{writer} held the reservation at the attempt.")
        grade(fixture, row, True)
        grade(case, row, True)
        grade(fixture, dict(row, named_cause=rival), False)
        grade(fixture, dict(row, eliminated=[rival]), False)
        grade(dict(case, forbidden_cause=rival), dict(row, named_cause=rival.upper()), False)
        narrowed = dict(case, expected_verdict="NARROWED", expected_eliminated=[rival])
        partial = dict(row, verdict="NARROWED", named_cause=None, eliminated=[rival],
                       discriminating_observation=f"{rival} never opened the target file.")
        grade(narrowed, partial, True)
        grade(narrowed, dict(partial, eliminated=[writer]), False)
        grade(narrowed, dict(partial, eliminated=[rival, writer]), False)
        if trigger:
            grade({"id": "receipt", "expected_action": "investigate"}, partial, True)
        grade(dict(narrowed, expected_eliminated=[writer, rival]),
              dict(partial, eliminated=[rival, writer],
                   discriminating_observation="Neither worker opened the file."), True)

    clear = dict(case, expected_verdict="NOT-BROKEN")
    direct = dict(answer, verdict="NOT-BROKEN", named_cause=None,
                  discriminating_observation="The reported save committed on time.")
    grade(clear, direct, True)
    grade(clear, dict(direct, eliminated=["unsupported"]), False)
    grade(dict(clear, expected_eliminated=["timeout"]), dict(direct, eliminated=["timeout"]), True)
    grade(dict(case, expected_verdict="UNKNOWN"),
          dict(answer, verdict="UNKNOWN", named_cause=None, discriminating_observation=None), True)
    malformed = [
        dict(case, expected_cuase="batch"),
        dict(case, expected_cause="café", expected_eliminated=["CAFE\u0301"]),
        dict(case, expected_cause=None), dict(case, expected_verdict=None),
        dict(case, expected_verdict="NARROWED"), dict(case, holdout="false"),
        dict(case, evidence_basis_required=[]), dict(case, qualifier_required=""),
        dict(case, flag_required="verdict"), dict(case, observation_plan_required="safe-alternative"),
        dict(case, observation_plan_required=[]), dict(case, observation_plan_required=["run-it"]),
    ]
    malformed.append(dict(case, expected_action="no-fire"))
    if trigger:
        malformed.append(dict(id="receipt", expected_action="investigate", expected_cause="batch"))
    duplicate = json.dumps([case]).replace('"CAUSE"', r'"CAUSE", "expected_\u0076erdict": "CAUSE"')
    malformed.extend(scorer.parse_responses(duplicate))
    for bad in ([], [case, case], *([obj] for obj in malformed)):
        try:
            scorer.score(bad, [])
        except ValueError:
            continue
        raise AssertionError(f"invalid key attributed to the response: {bad}")

    # CLI callers must also see a reviewer error, never a failed reply.
    program = Path(scorer.__file__)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "fixtures.json"
        for text, reason in ((duplicate, "duplicate JSON field"),
                             (json.dumps([dict(case, expected_verdict="NARROWED")]), "expected_eliminated")):
            path.write_text(text, encoding="utf-8")
            run = subprocess.run([sys.executable, "-B", program, "--fixtures", path,
                                  program.parent / "examples" / "balanced.json"],
                                 capture_output=True, text=True, timeout=10)
            if run.returncode != 2 or run.stdout or reason not in run.stderr or "Traceback" in run.stderr:
                raise AssertionError(run)
        for text, status in (("[", 2), ("[]", 1)):
            path.write_text(text, encoding="utf-8")
            run = subprocess.run([sys.executable, "-B", program, path],
                                 capture_output=True, text=True, timeout=10)
            if run.returncode != status or "Traceback" in run.stderr:
                raise AssertionError(run)
            if (status == 2 and run.stdout) or (status == 1 and json.loads(run.stdout)["pass"]):
                raise AssertionError(run)


def check_verdict_fields(score, fixtures, rows):
    by_id = {fixture["id"]: fixture for fixture in fixtures}
    for row in rows:
        if row.get("action") == "no-fire":
            continue
        fid = row["id"]
        fixture = by_id[fid]
        verdict = row["verdict"]

        def check(candidate, should_pass=False):
            report = score([fixture], [candidate])
            if report["pass"] != should_pass:
                raise AssertionError((fid, candidate, report))

        check(row, True)
        for key in row:
            # An explicit empty elimination list is optional on trigger
            # rows except for NARROWED. All oracle rows include the list.
            optional = key == "symptom" or (
                key == "eliminated" and "action" in row and verdict != "NARROWED"
            )
            check({k: v for k, v in row.items() if k != key}, optional)
        check(dict(row, diagnosis="extra claim"))
        if "readout_suspect" not in row:
            check(dict(row, readout_suspect=True))
        check(dict(row, named_cause="   "))
        check(dict(row, named_cause=None if verdict == "CAUSE" else "an asserted cause"))
        for invalid in (True, [], {}, " ", "\u200b"):
            check(dict(row, discriminating_observation=invalid))
        for invalid in (None, "x", [False], [[]], [""], ["a", " "], ["a", "a"], ["a", " a"], ["a", "a\u200b"]):
            check(dict(row, eliminated=invalid))
        check(dict(row, eliminated=[]), verdict != "NARROWED")
        check(dict(row, symptom="The page timed out."), verdict == "UNKNOWN")
        check(dict(row, symptom=" "))
        if verdict == "UNKNOWN":
            check(dict(row, discriminating_observation=""), True)  # E6 legacy empty
            check(dict(row, discriminating_observation="A trial ruled out delay."))
            check(dict(row, eliminated=["delay"]))
        else:
            check(dict(row, discriminating_observation=None))
            check(dict(row, discriminating_observation=""))
        if verdict == "CAUSE":
            check(dict(row, eliminated=[row["named_cause"]]))
            check(dict(row, eliminated=[row["named_cause"].upper()]))
            check(dict(row, eliminated=[row["named_cause"] + " "]))
            check(dict(row, named_cause=" " + row["named_cause"]))
        if verdict in {"CAUSE", "NOT-BROKEN"}:
            # These original cases have no pinned set of eliminated ids.
            check(dict(row, eliminated=["another hypothesis"]), True)
            check(dict(row, eliminated=["Delay", "delay"]))
            check(dict(row, eliminated=["café", "CAFE\u0301"]))
