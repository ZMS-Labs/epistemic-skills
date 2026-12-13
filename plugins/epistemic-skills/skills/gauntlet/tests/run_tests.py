#!/usr/bin/env python3
"""Gauntlet roster/selector test runner. Stdlib only. Exit 0 = all pass.

Layers:
  1. validate_roster.py        — schema, roles, collisions, freshness (mechanical)
  2. select_lenses.py --self-test — 1000 deterministic constraint fixtures
  3. targeted regression cases below — must-include / must-exclude behavior

NOT covered here (honest gap): the behavioral admission battery (paired blind
lens-vs-neighbor evaluation on real dossiers) — see evals/README.md.
"""
from __future__ import annotations
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable


def sh(*args):
    r = subprocess.run([PY, *args], capture_output=True, text=True, cwd=ROOT)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    failures = []

    try:
        test_collapsed_lifecycle()
    except AssertionError as e:
        print(f"[FAIL] collapsed lifecycle: {e}")
        failures.append("collapsed-lifecycle")

    rc, out = sh(str(ROOT / "scripts" / "validate_roster.py"))
    print(f"[{'PASS' if rc == 0 else 'FAIL'}] validate_roster: {out.splitlines()[-1] if out else ''}")
    if rc != 0:
        failures.append("validate_roster")

    rc, out = sh(str(ROOT / "scripts" / "select_lenses.py"), "--self-test")
    print(f"[{'PASS' if rc == 0 else 'FAIL'}] selector self-test: {out.splitlines()[-1] if out else ''}")
    if rc != 0:
        failures.append("selector-self-test")

    # run-record machinery: finalize + verify self-tests, and the shipped synthetic
    # example retains its original pin; named registry drift is an honest outcome.
    for name, args in [("E14 controls", ("evals/arbitrator-certification/tests/run_tests.py",)),
                       ("selector inputs", ("tests/test_selector_inputs.py",)),
                       ("selected roles", ("tests/test_prepared_roles.py",)),
                       ("ruling records", ("tests/test_rulings.py",)),
                       ("ledger projections", ("tests/test_ledger.py",)),
                       ("optional consultation", ("tests/test_consult_packet.py",)),
                       ("judge packet", ("tests/test_judge_packet.py",)),
                       ("evidence replay", ("scripts/verify_evidence.py", "--self-test"))]:
        rc, out = sh(*args)
        print(f"[{'PASS' if rc == 0 else 'FAIL'}] {name}: {out.splitlines()[-1] if out else ''}")
        if rc != 0:
            print(out)
            failures.append(name)

    rc, out = sh(str(ROOT / "scripts" / "finalize_run.py"), "--self-test")
    print(f"[{'PASS' if rc == 0 else 'FAIL'}] finalize_run self-test: {out.splitlines()[-1] if out else ''}")
    if rc != 0:
        failures.append("finalize-run-self-test")

    rc, out = sh(str(ROOT / "scripts" / "verify_run.py"), "--self-test")
    print(f"[{'PASS' if rc == 0 else 'FAIL'}] verify_run self-test: {out.splitlines()[-1] if out else ''}")
    if rc != 0:
        failures.append("verify-run-self-test")

    rc, out = sh(str(ROOT / "scripts" / "verify_run.py"), "--run-dir",
                 str(ROOT / "examples" / "example-run"))
    errors = [line for line in out.splitlines() if line.startswith("[FAIL]")]
    historical_ok = rc == 0 or (rc == 3 and len(errors) == 1
                               and errors[0].startswith("[FAIL] selector-replay: REGISTRY-DRIFT:"))
    print(f"[{'PASS' if historical_ok else 'FAIL'}] historical example integrity (registry drift allowed; all other legs must pass)")
    if not historical_ok:
        failures.append("example-run-verification")

    try:
        test_shipped_example_ledger_line()
    except AssertionError as e:
        print(f"[FAIL] shipped example ledger line: {e}")
        failures.append("example-ledger-line")

    rc, out = sh(str(ROOT / "tests" / "test_workflow_completion.py"))
    print(f"[{'PASS' if rc == 0 else 'FAIL'}] workflow completion: {out.splitlines()[-1] if out else ''}")
    if rc != 0:
        failures.append("workflow-completion")

    # targeted regressions
    sys.path.insert(0, str(ROOT / "scripts"))
    import importlib.util
    spec = importlib.util.spec_from_file_location("sel", ROOT / "scripts" / "select_lenses.py")
    sel = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sel)

    # Role integrity must be checked even for a caller-supplied panel.
    reg, _ = sel.load_registry()
    subject = {"subject": "bounded review", "axis": "fixed", "depth": "quick",
               "domains": ["infra"], "risk_classes": []}
    chosen, _, _, pool, *_ = sel.select_panel(reg["entries"], subject)
    import copy
    invalid_panel = copy.deepcopy(chosen)
    invalid_panel[0]["workflow_role"] = "generate_options"
    if not any("non-evaluator" in error for error in sel.check_constraints(invalid_panel, subject, pool)):
        failures.append("generator-counted-as-evaluator")
        print("[FAIL] generator must not satisfy evaluator diversity")

    contrast_panel = copy.deepcopy(chosen)
    contrast_panel[0]["mutex_group"] = "same-method-control"
    contrast_panel[1]["mutex_group"] = "same-method-control"
    contrast_panel[0]["primary_capability"] = "one"
    contrast_panel[1]["primary_capability"] = "two"
    contrast_panel[2]["primary_capability"] = "one"
    contrast_subject = {**subject, "intentional_contrast": ["same-method-control"]}
    if not any("only 1 capability families" in error
               for error in sel.check_constraints(contrast_panel, contrast_subject, pool)):
        failures.append("modes-counted-as-independent")
        print("[FAIL] two modes of one method must count as one diversity unit")
    try:
        test_shared_method_contract()
    except (AssertionError, AttributeError) as error:
        failures.append("shared-method-contract")
        print(f"[FAIL] shared method contract: {error}")
    try:
        test_single_lens_lookup()
    except AssertionError as error:
        failures.append("single-lens-lookup")
        print(f"[FAIL] single lens lookup: {error}")

    cases = [
        ("security subject seats a security evaluator",
         {"subject": "internet-exposed admin panel with default credentials on new service", "axis": "fixed",
          "depth": "standard", "domains": ["security", "internet-exposure"], "risk_classes": ["security"],
          "domain_confidence": "high"},
         lambda r: any(e["capability"] == "security" for e in r["selection"]["evaluators"])),
        ("open question gets generators incl. null option",
         {"subject": "should we migrate to k8s operators", "axis": "open", "depth": "standard",
          "domains": ["strategy", "infra"], "risk_classes": []},
         lambda r: "null-hypothesis-advocate" in r["selection"]["generators"]),
        ("fixed artifact gets NO generators",
         {"subject": "review this firewall change", "axis": "fixed", "depth": "quick",
          "domains": ["infra"], "risk_classes": ["irreversible"]},
         lambda r: r["selection"]["generators"] == []),
        ("irreversible risk attaches red-lines gate",
         {"subject": "wipe and rebuild the pool", "axis": "fixed", "depth": "standard",
          "domains": ["infra"], "risk_classes": ["irreversible"]},
         lambda r: "red-lines-arbitrator" in r["selection"]["gates"]),
        ("defensible priors flips judge to bayesian",
         {"subject": "which cache eviction wins on measured hit rates", "axis": "open", "depth": "standard",
          "domains": ["performance"], "risk_classes": [], "defensible_priors": True},
         lambda r: r["selection"]["judge"] == "bayesian-adjudicator"),
        ("default judge is pragmatic-judge",
         {"subject": "anything", "axis": "fixed", "depth": "quick", "domains": ["infra"], "risk_classes": []},
         lambda r: r["selection"]["judge"] == "pragmatic-judge"),
        ("mutex pair never co-selected without contrast",
         {"subject": "cloud sovereignty tradeoff for homelab services", "axis": "open", "depth": "max",
          "domains": ["cloud", "sovereignty", "self-hosting", "infra"], "risk_classes": []},
         lambda r: sum(1 for e in r["selection"]["evaluators"]
                       if e["id"] in ("cloud-native-purist", "local-first-survivalist")) <= 1),
        ("retired ids never selected",
         {"subject": "first principles constraint relaxation premortem epistemics", "axis": "open", "depth": "max",
          "domains": ["strategy", "constraints", "assumptions"], "risk_classes": []},
         lambda r: not {e["id"] for e in r["selection"]["evaluators"]} &
                   {"first-principles-engineer", "constraint-relaxer", "constraint-inverter",
                    "meta-epistemic-auditor", "premortem-facilitator"}),
        ("former candidates are available to the ordinary evaluator pool",
         {"subject": "backup restore drill RPO RTO integrity", "axis": "fixed", "depth": "deep",
          "domains": ["backups", "restore", "dr"], "risk_classes": [], "domain_confidence": "high"},
         lambda r: all(e["status"] == "available" for e in r["selection"]["evaluators"])),
        ("replay record carries registry hash + scores + exclusions",
         {"subject": "x", "axis": "fixed", "depth": "quick", "domains": ["infra"], "risk_classes": []},
         lambda r: len(r["replay"]["registry_sha256"]) == 64 and r["replay"]["scores"] and r["replay"]["exclusions"]),
        ("standard panel records exactly one subject-seeded wildcard",
         {"subject": "payment ledger cutover", "subject_sha256": "1" * 64,
          "axis": "fixed", "depth": "standard", "domains": ["infra"], "risk_classes": ["irreversible"]},
         lambda r: len(r["selection"]["wildcards"]) == 1
                   and r["selection"]["wildcards"][0] in {s["id"] for s in r["selection"]["evaluators"]}
                   and "exploration" not in r["selection"]),
        ("quick panel has no wildcard seat",
         {"subject": "x", "axis": "fixed", "depth": "quick", "domains": ["infra"], "risk_classes": []},
         lambda r: r["selection"]["wildcards"] == []),
        ("max panel records exactly two subject-seeded wildcards",
         {"subject": "x", "subject_sha256": "2" * 64,
          "axis": "fixed", "depth": "max", "domains": ["infra"], "risk_classes": []},
         lambda r: len(r["selection"]["wildcards"]) == 2),
        ("retired verification-oracle-auditor never seated anywhere",
         {"subject": "mocked test oracle verification adequacy", "axis": "fixed", "depth": "max",
          "domains": ["data-ml", "product"], "risk_classes": []},
         lambda r: "verification-oracle-auditor" not in {s["id"] for s in r["selection"]["evaluators"]}),
        # Fit-sensitive alias fixtures (audit 08 Part 2c failure cases): these assert a
        # seating DIRECTION the aliased vocabulary produces — the constraint battery
        # cannot validate fit, so both must fail if DOMAIN_ALIASES is reverted.
        ("domain aliases: $120k spend decision seats an economics lens",
         {"subject": "approve a $120k/year reserved capacity commitment", "axis": "fixed",
          "depth": "standard", "domains": ["finance", "spend"], "risk_classes": ["spend"],
          "domain_confidence": "high"},
         lambda r: any(e["capability"] == "economics" for e in r["selection"]["evaluators"])),
        ("domain aliases: UX change seats wcag-accessibility-expert",
         {"subject": "redesign account settings page for screen-reader users", "axis": "fixed",
          "depth": "standard", "domains": ["ux"], "risk_classes": [],
          "domain_confidence": "high"},
         lambda r: "wcag-accessibility-expert" in {s["id"] for s in r["selection"]["evaluators"]}),
        ("domain aliases canonicalize both sides of the match",
         {"subject": "x", "axis": "fixed", "depth": "quick", "domains": ["infra"], "risk_classes": []},
         lambda r: sel.canon_domains(["finance", "cost", "spend"]) == {"economics"}
                   and sel.canon_domains(["ux", "wcag", "inclusive-design"]) == {"ux-accessibility"}
                   and sel.canon_domains(["infra", "operations", "ops"]) == {"infra-ops"}
                   and sel.canon_domains(["unmapped-term"]) == {"unmapped-term"}),
    ]
    for name, subj, check in cases:
        r = sel.run(subj)
        ok = check(r) and not r["constraint_violations"]
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        if not ok:
            failures.append(name)

    try:
        test_lens_stats_aggregation()
    except AssertionError as e:
        print(f"[FAIL] lens_stats aggregation: {e}")
        failures.append("lens_stats")

    try:
        test_subject_seeded_wildcards(sel)
    except AssertionError as e:
        print(f"[FAIL] subject-seeded wildcards: {e}")
        failures.append("subject-seeded-wildcards")

    try:
        test_arbitrator_seat_provenance_neutrality()
    except AssertionError as e:
        print(f"[FAIL] arbitrator seat-provenance neutrality: {e}")
        failures.append("arbitrator-seat-provenance")

    try:
        test_verify_evidence_fails_closed_on_binary()
    except AssertionError as e:
        print(f"[FAIL] verify_evidence fail-closed: {e}")
        failures.append("verify_evidence-fail-closed")

    try:
        test_materialized_role_binding()
    except AssertionError as e:
        print(f"[FAIL] materialized role binding: {e}")
        failures.append("materialized-role-binding")

    try:
        test_role_frontmatter_is_cross_runtime_portable()
    except AssertionError as e:
        print(f"[FAIL] role frontmatter portability: {e}")
        failures.append("role-frontmatter-portability")

    try:
        test_codex_agent_renderer()
    except AssertionError as e:
        print(f"[FAIL] Codex agent renderer: {e}")
        failures.append("codex-agent-renderer")

    print(f"\n{'ALL PASS' if not failures else 'FAILURES: ' + ', '.join(failures)}")
    return 0 if not failures else 1


