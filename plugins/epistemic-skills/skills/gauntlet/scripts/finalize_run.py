#!/usr/bin/env python3
"""finalize_run.py — emit the gauntlet-run-record@1 manifest + ledger v2 line for a run.

Stdlib only. Deterministic: same run directory => same record. Adds nothing to the run
itself — it hashes and derives from artifacts that already exist (one writable home per
fact; this script never dual-writes):

  dossier.md            writable home of: freeze timestamp, subject path/revision,
                        evidence root path + content pin — via a machine-readable header
                        block (see below)
  prompts/selection.json  writable home of: panel selection + replay record (selector)
  prompts/seats.json    writable home of: per-seat model identity. The record carries
                        model at FAMILY granularity only; an exact "model" value is
                        local-only and is never copied into the record (data axis:
                        committed projections are family-granular)
  reports/*.md          per-lens reports (hashed)
  reports/fingerprint.json  Sovereign Fingerprint JSON (verify_evidence.py --json)
  gates/<id>.json       original selected gate replies, including findings
  arbitration.md        writable home of: the ruling-set@1 fenced JSON block — rulings,
                        acceptance criteria, computed verdict. The verdict is derived
                        from the saved gate replies and the rulings
  GAUNTLET-SUMMARY.md   writable home of: depth, docket mode, independence mode,
                        role binding — via the Meta block lines
  prompts/role-binding.json (optional)  earlier seat record (hashed)
  prompts/judge.binding.json  prepared final judge for materialized roles
  option-sets.json      original alternatives for a materialized open decision

Dossier header contract (an HTML comment at the top of dossier.md):

  <!-- gauntlet-dossier@1
  frozen_at: 2026-07-22T00:00:00Z
  subject_path: evidence/handoff-receipt.schema.json
  subject_revision: example-rev-1
  evidence_root: evidence
  evidence_root_sha256: <64-hex tree hash, from --pin-evidence-root at Step 1 freeze>
  -->

Verdict gate (re-derived, never trusted): any selected BLOCK or P1 ruling with status "open" => NO-GO;
else any P2 "open" => CONDITIONAL; else GO. The derivation must equal the ruling-set's
own computed_verdict or finalize FAILS — a computed verdict that disagrees with the
gate is a defect, not a choice.

Usage:
  python finalize_run.py --run-dir <dir> --prepare-judge  # create the prompt before arbitration
  python finalize_run.py --run-dir <dir>                 # writes <dir>/run-record.json
  python finalize_run.py --run-dir <dir> --ledger-line   # also print the ledger v2 line
  python finalize_run.py --run-dir <dir> --example       # stamp the line "example": true
  python finalize_run.py --pin-evidence-root <dir>       # print the tree hash (Step 1)
  python finalize_run.py --self-test                     # against examples/example-run

Exit codes: 0 ok · 1 derivation/check failure (named reason) · 2 invalid invocation
"""
from __future__ import annotations
import argparse, hashlib, json, re, runpy, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_RUN = ROOT / "examples" / "example-run"
# Older versions could emit this fictional dossier without an example flag.
EXAMPLE_DOSSIER = "acaed5b7182ada3f7ab2ffff39cb6186716d99c87a2238d30f58a9dc875f93fe"

RECORD_KIND = "gauntlet-run-record@1"
LEDGER_SCHEMA = "ledger@2"
DOSSIER_HEADER_RE = re.compile(r"<!--\s*gauntlet-dossier@1\s*(.*?)-->", re.S)
META_RES = {
    "depth": re.compile(r"^- \*\*Depth:\*\*\s*(\S+)", re.M),
    "docket_mode": re.compile(r"^- \*\*Docket mode:\*\*\s*(\S+)", re.M),
    "independence_mode": re.compile(r"^- \*\*Independence mode:\*\*\s*(.+?)\s*$", re.M),
    "role_binding": re.compile(r"^- \*\*Role binding:\*\*\s*(\S+)", re.M),
}
UPHELD = {"UPHELD", "UPHELD-WITH-QUALIFICATIONS"}


