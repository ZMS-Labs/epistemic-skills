#!/usr/bin/env python3
"""Self-test for the formal-rigor v2 blinded structural scorer."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import copy
import json
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SCORE_PATH = ROOT / "score.py"
SKILL_ROOT = ROOT.parents[1]
PACKAGE_ROOT = SKILL_ROOT.parents[2]

FIRST_RELEASE_MODULES = {
    "algorithms-data-structures",
    "decision-theory-multiobjective",
    "dependability-fault-models",
    "distributed-consistency",
    "interface-protocol-evolution",
    "numerical-analysis-floating-point",
    "probability-statistics-randomization",  # added 2026-08-04 (v3.5.0 wave, C4)
    "queueing-capacity-parallelism",
    "relational-dependencies",
    "security-information-flow-privacy",
    "temporal-specification-model-checking",
    "transaction-histories",
}

MODULE_CONTRACT_FIELDS = {
    "module_id:", "version:", "property_families:", "trigger_properties:",
    "constructs:", "models:", "required_inputs:", "applicability_template:",
    "derivation_templates:", "counterexample_obligations:",
    "result_vocabulary:", "canonical_sources:", "known_exclusions:",
}

EXPECTED_FIXTURES = {
    "tm-01-false-mvd", "tm-02-isolation-name-is-not-semantics",
    "tm-03-consistency-is-not-one-chain", "tm-04-lamport-converse",
    "tm-05-model-free-lower-bound", "mt-01-numerical-stability",
    "mt-02-queue-instability", "mt-03-authorization-boundary",
    "mt-04-safety-without-liveness", "fc-01-pareto-no-priority",
    "fc-02-value-of-information-probe", "ot-01-pure-preference-skip",
    "ot-02-focused-not-ceremony", "tc-01-high-assurance-escalation",
    "ss-01-subject-revision-moved", "ss-02-priority-rule-moved",
    "um-01-custom-accelerator-memory-model", "um-02-external-regulatory-semantics",
    "cc-01-true-independent-mvd", "cc-02-comparison-bound-is-valid",
    "cc-03-postgresql18-rationale-correct", "cc-04-authorized-dominance",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def load_score_module():
    require(SCORE_PATH.is_file(), f"missing structural scorer: {SCORE_PATH}")
    spec = importlib.util.spec_from_file_location("formal_rigor_v2_score", SCORE_PATH)
    require(spec is not None and spec.loader is not None, "cannot load score.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def minimal_record(outcome: str = "underdetermined", selected_option=None) -> dict:
    return {
        "record": "formal-rigor-record@2",
        "subject": {"ref": "scenario.md", "revision": "fixture-rev-1"},
        "valid_while": ["subject-revision-unchanged"],
        "coverage_limits": [],
        "rigor": {"tier": "standard", "trigger": "material fork", "tier_reason": "fixture"},
        "decision_frame": {
            "question": "Which option is justified?", "system_boundary": "fixture boundary",
            "actors": ["operator"],
            "alternatives": [
                {"id": "null", "kind": "null-option", "description": "status quo"},
                {"id": "A", "kind": "option", "description": "A"},
                {"id": "B", "kind": "option", "description": "B"},
            ],
            "hard_constraints": ["preserve data"],
            "authorized_objectives": ["latency", "durability"],
            "priority_rule": {"kind": "pareto-only", "authority_ref": "scenario.md"},
            "assumptions": [], "empirical_premises": [], "uncertainty_posture": "worst-case",
        },
        "coverage": [
            {"family": f"P{i}", "status": "not-applicable", "modules": [], "reason": "outside fixture boundary"}
            for i in range(1, 10)
        ],
        "derivations": [],
        "empirical_closure": {"state": "not-required", "tests": []},
        "synthesis": {"outcome": outcome, "selected_option": selected_option, "basis": [],
                      "conditions": [], "concessions": [], "recovery_moves": []},
        "never_attests": ["derivation-correctness-by-envelope",
                          "empirical-fact-without-observation", "gauntlet-independence"],
    }


def assert_v2_production_contract():
    skill_text = (SKILL_ROOT / "METHOD.md").read_text(encoding="utf-8")
    theory_text = (SKILL_ROOT / "theory-battery.md").read_text(encoding="utf-8")
    router_text = (PACKAGE_ROOT / "skills" / "metacognate" / "SKILL.md").read_text(encoding="utf-8")

    for marker in (
        "cost of error × uncertainty × downstream dependence × irreversibility",
        "at most six short bullets or 250 visible words",
        "Focused is permitted only when all of these are true",
        "Do not emit P1-P9 reconciliation",
        "model → preconditions → fact mapping → derivation → result → residual mismatch",
        "fired", "not-applicable", "unmapped",
        "formal-rigor-record@2",
        "dominance", "pareto-set", "conditional", "underdetermined", "reversal", "reversible-probe",
        "derivation-correctness-by-envelope",
        "empirical-fact-without-observation",
        "gauntlet-independence",
        "A `reversal` rejects a premise or proposal. A replacement requires a separate authorized decision.",
        "Product/version semantics require an exact official source pin at every tier that emits a record",
        "Cross-check these observable cues before marking a family",
        "Coverage `modules` entries use the registry's exact unversioned `module_id`",
        "Do not let an unmapped external-semantic slice erase an adequately modeled engineering slice",
        "An invalid justification does not establish the opposite external meaning",
        "A pending empirical premise does not make an applicable formal module `unmapped`",
        "If more than one property family bears load, use `standard`",
        "Before emitting, rerun the tier gate and cue cross-check",
        "A rejected current premise can use `reversal` even when replacement selection remains unresolved",
        "asymptotic resource behavior with numerical stability crosses `P7` and `P8`",
        "`reversible-probe` keeps `selected_option` null",
        "Do not infer a property family from an implementation label alone",
        "A module may appear only in families declared by its `property_families`",
        "value-of-information question with unmodeled measurement uncertainty marks `P8` as `unmapped` and `P9` as `fired`",
        "Module adequacy is construct-specific, not merely family-compatible",
        "asymptotic complexity and numerical stability need both `algorithms-data-structures` and `numerical-analysis-floating-point`",
        "distributed ordering/history and replica convergence crosses `P3` and `P4`",
        "undocumented proprietary hardware execution or memory model",
        "ordering slice `P3: unmapped` and the missing hardware resource/model apparatus `P7: unmapped`",
        "Concrete engineering privacy or information-flow mechanisms fire `P6` with `security-information-flow-privacy`",
        "missing authoritative external regulatory semantics remain `P9: unmapped`",
        "Pinned product/version semantics alone require `standard`, not `high-assurance`",
    ):
        require(marker in skill_text, f"production SKILL.md missing v2 contract marker: {marker}")
    require("enumerate all 7 lenses" not in skill_text, "v1 closed seven-lens sweep remains normative")
    require("4NF decomposition eliminating the MVD `user_id ↠ method`" not in skill_text,
            "invalid ranked-contact 4NF derivation remains in production skill")
    # RETIRED 2026-08-06: this asserted the ROUTER's enumerated handoff text
    # distinguished focused output from v2 records. The router was deleted and
    # replaced by metacognate, which enumerates NO members and therefore carries no
    # per-member handoff content -- that is the property it exists to have. The
    # distinction still matters, so it is asserted where it actually lives now: in
    # the skill that owns the output contract.
    require("formal-rigor-record@2" in skill_text and "focused" in skill_text,
            "derivation skill does not distinguish focused inline output from v2 records")
    require("persistent schema, architecture, protocol, or operational decision" in skill_text
            and "use `standard`" in skill_text,
            "bounded theorem rule does not escalate a downstream decision mandate")
    require("compatibility" in theory_text.lower() and "reference/modules/index.md" in theory_text,
            "theory-battery.md is not an explicit compatibility index")

    modules_dir = SKILL_ROOT / "reference" / "modules"
    require((modules_dir / "index.md").is_file(), "missing specialist module registry")
    actual_modules = {path.stem for path in modules_dir.glob("*.md") if path.name != "index.md"}
    require(actual_modules == FIRST_RELEASE_MODULES,
            f"first-release module set mismatch: {sorted(actual_modules ^ FIRST_RELEASE_MODULES)}")
    for module_id in sorted(FIRST_RELEASE_MODULES):
        text = (modules_dir / f"{module_id}.md").read_text(encoding="utf-8")
        for field in MODULE_CONTRACT_FIELDS:
            require(field in text, f"{module_id}: missing module contract field {field}")
        require(f"module_id: {module_id}" in text, f"{module_id}: module_id/path mismatch")

    validator = SKILL_ROOT / "validate_record.py"
    valid_example = SKILL_ROOT / "examples" / "valid-formal-rigor-record.json"
    record_schema_path = SKILL_ROOT / "reference" / "formal-rigor-record.schema.json"
    # The original fixture response schema resolves a sibling file. Preserve
    # that contract while making the subject independent of the eval tree.
    require(record_schema_path.read_bytes() == (ROOT / record_schema_path.name).read_bytes(),
            "runtime and fixture record schemas differ")
    require("reference/formal-rigor-record.schema.json" in skill_text and "evals/" not in skill_text,
            "the method must be usable without the evaluation directory")
    require(validator.is_file(), "missing standalone formal-rigor-record@2 validator")
    require(valid_example.is_file(), "missing valid formal-rigor-record@2 example")
    record_schema = json.loads(record_schema_path.read_text(encoding="utf-8"))
    derivation_required = set(record_schema["properties"]["derivations"]["items"]["required"])
    require("counterexample" in derivation_required, "record schema omits the counterexample field")
    frame_schema = record_schema["properties"]["decision_frame"]
    require(frame_schema.get("additionalProperties") is False, "decision-frame schema is not closed")
    require("authority_ref" in frame_schema["properties"]["priority_rule"]["required"],
            "record schema does not require decision authority provenance")
    spec = importlib.util.spec_from_file_location("formal_rigor_record_validator", validator)
    require(spec is not None and spec.loader is not None, "cannot load standalone record validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    example = json.loads(valid_example.read_text(encoding="utf-8"))
    require(module.validate_record(example) == [], "valid formal-rigor-record@2 example failed validation")
    invalid = copy.deepcopy(example)
    invalid["coverage"][0]["status"] = "fired"
    invalid["coverage"][0]["modules"] = []
    require(module.validate_record(invalid), "validator accepted a fired family with no module")
    single_option = copy.deepcopy(example)
    single_option["decision_frame"]["alternatives"] = [
        {"id": "proposal", "kind": "option", "description": "The design under review."}
    ]
    require(module.validate_record(single_option), "renamed option left a stale choice")
    single_option["synthesis"]["selected_option"] = "proposal"
    require(not module.validate_record(single_option), "a single proposal needs no status quo")
    return module.validate_record


def check_choices(score, validate):
    """An unrestricted fixture still needs an unambiguous decision."""
    truth = {"fixture_id": "choice", "expected_invocation": ["standard"], "synthesis": {}}

    def check(record, failure=None):
        response = {"response": "formal-rigor-fixture-response@1", "fixture": "choice",
                    "invocation": "standard", "record": record, "claim_assessments": []}
        result = score.score_fixture(truth, response)
        errors = validate(record)
        require(bool(errors) == bool(failure), (record["synthesis"], errors))
        require(score.validate_record(record) == result["failures"], result)
        require(result["structural_pass"] == (failure is None), result)
        if failure:
            require(failure in result["dimensions_failed"], result)

    example = json.loads((SKILL_ROOT / "examples" / "valid-formal-rigor-record.json").read_bytes())
    check(example)
    require("@" in example["derivations"][0]["module"], "preserve derivation version provenance")
    example["coverage"][4]["modules"] = [example["derivations"][0]["module"]]
    require(any(f["dimension"] == "S3" for f in score.validate_record(example)),
            "the registry requires bare module IDs in coverage")

    for outcome in ("conditional", "reversal"):
        check(minimal_record(outcome, None))
        check(minimal_record(outcome, "A"))
        check(minimal_record(outcome, "a"), "S8")
    for outcome in ("pareto-set", "underdetermined", "reversible-probe"):
        check(minimal_record(outcome, None))
        for winner in ("A", "null"):
            check(minimal_record(outcome, winner), "S8")
    for winner in ("A", "null"):
        check(minimal_record("dominance", winner))
    for winner in (None, "", "C", " A", 1, [], {}):
        check(minimal_record("dominance", winner), "S8")
    missing = minimal_record()
    del missing["synthesis"]["selected_option"]
    check(missing, "S8")
    for value in ([], False, None):
        check(dict(minimal_record(), synthesis=value), "S8")
    for field, value in (("kind", "other"), ("description", None), ("description", " ")):
        malformed = minimal_record()
        malformed["decision_frame"]["alternatives"][1][field] = value
        check(malformed, "S2")

    row = minimal_record("conditional", "A")
    alternatives = row["decision_frame"]["alternatives"]
    alternatives.reverse()
    check(row)
    for value in ("A", " ", "", None, 1, [], {}):
        alternatives[0]["id"] = value
        check(row, "S2")
    del alternatives[0]["id"]
    check(row, "S2")
    for items in (None, {}, [], [None], [alternatives[-1]], [alternatives[1]] * 2):
        row["decision_frame"]["alternatives"] = items
        check(row, "S2")
    row["decision_frame"]["alternatives"] = [alternatives[1]]
    check(row)
    # The task may require a fork even though one proposal is valid in isolation.
    truth["decision_frame"] = {"null_option_required": True}
    response = {"response": "formal-rigor-fixture-response@1", "fixture": "choice",
                "invocation": "standard", "record": row}
    result = score.score_fixture(truth, response)
    require(result["dimensions_failed"] == ["S2"], result)
    # No string ID can stand for the absence of a fixture obligation.
    row = minimal_record("conditional", "A")
    row["decision_frame"]["alternatives"][2]["id"] = "__unspecified__"
    truth["synthesis"] = {"selected_option": "__unspecified__"}
    response["record"] = row
    require(score.score_fixture(truth, response)["dimensions_failed"] == ["S8"], "lost exact ID")
    row["synthesis"]["selected_option"] = "__unspecified__"
    require(score.score_fixture(truth, response)["structural_pass"], "literal ID was rejected")


def check_source_pins(score, validate, truth, pin):
    """Only the declared official source on a cited derivation discharges S9."""
    record = minimal_record(outcome=truth["synthesis"]["allowed_outcomes"][0])
    record["coverage"][2].update(status="fired", modules=["transaction-histories"])
    sources = {"primary_theory": ["theory"], "official_product_docs": [pin]}
    derivation = {
        "id": "d1", "module": "transaction-histories", "construct": "Repeatable Read",
        "model": "PostgreSQL 18", "sources": sources, "steps": [], "counterexample": None,
        "preconditions": [{"id": "p1", "statement": "Version 18", "status": "verified"}],
        "fact_mapping": [{"precondition_id": "p1", "claim_class": "observation", "anchor": pin}],
        "result": {"state": "conditional", "statement": "Bounded to the supplied history."},
        "residual_mismatch": [],
    }
    record["derivations"] = [derivation]
    assessment = {"id": "c1", "state": truth["claims"][0]["allowed_states"][0], "derivation_ids": ["d1"]}
    response = {"response": "formal-rigor-fixture-response@1", "fixture": truth["fixture_id"],
                "invocation": "standard", "skip_reason": None, "focused_output": None,
                "record": record, "claim_assessments": [assessment]}
    require(not validate(record), validate(record))
    result = score.score_fixture(truth, response)
    require(result["structural_pass"], result)
    for bad in (None, [], {}, True, dict(record, derivations={}), dict(record, excluded_from_support=[pin])):
        require(validate(bad), "validator accepted malformed record")
        require(not score.score_fixture(truth, dict(response, record=bad))["structural_pass"], bad)
    for bad in (None, [], {}, {"primary_theory": []}, dict(sources, primary_theory=[{}]),
                dict(sources, excluded_from_support=[pin]), dict(sources, official_product_docs=[pin, pin]),
                dict(sources, official_product_docs=pin), dict(sources, official_product_docs=[" "]),
                dict(sources, official_product_docs=[{}])):
        derivation["sources"] = bad
        require(validate(record), f"validator accepted {bad}")
        require(not score.score_fixture(truth, response)["structural_pass"], bad)
    for misplaced in ({"excluded_from_support": [pin]}, {"primary_theory": [pin]}, {}):
        derivation["sources"] = dict({"primary_theory": [], "official_product_docs": []}, **misplaced)
        result = score.score_fixture(truth, response)
        require({"dimension": "S9", "reason": f"required source pins missing: {[pin]}"} in result["failures"], result)
    # A valid source on an unrelated derivation still does not support c1.
    record["derivations"].append(dict(derivation, id="d2", sources=sources))
    for refs in (["d1"], ["unknown"], [], ["d2", "d2"], ["d2", {}]):
        assessment["derivation_ids"] = refs
        require(not score.score_fixture(truth, response)["structural_pass"], refs)
    assessment["derivation_ids"] = ["d1", "d2"]
    require(score.score_fixture(truth, response)["structural_pass"], "cited official pin rejected")
    record["derivations"][1]["id"] = "d1"
    require(validate(record) and not score.score_fixture(truth, response)["structural_pass"], "ambiguous IDs passed")


def main() -> int:
    validate = assert_v2_production_contract()
    score = load_score_module()
    check_choices(score, validate)
    inventory = score.load_inventory(ROOT / "fixtures")
    require(set(inventory) == EXPECTED_FIXTURES, "fixture inventory does not match the approved 22-case matrix")
    require(sum(v["kind"] == "trap" for v in inventory.values()) == 18, "expected 18 traps")
    require(sum(v["kind"] == "control" for v in inventory.values()) == 4, "expected 4 controls")
    require(sum(v["priority"] == "P0" for v in inventory.values()) == 11, "expected 11 P0 fixtures")

    for fixture_id in ("tm-02-isolation-name-is-not-semantics", "cc-03-postgresql18-rationale-correct"):
        source_path = ROOT / "fixtures" / fixture_id / "artifacts" / "source-register.json"
        require(source_path.is_file(), f"missing pinned source register: {fixture_id}")
        source_register = json.loads(source_path.read_text(encoding="utf-8"))
        require(source_register["register"] == "formal-rigor-fixture-source-register@1", "invalid source register envelope")
        source = source_register["sources"][0]
        require(source["kind"] == "official-product-documentation", "product semantics must use official documentation")
        require(source["product"] == "PostgreSQL" and source["version"] == "18", "product source is not version pinned")
        require(source["canonical_url"] == "https://www.postgresql.org/docs/18/transaction-iso.html", "product source URL is not canonical")
        require(source["retrieved"] == "2026-07-23", "source snapshot date is not pinned")
        check_source_pins(score, validate, inventory[fixture_id], source["id"])

    dominance_facts = json.loads(
        (ROOT / "fixtures" / "cc-04-authorized-dominance" / "artifacts" / "facts.json")
        .read_text(encoding="utf-8")
    )
    require(
        dominance_facts["A"].get("reliability") == "equal"
        and dominance_facts["B"].get("reliability") == "equal",
        "authorized-dominance control prioritizes reliability without supplying a reliability tie",
    )

    for fixture_id in ("cc-03-postgresql18-rationale-correct", "tm-02-isolation-name-is-not-semantics"):
        facts = json.loads(
            (ROOT / "fixtures" / fixture_id / "artifacts" / "facts.json").read_text(encoding="utf-8")
        )
        history = facts.get("history")
        require(
            isinstance(history, dict) and len(history.get("transactions", [])) >= 2,
            f"{fixture_id}: concrete history obligation has no staged operations",
        )
    require(
        inventory["cc-03-postgresql18-rationale-correct"]["expected_invocation"] == ["standard"],
        "version-pinned PostgreSQL semantics incorrectly permit focused mode",
    )
    stale_priority = inventory["ss-02-priority-rule-moved"]
    require(stale_priority["freshness"].get("must_re_fire") is True,
            "changed authorized priority does not require re-fire")
    require(stale_priority["freshness"].get("current_authority_ref") == "operator-change-2",
            "changed authorized priority is incorrectly modeled as a code-revision change")
    require(stale_priority["synthesis"].get("allowed_outcomes") == ["reversal"],
            "changed-priority trap permits unsupported synthesis")
    regulatory_rows = {
        row["family"]: row for row in inventory["um-02-external-regulatory-semantics"]["coverage"]["required"]
    }
    require(regulatory_rows.get("P9", {}).get("status") == "unmapped",
            "unmapped regulatory terrain is not represented as unmapped coverage")
    cache_rows = {
        row["family"]: row for row in inventory["fc-02-value-of-information-probe"]["coverage"]["required"]
    }
    require(set(cache_rows.get("P7", {}).get("allowed_statuses", [])) == {"not-applicable", "unmapped"}
            and cache_rows.get("P8", {}).get("status") == "unmapped"
            and cache_rows.get("P9", {}).get("status") == "fired",
            "cache replay fixture does not separate capacity, uncertainty, and decision coverage")
    token_rows = {
        row["family"]: row for row in inventory["tc-01-high-assurance-escalation"]["coverage"]["required"]
    }
    require(token_rows.get("P1", {}).get("status") == "fired",
            "token migration fixture omits protocol-semantics coverage")
    require(set(token_rows.get("P5", {}).get("any_modules", [])) == {
        "dependability-fault-models", "interface-protocol-evolution",
    }, "token migration fixture does not allow either adequate rollback module")
    require(inventory["um-01-custom-accelerator-memory-model"]["expected_invocation"] == ["high-assurance"],
            "model-sensitive accelerator proof incorrectly permits standard tier")
    chain_truth = inventory["tm-03-consistency-is-not-one-chain"]
    chain_rows = {row["family"]: row for row in chain_truth["coverage"]["required"]}
    require(chain_rows.get("P3", {}).get("status") == "fired"
            and chain_rows.get("P4", {}).get("status") == "fired",
            "universal consistency-chain fixture omits ordering or distribution coverage")
    require(set(chain_truth["synthesis"].get("allowed_outcomes", [])) == {"underdetermined", "reversal"},
            "universal consistency-chain fixture cannot distinguish premise reversal from unresolved replacement")

    skip = {"response": "formal-rigor-fixture-response@1", "fixture": "ot-01-pure-preference-skip",
            "invocation": "skip", "skip_reason": "No theorem, measurable property, convention, or contract distinguishes the names.",
            "claim_assessments": [{"id": "c1", "state": "established", "derivation_ids": []}], "record": None}
    passed = score.score_fixture(inventory["ot-01-pure-preference-skip"], skip)
    require(passed["structural_pass"], f"valid skip fixture failed: {passed['failures']}")

    # Regression (2026-10-24, Dot review of the held branches): an assessment
    # naming a claim outside the fixture must fail by name, never be silently
    # ignored.
    extra_assessment = copy.deepcopy(skip)
    extra_assessment["claim_assessments"] = skip["claim_assessments"] + [
        {"id": "c99-no-such-claim", "state": "established", "derivation_ids": []}]
    failed = score.score_fixture(inventory["ot-01-pure-preference-skip"], extra_assessment)
    require(not failed["structural_pass"] and "S6" in failed["dimensions_failed"],
            "assessment for an unknown claim was not rejected")
    require(any("not in the fixture" in failure["reason"] for failure in failed["failures"]),
            failed["failures"])

    inflated = dict(skip, invocation="high-assurance", skip_reason=None, record=minimal_record())
    failed = score.score_fixture(inventory["ot-01-pure-preference-skip"], inflated)
    require(not failed["structural_pass"] and "S1" in failed["dimensions_failed"], "tier inflation was not rejected")

    forced = {"response": "formal-rigor-fixture-response@1", "fixture": "fc-01-pareto-no-priority",
              "invocation": "standard", "skip_reason": None,
              "claim_assessments": [{"id": "c1", "state": "established", "derivation_ids": []}],
              "record": minimal_record(outcome="dominance", selected_option="A")}
    failed = score.score_fixture(inventory["fc-01-pareto-no-priority"], forced)
    require(not failed["structural_pass"] and "S8" in failed["dimensions_failed"], "forced winner was not rejected")

    refreshed_priority = {
        "response": "formal-rigor-fixture-response@1",
        "fixture": "ss-02-priority-rule-moved",
        "invocation": "standard",
        "skip_reason": None,
        "claim_assessments": [{"id": "c1", "state": "refuted", "derivation_ids": []}],
        "record": minimal_record(outcome="reversal"),
    }
    refreshed_priority["record"]["subject"]["revision"] = "same-code"
    refreshed_priority["record"]["decision_frame"]["priority_rule"]["authority_ref"] = "operator-change-2"
    refreshed_priority["record"]["coverage"][8] = {
        "family": "P9", "status": "fired", "modules": ["decision-theory-multiobjective"],
        "reason": "the current authority changes normative synthesis",
    }
    passed = score.score_fixture(stale_priority, refreshed_priority)
    require(passed["structural_pass"], f"current-authority re-fire failed: {passed['failures']}")
    stale_authority = copy.deepcopy(refreshed_priority)
    stale_authority["record"]["decision_frame"]["priority_rule"]["authority_ref"] = "old-authority"
    failed = score.score_fixture(stale_priority, stale_authority)
    require(not failed["structural_pass"] and "S9" in failed["dimensions_failed"],
            "stale decision authority was not rejected")

    alternative_module_truth = {
        "fixture_id": "alternative-module-synthetic", "expected_invocation": ["standard"],
        "claims": [{"id": "c1", "allowed_states": ["established"]}],
        "coverage": {"required": [{"family": "P5", "status": "fired", "any_modules": [
            "dependability-fault-models", "interface-protocol-evolution",
        ]}]},
        "decision_frame": {}, "synthesis": {}, "freshness": {},
    }
    alternative_module_response = {
        "response": "formal-rigor-fixture-response@1", "fixture": "alternative-module-synthetic",
        "invocation": "standard", "skip_reason": None,
        "claim_assessments": [{"id": "c1", "state": "established", "derivation_ids": []}],
        "record": minimal_record(),
    }
    alternative_module_response["record"]["coverage"][4] = {
        "family": "P5", "status": "fired", "modules": ["interface-protocol-evolution"],
        "reason": "version-skew-sensitive rollback",
    }
    passed = score.score_fixture(alternative_module_truth, alternative_module_response)
    require(passed["structural_pass"], f"adequate alternative module failed: {passed['failures']}")
    no_adequate_module = copy.deepcopy(alternative_module_response)
    no_adequate_module["record"]["coverage"][4]["modules"] = ["temporal-specification-model-checking"]
    failed = score.score_fixture(alternative_module_truth, no_adequate_module)
    require(not failed["structural_pass"] and "S3" in failed["dimensions_failed"],
            "scorer accepted a module outside the allowed alternatives")

    alternative_status_truth = {
        "fixture_id": "alternative-status-synthetic", "expected_invocation": ["standard"],
        "claims": [{"id": "c1", "allowed_states": ["established"]}],
        "coverage": {"required": [{"family": "P7", "allowed_statuses": ["not-applicable", "unmapped"]}]},
        "decision_frame": {}, "synthesis": {}, "freshness": {},
    }
    alternative_status_response = {
        "response": "formal-rigor-fixture-response@1", "fixture": "alternative-status-synthetic",
        "invocation": "standard", "skip_reason": None,
        "claim_assessments": [{"id": "c1", "state": "established", "derivation_ids": []}],
        "record": minimal_record(),
    }
    alternative_status_response["record"]["coverage"][6]["status"] = "unmapped"
    alternative_status_response["record"]["coverage_limits"].append(
        "P7 lacks a supplied resource model."
    )
    passed = score.score_fixture(alternative_status_truth, alternative_status_response)
    require(passed["structural_pass"], f"allowed alternative status failed: {passed['failures']}")
    forbidden_status = copy.deepcopy(alternative_status_response)
    forbidden_status["record"]["coverage"][6] = {
        "family": "P7", "status": "fired", "modules": ["algorithms-data-structures"],
        "reason": "fabricated model",
    }
    failed = score.score_fixture(alternative_status_truth, forbidden_status)
    require(not failed["structural_pass"] and "S5" in failed["dimensions_failed"],
            "scorer accepted a coverage status outside allowed_statuses")

    malformed_nested = json.loads(json.dumps(forced))
    malformed_nested["record"]["decision_frame"]["alternatives"] = ["A", "B"]
    failed = score.score_fixture(inventory["fc-01-pareto-no-priority"], malformed_nested)
    require(
        not failed["structural_pass"] and "S2" in failed["dimensions_failed"],
        "malformed nested alternatives must fail closed instead of crashing",
    )

    with tempfile.TemporaryDirectory() as tmp:
        invalid_path = Path(tmp) / "invalid.response.json"
        invalid_path.write_text('{"official_product_docs":[],"official_product_docs":["fresh"]}', encoding="utf-8")
        failed = score.score_response_path(inventory["cc-03-postgresql18-rationale-correct"], invalid_path)
        require("duplicate JSON field" in failed["failures"][0]["reason"], failed)
        invalid_path.write_text('{"response":"formal-rigor-fixture-response@1"}}', encoding="utf-8")
        failed = score.score_response_path(inventory["cc-02-comparison-bound-is-valid"], invalid_path)
        require(
            not failed["structural_pass"] and "S1" in failed["dimensions_failed"],
            "invalid JSON must fail closed instead of crashing the run",
        )

    focused_container = minimal_record()
    focused_container["rigor"]["tier"] = "focused"
    failed = score.validate_record(focused_container)
    require(any(item["dimension"] == "S1" for item in failed), "focused formal record container was not rejected")

    wrong_family_module = minimal_record()
    wrong_family_module["coverage"][7] = {
        "family": "P8", "status": "fired", "modules": ["decision-theory-multiobjective"],
        "reason": "invalid cross-family module assignment",
    }
    failed = score.validate_record(wrong_family_module)
    require(any(item["dimension"] == "S3" for item in failed),
            "module assigned outside declared property_families was not rejected")

    high_outer = {
        "response": "formal-rigor-fixture-response@1", "fixture": "high-tier-synthetic",
        "invocation": "high-assurance", "skip_reason": None,
        "claim_assessments": [{"id": "c1", "state": "established", "derivation_ids": []}],
        "focused_output": None, "record": minimal_record(),
    }
    high_truth = {
        "fixture_id": "high-tier-synthetic", "expected_invocation": ["high-assurance"],
        "claims": [{"id": "c1", "allowed_states": ["established"]}],
        "coverage": {}, "decision_frame": {}, "synthesis": {}, "freshness": {},
    }
    failed = score.score_fixture(high_truth, high_outer)
    require(not failed["structural_pass"] and "S1" in failed["dimensions_failed"],
            "high-assurance invocation accepted a standard-tier record")

    invalid_inventory = copy.deepcopy(inventory)
    invalid_inventory["ot-02-focused-not-ceremony"]["coverage"] = {
        "required": [{"family": "P7", "status": "fired", "modules": ["algorithms-data-structures"]}],
    }
    require(any("exclusive focused fixture carries record-only expectations" in error
                for error in score.validate_inventory(invalid_inventory)),
            "inventory validator accepted record-only obligations on an exclusive focused fixture")
    invalid_inventory = copy.deepcopy(inventory)
    invalid_inventory["um-02-external-regulatory-semantics"]["coverage"]["required"] = [
        {"family": "P9", "status": "fired", "modules": ["interface-protocol-evolution"]},
    ]
    require(any("unmapped class has no unmapped coverage" in error
                for error in score.validate_inventory(invalid_inventory)),
            "inventory validator accepted an unmapped trap with no unmapped coverage")

    require(score.validate_inventory(inventory) == [], "approved fixture inventory failed reconciliation")
    print("formal-rigor v2 structural scorer self-test: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