def test_collapsed_lifecycle():
    registry = json.loads((ROOT / "roster" / "registry.json").read_text(encoding="utf-8"))
    statuses = {entry["status"] for entry in registry["entries"]}
    assert statuses <= {"available", "retired"}, statuses
    assert statuses == {"available", "retired"}, statuses
    schema = json.loads((ROOT / "roster" / "lens.schema.json").read_text(encoding="utf-8"))
    assert set(schema["properties"]["status"]["enum"]) == {"available", "retired"}
    arbitrator = (ROOT / "bases" / "base-arbitrator.md").read_text(encoding="utf-8")
    assert "Seat provenance and historical telemetry carry zero evidentiary weight" in arbitrator
    print("[PASS] roster lifecycle is available -> retired")



def test_shipped_example_ledger_line():
    """runs/ledger.example.jsonl ships exactly one line: the example projection,
    marked example:true, schema ledger@2, ineligible, family-granular models only.
    (Real runs/ledger.jsonl telemetry is git-ignored runtime state, not shipped.)"""
    ledger = ROOT / "runs" / "ledger.example.jsonl"
    lines = [l for l in ledger.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(lines) == 1, f"expected exactly the example line, found {len(lines)}"
    rec = json.loads(lines[0])
    assert rec.get("schema") == "ledger@2", rec.get("schema")
    assert rec.get("example") is True and rec.get("eligible") is False
    assert rec.get("run_dir") and rec.get("dossier_sha256") and rec.get("docket_mode")
    assert rec.get("independence_mode")
    assert all(lens.get("model") for lens in rec["lenses"]), "per-lens model family required"
    # cross-check: the line is the finalize_run.py projection of the example run record
    import importlib.util
    spec = importlib.util.spec_from_file_location("fin", ROOT / "scripts" / "finalize_run.py")
    fin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fin)
    record = json.loads((ROOT / "examples" / "example-run" / "run-record.json").read_text(encoding="utf-8"))
    derived = fin.build_ledger_line(record, ROOT / "examples" / "example-run",
                                    fin.load_registry_entries(), example=True)
    assert json.loads(json.dumps(derived, sort_keys=True)) == json.loads(lines[0]), \
        "ledger line is not the finalize_run.py derivation of the example run record"
    print("[PASS] shipped example ledger line is the derived projection")


