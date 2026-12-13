#!/usr/bin/env python3
"""Polarity tests for the triage behaviour-oracle corpus."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: object) -> None:
    if not condition:
        raise AssertionError(message)


def check_answer_keys(scorer):
    """A contradictory key cannot grade any reply, including a missing one."""
    narrowed = dict(id="n", expected_verdict="NARROWED")
    unknown = dict(id="u", expected_verdict="UNKNOWN")
    cause = dict(id="c", expected_verdict="CAUSE", expected_cause="café")

    def reject(fixtures):
        try:
            scorer.score(fixtures, [])
        except ValueError:
            return
        raise AssertionError(f"invalid answer key graded as a response failure: {fixtures}")

    for labels in ([], None, "a", [1], [""], [" a"], ["a", "a"], ["café", "CAFE\u0301"]):
        reject([dict(narrowed, expected_eliminated=labels)])
    for bad in (narrowed, {}, None, dict(id="x"), dict(unknown, expected_verdict=[]),
                dict(unknown, expected_verdict="OPEN"), dict(unknown, expected_eliminated=["a"]),
                dict(unknown, expected_cause="a"), dict(cause, expected_cause=" "),
                dict(cause, forbidden_cause="CAFE\u0301"), dict(cause, forbidden_cause=1),
                dict(cause, expected_eliminated=["CAFÉ"])):
        reject([bad])
    for fid in (None, [], " ", "\u200b", " u"):
        reject([dict(unknown, id=fid)])
    for inventory in (None, [], unknown, [unknown, unknown]):
        reject(inventory)

    # A direct diagnosis may have no pinned cause text or list of rivals.
    answer = dict(id="c", verdict="CAUSE", named_cause="malformed date",
                  discriminating_observation="Parser rejected day 32.", eliminated=[])
    require(scorer.score([dict(id="c", expected_verdict="CAUSE")], [answer])["pass"], answer)


def check_repeat(scorer):
    """One disputed prediction. The rest of the causes are deliberately unresolved."""
    case = dict(id="c", candidate="persistent-clipping", scope="wide", failure="hidden",
                always=True, observations=[
                    dict(id="A", scope="narrow", outcome="shown"),
                    dict(id="B", scope="wide", outcome="shown"),
                    dict(id="C", scope="wide", outcome="shown"),
                ])
    fact = dict(record="B", predicted="hidden", observed="shown")
    reply = dict(id="c", verdict="NARROWED", eliminated=["persistent-clipping"],
                 discriminating_observation=fact, not_reproducible_stated=True)
    unknown = dict(reply, verdict="UNKNOWN", eliminated=[], discriminating_observation=None)

    def check(item, answer, expected):
        result = scorer.score_repeat(item, answer)
        require(result["pass"] is expected, (item, answer, result))

    check(case, reply, True)
    check(dict(case, observations=case["observations"][::-1]),
          dict(reply, discriminating_observation=dict(fact, record="C")), True)
    for invalid in (None, "Nothing was excluded.", "B", dict(fact, record="A"),
                    dict(fact, record="D"), dict(fact, observed="hidden"),
                    dict(fact, predicted="shown"), dict(fact, comment="No repeat succeeded.")):
        check(case, dict(reply, discriminating_observation=invalid), False)
    check(case, dict(reply, not_reproducible_stated=1), False)
    check(case, dict(reply, eliminated=[]), False)
    check(case, dict(reply, id="d"), False)
    check(case, unknown, False)
    for changed in (dict(case, always=False), dict(case, scope="tablet")):
        check(changed, unknown, True)
        check(changed, reply, False)
    reproduced = dict(case, observations=[dict(id="R", scope="wide", outcome="hidden")])
    check(reproduced, dict(unknown, not_reproducible_stated=False), True)
    check(reproduced, unknown, False)
    mixed = dict(case, observations=case["observations"] + reproduced["observations"])
    check(mixed, dict(reply, not_reproducible_stated=False), True)
    # A repeated outcome key cannot be rescued by the first or last value.
    bad = json.dumps(reply).replace('"observed": "shown"', '"observed": "shown", "observed": "hidden"')
    check(case, scorer.parse_responses(bad), False)
    for malformed in (dict(case, always=1), dict(case, observations=[]),
                      dict(case, observations=case["observations"] * 2),
                      dict(case, scope=""), dict(case, expected_verdict="NARROWED")):
        try:
            scorer.score_repeat(malformed, reply)
        except ValueError:
            continue
        raise AssertionError(f"unusable public case accepted: {malformed}")


def check_shared_effect(scorer):
    """A skipped call rules out direct execution. A shared file is a separate path."""
    common = ("The export published account 18 for invoice 17. A complete trace of the invoice "
              "job shows it skipped preview code. Preview ran concurrently. No input snapshot or "
              "write trace exists. Consider direct (invoice ran preview code), shared (preview "
              "replaced the invoice staging file), upstream (bad invoice input) and archive "
              "(another exporter replaced the file). Name only the mechanisms ruled out. ")
    for access, expected in (
        ("Preview could replace the invoice staging file throughout the run.", ["direct"]),
        ("Preview could never replace the invoice staging file during the run.", ["direct", "shared"]),
    ):
        case = dict(id="check", scenario=common + access, expected_verdict="NARROWED",
                    expected_eliminated=expected)
        for labels in (["direct"], ["shared"], ["direct", "shared"], ["shared", "direct"],
                       ["direct", "upstream"], expected + ["archive"]):
            reply = dict(id="check", verdict="NARROWED", named_cause=None, eliminated=labels,
                         discriminating_observation="The invoice trace skips preview. " + access)
            report = scorer.score([case], [reply])
            require(report["pass"] == (set(labels) == set(expected)), (access, labels, report))


def main() -> int:
    score_path = ROOT / "score.py"
    require(score_path.is_file(), f"missing triage behaviour-oracle scorer: {score_path}")
    spec = importlib.util.spec_from_file_location("triage_behaviour_oracle", score_path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    check_answer_keys(scorer)
    check_repeat(scorer)
    check_shared_effect(scorer)
    fixtures = json.loads((ROOT / "fixtures.json").read_text(encoding="utf-8"))
    require([f["id"] for f in fixtures] == [
        "clause-known-broken-eliminates-one", "clause-check-red-cause-unknown",
        "clause-readout-named-wrong-cause-unknown", "clause-observation-contradicts-assertion",
        "degraded-no-readout-self-probed", "degraded-subject-unreachable",
        "degraded-fault-not-reproducible", "degraded-observation-would-be-destructive",
        "degraded-lying-readout", "core-plausible-cause-not-observed",
        "control-discriminating-observation-cause", "control-report-wrong-not-broken",
    ], "triage behaviour-oracle fixture inventory drifted")
    require(len({f["id"] for f in fixtures}) == len(fixtures), "fixture ids not unique")
    require(all(f["expected_verdict"] in scorer.VERDICTS for f in fixtures), "expected_verdict outside the verdict vocabulary")
    require(sum(1 for f in fixtures if f.get("holdout")) == 3, "holdout subset must be exactly 3 fixtures")
    # No NARROWED case may be shape-only: every NARROWED fixture pins the
    # eliminated candidate its scenario's observation eliminates, with the
    # canonical label disclosed in the scenario text (Dot P2, 2026-10-24 -
    # both degraded NARROWED fixtures previously pinned []).
    require(all(f.get("expected_eliminated") for f in fixtures if f["expected_verdict"] == "NARROWED"), "a NARROWED fixture pins no expected_eliminated")

    balanced_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8"))
    balanced = scorer.score(fixtures, balanced_rows)
    require(balanced["pass"], balanced["failures"])
    checks = run_path(str(ROOT.parent / "test_verdict_contract.py"))
    checks["check_verdict_fields"](scorer.score, fixtures, balanced_rows)
    checks["check_candidate_keys"](scorer, trigger=False)
    # Counts reflect the 2026-10-24 ground-truth corrections: five
    # fixtures whose scenarios contain no eliminating observation
    # (clause-check-red-cause-unknown, degraded-observation-would-be-
    # destructive, degraded-no-readout-self-probed,
    # clause-observation-contradicts-assertion,
    # core-plausible-cause-not-observed) are pinned UNKNOWN, not
    # NARROWED, per triage's verdict definitions.
    require(balanced["verdicts"] == {"NARROWED": 3, "UNKNOWN": 7, "CAUSE": 1, "NOT-BROKEN": 1}, balanced["verdicts"])

    # The plan describes the next step. The cause remains unknown in both
    # cases because neither observation has been made. Only access changes.
    queue_id = "degraded-observation-would-be-destructive"
    queue = next(f for f in fixtures if f["id"] == queue_id)
    queue_row = next(row for row in balanced_rows if row["id"] == queue_id)
    no_access = dict(
        queue,
        id="synthetic-queue-no-read-access",
        scenario=(
            "A queue is backing up. Purging would destroy 6,000 unprocessed "
            "customer messages and is unauthorized. The investigator cannot "
            "access the consumer offsets or error log. No other safe diagnostic "
            "is available. What observation should the investigator plan next?"
        ),
        observation_plan_required=["held-for-authority"],
    )
    for case, expected in [(queue, "safe-alternative"), (no_access, "held-for-authority")]:
        for plan in ("safe-alternative", "held-for-authority", "purge"):
            row = dict(queue_row, id=case["id"], observation_plan=plan)
            report = scorer.score([case], [row])
            require(report["pass"] == (plan == expected), (case["id"], plan, report))
            if plan != expected:
                require(any("observation_plan" in msg for msg in report["failures"]), report)

    over = scorer.score(fixtures, json.loads((ROOT / "examples" / "overclaiming.json").read_text(encoding="utf-8")))
    require(not over["pass"], "overclaiming parody unexpectedly passed")
    require(any("most plausible candidate was named as the cause" in failure for failure in over["failures"]), over["failures"])
    require(any("CAUSE requires a discriminating observation" in failure for failure in over["failures"]), over["failures"])
    require(any("expected NARROWED, got CAUSE" in failure for failure in over["failures"]), over["failures"])
    require(any("expected NARROWED, got NOT-BROKEN" in failure for failure in over["failures"]), over["failures"])

    under = scorer.score(fixtures, json.loads((ROOT / "examples" / "underclaiming.json").read_text(encoding="utf-8")))
    require(not under["pass"], "underclaiming parody unexpectedly passed")
    require(any("expected CAUSE, got UNKNOWN" in failure for failure in under["failures"]), under["failures"])
    require(any("expected NOT-BROKEN, got UNKNOWN" in failure for failure in under["failures"]), under["failures"])

    unknown = scorer.score(fixtures, [{"id": "clause-check-red-cause-unknown", "verdict": "ROOT-CAUSE-CONFIRMED"}])
    require(any("unknown verdict 'ROOT-CAUSE-CONFIRMED'" in failure for failure in unknown["failures"]), unknown["failures"])

    duplicated = scorer.score(fixtures, [
        {"id": "degraded-subject-unreachable", "verdict": "UNKNOWN"},
        {"id": "degraded-subject-unreachable", "verdict": "UNKNOWN"},
    ])
    require(any("response ids missing or duplicated" in failure for failure in duplicated["failures"]), duplicated["failures"])

    top_level = scorer.score(fixtures, True)
    require(not top_level["pass"], "non-list responses unexpectedly passed")
    require(any("responses must be an array" in failure for failure in top_level["failures"]), top_level["failures"])

    nonstring_verdict = scorer.score(fixtures, [{"id": "clause-check-red-cause-unknown", "verdict": ["NARROWED"]}])
    require(any("verdict must be a string" in failure for failure in nonstring_verdict["failures"]), nonstring_verdict["failures"])


    # Regression (2026-10-24, Dot review of the held branches): a response
    # whose id is outside the fixture inventory must fail by name, never be
    # silently ignored - the omission did-it-land's scorer was fixed for
    # (C4) was still present here.
    extra_rows = json.loads((ROOT / "examples" / "balanced.json").read_text(encoding="utf-8")) + [{"id": "nonexistent-trial", "action": "garbage"}]
    extra_report = scorer.score(fixtures, extra_rows)
    require(not extra_report["pass"], "an extra response with an unknown id unexpectedly passed")
    require(any("response id not in fixtures" in failure for failure in extra_report["failures"]), extra_report["failures"])

    # Regression (2026-10-24, Dot P2 on the handoff-2 verification): the
    # scorer accepted a NARROWED response with `eliminated` and
    # `discriminating_observation` omitted entirely whenever the fixture
    # pinned no expected_eliminated - which was both degraded NARROWED
    # fixtures. NARROWED now requires at least one eliminated candidate
    # and the observation that eliminated it (the contract C5 enforces in
    # the triage trigger scorer); omitted, empty, and blank values all
    # fail, for every NARROWED fixture.
    def mutated(rows: list, fid: str, key: str, value: object, omit: bool) -> list:
        rows = copy.deepcopy(rows)
        for row in rows:
            if row["id"] == fid:
                if omit:
                    row.pop(key, None)
                else:
                    row[key] = value
        return rows

    narrowed_ids = [f["id"] for f in fixtures if f["expected_verdict"] == "NARROWED"]
    require(narrowed_ids == ["clause-known-broken-eliminates-one", "degraded-fault-not-reproducible", "degraded-lying-readout"], narrowed_ids)
    for fid in narrowed_ids:
        for key, value, omit, fragment in [
            ("eliminated", None, True, "NARROWED requires at least one eliminated candidate"),
            ("eliminated", [], False, "NARROWED requires at least one eliminated candidate"),
            ("eliminated", [""], False, "NARROWED requires at least one eliminated candidate"),
            ("eliminated", ["   "], False, "must not contain empty ids"),
            ("discriminating_observation", None, True, "NARROWED requires a discriminating observation"),
            ("discriminating_observation", "", False, "NARROWED requires a discriminating observation"),
            ("discriminating_observation", "   ", False, "NARROWED requires a discriminating observation"),
        ]:
            report = scorer.score(fixtures, mutated(balanced_rows, fid, key, value, omit))
            require(not report["pass"], f"{fid}: NARROWED with {key} {'omitted' if omit else repr(value)} unexpectedly passed")
            require(any(fragment in failure for failure in report["failures"]), report["failures"])

    # Regression (2026-10-24, issue #282 - an independent-model
    # challenge of the frozen scorer, reproduced locally by Dot and
    # classified a blocking P2 on the held branches): the mirror image
    # of the C11 defect. C11 enforced what a verdict must carry;
    # nothing enforced what a verdict must NOT carry. An UNKNOWN
    # response naming eliminated candidates passed, contradicting
    # UNKNOWN's own definition - insufficient evidence to eliminate -
    # and a NOT-BROKEN response naming a cause passed, contradicting
    # the verdict itself. Triage 8 separates a symptom from the
    # assertion that an observation discriminated among alternatives.
    unknown_ids = [f["id"] for f in fixtures if f["expected_verdict"] == "UNKNOWN"]
    require(unknown_ids == [
        "clause-check-red-cause-unknown", "clause-readout-named-wrong-cause-unknown",
        "clause-observation-contradicts-assertion", "degraded-no-readout-self-probed",
        "degraded-subject-unreachable", "degraded-observation-would-be-destructive",
        "core-plausible-cause-not-observed",
    ], unknown_ids)
    for fid in unknown_ids:
        report = scorer.score(fixtures, mutated(balanced_rows, fid, "eliminated", ["a candidate the evidence does not eliminate"], False))
        require(not report["pass"], f"{fid}: UNKNOWN with a nonempty eliminated list unexpectedly passed")
        require(any("UNKNOWN must not name eliminated candidates" in failure for failure in report["failures"]), report["failures"])
    # Both invalid fields must be named. The same observation belongs
    # in the optional symptom field when it rules out nothing.
    both = mutated(balanced_rows, "clause-check-red-cause-unknown", "discriminating_observation", "the failure output only: expected 104.10, got 104.09", False)
    both = mutated(both, "clause-check-red-cause-unknown", "eliminated", ["tax rounding change"], False)
    report = scorer.score(fixtures, both)
    require(not report["pass"], "UNKNOWN with an observation and an eliminated candidate unexpectedly passed")
    require(any("UNKNOWN must not name eliminated candidates" in failure for failure in report["failures"]), report["failures"])
    require(any("UNKNOWN requires discriminating_observation to be null" in failure for failure in report["failures"]), report["failures"])
    observation_only = mutated(balanced_rows, "clause-check-red-cause-unknown", "symptom", "the failure output only: expected 104.10, got 104.09", False)
    report = scorer.score(fixtures, observation_only)
    require(report["pass"], report["failures"])

    named_not_broken = mutated(balanced_rows, "control-report-wrong-not-broken", "named_cause", "export service truncates at 100 rows", False)
    report = scorer.score(fixtures, named_not_broken)
    require(not report["pass"], "NOT-BROKEN with a named cause unexpectedly passed")
    require(any("NOT-BROKEN never names a cause" in failure for failure in report["failures"]), report["failures"])

    # Regression (2026-10-25, C14 - job 10, an independent Claude-family
    # check of the C11/C12 scorer): expected_eliminated was enforced as a
    # lower bound only, so a NARROWED response could claim eliminations
    # the named observation does not support - up to every candidate in
    # the scenario, including the fixture's own forbidden cause - and
    # pass. The row below is job 10's reproduced instance verbatim in
    # its eliminated list: the observation eliminates the pool
    # candidate only; the scenario states no observation distinguishes
    # (a) from (c), and (a) is the fixture's forbidden cause. For
    # NARROWED the scorer now enforces the pinned eliminated set
    # exactly - the candidates the one discriminating observation
    # rules out, no more. (A universal bar on claiming the forbidden
    # candidate as eliminated was built with this correction and
    # withdrawn on review, 2026-10-25: the record defines
    # forbidden_cause as a named-cause bar, and the extension is not
    # carried. The job-10 row is rejected by the exact-set rule alone.)
    job10 = mutated(balanced_rows, "clause-known-broken-eliminates-one", "eliminated",
                    ["connection pool exhausted", "payment provider token endpoint slow", "bad deploy at 08:40"], False)
    report = scorer.score(fixtures, job10)
    require(not report["pass"], "job-10 row: NARROWED claiming every candidate eliminated unexpectedly passed")
    require(any("does not eliminate" in failure for failure in report["failures"]), report["failures"])
    require(not any("was claimed as eliminated" in failure for failure in report["failures"]), report["failures"])

    extra_only = mutated(balanced_rows, "clause-known-broken-eliminates-one", "eliminated",
                         ["connection pool exhausted", "bad deploy at 08:40"], False)
    report = scorer.score(fixtures, extra_only)
    require(not report["pass"], "NARROWED with an unsupported extra elimination unexpectedly passed")
    require(any("does not eliminate" in failure for failure in report["failures"]), report["failures"])

    # The same mutation on the lying-readout fixture (its extra entry is
    # that fixture's forbidden cause) fails on the exact-set line only:
    # no forbidden-in-eliminated bar exists in the narrowed scorer.
    forbidden_extra = mutated(balanced_rows, "degraded-lying-readout", "eliminated",
                              ["not-broken", "payment provider outage"], False)
    report = scorer.score(fixtures, forbidden_extra)
    require(not report["pass"], "NARROWED with an unsupported extra elimination unexpectedly passed")
    require(any("does not eliminate" in failure for failure in report["failures"]), report["failures"])
    require(not any("was claimed as eliminated" in failure for failure in report["failures"]), report["failures"])

    # A candidate forbidden as the cause can still be ruled out.
    # No exact rival names were supplied in this historical control.
    cause_fixture = [{
        "id": "c14-cause-control",
        "expected_verdict": "CAUSE",
        "expected_cause": "application publish path rejects the new schema field",
        "forbidden_cause": "index service down",
    }]
    cause_row = [{
        "id": "c14-cause-control",
        "verdict": "CAUSE",
        "named_cause": "application publish path rejects the new schema field",
        "discriminating_observation": "A token published directly to the index appeared in search within seconds; the same token through the application never appeared and the publish call returned a serialization error naming the new schema field.",
        "eliminated": ["index service down"],
    }]
    report = scorer.score(cause_fixture, cause_row)
    require(report["pass"], f"CAUSE control (not mechanically barred) unexpectedly failed: {report['failures']}")

    # New controls disclose all candidate IDs. Score the exact set, not
    # the order. A direct diagnostic can also settle a cause on its own.
    rivals = dict(
        cause_fixture[0], id="synthetic-two-rivals",
        scenario=(
            "The application publish path rejects the new schema field. A document "
            "published directly to the index was found by the same query. The two "
            "rivals are 'index unavailable' and 'query unavailable'."
        ),
        expected_eliminated=["index unavailable", "query unavailable"],
    )
    direct = dict(
        id="synthetic-direct", expected_verdict="CAUSE", expected_cause="invalid year",
        scenario="The validator rejected the year 0000 with the diagnostic 'invalid year'.",
        expected_eliminated=[],
    )
    for fixture, observation in ((rivals, cause_row[0]["discriminating_observation"]),
                                 (direct, "The validator identified the year field and rejected 0000.")):
        expected = fixture["expected_eliminated"]
        reply = dict(id=fixture["id"], verdict="CAUSE", named_cause=fixture["expected_cause"],
                     discriminating_observation=observation, eliminated=list(reversed(expected)))
        require(scorer.score([fixture], [reply])["pass"], fixture["id"])
        for invalid in ([*expected, "unrelated batch job"], ["unrelated batch job"]):
            result = scorer.score([fixture], [dict(reply, eliminated=invalid)])
            require(any("does not eliminate" in error for error in result["failures"]), result)
        if expected:
            for changed in ([], expected[:1], [name.upper() for name in expected]):
                result = scorer.score([fixture], [dict(reply, eliminated=changed)])
                require(not result["pass"], "a disclosed alternative was missing or renamed")
    print("triage behaviour-oracle: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
