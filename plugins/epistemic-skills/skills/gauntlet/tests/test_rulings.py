"""Synthetic dossiers exercise the same record builders used by the two CLIs."""
from dataclasses import asdict
import json
from pathlib import Path
import re
import runpy
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent.parent
check = runpy.run_path(str(ROOT / "scripts" / "verify_run.py"))
build = check["finalizer"]
fingerprint = runpy.run_path(str(ROOT / "scripts" / "verify_evidence.py"))["verify_report"]


def encode(packet):
    return "```json\n" + json.dumps(packet) + "\n```\n"


class RecordTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.run_dir = Path(temp.name) / "review"
        self.control()

    def control(self, **changes):
        check["current_control"](self.run_dir, **changes)
        self.arb = self.run_dir / "arbitration.md"
        self.packet = build["extract_ruling_set"](self.arb.read_text(encoding="utf-8"))
        self.rows = self.packet["rulings"]
        self.reports = self.run_dir / "reports"
        self.summary = self.run_dir / "GAUNTLET-SUMMARY.md"
        self.record = self.run_dir / "run-record.json"

    def refresh(self):
        rows = [dict(asdict(fingerprint(p, self.run_dir / "evidence")), report_path=p.name)
                for p in sorted(self.reports.glob("*.md"))]
        (self.reports / "fingerprint.json").write_text(json.dumps(rows), encoding="utf-8")

    def save(self, verdict):
        self.packet["computed_verdict"] = verdict
        self.arb.write_text(encode(self.packet), encoding="utf-8")
        text = self.summary.read_text(encoding="utf-8")
        if verdict != "CONDITIONAL":
            text = re.sub(r"(?ms)^- \*\*Conditions .*?^  ~~~\n", "", text)
        text = re.sub(r"(?m)^- \*\*Computed Verdict:\*\*.*", "- **Computed Verdict:** " + verdict, text)
        self.summary.write_text(text, encoding="utf-8")

    def accept(self, verdict):
        result = build["build_record"](self.run_dir)
        self.assertEqual(result["verdict"], verdict)
        self.record.write_text(json.dumps(result), encoding="utf-8")
        self.assertEqual(self.failures(), [])
        return result

    def failures(self):
        legs, _ = check["verify_run"](self.run_dir)
        return [failure for leg in legs for failure in leg.failures]

    def reject(self, code):
        with self.assertRaisesRegex(build["FinalizeError"], code):
            build["build_record"](self.run_dir)
        self.assertTrue(any(code in failure for failure in self.failures()), code)

    def test_summary_must_report_the_actual_panel(self):
        selection = json.loads((self.run_dir / "prompts/selection.json").read_bytes())["selection"]
        names = [e["id"] for e in selection["evaluators"]]
        wildcard, = selection["wildcards"]
        label = "- **Panel composition:** "
        original = self.summary.read_text(encoding="utf-8")
        line = label + ", ".join(names)
        self.assertIn(line, original)

        def annotated(name):
            return label + ", ".join(n + " (subject-seeded wildcard)" if n == name else n
                                     for n in reversed(names))

        self.summary.write_text(original.replace(line, annotated(wildcard)), encoding="utf-8")
        self.accept("CONDITIONAL")
        for replacement in ("", line + "\n" + line, line + ", " + names[0], label + ", ".join(names[1:]),
                            line.replace(names[0], "business-continuity-auditor"),
                            annotated(next(n for n in names if n != wildcard))):
            with self.subTest(replacement=replacement):
                self.summary.write_text(original.replace(line, replacement), encoding="utf-8")
                self.reject("SUMMARY-PANEL")

    def test_uppercase_open_and_conditions(self):
        self.rows[0]["status"] = "OPEN"
        self.save("CONDITIONAL")
        self.assertEqual(self.accept("CONDITIONAL")["conditions"], self.rows[0]["acceptance_criteria"])
        path = self.reports / "integration-weaver.md"
        path.write_text(path.read_text(encoding="utf-8").replace("F1 (P2)", "F1 (P1)"), encoding="utf-8")
        self.refresh()
        self.rows[0]["priority"] = "P1"
        self.save("NO-GO")
        self.accept("NO-GO")
        self.save("GO")
        self.reject("VERDICT-MISMATCH")

    def test_missing_malformed_or_ambiguous_ruling(self):
        for field, value, expected in (
            ("status", None, "STATUS-INVALID"), ("status", "closed", "STATUS-INVALID"),
            ("priority", ["P2"], "PRIORITY-INVALID"), ("ruling", "accepted", "RULING-INVALID"),
            ("acceptance_criteria", [], "CRITERIA-INVALID"),
            ("dissent_preserved", "", "RULING-INCOMPLETE"), ("justification", "", "RULING-INCOMPLETE"),
        ):
            with self.subTest(field=field, value=value):
                before = self.rows[0][field]
                self.rows[0][field] = value
                self.save("CONDITIONAL")
                self.reject(expected)
                self.rows[0][field] = before
        del self.rows[0]["status"]
        self.save("GO")
        self.reject("STATUS-INVALID")
        del self.packet["rulings"]
        self.save("GO")
        self.reject("RULINGS-TYPE")

    def test_duplicate_keys_or_multiple_blocks(self):
        raw = encode(self.packet)
        for text, reason in ((raw + raw, "RULING-SET-AMBIGUOUS"), (raw + raw[:-5], "INVALID-JSON"),
                             (raw.replace('"status": "open"', r'"st\u0061tus": "resolved", "status":"open"'),
                              "DUPLICATE-KEY")):
            self.arb.write_text(text, encoding="utf-8")
            self.reject(reason)

    def test_material_objection_must_remain_bound(self):
        self.rows[0]["lens"] = "compliance-litigator"
        self.save("CONDITIONAL")
        self.reject("FINDING-MISMATCH")
        self.rows[0].update(lens="integration-weaver", priority="P4")
        self.save("GO")
        self.reject("FINDING-MISMATCH")
        self.rows.pop(0)
        self.save("GO")
        self.reject("FINDING-UNANSWERED")

    def test_dismissal_and_clean_panel(self):
        path = self.reports / "integration-weaver.md"
        path.write_text("No findings.\n", encoding="utf-8")
        self.rows.pop(0)
        self.save("GO")
        self.reject("FINGERPRINT-MISMATCH")
        self.refresh()
        self.accept("GO")
        self.rows[0]["validation_kernel"] = " "
        self.save("GO")
        self.reject("VALIDATION-KERNEL-MISSING")
        for report in self.reports.glob("*.md"):
            report.write_text("No findings.\n", encoding="utf-8")
        self.rows.clear()
        self.save("GO")
        self.refresh()
        self.accept("GO")
        path.rename(path.with_suffix(".excluded"))
        self.refresh()
        self.reject("REPORT-COVERAGE")

    def test_dismissal_requires_source(self):
        path = self.reports / "compliance-litigator.md"
        path.write_text(re.sub(r"\[V [^\]]+\]", "[H]", path.read_text(encoding="utf-8")), encoding="utf-8")
        self.refresh()
        self.reject("RESOLUTION-UNANCHORED")

    def test_selected_gate_and_block(self):
        self.run_dir = self.run_dir.with_name("gated")
        self.control(risk_classes=["irreversible"])
        gate, = self.packet["gates"]
        self.accept("CONDITIONAL")
        gate["result"] = "BLOCK"
        self.write_gate(gate)
        self.save("CONDITIONAL")
        self.reject("VERDICT-MISMATCH")
        self.save("NO-GO")
        self.accept("NO-GO")
        self.packet["gates"] = []
        self.save("CONDITIONAL")
        self.reject("GATE-COVERAGE")

    def write_gate(self, gate):
        path = self.run_dir / "gates" / (gate["gate"] + ".json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(gate), encoding="utf-8")
        return path

    def gated(self, **changes):
        self.run_dir = self.run_dir.with_name("gated")
        self.control(risk_classes=["irreversible"], **changes)
        for p in self.reports.glob("*.md"):
            p.write_text("No findings.\n", encoding="utf-8")
        self.rows.clear()
        self.refresh()
        return self.packet["gates"]

    def test_unchanged_anchor_different_claim(self):
        self.accept("CONDITIONAL")
        path = self.reports / "integration-weaver.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(text + "\nThe reported measurement changed.\n", encoding="utf-8")
        self.reject("FINGERPRINT-MISMATCH")
        self.refresh()
        self.accept("CONDITIONAL")

    def test_block_transcribed_as_pass_or_stripped_of_findings(self):
        copy, = self.gated()
        block = dict(copy, result="BLOCK", findings=["A required permission is absent."])
        self.write_gate(block)
        self.save("GO")
        self.reject("GATE-MISMATCH")
        copy["result"] = "BLOCK"
        self.save("NO-GO")
        self.reject("GATE-MISMATCH")
        copy.update(block)
        self.save("NO-GO")
        self.accept("NO-GO")
        self.save("GO")
        self.reject("VERDICT-MISMATCH")

    def test_saved_gate_without_copy(self):
        gate, = self.gated()
        del self.packet["gates"]
        gate.update(result="BLOCK", findings=["The owner declined."])
        path = self.write_gate(gate)
        self.save("GO")
        self.reject("VERDICT-MISMATCH")
        self.assertTrue(build["rules"]["validate_path"](self.arb))
        self.save("NO-GO")
        self.assertEqual(build["rules"]["validate_path"](self.arb), [])
        record = self.accept("NO-GO")
        self.assertEqual(record["gate_responses"], [
            {"path": "gates/" + path.name, "sha256": build["sha256_file"](path)}])
        self.record.write_text(json.dumps(dict(record, gate_responses=[])), encoding="utf-8")
        self.assertIn("RECORD-MISMATCH:gate_responses", self.failures())
        self.record.write_text(json.dumps(record), encoding="utf-8")
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertTrue(any("HASH-MISMATCH:gates/" in s for s in self.failures()))
        self.write_gate(dict(gate, result="PASS", findings=[]))
        self.reject("VERDICT-MISMATCH")
        self.save("GO")
        self.accept("GO")
        path.unlink()
        self.reject("GATE-COVERAGE")

    def test_two_gates_and_crossed_files(self):
        first, second = self.gated(depth="deep")
        first.update(result="PASS-WITH-NOTES", findings=["Budget is provisional."])
        p, q = self.write_gate(first), self.write_gate(second)
        self.packet["gates"].reverse()
        self.save("GO")
        self.assertEqual(len(self.accept("GO")["gate_responses"]), 2)
        second["result"] = "BLOCK"
        self.write_gate(second)
        self.save("GO")
        self.reject("VERDICT-MISMATCH")
        self.save("NO-GO")
        self.accept("NO-GO")
        p.write_bytes(q.read_bytes())
        self.reject("GATE-IDENTITY")
        self.write_gate(first)
        q.unlink()
        self.reject("GATE-COVERAGE")

    def test_gate_source_shape_and_identity(self):
        gate, = self.gated()
        path = self.write_gate(gate)
        self.save("GO")
        self.accept("GO")
        for change in (dict(result="INCOMPLETE"), dict(findings="missing array"),
                       dict(findings=[None]), dict(findings=[" "])):
            with self.subTest(change=change):
                self.write_gate(dict(gate, **change))
                self.reject("GATE-INVALID")
        path.write_text('{"result":"BLOCK", "result":"PASS"}', encoding="utf-8")
        self.reject("DUPLICATE-KEY")
        path.unlink()
        self.reject("GATE-COVERAGE")

    def test_copy_preserves_typed_details(self):
        gate, = self.gated()
        gate.update(result="PASS-WITH-NOTES", findings=["Retain the old dataset."], details={"cost": 1})
        self.write_gate(gate)
        self.save("GO")
        self.accept("GO")
        gate["details"]["cost"] = True
        self.save("GO")
        self.reject("GATE-MISMATCH")

    def test_no_gate_no_new_files(self):
        self.assertFalse((self.run_dir / "gates").exists())
        self.assertNotIn("gate_responses", self.accept("CONDITIONAL"))
        self.write_gate({"gate": "unselected", "result": "PASS"})
        self.reject("GATE-COVERAGE")

    def test_subject_and_selector(self):
        selection = self.run_dir / "prompts" / "selection.json"
        original = json.loads(selection.read_bytes())
        selection.write_text(json.dumps(dict(original, constraint_violations=["missing stance"])), encoding="utf-8")
        self.reject("PANEL-CONSTRAINTS")
        original["replay"]["subject_vector"]["subject_sha256"] = "0" * 64
        selection.write_text(json.dumps(original), encoding="utf-8")
        self.reject("SUBJECT-MISMATCH")

    def test_markdown_prefix_cannot_hide_an_open_blocker(self):
        report = self.reports / "compliance-litigator.md"
        text = report.read_text(encoding="utf-8")
        for prefix in ("- ", "  ", "### ", "1. "):
            report.write_text(text + f"\n{prefix}**Finding F4 (P1):** unresolved.\n", encoding="utf-8")
            self.refresh()
            self.reject("FINDING-UNANSWERED")
        report.write_text(text.split("- Falsifier:")[0] + "\n", encoding="utf-8")
        self.rows.pop()
        self.refresh()
        self.save("CONDITIONAL")
        self.reject("REVISION-MISSING")

    def test_subject_or_dossier_pin(self):
        dossier = self.run_dir / "dossier.md"
        seed = build["sha256_file"](dossier)
        dossier.write_text(dossier.read_text(encoding="utf-8").replace("subject_path: evidence/",
                          "subject_path: missing/"), encoding="utf-8")
        self.reject("SUBJECT-MISMATCH")
        self.run_dir = self.run_dir.with_name("dossier-seed")
        self.control(subject_sha256=seed)
        self.accept("CONDITIONAL")

    def test_open_question_requires_selected_options_and_status_quo(self):
        self.run_dir = self.run_dir.with_name("choice")
        self.control(axis="open", depth="deep")
        self.reject("OPTION-COVERAGE")
        selection = json.loads((self.run_dir / "prompts" / "selection.json").read_bytes())
        options = [dict(option=name, is_null_option=(i == 0), assumptions=[], evidence_status="synthetic",
                        differentiators="extension scope", upside="compatibility", risks="drift",
                        cheapest_discriminator_test="schema diff", kill_criterion="consumer breaks")
                   for i, name in enumerate(("Keep draft", "Add a procedure", "Open extension field"))]
        self.packet["option_sets"] = [{"persona": g, "options": options}
                                       for g in selection["selection"]["generators"]]
        self.save("CONDITIONAL")
        self.accept("CONDITIONAL")
        options[0]["is_null_option"] = False
        self.save("CONDITIONAL")
        self.reject("OPTION-INCOMPLETE")

    def test_summary_and_record_projections(self):
        record = self.accept("CONDITIONAL")
        for key, value in (("conditions", []), ("reports", []), ("subject", {"revision": "elsewhere"})):
            self.record.write_text(json.dumps({**record, key: value}), encoding="utf-8")
            self.assertIn("RECORD-MISMATCH:" + key, self.failures())
        original = self.summary.read_text(encoding="utf-8")
        for old, new, error in (("** CONDITIONAL", "** GO", "SUMMARY-VERDICT"),
                                ("schema-author", "other", "SUMMARY-CONDITIONS"),
                                ("Residual uncertainty", "Dropped", "SUMMARY-COVERAGE")):
            self.summary.write_text(original.replace(old, new), encoding="utf-8")
            self.reject(error)


if __name__ == "__main__":
    unittest.main()