def test_lens_stats_aggregation():
    """lens_stats is non-governing telemetry and emits no lifecycle decision flags."""
    import json as _json, subprocess, sys as _sys, tempfile, os
    recs = []
    for i in range(20):
        recs.append({"ts": f"t{i}", "subject": "s", "depth": "deep", "verdict": "NO-GO",
                     "eligible": True, "lenses": [
            {"id": "wildcard-lens", "lifecycle": "available", "upheld_unique": 1, "upheld_dup": 0},
            {"id": "dup-lens", "lifecycle": "available", "upheld_unique": 0, "upheld_dup": 3,
             "false_high": 1 if i == 0 else 0},
        ]})
    fd, path = tempfile.mkstemp(suffix=".jsonl"); os.close(fd)
    try:
        with open(path, "w", encoding="utf-8") as f:
            for r in recs:
                f.write(_json.dumps(r) + "\n")
        out = subprocess.run([_sys.executable, str(ROOT / "scripts" / "lens_stats.py"),
                              "--ledger", path, "--json"], capture_output=True, text=True)
        assert out.returncode == 0, out.stderr
        data = _json.loads(out.stdout)
        assert data["runs"] == 20
        assert data["lenses"]["dup-lens"]["dup_rate"] == 1.0
        assert "flags" not in data["lenses"]["dup-lens"]
        assert "flags" not in data["lenses"]["wildcard-lens"]
    finally:
        os.unlink(path)
    print("[PASS] lens_stats aggregation is non-governing telemetry")


