"""Synthetic controls for a judge's evidence before and after the decision."""
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
records = runpy.run_path(str(ROOT / "tests/test_rulings.py"))
GATE = "red-lines-arbitrator"


class JudgePacket(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def start(self, **changes):
        self.c = records["RecordTests"]()
        self.run = self.c.run_dir = self.tmp / "review"
        self.c.control(**changes)
        self.c.record.unlink()  # remove the synthetic template's old copy
        self.c.summary.write_text(re.sub(r"(?m)^- \*\*Role binding:\*\*.*$",
            "- **Role binding:** materialized-role", self.c.summary.read_text(encoding="utf-8")), encoding="utf-8")
        self.out = self.run / "prompts/judge.binding.json"
        self.source = self.run / "gates" / (GATE + ".json")

    def cli(self, *args, error=None):
        result = subprocess.run([sys.executable, "-IB", ROOT/"scripts/finalize_run.py", "--run-dir",
                                 self.run, "--prepare-judge", *args],
                                capture_output=True, text=True, cwd=self.tmp, timeout=15)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.c.record.exists())
        return json.loads(self.out.read_bytes())

    def reject(self, code):
        with self.assertRaisesRegex(records["build"]["FinalizeError"], code):
            records["build"]["build_record"](self.run)

    def test_original_block_and_fresh_revision(self):
        self.start(risk_classes=["irreversible"])
        for path in self.c.reports.glob("*.md"):
            path.write_text("No findings.\n", encoding="utf-8")
        self.c.rows.clear()
        self.c.refresh()
        saved = self.source.read_bytes()
        block = dict(gate=GATE, result="BLOCK", findings=["The owner declined."])
        self.source.write_text(json.dumps(block), encoding="utf-8")
        self.c.packet.pop("gates")
        self.c.save("NO-GO")
        first = self.cli()
        self.assertIn(block["findings"][0], first["prompt"])
        original = self.out.read_bytes()
        self.cli(error="JUDGE-EXISTS")
        self.assertEqual(self.out.read_bytes(), original)
        self.source.write_bytes(saved)
        self.c.save("GO")
        self.reject("JUDGE-MISMATCH")
        self.source.write_text(json.dumps(block), encoding="utf-8")
        self.c.save("NO-GO")
        prior = self.c.accept("NO-GO")
        self.assertEqual(prior["role_binding"]["judge"]["sha256"], sha256(original).hexdigest())
        self.run.rename(self.tmp / "original")
        self.start(risk_classes=["irreversible"])
        revised = self.cli()
        self.assertNotEqual(first["prompt_sha256"], revised["prompt_sha256"])
        self.c.accept("CONDITIONAL")
        self.assertEqual((self.tmp/"original/prompts/judge.binding.json").read_bytes(), original)

    def test_ungated_and_moved(self):
        self.start(defensible_priors=True)
        self.assertFalse(self.source.parent.exists())
        self.reject("JUDGE-MISSING")
        record = self.cli()
        self.assertEqual(record["persona_id"], "bayesian-adjudicator")
        self.assertEqual(record["role_path"], "agents/gauntlet-arbitrator.md")
        self.c.accept("CONDITIONAL")
        dest = self.tmp / "elsewhere" / "review"
        shutil.copytree(self.run, dest)
        legs, drift = records["check"]["verify_run"](dest)
        self.assertFalse(drift or any(leg.failures for leg in legs))
        self.out.unlink()
        self.assertTrue(any("ARTIFACT-MISSING:prompts/judge.binding.json" in x for x in self.c.failures()))
        self.reject("JUDGE-MISSING")

    def test_only_selected_input(self):
        self.start()
        self.c.summary.rename(self.tmp/"summary")
        self.c.arb.rename(self.tmp/"arbitration")
        for path in ("prompts/seats.json","prompts/evaluator.binding.json","arbitration.md",
                     "GAUNTLET-SUMMARY.md", "reports/private.txt","option-sets.json"):
            (self.run/path).write_text("WITHHELD-FROM-JUDGE", encoding="utf-8")
        fp = self.c.reports/"fingerprint.json"
        rows = json.loads(fp.read_bytes())
        for row in rows:
            row["report_path"] = str(self.c.reports/row["report_path"])
        fp.write_text(json.dumps(rows), encoding="utf-8")
        record = self.cli()
        self.assertNotIn("WITHHELD-FROM-JUDGE", record["prompt"])
        self.assertNotIn(str(self.tmp), record["prompt"])
        self.assertNotIn("ranking_sha256", record["prompt"])
        self.assertIn("integration-weaver", record["prompt"])
        self.assertIn("report_sha256", record["prompt"])
        self.assertEqual(record["prompt_sha256"], sha256(record["prompt"].encode()).hexdigest())

    def test_false_copy_and_missing_response(self):
        self.start(risk_classes=["irreversible"])
        self.source.unlink()
        self.cli(error="GATE-COVERAGE")
        self.assertFalse(self.out.exists())
        self.source.write_text(json.dumps(dict(gate=GATE, result="PASS")), encoding="utf-8")
        record = self.cli()
        record["prompt"] += "unrecorded instruction"
        record["prompt_sha256"] = sha256(record["prompt"].encode()).hexdigest()
        self.out.write_text(json.dumps(record), encoding="utf-8")
        self.reject("JUDGE-MISMATCH")

    def test_conflicting_modes_and_legacy_copy(self):
        self.start()
        summary = self.c.summary.read_bytes()
        self.c.summary.write_bytes(b"- **Role binding:** native-agent\n" + summary)
        self.reject("SUMMARY-META-AMBIGUOUS")
        self.c.summary.write_bytes(summary)
        record = self.cli()
        self.c.summary.write_bytes(summary.replace(b"materialized-role", b"native-agent"))
        self.reject("JUDGE-MODE")
        self.out.rename(self.tmp / "prepared")
        record.pop("gate_responses")
        (self.run/"prompts/role-binding.json").write_text(json.dumps(record), encoding="utf-8")
        self.reject("JUDGE-LEGACY")

    def test_report_edit_even_with_fresh_fingerprint(self):
        self.start()
        p = self.c.reports / "integration-weaver.md"
        original = p.read_bytes()
        p.write_bytes(original + b"Updated claim.")
        self.cli(error="FINGERPRINT-MISMATCH")
        self.assertFalse(self.out.exists())
        p.write_bytes(original)
        self.cli()
        p.write_bytes(original + b"Updated claim.")
        self.c.refresh()
        self.reject("JUDGE-MISMATCH")

    def test_alternatives_before_arbitration(self):
        self.start(axis="open", depth="deep")
        self.cli(error="OPTION-")
        roles = json.loads((self.run/"prompts/selection.json").read_bytes())["selection"]
        alternatives = [dict(option=name, is_null_option=(i==0), assumptions=[], evidence_status="synthetic",
                             differentiators=name, upside="smaller", risks="delay",
                             cheapest_discriminator_test="read", kill_criterion="fails")
                        for i,name in enumerate(("Retain the schema", "Change type", "Drop field"))]
        groups = [dict(persona=name, options=alternatives, model="WITHHELD-FROM-JUDGE")
                  for name in roles["generators"]]
        path = self.run/"option-sets.json"
        path.write_text(json.dumps(groups), encoding="utf-8")
        prompt = self.cli()["prompt"]
        self.assertIn("Retain the schema", prompt)
        self.assertNotIn("WITHHELD-FROM-JUDGE", prompt)
        self.c.packet["option_sets"] = groups
        self.c.save("CONDITIONAL")
        self.c.accept("CONDITIONAL")
        alternatives[1]["risks"] = "loss"
        self.c.save("CONDITIONAL")
        self.reject("OPTION-MISMATCH")
        path.write_text(json.dumps(groups), encoding="utf-8")
        self.reject("JUDGE-MISMATCH")


if __name__ == "__main__":
    unittest.main()
