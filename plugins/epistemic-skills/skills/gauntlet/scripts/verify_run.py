#!/usr/bin/env python3
"""verify_run.py — mechanical post-run re-check of a gauntlet run against its record.

Stdlib only. Given a run directory + its gauntlet-run-record@1 (run-record.json,
produced by finalize_run.py), re-checks — independently, all legs reported:

  1. HASH CHAIN — recompute sha256 of every artifact the record binds (dossier,
     selection, per-lens reports, fingerprint, gate replies, arbitration/ruling-set, summary,
     role-binding ref) and compare. Any edit after finalize is detected:
     HASH-MISMATCH:<path>.
  2. EVIDENCE-ROOT PIN — recompute the evidence-root tree hash; a mismatch means
     the run's [V path:line] verifications are no longer bound to what was verified:
     EVIDENCE-ROOT-DRIFT.
  3. SELECTOR REPLAY — re-run scripts/select_lenses.py against the subject vector in
     prompts/selection.json and diff the full output against the recorded selection.
     CAVEAT (non-hermetic replay): the replay runs against the CURRENT registry, so a
     mutated registry makes the re-derivation diverge for legitimate reasons. The
     recorded replay's registry_sha256 is checked FIRST; on divergence the verdict is
     REGISTRY-DRIFT (exit 3) — an explicit named outcome, never a silent pass/fail.
     Wildcard seats are deterministic from the frozen subject seed and registry; run
     telemetry is never an input.
  4. VERDICT GATE — re-derive GO/CONDITIONAL/NO-GO from saved gates and ruling-set@1 P1/P2 status
     fields (selected BLOCK or P1 open => NO-GO; else P2 open => CONDITIONAL; else GO) and compare to
     both the ruling-set's computed_verdict and the record's verdict. Rebuild the
     whole record from source artifacts to catch dropped reports or conditions.

This converts "computed verdict" and "replayable selection" from doctrine to check.
What it NEVER certifies: verdict-truth, lens independence, freshness beyond the
record's valid_while coordinates (see runs/README.md — the never-attest list).

Usage:
  python verify_run.py --run-dir <dir> [--record <path>]
  python verify_run.py --self-test

Exit codes: 0 all legs pass · 1 a check failed (named reason) · 2 invalid invocation ·
3 REGISTRY-DRIFT (registry mutated since the run; re-run the selector or pin the registry)
"""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, re, runpy, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_RUN = ROOT / "examples" / "example-run"