class FinalizeError(Exception):
    """Named-reason failure; message IS the reason (fail closed, never silent)."""


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_sha256(root: Path) -> str:
    """Content pin over a directory: sha256 of sorted (relpath, file-sha256) pairs.

    Deterministic; ignores nothing — every file under the root is bound. This is the
    evidence-root pin: a [V path:line] verification is valid only while the pin holds.
    """
    root = Path(root)
    if not root.is_dir():
        raise FinalizeError(f"EVIDENCE-ROOT-MISSING: {root}")
    h = hashlib.sha256()
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        h.update(f.relative_to(root).as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(hashlib.sha256(f.read_bytes()).hexdigest().encode("ascii"))
        h.update(b"\n")
    return h.hexdigest()


def parse_dossier_header(text: str) -> dict:
    m = DOSSIER_HEADER_RE.search(text)
    if not m:
        raise FinalizeError("DOSSIER-HEADER-MISSING: no <!-- gauntlet-dossier@1 ... --> block")
    if len(DOSSIER_HEADER_RE.findall(text)) != 1:
        raise FinalizeError("DOSSIER-HEADER-AMBIGUOUS")
    header = {}
    for line in m.group(1).strip().splitlines():
        if ":" not in line:
            raise FinalizeError(f"DOSSIER-HEADER-MALFORMED: {line!r}")
        k, v = line.split(":", 1)
        if k.strip() in header:
            raise FinalizeError(f"DOSSIER-HEADER-DUPLICATE:{k}")
        header[k.strip()] = v.strip()
    required = ("frozen_at", "subject_path", "subject_revision", "evidence_root",
                "evidence_root_sha256")
    missing = [k for k in required if not header.get(k)]
    if missing:
        raise FinalizeError(f"DOSSIER-HEADER-INCOMPLETE: missing {missing}")
    return header


# Resolve sibling modules by file so installed scripts and isolated replays
# use the same implementation even when the working directory differs.
rules = runpy.run_path(str(ROOT / "scripts" / "validate_ruling_set.py"))
derive_verdict = rules["derive_verdict"]
derive_conditions = rules["derive_conditions"]
extract_ruling_set = rules["extract_ruling_set"]
words = rules["words"]

HEADING = r"^[ \t]*(?:(?:#{1,6}|[-+*>]|[0-9]+[.)])[ \t]+)*(?:\*\*)?Finding\b"
FINDING = re.compile(HEADING + r" ([\w.:-]+) \((P[1-4])\):(?:\*\*)?", re.M)
REVISION = re.compile(r"(?im)^[ \t]*(?:[-*][ \t]+)?(?:Falsifier|Revision condition):[ \t]*\S")
COVERAGE = ("Capability families actually exercised", "Material assumptions reviewed",
            "Known unknowns / untested behavior", "Evidence freshness", "Residual uncertainty")


def check_summary_panel(text: str, panel: dict) -> None:
    lines = re.findall(r"^- \*\*Panel composition:\*\*(.*)$", text, re.M)
    if len(lines) != 1:
        raise FinalizeError("SUMMARY-PANEL: list the selected evaluator IDs on one panel line")
    names = []
    for item in lines[0].split(","):
        entry = item.strip()
        name = entry.removesuffix(" (subject-seeded wildcard)")
        if name != entry and name not in panel["wildcards"]:
            raise FinalizeError(f"SUMMARY-PANEL: {name} was not a selected wildcard")
        names.append(name)
    if sorted(names) != sorted(row["id"] for row in panel["evaluators"]):
        raise FinalizeError("SUMMARY-PANEL: give every selected evaluator ID exactly once")


def check_summary(text: str, verdict: str, conditions: list) -> None:
    declared = re.findall(r"^- \*\*Computed Verdict:\*\*[ \t]*(.*)$", text, re.M)
    if [v.strip() for v in declared] != [verdict]:
        raise FinalizeError("SUMMARY-VERDICT: expected one computed verdict matching arbitration")
    if verdict in ("GO", "CONDITIONAL"):
        for label in COVERAGE:
            values = re.findall(r"^- \*\*" + re.escape(label) + r":\*\*(.*)$", text, re.M)
            if len(values) != 1 or values[0].strip() in ("", "...", "…"):
                raise FinalizeError(f"SUMMARY-COVERAGE: {label}")
    sections = re.findall(r"^- \*\*Conditions \(if CONDITIONAL\):\*\*(.*?)(?=^- |^## |\Z)",
                          text, re.M | re.S)
    if verdict != "CONDITIONAL" and len(sections) == 1 and sections[0].strip() == "N/A":
        return
    if verdict == "CONDITIONAL" or sections:
        blocks = rules["FENCED_JSON_RE"].findall(sections[0]) if len(sections) == 1 else []
        if len(blocks) != 1 or rules["strict_json"](blocks[0][1]) != conditions:
            raise FinalizeError("SUMMARY-CONDITIONS: lift the open P2 conditions verbatim")


def read_reports(reports_dir: Path, panel: dict, evidence_root: Path, archived_example: bool):
    evidence = runpy.run_path(str(ROOT / "scripts" / "verify_evidence.py"))
    # Only the complete original report directory predates per-report hashes.
    original = archived_example and tree_sha256(reports_dir) == "1a6ad699748ab7c8663b5a391c57e3fe8bd239c477f3f37f29f50145e1217a2f"
    problems = evidence["verify_fingerprint"](reports_dir, evidence_root, archived=original)
    if problems:
        raise FinalizeError(", ".join(problems))
    expected = {row["id"] for row in panel["evaluators"]}
    reports = sorted(reports_dir.glob("*.md"))
    actual = {path.stem for path in reports}
    if (not expected or not actual or not actual <= expected
            or (not archived_example and actual != expected)):
        raise FinalizeError(f"REPORT-COVERAGE: missing or unselected reports {sorted(expected ^ actual)}")
    findings = {}
    texts = {}
    for path in reports:
        texts[path.stem] = text = path.read_text(encoding="utf-8")
        headers = list(FINDING.finditer(text))
        clean = bool(re.search(r"^No findings\.[ \t]*$", text, re.M))
        if clean == bool(headers) or len(headers) != len(re.findall(HEADING, text, re.M | re.I)):
            raise FinalizeError(f"REPORT-FORMAT: {path.name} needs finding headers or No findings.")
        for i, header in enumerate(headers):
            key, priority = header.groups()
            if key in findings:
                raise FinalizeError(f"DUPLICATE-FINDING:{key}")
            body = text[header.end():headers[i + 1].start() if i+1 < len(headers) else len(text)]
            if not words(body):
                raise FinalizeError(f"EMPTY-FINDING:{key}")
            findings[key] = (path.stem, priority, body)
    return texts, findings, evidence


def check_findings(findings: dict, ruling_set: dict, evidence: dict, archived_example: bool) -> None:
    """Match declarations. Meaning and actual remediation still require judgment."""
    for row in ruling_set["rulings"]:
        key = row["id"]
        source = findings.pop(key, None)
        if not source or source[:2] != (row["lens"], row["priority"]):
            raise FinalizeError(f"FINDING-MISMATCH:{key} must retain original lens and priority")
        if row["priority"] in ("P1", "P2"):
            if not archived_example and not all(words(row.get(k)) for k in
                    ("validation_kernel", "justification", "dissent_preserved")):
                raise FinalizeError(f"RULING-INCOMPLETE:{key} needs kernel, justification and dissent")
            if rules["status"](row) == "resolved":
                if not evidence["TAG_RE"].search(source[2]):
                    raise FinalizeError(f"RESOLUTION-UNANCHORED:{key} cite the basis in the report")
                if not REVISION.search(source[2]):
                    raise FinalizeError(f"REVISION-MISSING:{key} record the revision condition")
    pending = [k for k, (_, tier, _) in findings.items() if tier in ("P1", "P2")]
    if pending:
        raise FinalizeError(f"FINDING-UNANSWERED:{pending}")


OPTION_FIELDS = ("option", "differentiators", "evidence_status", "upside",
                 "risks", "cheapest_discriminator_test", "kill_criterion")


def check_options(generators: list, sets: list) -> None:
    if not isinstance(sets, list) or sorted(s["persona"] for s in sets) != sorted(generators):
        raise FinalizeError("OPTION-COVERAGE: include every selected generator")
    for group in sets:
        options = group["options"]
        if not isinstance(options, list) or not 3 <= len(options) <= 5:
            raise FinalizeError("OPTION-COUNT: provide three to five alternatives")
        names = set()
        for i, option in enumerate(options):
            if (option.get("is_null_option") is not (i == 0)
                    or not isinstance(option.get("assumptions"), list)
                    or not all(words(a) for a in option["assumptions"])
                    or not all(words(option.get(k)) for k in OPTION_FIELDS)):
                raise FinalizeError("OPTION-INCOMPLETE: include the status quo first")
            names.add(option["option"].strip())
        if len(names) != len(options):
            raise FinalizeError("OPTION-DUPLICATE: use distinct alternatives")


def check_subject(run_dir: Path, header: dict, subject: dict) -> None:
    subject_file = run_dir / header["subject_path"]
    explicit = subject.get("subject_sha256")
    if explicit is not None and explicit != sha256_file(run_dir / "dossier.md"):
        if not subject_file.is_file() or sha256_file(subject_file) != explicit:
            raise FinalizeError("SUBJECT-MISMATCH: seed matches neither dossier nor subject file")


def check_panel(selection: dict, run_dir: Path, header: dict, meta: dict, seats: list,
                archived: bool) -> None:
    if selection.get("constraint_violations") != []:
        raise FinalizeError(f"PANEL-CONSTRAINTS: {selection.get('constraint_violations')}")
    panel = selection["selection"]
    subject = selection["replay"]["subject_vector"]
    if meta["depth"] != subject.get("depth", "standard"):
        raise FinalizeError("DEPTH-MISMATCH: summary and selector disagree")
    check_subject(run_dir, header, subject)
    if not archived:
        selector = runpy.run_path(str(ROOT / "scripts" / "select_lenses.py"))
        rerun = selector["run"](subject)
        if selection != json.loads(json.dumps(rerun)):
            raise FinalizeError("SELECTOR-MISMATCH: compare recorded selection with current replay")
    expected = {"evaluator:" + row["id"] for row in panel["evaluators"]} | {"judge:" + panel["judge"]}
    names = {row["seat"] for row in seats}
    if not expected <= names or len(names) != len(seats) or any(
            name.startswith(("evaluator:", "judge:")) and name not in expected for name in names
    ) or any(not words(row["model_family"]) for row in seats):
        raise FinalizeError("SEAT-MISMATCH: account for the selected evaluators and judge with model families")


def derive_lens_counts(rulings: list) -> dict:
    """Per-lens arbitration counts (the ledger's telemetry fields) from the ruling-set.

    upheld_unique vs upheld_dup uses basin disjointness: a basin reached by exactly one
    lens's upheld rulings is unique to that lens. SPLIT counts toward findings_p1p2 only.
    STRUCK-UNSUPPORTED / STRUCK-FALSE-HIGH are mechanical-criticism outcomes.
    """
    counts = {}
    basins = {}
    for r in rulings:
        lens = r.get("lens")
        if not lens or r.get("priority") not in ("P1", "P2"):
            continue  # ledger telemetry counts P1/P2 rulings only (runs/README.md)
        c = counts.setdefault(lens, {"findings_p1p2": 0, "upheld_unique": 0, "upheld_dup": 0,
                                     "overruled": 0, "unsupported": 0, "false_high": 0})
        c["findings_p1p2"] += 1
        ruling = r.get("ruling")
        if ruling in UPHELD:
            basins.setdefault(r.get("basin", r.get("id")), set()).add(lens)
        if ruling == "OVERRULED":
            c["overruled"] += 1
        elif ruling == "STRUCK-UNSUPPORTED":
            c["unsupported"] += 1
        elif ruling == "STRUCK-FALSE-HIGH":
            c["false_high"] += 1
    for r in rulings:
        lens, ruling = r.get("lens"), r.get("ruling")
        if lens and r.get("priority") in ("P1", "P2") and ruling in UPHELD:
            key = "upheld_unique" if len(basins[r.get("basin", r.get("id"))]) == 1 else "upheld_dup"
            counts[lens][key] += 1
    return counts


def parse_summary_meta(text: str) -> dict:
    meta = {}
    for field, rx in META_RES.items():
        m = rx.search(text)
        if not m:
            raise FinalizeError(f"SUMMARY-META-MISSING: no '{field}' line in GAUNTLET-SUMMARY.md "
                                "(Step 8 mandates recording depth, docket mode, independence "
                                "mode, role binding)")
        if rx.search(text, m.end()):
            raise FinalizeError(f"SUMMARY-META-AMBIGUOUS: multiple '{field}' lines")
        meta[field] = m.group(1)
    return meta


def load_json(path: Path, reason: str):
    try:
        return rules["strict_json"](path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise FinalizeError(f"{reason}: {path}: {e}")


def pinned_json(path, reason):
    """Parse and identify the same bytes."""
    raw = path.read_bytes()
    try:
        return rules["strict_json"](raw.decode("utf-8")), hashlib.sha256(raw).hexdigest()
    except ValueError as exc:
        raise FinalizeError(f"{reason}: {exc}") from exc


JUDGE_FILE = "prompts/judge.binding.json"


def read_dossier(run_dir: Path):
    text = (run_dir / "dossier.md").read_text(encoding="utf-8")
    header = parse_dossier_header(text)
    evidence_root = run_dir / header["evidence_root"]
    pin = tree_sha256(evidence_root)
    if pin != header["evidence_root_sha256"]:
        raise FinalizeError("EVIDENCE-ROOT-DRIFT: dossier pin "
                            f"{header['evidence_root_sha256'][:12]}… != live tree {pin[:12]}… "
                            "— the evidence root moved after the Step 1 freeze")
    return text, header, evidence_root, pin


def judge_binding(run_dir, dossier, reports, gates, responses, arbitration=None):
    """Construct the same role and evidence before judgment and during replay."""
    prepare = runpy.run_path(str(ROOT / "scripts" / "prepare_workflow.py"))
    roles = prepare["selected_roles"](run_dir / "prompts" / "selection.json")
    judge = roles["judge"]
    generators = [seat["persona"] for seat in roles["generators"]]
    options = []
    if generators:
        path = run_dir / "option-sets.json"
        if path.is_symlink() or not path.is_file():
            raise FinalizeError("OPTION-MISSING: save the original option sets before judgment")
        options = load_json(path, "OPTION-INVALID")
        check_options(generators, options)
        if arbitration is not None and prepare["canonical"](options) != prepare["canonical"](
                arbitration.get("option_sets")):
            raise FinalizeError("OPTION-MISMATCH: arbitration changed the alternatives")

    # Include the checked rows without disclosing local directory names. Do not
    # send registry scores, model identities, unrelated notes or draft decisions.
    rows = load_json(run_dir / "reports" / "fingerprint.json", "FINGERPRINT-INVALID")
    for row in rows:
        row["report_path"] = Path(row["report_path"].replace("\\", "/")).name
    fields = (*OPTION_FIELDS, "is_null_option", "assumptions")
    data = {
        "dossier": dossier, "reports": reports, "fingerprint": rows,
        "option_sets": [{"persona": group["persona"], "options": [
            {key: item[key] for key in fields} for item in group["options"]]} for group in options],
        "gates": [{key: g[key] for key in ("gate", "result", "findings") if key in g} for g in gates],
        "judge": judge["persona"], "axis": roles["axis"],
    }
    packet = json.dumps(data, ensure_ascii=False, sort_keys=True, allow_nan=False)
    builder = runpy.run_path(str(ROOT / "scripts" / "materialize_role.py"))
    record = builder["materialize"]("gauntlet-arbitrator", judge["cardText"], packet)
    record["prompt"] = "Final judge call. Adjudicate the supplied reports and gate results.\n\n" + record["prompt"]
    record["prompt_sha256"] = builder["sha256"](record["prompt"])
    # A restored package may have a different absolute installation path.
    record.update(role_path="agents/gauntlet-arbitrator.md", persona_id=judge["persona"],
                  selection_sha256=roles["selectionSha256"], gate_responses=responses)
    if generators:
        record["options_sha256"] = builder["sha256"](prepare["canonical"](options))
    return record


def prepare_judge(run_dir: Path) -> None:
    target = run_dir / JUDGE_FILE
    if target.exists() or (run_dir / "run-record.json").exists():
        raise FinalizeError("JUDGE-EXISTS: retain the earlier review and use a fresh run")
    if any((run_dir / p).is_symlink() for p in ("prompts", "prompts/selection.json", "dossier.md")):
        raise FinalizeError("JUDGE-INPUT: use local files for the selection and dossier")
    dossier, header, evidence_root, _ = read_dossier(run_dir)
    selection = load_json(run_dir / "prompts/selection.json", "SELECTION-MALFORMED")
    check_subject(run_dir, header, selection["replay"]["subject_vector"])
    panel = selection["selection"]
    reports, _, _ = read_reports(run_dir / "reports", panel, evidence_root, False)
    gates, responses = rules["saved_gates"](run_dir, panel["gates"], {})
    binding = judge_binding(run_dir, dossier, reports, gates, responses)
    with target.open("x", encoding="utf-8", newline="\n") as output:
        output.write(json.dumps(binding, ensure_ascii=False, indent=2) + "\n")


def build_record(run_dir: Path) -> dict:
    return read_review(run_dir)[0]


def read_review(run_dir: Path):
    """Keep the parsed inputs for a projection in this same pass."""
    try:
        return _build_record(Path(run_dir))
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        raise FinalizeError(f"RECORD-INVALID: {exc}") from exc


def _build_record(run_dir: Path):
    dossier_path = run_dir / "dossier.md"
    selection_path = run_dir / "prompts" / "selection.json"
    arbitration_path = run_dir / "arbitration.md"
    summary_path = run_dir / "GAUNTLET-SUMMARY.md"
    for p in (dossier_path, selection_path, arbitration_path, summary_path):
        if not p.is_file():
            raise FinalizeError(f"ARTIFACT-MISSING: {p}")

    dossier, header, evidence_root, pin = read_dossier(run_dir)

    selection, selection_pin = pinned_json(selection_path, "SELECTION-MALFORMED")
    replay = selection["replay"]
    arbitration = arbitration_path.read_bytes()
    ruling_set = extract_ruling_set(arbitration.decode("utf-8"))
    ruling_pin = hashlib.sha256(arbitration).hexdigest()
    errors = rules["validate_ruling_set"](ruling_set)
    if errors:
        raise FinalizeError(", ".join(errors))
    rulings = ruling_set["rulings"]
    summary = summary_path.read_text(encoding="utf-8")
    meta = parse_summary_meta(summary)

    seats_doc = load_json(run_dir / "prompts" / "seats.json", "SEATS-MALFORMED")
    seats = [{"seat": s["seat"], "model_family": s["model_family"]} for s in seats_doc["seats"]]
    # Only the original shipped CONDITIONAL example records three empty seats
    # and the arbitrator's reasons in prose. Never infer this from synthetic=true.
    archived = (selection_pin == "105bc3c1d3a98275af7317b40327b760de75bf0cd4d01934c5dd9b8d4d5adca3"
                and ruling_pin == "8c0cbfc5a180146b9a48193ffbb882cd20427c648c5b9444d01ddb1983977375")
    gates, responses = rules["saved_gates"](run_dir, selection["selection"]["gates"], ruling_set)
    verdict = derive_verdict(rulings, gates)
    recorded = ruling_set.get("computed_verdict")
    if recorded != verdict:
        raise FinalizeError(f"VERDICT-MISMATCH: gate derives {verdict} but ruling-set records {recorded!r}")
    conditions = derive_conditions(rulings)
    check_panel(selection, run_dir, header, meta, seats, archived)
    check_options(selection["selection"]["generators"], ruling_set.get("option_sets", []))
    reports_dir = run_dir / "reports"
    texts, findings, evidence = read_reports(reports_dir, selection["selection"], evidence_root, archived)
    check_findings(findings, ruling_set, evidence, archived)
    check_summary_panel(summary, selection["selection"])
    check_summary(summary, verdict, conditions)

    reports = []
    for p in sorted(reports_dir.glob("*.md")):
        reports.append({"lens": p.stem, "path": p.relative_to(run_dir).as_posix(),
                        "sha256": sha256_file(p)})
    fingerprint_path = reports_dir / "fingerprint.json"
    fingerprint = ({"path": fingerprint_path.relative_to(run_dir).as_posix(),
                    "sha256": sha256_file(fingerprint_path)}
                   if fingerprint_path.is_file() else None)
    binding_path = run_dir / "prompts" / "role-binding.json"
    binding_ref, old = None, {}
    if binding_path.is_file():
        old, binding_pin = pinned_json(binding_path, "BINDING-INVALID")
        binding_ref = {"path": binding_path.relative_to(run_dir).as_posix(), "sha256": binding_pin}
    binding = {"mode": meta["role_binding"], "ref": binding_ref}
    judge_path = run_dir / JUDGE_FILE
    if binding_ref and not archived:
        if old.get("role") == "gauntlet-arbitrator" and old.get("persona_id") == selection["selection"]["judge"]:
            raise FinalizeError("JUDGE-LEGACY: prepare the selected judge in a fresh run with --prepare-judge")
    claims_materialized = binding["mode"].casefold() == "materialized-role"
    if judge_path.exists() or judge_path.is_symlink() or (not archived and claims_materialized):
        if binding["mode"] != "materialized-role":
            raise FinalizeError("JUDGE-MODE: identify the prepared judge as materialized-role")
        if judge_path.is_symlink() or not judge_path.is_file():
            raise FinalizeError("JUDGE-MISSING: prepare the judge before arbitration")
        actual = load_json(judge_path, "JUDGE-INVALID")
        expected = judge_binding(run_dir, dossier, texts, gates, responses, ruling_set)
        if actual != expected:
            raise FinalizeError("JUDGE-MISMATCH: the saved prompt or its inputs changed after preparation")
        binding["judge"] = {"path": JUDGE_FILE, "sha256": sha256_file(judge_path)}

    record = {
        "run_record": RECORD_KIND,
        "run_id": run_dir.name,
        "generated_by": "scripts/finalize_run.py",
        "dossier": {"path": "dossier.md", "sha256": sha256_file(dossier_path),
                    "frozen_at": header["frozen_at"]},
        "subject": {"path": header["subject_path"], "revision": header["subject_revision"]},
        "evidence_root": {"path": header["evidence_root"], "content_sha256": pin},
        "selection": {"path": "prompts/selection.json",
                      "replay_sha256": selection_pin,
                      "registry_version": replay.get("registry_version"),
                      "registry_sha256": replay.get("registry_sha256"),
                      "selected_ids": replay.get("selected_ids", []),
                      "wildcard_ids": replay.get("wildcard_ids", []),
                      "subject_seed_sha256": replay.get("subject_seed_sha256"),
                      "seed_source": replay.get("seed_source")},
        "reports": reports,
        **({"gate_responses": responses} if responses else {}),
        "fingerprint": fingerprint,
        "ruling_set": {"path": "arbitration.md", "sha256": ruling_pin},
        "summary": {"path": "GAUNTLET-SUMMARY.md", "sha256": sha256_file(summary_path)},
        "verdict": verdict,
        "conditions": conditions,
        "depth": meta["depth"],
        "docket_mode": meta["docket_mode"],
        "independence_mode": meta["independence_mode"],
        "role_binding": binding,
        "seats": seats,
        "valid_while": {"subject_revision": header["subject_revision"],
                        "evidence_root_sha256": pin},
    }
    markers = [source.get("synthetic", False) for source in (ruling_set, seats_doc, old)]
    return record, selection, ruling_set, markers


def build_ledger_line(record: dict, run_dir: Path, registry_entries: dict,
                      example: bool = False) -> dict:
    """Recheck a separately supplied record before deriving its counts."""
    review = read_review(run_dir)
    if review[0] != record:
        raise FinalizeError("LEDGER-MISMATCH: review inputs changed since finalization")
    return project_review(*review, registry_entries, example)


def project_review(record, selection, ruling_set, markers, registry_entries, example):
    """Use the very same rulings and selection that supplied the verified fields."""
    counts = derive_lens_counts(ruling_set.get("rulings", []))
    seat_family = {s["seat"]: s["model_family"] for s in record["seats"]}
    lenses = []
    seats = [(e, "wildcard" if e["id"] in selection["selection"].get("wildcards", []) else "core")
             for e in selection["selection"]["evaluators"]]
    zero = {"findings_p1p2": 0, "upheld_unique": 0, "upheld_dup": 0,
            "overruled": 0, "unsupported": 0, "false_high": 0}
    for entry, seat in seats:
        lid = entry["id"]
        reg = registry_entries.get(lid, {})
        lenses.append({
            "id": lid,
            "role": reg.get("workflow_role", "evaluate"),
            "lifecycle": reg.get("status", entry.get("status")),
            "seat": seat,
            "model": seat_family.get(f"evaluator:{lid}"),
            **counts.get(lid, dict(zero)),
        })
    line = {
        "schema": LEDGER_SCHEMA,
        "ts": record["dossier"]["frozen_at"],
        "subject": record["run_id"],
        "depth": record["depth"],
        "registry_sha256": record["selection"]["registry_sha256"],
        "verdict": record["verdict"],
        "eligible": record["depth"] in ("standard", "deep", "max"),
        "run_dir": record["run_id"],
        "dossier_sha256": record["dossier"]["sha256"],
        "docket_mode": record["docket_mode"],
        "independence_mode": record["independence_mode"],
        "lenses": lenses,
    }
    # A renamed copy can still be synthetic. No marker relaxes review checks.
    if any(type(marker) is not bool for marker in markers):
        raise FinalizeError("SYNTHETIC-INVALID: use a boolean marker")
    if (example or any(markers) or record["role_binding"]["mode"].casefold() == "synthetic"
            or line["dossier_sha256"] == EXAMPLE_DOSSIER):
        line["example"] = True
        line["eligible"] = False  # synthetic telemetry never represents a live run
    return line


def load_registry_entries() -> dict:
    reg = json.loads((ROOT / "roster" / "registry.json").read_text(encoding="utf-8"))
    return {e["id"]: e for e in reg["entries"]}


def self_test() -> int:
    """Positive control: the shipped synthetic example finalizes into a schema-conformant
    record byte-identical to the shipped run-record.json, plus a conformant ledger line.
    Negative control: a tampered copy (verdict flipped in the ruling-set) must FAIL with
    a named reason."""
    fails = 0
    shipped = EXAMPLE_RUN / "run-record.json"
    record = build_record(EXAMPLE_RUN)
    emitted = json.dumps(record, indent=1, sort_keys=True) + "\n"
    if not shipped.is_file():
        print("self-test: FAIL — examples/example-run/run-record.json not shipped", file=sys.stderr)
        return 1
    if shipped.read_text(encoding="utf-8") != emitted:
        fails += 1
        print("self-test: FAIL — emitted record != shipped run-record.json "
              "(regenerate: python scripts/finalize_run.py --run-dir examples/example-run)",
              file=sys.stderr)
    for key in ("dossier", "subject", "evidence_root", "selection", "reports",
                "ruling_set", "summary", "verdict", "conditions", "depth",
                "docket_mode", "independence_mode", "role_binding", "seats", "valid_while"):
        if key not in record:
            fails += 1
            print(f"self-test: FAIL — record missing {key}", file=sys.stderr)
    if any("model" in s for s in record["seats"]):
        fails += 1
        print("self-test: FAIL — exact model identity leaked into the record (family only)",
              file=sys.stderr)
    line = build_ledger_line(record, EXAMPLE_RUN, load_registry_entries())
    if line["dossier_sha256"] != EXAMPLE_DOSSIER:
        fails += 1
        print("self-test: FAIL — unexpected example dossier", file=sys.stderr)
    if line["schema"] != LEDGER_SCHEMA or not line.get("example") or line.get("eligible"):
        fails += 1
        print("self-test: FAIL — ledger line not a conformant example projection", file=sys.stderr)
    if any(not l.get("model") for l in line["lenses"]):
        fails += 1
        print("self-test: FAIL — ledger lenses missing family-granular model", file=sys.stderr)

    with tempfile.TemporaryDirectory() as td:
        import shutil
        tampered = Path(td) / "run"
        shutil.copytree(EXAMPLE_RUN, tampered)
        arb = tampered / "arbitration.md"
        arb.write_text(arb.read_text(encoding="utf-8").replace(
            '"computed_verdict": "CONDITIONAL"', '"computed_verdict": "GO"'), encoding="utf-8")
        try:
            build_record(tampered)
            fails += 1
            print("self-test: FAIL — tampered ruling-set verdict did not fail closed",
                  file=sys.stderr)
        except FinalizeError as e:
            if "VERDICT-MISMATCH" not in str(e):
                fails += 1
                print(f"self-test: FAIL — wrong reason: {e}", file=sys.stderr)

    print(f"finalize_run self-test: {'PASS' if fails == 0 else 'FAIL'}"
          " (example record reproducible, ledger projection conformant, tamper fails closed)")
    return 0 if fails == 0 else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", type=Path)
    ap.add_argument("--prepare-judge", action="store_true",
                    help="create prompts/judge.binding.json before a materialized judgment")
    ap.add_argument("--ledger-line", action="store_true")
    ap.add_argument("--ledger-out", type=Path,
                    help="create a new single-record file, never overwrite a ledger")
    ap.add_argument("--example", action="store_true",
                    help="stamp the ledger line example:true (synthetic runs only)")
    ap.add_argument("--pin-evidence-root", type=Path,
                    help="print the evidence-root content pin (use at Step 1 freeze)")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.prepare_judge:
        if not args.run_dir or args.self_test or args.pin_evidence_root or args.ledger_line or args.ledger_out or args.example:
            ap.error("use --prepare-judge with --run-dir alone")
        try:
            prepare_judge(args.run_dir)
        except (FinalizeError, OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        print(f"prepared {args.run_dir / JUDGE_FILE}")
        return 0
    if args.self_test:
        return self_test()
    if args.pin_evidence_root:
        try:
            print(tree_sha256(args.pin_evidence_root))
            return 0
        except FinalizeError as e:
            print(f"ERROR: {e}", file=sys.stderr)
            return 1
    if not args.run_dir:
        print("ERROR: --run-dir (or --self-test / --pin-evidence-root) required",
              file=sys.stderr)
        return 2
    try:
        review = read_review(args.run_dir)
        record = review[0]
        line = None
        if args.ledger_line or args.example or args.ledger_out:
            line = project_review(*review, load_registry_entries(), args.example)
    except FinalizeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    out_path = args.run_dir / "run-record.json"
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record, indent=1, sort_keys=True) + "\n")
    print(f"wrote {out_path}")
    if line is not None:
        if args.ledger_out:
            try:
                with open(args.ledger_out, "x", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(line, sort_keys=True) + "\n")
            except OSError:
                print("ERROR: could not create --ledger-out file. Use a new, writable path.", file=sys.stderr)
                return 1
            print(f"wrote {args.ledger_out}")
        print(json.dumps(line, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