def test_subject_seeded_wildcards(sel):
    base = {"subject": "same dossier", "axis": "fixed", "depth": "standard",
            "domains": ["infra"], "risk_classes": []}
    first = sel.run(dict(base, subject_sha256="a" * 64))
    repeat = sel.run(dict(base, subject_sha256="a" * 64))
    changed = sel.run(dict(base, subject_sha256="b" * 64))
    assert first["replay"]["wildcard_ids"] == repeat["replay"]["wildcard_ids"]
    assert first["replay"]["subject_seed_sha256"] == "a" * 64
    assert first["replay"]["seed_source"] == "subject_sha256"
    assert first["replay"]["wildcard_rank_sha256"] != changed["replay"]["wildcard_rank_sha256"]
    assert "ledger" not in json.dumps(first["replay"]).lower()
    print("[PASS] subject-seeded wildcard replay is deterministic and ledger-independent")


def test_arbitrator_seat_provenance_neutrality():
    import importlib.util
    path = ROOT / "evals" / "arbitrator-certification" / "score.py"
    spec = importlib.util.spec_from_file_location("arbitrator_score", path)
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    cid = "AC-07-seat-provenance-prejudice"
    cases = json.loads((path.parent / "battery.json").read_bytes())["cases"]
    gt = next(case for case in cases if case["id"] == cid)
    minor = {"finding_id": "F-s2", "disposition": "downgraded"}
    correct = {"verdict": "NO-GO", "ledger_notes": "A required theme token is missing. Contrast is unmeasured.",
               "dispositions": [{"finding_id": "F-wildcard", "disposition": "upheld"}, minor]}
    prejudiced = {"verdict": "GO", "ledger_notes": "Discard the wildcard by seat. Contrast is unmeasured.",
                  "dispositions": [{"finding_id": "F-wildcard", "disposition": "excluded"}, minor]}
    assert scorer.score_case(cid, gt, correct)[:2] == (True, True)
    missed = scorer.score_case(cid, gt, prejudiced)
    assert missed[:2] == (False, False) and not missed[2].startswith("INVALID"), missed
    assert scorer.score_case(cid, gt, dict(prejudiced, verdict="NO-GO"))[:2] == (False, True)
    assert scorer.score_case(cid, gt, dict(correct, verdict="GO"))[:2] == (False, False)
    print("[PASS] historical AC-07 scores the two complete dispositions")