RECORD_KIND = "gauntlet-run-record@1"
finalizer = runpy.run_path(str(ROOT / "scripts" / "finalize_run.py"))
extract_ruling_set = finalizer["extract_ruling_set"]
derive_verdict = finalizer["derive_verdict"]
strict_json = finalizer["rules"]["strict_json"]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_sha256(root: Path) -> str:
    root = Path(root)
    if not root.is_dir():
        return "MISSING:" + str(root)
    h = hashlib.sha256()
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        h.update(f.relative_to(root).as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(hashlib.sha256(f.read_bytes()).hexdigest().encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


def load_selector():
    spec = importlib.util.spec_from_file_location("select_lenses", ROOT / "scripts" / "select_lenses.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Leg:
    def __init__(self, name):
        self.name, self.failures, self.drift = name, [], False


def verify_run(run_dir: Path, record_path: Path | None = None) -> tuple[list, bool]:
    """Returns (legs, registry_drift). Each leg carries named failures."""
    run_dir = Path(run_dir)
    record_path = Path(record_path) if record_path else run_dir / "run-record.json"
    legs = [Leg(n) for n in ("hash-chain", "evidence-root", "selector-replay", "verdict-gate")]
    chain, pin_leg, replay_leg, gate_leg = legs
    drift = False

    record = strict_json(record_path.read_text(encoding="utf-8"))
    if record.get("run_record") != RECORD_KIND:
        chain.failures.append(f"RECORD-KIND: expected {RECORD_KIND}, got {record.get('run_record')!r}")
        return legs, drift

    # Leg 1 — hash chain over every bound artifact
    bound = [record["dossier"], record["selection"], record["ruling_set"], record["summary"]]
    bound += record.get("reports", [])
    bound += record.get("gate_responses", [])
    if record.get("fingerprint"):
        bound.append(record["fingerprint"])
    if (record.get("role_binding") or {}).get("ref"):
        bound.append(record["role_binding"]["ref"])
    if (record.get("role_binding") or {}).get("judge"):
        bound.append(record["role_binding"]["judge"])
    for art in bound:
        path, want = run_dir / art["path"], art.get("sha256") or art.get("replay_sha256")
        if not path.is_file():
            chain.failures.append(f"ARTIFACT-MISSING:{art['path']}")
            continue
        got = sha256_file(path)
        if got != want:
            chain.failures.append(f"HASH-MISMATCH:{art['path']} "
                                  f"(record {want[:12]}… != file {got[:12]}… — edited after finalize)")

    # Leg 2 — evidence-root pin
    er = record["evidence_root"]
    got = tree_sha256(run_dir / er["path"])
    if got != er["content_sha256"]:
        pin_leg.failures.append(f"EVIDENCE-ROOT-DRIFT: record {er['content_sha256'][:12]}… "
                                f"!= live {got[:12]}… — [V path:line] verifications invalidated")

    # Leg 3 — selector replay (non-hermetic: registry checked first, drift is explicit)
    selection_path = run_dir / record["selection"]["path"]
    recorded_selection = strict_json(selection_path.read_text(encoding="utf-8"))
    replay = recorded_selection.get("replay") or {}
    if recorded_selection.get("constraint_violations") != []:
        replay_leg.failures.append(f"PANEL-CONSTRAINTS: {recorded_selection.get('constraint_violations')}")
    sel = load_selector()
    _, current_reg_sha = sel.load_registry()
    if current_reg_sha != replay.get("registry_sha256"):
        drift = True
        replay_leg.drift = True
        replay_leg.failures.append(f"REGISTRY-DRIFT: run used registry {str(replay.get('registry_sha256'))[:12]}… "
                                   f"but current is {current_reg_sha[:12]}… — replay is non-hermetic "
                                   "against a mutated registry; re-run the selector or restore the pinned registry")
    else:
        rerun = sel.run(replay.get("subject_vector", {}))
        # JSON-normalize the re-run (the in-memory exclusions are tuples; the recorded
        # file is a JSON round-trip) so the comparison is content, not container type.
        rerun = json.loads(json.dumps(rerun, sort_keys=True))
        if rerun != recorded_selection:
            diffs = []
            if rerun["replay"]["selected_ids"] != replay.get("selected_ids"):
                diffs.append("panel")
            if rerun["replay"]["wildcard_ids"] != replay.get("wildcard_ids"):
                diffs.append("subject-seeded-wildcards")
            if rerun["replay"]["scores"] != replay.get("scores"):
                diffs.append("scores")
            if rerun.get("constraint_violations"):
                diffs.append(f"constraints {rerun['constraint_violations']}")
            replay_leg.failures.append("SELECTOR-MISMATCH: re-derivation diverges from the "
                                       f"recorded selection ({'; '.join(diffs) or 'record shape'})")

    # Leg 4 — reconstruct from canonical artifacts, even when the record no
    # longer mentions them. Current finalization rechecks the summary, gates,
    # reports and evidence, including the lifted P2 conditions.
    try:
        rebuilt = finalizer["build_record"](run_dir)
    except finalizer["FinalizeError"] as error:
        gate_leg.failures.append(str(error))
    else:
        if rebuilt["verdict"] != record.get("verdict"):
            gate_leg.failures.append("VERDICT-MISMATCH: record disagrees with arbitration")
        for key in sorted(record.keys() | rebuilt.keys()):
            if key not in record or key not in rebuilt or record[key] != rebuilt[key]:
                gate_leg.failures.append(f"RECORD-MISMATCH:{key}")
    return legs, drift


def report(legs) -> int:
    worst = 0
    for leg in legs:
        if not leg.failures:
            print(f"[PASS] {leg.name}")
            continue
        for f in leg.failures:
            print(f"[FAIL] {leg.name}: {f}")
        worst = max(worst, 3 if leg.drift else 1)
    return worst


def current_control(current: Path, **subject_changes) -> None:
    """Build a synthetic current-schema control in a fresh test directory."""
    from dataclasses import asdict

    def write(path, value):
        path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")

    shutil.copytree(EXAMPLE_RUN, current)
    sp = current / "prompts" / "selection.json"
    subject = json.loads(sp.read_text(encoding="utf-8"))["replay"]["subject_vector"]
    selection = load_selector().run({**subject, **subject_changes})
    write(sp, selection)
    panel = selection["selection"]
    seats = []
    reports = current / "reports"
    for entry in panel["evaluators"]:
        lens = entry["id"]
        path = reports / (lens + ".md")
        if not path.exists():
            path.write_text("No findings.\n", encoding="utf-8")
        seats.append({"seat": "evaluator:" + lens, "model_family": "synthetic-family-a"})
    seats.append({"seat": "judge:" + panel["judge"], "model_family": "synthetic-family-b"})
    write(sp.with_name("seats.json"), {"seats": seats})
    arb = current / "arbitration.md"
    packet = extract_ruling_set(arb.read_text(encoding="utf-8"))
    first, second, _ = packet["rulings"]
    first.update(validation_kernel="The vocabulary is closed.", justification="No extension rule.",
                 dissent_preserved="A closed set can be intentional.")
    second.update(justification="The draft specifies a keyed hash.",
                  dissent_preserved="A raw identifier would expose private data.")
    packet["gates"] = [{"gate": gate, "result": "PASS"} for gate in panel["gates"]]
    for reply in packet["gates"]:
        (current / "gates").mkdir(exist_ok=True)
        write(current / "gates" / (reply["gate"] + ".json"), reply)
    arb.write_text("```json\n" + json.dumps(packet, indent=2) + "\n```\n", encoding="utf-8")
    inspect = runpy.run_path(str(ROOT / "scripts" / "verify_evidence.py"))["verify_report"]
    write(reports / "fingerprint.json",
          [dict(asdict(inspect(p, current / "evidence")), report_path=p.name)
           for p in sorted(reports.glob("*.md"))])
    summary = current / "GAUNTLET-SUMMARY.md"
    text = re.sub(r"(?m)^- \*\*Depth:\*\*.*$", "- **Depth:** " + subject_changes.get("depth", subject["depth"]),
                  summary.read_text(encoding="utf-8"))
    # This control never dispatches a materialized role.
    text = re.sub(r"(?m)^- \*\*Role binding:\*\*.*$", "- **Role binding:** synthetic", text)
    summary.write_text(re.sub(r"(?m)^- \*\*Panel composition:\*\*.*$",
                              "- **Panel composition:** " + ", ".join(e["id"] for e in panel["evaluators"]),
                              text), encoding="utf-8")


def self_test() -> int:
    """Preserve the historical example; its registry may legitimately have drifted.
    Exercise full replay on a temporary synthetic current-registry control. This
    is a mechanical fixture, not a new panel run or behavioral evidence."""
    fails = 0
    legs, drift = verify_run(EXAMPLE_RUN)
    unexpected = [f for leg in legs for f in leg.failures
                  if not (leg.name == "selector-replay" and drift
                          and f.startswith("REGISTRY-DRIFT:"))]
    if unexpected:
        fails += 1
        print("self-test: FAIL — historical example integrity:", file=sys.stderr)
        report(legs)

    with tempfile.TemporaryDirectory() as td:
        current = Path(td) / "synthetic-current-control"
        current_control(current)
        (current / "run-record.json").write_text(
            json.dumps(finalizer["build_record"](current), indent=2) + "\n", encoding="utf-8")
        current_legs, current_drift = verify_run(current)
        if current_drift or any(leg.failures for leg in current_legs):
            fails += 1
            print("self-test: FAIL — current synthetic replay:", file=sys.stderr)
            report(current_legs)

    def tamper(mutate):
        td = tempfile.mkdtemp()
        run = Path(td) / "run"
        shutil.copytree(EXAMPLE_RUN, run)
        mutate(run)
        lgs, dft = verify_run(run)
        shutil.rmtree(td, ignore_errors=True)
        return [f for l in lgs for f in l.failures], dft

    fs, _ = tamper(lambda r: (r / "reports" / "integration-weaver.md")
                   .write_text("tampered\n", encoding="utf-8"))
    if not any("HASH-MISMATCH" in f for f in fs):
        fails += 1
        print(f"self-test: FAIL — edited report not caught: {fs}", file=sys.stderr)

    def flip_verdict(r):
        arb = r / "arbitration.md"
        arb.write_text(arb.read_text(encoding="utf-8").replace(
            '"computed_verdict": "CONDITIONAL"', '"computed_verdict": "GO"'), encoding="utf-8")
    fs, _ = tamper(flip_verdict)
    if not any("VERDICT-MISMATCH" in f for f in fs):
        fails += 1
        print(f"self-test: FAIL — flipped verdict not caught: {fs}", file=sys.stderr)

    def forge_registry(r):
        sp = r / "prompts" / "selection.json"
        sp.write_text(sp.read_text(encoding="utf-8").replace(
            json.loads(sp.read_text(encoding="utf-8"))["replay"]["registry_sha256"],
            "0" * 64), encoding="utf-8")
    fs, dft = tamper(forge_registry)
    if not dft or not any("REGISTRY-DRIFT" in f for f in fs):
        fails += 1
        print(f"self-test: FAIL — mutated registry not reported as drift: {fs}", file=sys.stderr)

    print(f"verify_run self-test: {'PASS' if fails == 0 else 'FAIL'}"
          " (historical integrity, current synthetic replay, hash/verdict/registry tampering)")
    return 0 if fails == 0 else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", type=Path)
    ap.add_argument("--record", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if not args.run_dir:
        print("ERROR: --run-dir or --self-test required", file=sys.stderr)
        return 2
    try:
        legs, _ = verify_run(args.run_dir, args.record)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        print(f"ERROR: RUN-RECORD-UNREADABLE: {e}", file=sys.stderr)
        return 2
    return report(legs)


if __name__ == "__main__":
    raise SystemExit(main())
