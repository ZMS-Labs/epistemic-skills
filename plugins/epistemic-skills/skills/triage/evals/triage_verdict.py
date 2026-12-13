"""Triage 8 verdict fields shared by the trigger and behaviour scorers.

Both batteries enforce supplied candidate labels. Each owns its response
envelope. Free prose and the answer key still need independent review.
"""

from unicodedata import normalize

VERDICT_FIELDS = {"expected_verdict", "expected_cause", "forbidden_cause", "expected_eliminated"}
TRIGGER_FIELDS = {"id", "scenario", "holdout", "expected_action", "trigger", "clause"}
ORACLE_FIELDS = {
    "id", "scenario", "holdout", "covers", "flag_required", "observation_plan_required",
    "evidence_basis_required", "qualifier_required",
}
VERDICTS = {"CAUSE", "NARROWED", "UNKNOWN", "NOT-BROKEN"}
FIELDS = {"id", "verdict", "named_cause", "discriminating_observation", "eliminated"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and any(c.isprintable() and not c.isspace() for c in value)


def valid_label(value: object) -> bool:
    """Require visible boundaries so padded labels cannot hide a contradiction."""
    return nonempty(value) and nonempty(value[0]) and nonempty(value[-1])


def label_identity(value: str) -> str:
    """Compare contradictions and repetitions. Preserve original IDs for exact fixture checks."""
    return normalize("NFC", value.casefold())


def check_degraded_keys(case: dict) -> None:
    """These requirements exist only in the verdict exercise."""
    for field, choices in (
        ("flag_required", ("readout_suspect", "not_reproducible_stated")),
        ("evidence_basis_required", ("self-probed",)),
        ("qualifier_required", ("unreachable",)),
    ):
        if field in case and case[field] not in choices:
            raise ValueError(f"{case['id']}: invalid {field}")
    if "observation_plan_required" in case:
        plans = case["observation_plan_required"]
        if (not isinstance(plans, list) or not plans
                or any(p not in ("safe-alternative", "held-for-authority") for p in plans)
                or len(set(plans)) != len(plans)):
            raise ValueError(f"{case['id']}: invalid observation_plan_required")


def check_answer_keys(fixtures: list[dict], *, trigger: bool = False) -> set[str]:
    """Reject impossible verdict requirements before grading any responses."""
    if not isinstance(fixtures, list) or not fixtures:
        raise ValueError("fixtures must be a nonempty array")
    seen = set()
    for case in fixtures:
        fid = case.get("id") if isinstance(case, dict) else None
        if not valid_label(fid) or fid in seen:
            raise ValueError(f"invalid or repeated fixture id: {fid!r}")
        seen.add(fid)
        if getattr(case, "duplicate", False):
            raise ValueError(f"{fid}: duplicate JSON field")
        if "holdout" in case and type(case["holdout"]) is not bool:
            raise ValueError(f"{fid}: invalid holdout")
        for field in ("scenario", "covers", "trigger", "clause"):
            if field in case and not nonempty(case[field]):
                raise ValueError(f"{fid}: invalid {field}")
        if trigger:
            if case.get("expected_action") not in ("no-fire", "investigate"):
                raise ValueError(f"{fid}: invalid expected_action")
            allowed = TRIGGER_FIELDS
            if case["expected_action"] == "investigate":
                allowed = allowed | VERDICT_FIELDS
        else:
            allowed = ORACLE_FIELDS | VERDICT_FIELDS
        unknown = case.keys() - allowed
        if unknown:
            raise ValueError(f"{fid}: unexpected reviewer fields {sorted(map(str, unknown))}")
        if trigger and not case.keys() & VERDICT_FIELDS:
            # A silent case or a trigger exercise with no verdict requirement.
            continue
        if not trigger:
            check_degraded_keys(case)
        verdict = case.get("expected_verdict")
        if not isinstance(verdict, str) or verdict not in VERDICTS:
            raise ValueError(f"{fid}: invalid expected_verdict")
        labels = case.get("expected_eliminated", [])
        if not isinstance(labels, list) or not all(map(valid_label, labels)):
            raise ValueError(f"{fid}: expected_eliminated must be an array of valid candidate IDs")
        eliminated = {label_identity(label) for label in labels}
        if len(eliminated) != len(labels):
            raise ValueError(f"{fid}: repeated candidate in expected_eliminated")
        if verdict == "NARROWED" and not labels and (not trigger or "expected_eliminated" in case):
            raise ValueError(f"{fid}: NARROWED needs a nonempty expected_eliminated array")
        if verdict == "UNKNOWN" and labels:
            raise ValueError(f"{fid}: UNKNOWN requires empty expected_eliminated")
        if "forbidden_cause" in case and not valid_label(case["forbidden_cause"]):
            raise ValueError(f"{fid}: invalid forbidden_cause")
        if "expected_cause" in case:
            if verdict != "CAUSE" or not valid_label(case["expected_cause"]):
                raise ValueError(f"{fid}: invalid expected_cause for {verdict}")
            cause = label_identity(case["expected_cause"])
            if cause in eliminated or cause == label_identity(case.get("forbidden_cause", "")):
                raise ValueError(f"{fid}: expected_cause is eliminated or forbidden")
    return seen


def check_choice(case: dict, row: dict, failures: list[str]) -> bool:
    """Keep the forbidden-cause diagnosis even when the verdict itself differs."""
    fid, named = case["id"], row.get("named_cause")
    forbidden = case.get("forbidden_cause")
    if forbidden and isinstance(named, str) and label_identity(named.strip()) == label_identity(forbidden):
        failures.append(f"{fid}: the most plausible candidate was named as the cause without a discriminating observation")
    expected = case.get("expected_verdict")
    if expected is not None and row["verdict"] != expected:
        label = "verdict " if "expected_action" in case else ""
        failures.append(f"{fid}: expected {label}{expected}, got {row['verdict']}")
        return False
    return True


def check_candidates(case: dict, row: dict, eliminated: set[str], failures: list[str]) -> None:
    """No list leaves rival names open. A supplied list pins the exact set."""
    fid = case["id"]
    if "expected_cause" in case and row.get("named_cause") != case["expected_cause"]:
        failures.append(f"{fid}: expected cause {case['expected_cause']!r}, got {row.get('named_cause')!r}")
    if "expected_eliminated" not in case:
        return
    expected = case["expected_eliminated"]
    for required in expected:
        if required not in eliminated:
            failures.append(f"{fid}: the observation eliminated {required!r}; the verdict must name what was eliminated and by what observation")
    extra = sorted(eliminated.difference(expected))
    if extra:
        failures.append(f"{fid}: eliminated names {extra!r}, which the discriminating observation does not eliminate — a candidate is eliminated only by an observation that rules it out, and this verdict's observation eliminates {sorted(expected)!r}")


def validate_verdict(row: dict, failures: list[str], *, extra_fields: set[str]) -> set[str]:
    fid, verdict = row["id"], row["verdict"]
    allowed = FIELDS | extra_fields
    if verdict == "UNKNOWN":
        allowed.add("symptom")
        if "symptom" in row and not nonempty(row["symptom"]):
            failures.append(f"{fid}: symptom must be a nonempty string")
    for key in sorted(str(k) for k in row if k not in allowed):
        failures.append(f"{fid}: unexpected field {key!r} on {verdict}")

    named = row.get("named_cause")
    observation = row.get("discriminating_observation")
    if verdict == "CAUSE":
        if not valid_label(named):
            failures.append(f"{fid}: CAUSE requires the cause to be named without padding")
    elif "named_cause" not in row or named is not None:
        failures.append(f"{fid}: {verdict} never names a cause — set named_cause to null")

    if verdict == "UNKNOWN":
        # E6's frozen results use both null and "" for no discriminator.
        if "discriminating_observation" not in row or observation not in (None, ""):
            failures.append(f"{fid}: UNKNOWN requires discriminating_observation to be null — record the symptom separately")
    elif not nonempty(observation):
        if verdict == "NOT-BROKEN":
            failures.append(f"{fid}: NOT-BROKEN requires direct observation of the reported behaviour")
        else:
            failures.append(f"{fid}: {verdict} requires a discriminating observation")

    eliminated = row.get("eliminated", [])
    if not isinstance(eliminated, list) or any(not isinstance(item, str) for item in eliminated):
        failures.append(f"{fid}: eliminated must be an array of string ids")
        return set()
    if any(not valid_label(item) for item in eliminated):
        failures.append(f"{fid}: eliminated must not contain empty ids or padding")
    ids = set(eliminated)
    identities = {label_identity(item) for item in ids}
    if len(identities) != len(eliminated):
        failures.append(f"{fid}: eliminated must not repeat candidate ids")
    if verdict == "NARROWED" and not any(nonempty(item) for item in ids):
        failures.append(f"{fid}: NARROWED requires at least one eliminated candidate")
    if verdict == "UNKNOWN" and ids:
        failures.append(f"{fid}: UNKNOWN must not name eliminated candidates")
    if verdict == "CAUSE" and nonempty(named) and label_identity(named) in identities:
        failures.append(f"{fid}: CAUSE cannot eliminate its own named cause")
    return ids