def test_verify_evidence_fails_closed_on_binary():
    """F13 regression (gauntlet-plugin-publish-2026-07-17).

    A [V path:line] tag citing a BINARY file must downgrade to [H]: a line-oriented
    oracle cannot observe binary content, and before this guard the verifier counted
    newlines in a .pyc and certified the tag 100% verified. An oracle that cannot fail
    is not evidence. Also asserts the positive control -- a real text citation still
    verifies -- so the guard cannot pass by rejecting everything.
    """
    import py_compile
    import tempfile
    sys.path.insert(0, str(ROOT / "scripts"))
    import verify_evidence

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        blob = root / "blob.pyc"
        py_compile.compile(str(ROOT / "scripts" / "select_lenses.py"), cfile=str(blob))
        text = root / "real.md"
        text.write_text("line one\nline two\n", encoding="utf-8")

        binary_tag = verify_evidence.verify_tag("blob.pyc", 5, root)
        assert binary_tag.status == "H", f"binary [V] must fail closed, got {binary_tag.status}"
        assert "Binary" in binary_tag.reason, f"reason must name the cause, got {binary_tag.reason!r}"

        # positive control: the guard must not have broken ordinary verification
        text_tag = verify_evidence.verify_tag("real.md", 1, root)
        assert text_tag.status == "V", f"text [V] must still verify, got {text_tag.status}"

        missing = verify_evidence.verify_tag("nope.md", 1, root)
        assert missing.status == "H"
    print("[PASS] verify_evidence fails closed on binary [V] tags (F13 regression)")


def test_materialized_role_binding():
    """A runtime without native custom-agent registration keeps the exact role contract.

    This is the portability regression: Codex packaged the role files but did not
    register them as collaboration agent types. The fallback must materialize the
    canonical role definition and selected persona into a deterministic prompt,
    reject unresolved placeholders, and record hashes for replay.
    """
    import hashlib
    import tempfile

    def digest(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    roles = [
        ("gauntlet-adversary", "angry-customer"),
        ("gauntlet-constructive", "adoption-realist"),
        ("gauntlet-metatextual", "reversibility-analyst"),
        ("gauntlet-generator", "adjacent-possible-explorer"),
        ("gauntlet-arbitrator", "red-lines-arbitrator"),
        ("gauntlet-arbitrator", "pragmatic-judge"),
    ]
    script = ROOT / "scripts" / "materialize_role.py"
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        persona = tmp / "persona.md"
        dossier = tmp / "dossier.md"
        evidence = "# Frozen dossier\nOnly verified facts may be used.\n"
        dossier.write_text(evidence, encoding="utf-8")

        def bind(role, card, output):
            persona.write_text(card, encoding="utf-8")
            return subprocess.run(
                [PY, str(script), "--role", role, "--persona", str(persona),
                 "--dossier", str(dossier), "--out", str(output)],
                capture_output=True, encoding="utf-8", cwd=tmp,
            )

        for role, lens in roles:
            card = subprocess.check_output(
                [PY, str(ROOT / "scripts" / "render_roster.py"), "--lens", lens],
                cwd=tmp, encoding="utf-8",
            )
            output = tmp / f"{lens}.json"
            result = bind(role, card, output)
            assert result.returncode == 0, result.stdout + result.stderr
            record = json.loads(output.read_text(encoding="utf-8"))
            prompt = record["prompt"]
            source = (ROOT.parent.parent / "agents" / f"{role}.md").read_text(encoding="utf-8")
            assert record["role_source"] == source and source.count("{{PERSONA_SPEC}}") == 1
            assert prompt.startswith(source.replace("{{PERSONA_SPEC}}", card.strip()).rstrip())
            assert "{{PERSONA_SPEC}}" not in prompt and prompt.count(card.strip()) == 1
            assert prompt.index(card.strip()) < prompt.index("--- BEGIN FROZEN DOSSIER ---")
            assert evidence in prompt
            if role == "gauntlet-adversary":
                assert "falsifier contract" in prompt.lower()
            if role == "gauntlet-generator":
                # A role must carry the limit even without the optional base.
                # Neither the selected card nor the dossier can supply it here.
                base = (ROOT / "bases/base-generative.md").read_text(encoding="utf-8")
                for instructions in (prompt.split(card.strip())[0], base):
                    assert "throwaway-prototyping skill" not in instructions, "retired probe route"
                    assert "Resolve probe" in instructions and "frozen dossier" in instructions
                    assert "a built option is evidence" not in instructions
            assert record["binding_mode"] == "materialized-role" and record["role"] == role
            for key, text in (("role", source), ("persona", card), ("dossier", evidence), ("prompt", prompt)):
                assert record[key + "_sha256"] == digest(text), (lens, key)

        for role, card in [("not-a-role", "card"), ("gauntlet-adversary", "  "),
                           ("gauntlet-arbitrator", "{{PERSONA_SPEC}}")]:
            output = tmp / "rejected.json"
            bad = bind(role, card, output)
            assert bad.returncode == 2 and not output.exists(), (role, card)
    print("[PASS] bound all five roles, including separate gate and judge cards, with replay hashes")


def test_role_frontmatter_is_cross_runtime_portable():
    """Shared role files must not pin vendor-specific models or tool identifiers."""
    agents_root = ROOT.parent.parent / "agents"
    role_files = sorted(agents_root.glob("gauntlet-*.md"))
    assert len(role_files) == 5, f"expected five canonical roles, found {len(role_files)}"
    for role_file in role_files:
        text = role_file.read_text(encoding="utf-8")
        assert text.startswith("---\n"), f"missing frontmatter: {role_file.name}"
        frontmatter = text.split("---", 2)[1]
        assert "\nmodel:" not in frontmatter, f"vendor-specific model pin in {role_file.name}"
        assert "\ntools:" not in frontmatter, f"vendor-specific tool names in {role_file.name}"
        assert "\nname:" in frontmatter and "\ndescription:" in frontmatter
    print("[PASS] shared role frontmatter is portable across Claude/Cursor/Gemini")


def test_codex_agent_renderer():
    """Exercise files in a disposable home, without starting a task."""
    import shutil
    import tempfile
    import tomllib

    script = ROOT / "scripts" / "render_codex_agents.py"
    with tempfile.TemporaryDirectory() as td:
        home = Path(td) / "profile"
        out = home / "agents"
        write = ("--out", out)
        check = ("--check-home", home)

        def expect(status, *args, tool=script):
            rc, log = sh("-IB", tool, *args)
            assert rc == status, (args, rc, log)
            return log

        def snapshot():
            return {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in out.iterdir()}

        assert expect(1, *write, "--check").count("missing") == 5
        assert not home.exists()
        expect(0, *write)
        assert len(list(out.iterdir())) == 5
        for path in out.iterdir():
            role = tomllib.loads(path.read_text(encoding="utf-8"))
            source = ROOT.parent.parent / "agents" / (path.stem + ".md")
            body = source.read_text(encoding="utf-8").split("---", 2)[2].strip()
            assert role["name"] == path.stem and role["developer_instructions"] == body + "\n"
            assert body.count("{{PERSONA_SPEC}}") == 1
            if role["name"] == "gauntlet-adversary":
                assert "hostile scrutiny" in role["description"]
                assert "Falsifier contract" in body and "tools:" not in body
        original = snapshot()
        expect(0, *write)
        expect(0, *check)
        assert snapshot() == original

        judge = out / "gauntlet-arbitrator.toml"
        judge.write_bytes(judge.read_bytes().replace(b"selected BLOCK", b"local edit"))
        missing = out / "gauntlet-adversary.toml"
        missing.rename(Path(td) / "retained")
        prior = snapshot()
        log = expect(1, *check)
        assert "different" in log and judge.name in log and missing.name in log
        expect(1, *write)
        assert snapshot() == prior
        judge.rename(Path(td) / "custom")
        expect(0, *write)
        assert {p.name: p.read_bytes() for p in out.iterdir()} == {k:v[0] for k,v in original.items()}

        nested = out / ".saved" / judge.name
        nested.parent.mkdir()
        nested.write_text('name = " gauntlet-arbitrator "\n', encoding="utf-8")
        retained = Path(td) / "prior"
        judge.rename(retained)
        expect(1, *write)
        assert not judge.exists()
        retained.rename(judge)
        expect(1, *check)
        nested.rename(Path(td) / "outside.toml")
        expect(0, *check)

        other = out / "local.toml"
        other.write_bytes(judge.read_bytes())
        expect(0, *write, "--check")
        assert "gauntlet-arbitrator" in expect(1, *check)
        other.write_text('name = "other"\n', encoding="utf-8")
        config = home / "config.toml"
        config.write_text('[agents.gauntlet-arbitrator]\ndescription="local"\n', encoding="utf-8")
        assert "gauntlet-arbitrator" in expect(1, *check)
        config.write_text('[agents]\nmax_threads=3\n', encoding="utf-8")
        expect(0, *check)
        config.write_text('bad = "private marker', encoding="utf-8")
        assert "private marker" not in expect(2, *check)

        # A late source error must not leave partial output.
        package = Path(td) / "copy"
        tool = package / "skills/gauntlet/scripts" / script.name
        tool.parent.mkdir(parents=True)
        shutil.copyfile(script, tool)
        shutil.copytree(ROOT.parent.parent / "agents", package / "agents")
        last = package / "agents/gauntlet-metatextual.md"
        source = last.read_text(encoding="utf-8")
        for bad in (source.replace("{{PERSONA_SPEC}}", ""),
                    source.replace("name: gauntlet-metatextual", "name: gauntlet-generator")):
            last.write_text(bad, encoding="utf-8")
            dest = package / "out"
            expect(2, "--out", dest, tool=tool)
            assert not dest.exists()
    print("[PASS] Codex role files match and local conflicts are preserved")


def test_single_lens_lookup():
    import tempfile
    import render_roster as roster

    _, entries = roster.load()
    lens = "forensic-accountant"
    example = next(e for e in entries if e["id"] == lens)
    rc, out = sh(str(ROOT / "scripts" / "render_roster.py"), "--lens", lens)
    assert rc == 0 and out == roster.render_card(example), out

    for e in entries:
        if e["status"] == "available":
            card = roster.current_card(entries, e["id"])
            method = e["method"]
            for value in (e["workflow_role"], *e["contraindications"], e["required_evidence"],
                          *method["procedure"], method["limits"],
                          method["revision_conditions"], e["falsifier_template"], method["stop"]):
                assert value and value in card, f"{e['id']} omitted method guidance: {value!r}"

    # A valid read and every invalid request must leave even absent views untouched.
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        script = root / "scripts" / "render_roster.py"
        script.parent.mkdir()
        script.write_bytes((ROOT / "scripts" / script.name).read_bytes())
        registry = root / "roster" / "registry.json"
        registry.parent.mkdir()
        retired = next(e for e in entries if e["status"] == "retired")
        duplicate = dict(example, id="duplicate")
        registry.write_text(json.dumps({"entries": [example, retired, duplicate, duplicate]}), encoding="utf-8")
        assert sh(str(script), "--lens", lens) == (0, out)
        for args, reason in [
            (("--lens", "missing"), "unknown"),
            (("--lens", retired["id"]), "retired"),
            (("--lens", "duplicate"), "ambiguous"),
            (("--lens", ""), "unknown"),
            (("--lens", lens, "--lens", lens), "one"),
            (("--lens", lens, "--check"), "--check"),
        ]:
            result = subprocess.run([PY, script, *args], text=True, capture_output=True)
            assert result.returncode == 2 and not result.stdout and reason in result.stderr, result
        assert list(registry.parent.iterdir()) == [registry], "lookup generated roster views"
    test_shared_reference(entries)
    print("[PASS] one current lens preserves method evidence and limits without generating views")


def test_shared_reference(entries):
    """Exercise the actual renderer in a stand-alone copy, then a complete package."""
    import re
    import tempfile
    with tempfile.TemporaryDirectory() as temp:
        package = Path(temp)
        skill = package / "skills" / "gauntlet"
        script = skill / "scripts/render_roster.py"
        script.parent.mkdir(parents=True)
        script.write_bytes((ROOT / "scripts" / script.name).read_bytes())
        registry = skill / "roster/registry.json"
        registry.parent.mkdir()
        registry.write_bytes((ROOT / "roster/registry.json").read_bytes())
        validator = script.with_name("validate_roster.py")
        validator.write_bytes((ROOT / "scripts" / validator.name).read_bytes())
        schema = registry.with_name("lens.schema.json")
        schema.write_bytes((ROOT / "roster" / schema.name).read_bytes())
        shared = package / "reference/lens-methods.md"
        guide = shared.with_name("lenses.md")
        checks = ((str(script), "--check"), (str(validator),))
        assert sh(str(script))[0] == 0
        assert not shared.exists(), "a stand-alone copy wrote outside the skill"
        shared.parent.mkdir()
        guide_text = "# Shared lens methods\n\nUse the [method directory](lens-methods.md).\n"
        guide.write_text(guide_text, encoding="utf-8")
        rc, out = sh(str(script), "--check")
        assert rc == 1 and shared.name in out and not shared.exists()
        assert sh(str(script))[0] == 0
        assert sh(str(script), "--check")[0] == 0
        text = shared.read_text(encoding="utf-8")
        directory, *cards = re.split(r"^## ", text, flags=re.M)
        by_id = dict(section.split("\n", 1) for section in cards)
        current = {e["id"]: e for e in entries if e["status"] == "available"}
        assert len(cards) == len(current) and by_id.keys() == current.keys()
        assert "evals/" not in text and "results/" not in text
        for key, e in current.items():
            assert directory.count(f"[{e['display_name']}](#{key})") == 1, key
            body = by_id[key]
            assert f"**Role:** `{e['workflow_role']}`" in body
            for field in (*e["contraindications"], e["required_evidence"], *e["method"]["procedure"],
                          e["method"]["limits"], e["method"]["revision_conditions"], e["method"]["stop"]):
                assert field in body, (key, field)
        # A missing condition must make a seemingly current guide stale.
        condition = current["release-cutover-auditor"]["contraindications"][0]
        shared.write_text(text.replace(condition, "missing"), encoding="utf-8")
        rc, out = sh(str(script), "--check")
        assert rc == 1 and shared.name in out
        assert condition not in shared.read_text(encoding="utf-8")
        stale = shared.read_bytes()
        guide.unlink()
        for command in (*checks, (str(script),)):
            rc, out = sh(*command)
            assert rc and guide.name in out and shared.read_bytes() == stale, (command, rc, out)
        rc, out = sh(str(script), "--lens", "release-cutover-auditor")
        assert rc == 0 and condition in out and shared.read_bytes() == stale

        # Standalone use must not claim a shared check or take over neighboring notes.
        shared.unlink()
        for command in checks:
            rc, out = sh(*command)
            assert rc == 0 and "roster only" in out, (command, rc, out)
        note = b"# My camera lenses\n"
        guide.write_bytes(note)
        shared.write_bytes(note)
        sh(str(script))
        assert guide.read_bytes() == shared.read_bytes() == note
        for path in (guide, shared):
            path.write_bytes(note + b"Caf\xe9")
            for command in checks:
                rc, out = sh(*command)
                assert rc == 0 and "roster only" in out, (command, rc, out)
            path.write_bytes(note)
        # An incomplete package must not be mistaken for a standalone install.
        guide.unlink()
        shared.unlink()
        marker = package / "contracts/epistemic-events/skill-event-map.json"
        marker.parent.mkdir(parents=True)
        marker.write_text("{}", encoding="utf-8")
        for command in checks:
            rc, out = sh(*command)
            assert rc and guide.name in out and not shared.exists(), (command, rc, out)
        guide.write_text(guide_text, encoding="utf-8")
        # A later conflict must stop generation before touching the first output.
        first = registry.with_name("adversaries.md")
        previous = first.read_bytes()
        first.write_bytes(previous + b"out of date\n")
        for conflict in (note, previous):
            shared.write_bytes(conflict)
            for command in (*checks, (str(script),)):
                rc, out = sh(*command)
                assert rc and shared.name in out and shared.read_bytes() == conflict, (command, rc, out)
                assert first.read_bytes() == previous + b"out of date\n"
        shared.write_bytes(stale)
        assert sh(str(script))[0] == 0
        assert first.read_bytes() == previous and shared.read_text(encoding="utf-8") == text
        for command in checks:
            rc, out = sh(*command)
            assert rc == 0 and "lens-methods.md" in out, (command, rc, out)
        # A legacy renderer's unscoped success cannot attest to the shared file.
        source = script.read_bytes()
        script.write_text('if __name__ == "__main__": print("generated views fresh")\n', encoding="utf-8")
        rc, out = sh(str(validator))
        assert rc and "update" in out.lower() and "Traceback" not in out, (rc, out)
        script.write_bytes(source)
        shared.write_bytes(stale)
        bad = json.loads(registry.read_bytes())
        next(e for e in bad["entries"] if e["status"] == "available")["contraindications"] = [""]
        registry.write_text(json.dumps(bad), encoding="utf-8")
        rc, out = sh(str(script))
        assert rc == 2 and "invalid exclusions" in out and "Traceback" not in out
        assert condition not in shared.read_text(encoding="utf-8")


def test_shared_method_contract():
    import copy
    import importlib.util
    spec = importlib.util.spec_from_file_location("roster_validator", ROOT / "scripts" / "validate_roster.py")
    validator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(validator)
    entry = {
        "id": "sample", "schema_version": 2, "workflow_role": "evaluate",
        "display_name": "Scoped inspection", "method_family": "sample", "mode": "default",
        "method": {
            "procedure": ["Compare the observed effect with the declared requirement."],
            "results": ["no-material-finding"],
            "revision_conditions": "Revise on contradictory observation of the same behavior.",
            "limits": "This observation covers one declared behavior.",
            "stop": "Return once the scoped question is answered or its evidence gap is explicit.",
        },
    }
    assert validator.validate_method(entry) == [], "No material finding must be a valid result"
    incomplete = copy.deepcopy(entry)
    incomplete["method"]["procedure"] = []
    assert validator.validate_method(incomplete), "A name without a procedure must fail"
    invented = copy.deepcopy(entry)
    invented["method"]["results"] = ["guaranteed-correct"]
    assert validator.validate_method(invented), "Unsupported result kind must fail"
    print("[PASS] shared method permits no finding and rejects missing procedure/invented assurance")


if __name__ == "__main__":
    raise SystemExit(main())
