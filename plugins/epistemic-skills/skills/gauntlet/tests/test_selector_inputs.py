"""Check evaluator requests, mandatory gates and judge eligibility."""
import importlib.util
import itertools
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "select_lenses.py"
SUBJECT = {"subject": "Restore the archive", "axis": "fixed", "depth": "quick",
           "domains": ["operations"], "risk_classes": []}
FLAGS = ("defensible_priors", "operator_values_in_dossier")


class SelectorInputs(unittest.TestCase):
    def test_booleans_and_omission_preserve_input_and_judge(self):
        run = runpy.run_path(str(SCRIPT))["run"]
        for priors, values in itertools.product((None, False, True), repeat=2):
            with self.subTest(priors=priors, values=values):
                subject = SUBJECT.copy()
                if priors is not None:
                    subject["defensible_priors"] = priors
                if values is not None:
                    subject["operator_values_in_dossier"] = values
                result = run(subject.copy())
                self.assertEqual(result["replay"]["subject_vector"], subject)
                panel = result["selection"]
                self.assertEqual(panel["judge"], "bayesian-adjudicator" if priors else "pragmatic-judge")
                self.assertEqual("sovereign-ruler" in panel["judge_note"], bool(values))

    def test_invalid_flags_stop_before_panel_selection(self):
        spec = importlib.util.spec_from_file_location("selector", SCRIPT)
        selector = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(selector)
        with patch.object(selector, "select_panel", side_effect=AssertionError("selected a panel")):
            for key, value in itertools.product(FLAGS, ("false", "true", None, 0, 1, [], [False], {}, {"ok": False})):
                with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, key):
                    selector.run({**SUBJECT, key: value})

    def test_gate_uses_the_risk_list(self):
        run = runpy.run_path(str(SCRIPT))["run"]
        for risk in ("irreversible", "safety", "security", "consent", "legality"):
            for text in (risk, risk.title(), " " + risk + " "):
                with self.subTest(text=text):
                    result = run(dict(SUBJECT, risk_classes=[text]))
                    self.assertEqual(result["selection"]["gates"], ["red-lines-arbitrator"])
                    self.assertEqual(result["replay"]["subject_vector"]["risk_classes"], [text])
        self.assertFalse(run(dict(SUBJECT, risk_classes=["reputation"]))["selection"]["gates"])
        for value in ("consent", {"consent": True}, [False], [""], None):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "risk_classes"):
                run(dict(SUBJECT, risk_classes=value))

    def test_override_lists_require_eligible_evaluators(self):
        run = runpy.run_path(str(SCRIPT))["run"]
        for key, invalid in itertools.product(("include_ids", "exclude_ids"), (
            "chaos-monkey", [1], [False], [None], [{}], [""], [" "], None, {},
            ["unknown"], ["constraint-inverter"], ["chaos-monkey", "chaos-monkey"],
            ["pragmatic-judge"], ["null-hypothesis-advocate"], ["red-lines-arbitrator"],
        )):
            with self.subTest(key=key, invalid=invalid), self.assertRaisesRegex(ValueError, key):
                run({**SUBJECT, key: invalid})
        with self.assertRaisesRegex(ValueError, "conflict"):
            run(dict(SUBJECT, include_ids=["chaos-monkey"], exclude_ids=["chaos-monkey"]))

    def test_coverage_repair_keeps_request_wildcard_and_gates(self):
        run = runpy.run_path(str(SCRIPT))["run"]
        subject = dict(SUBJECT, subject="Rethink the order intake process", depth="deep",
                       axis="open", risk_classes=["consent"], include_ids=["business-continuity-auditor"])
        result = run(subject)
        panel = result["selection"]
        self.assertEqual(result["constraint_violations"], [])
        self.assertIn("business-continuity-auditor", {e["id"] for e in panel["evaluators"]})
        self.assertEqual(panel["wildcards"], ["lifecycle-impact-auditor"])
        self.assertEqual(panel["gates"], ["governance-lawyer", "red-lines-arbitrator"])
        self.assertEqual(result["replay"]["subject_vector"], subject)

    def test_wildcard_can_also_supply_a_missing_stance(self):
        run = runpy.run_path(str(SCRIPT))["run"]
        for depth in ("standard", "deep"):
            subject = dict(SUBJECT, depth=depth, domains=["continuity"], domain_confidence="high",
                           include_ids=["chaos-monkey", "angry-customer"])
            result = run(subject)
            self.assertEqual(result["constraint_violations"], [])
            choice = result["selection"]
            stances = {e["id"]: e["stance"] for e in choice["evaluators"]}
            self.assertTrue(set(subject["include_ids"]) <= stances.keys())
            self.assertIn("business-continuity-auditor", stances)
            wildcard, = choice["wildcards"]
            self.assertIn(stances[wildcard], ("constructive", "metatextual"))
            self.assertEqual(choice, run(dict(subject, include_ids=subject["include_ids"][::-1]))["selection"])
            self.assertEqual(result, run(subject))

    def test_reserved_seats_leave_room_for_exploration(self):
        run = runpy.run_path(str(SCRIPT))["run"]
        for depth, count in (("quick", 0), ("standard", 1), ("deep", 1), ("max", 2)):
            subject = dict(SUBJECT, depth=depth)
            base = run(subject)
            self.assertEqual(base["selection"], run(dict(subject, include_ids=[], exclude_ids=[]))["selection"])
            ids = [e["id"] for e in base["selection"]["evaluators"]]
            reserved = ids[:len(ids)-count]
            panel = run(dict(subject, include_ids=reserved))["selection"]
            self.assertEqual(len(set(panel["wildcards"])), count)
            self.assertFalse(set(reserved) & set(panel["wildcards"]))
            self.assertEqual(set(reserved) | set(panel["wildcards"]), {e["id"] for e in panel["evaluators"]})
            if count:
                with self.assertRaisesRegex(ValueError, "wildcard"):
                    run(dict(subject, include_ids=reserved + [ids[-1]]))

    def test_invalid_panels_and_authorized_contrast(self):
        run = runpy.run_path(str(SCRIPT))["run"]
        pair = ["cloud-native-purist", "local-first-survivalist"]
        with self.assertRaises(ValueError):
            run(dict(SUBJECT, depth="standard", include_ids=pair))
        with self.assertRaises(ValueError):
            run(dict(SUBJECT, include_ids=["chaos-monkey", "angry-customer"]))
        valid = run(dict(SUBJECT, depth="standard", include_ids=pair,
                         intentional_contrast=["leverage-vs-sovereignty"], exclude_ids=["chaos-monkey"]))
        ids = {e["id"] for e in valid["selection"]["evaluators"]}
        self.assertTrue(set(pair) <= ids)
        self.assertNotIn("chaos-monkey", ids)
        self.assertEqual(valid["constraint_violations"], [])

    def test_stance_capacity_counts_mutex_peers_once_unless_contrasted(self):
        tool = runpy.run_path(str(SCRIPT))
        entries = tool["load_registry"]()[0]["entries"]
        pool, _ = tool["eligible_evaluators"](entries, SUBJECT)
        others = {"cloud-native-purist", "local-first-survivalist", "analogical-historian"}
        excluded = [e["id"] for e in pool if e["stance"] != "adversarial" and e["id"] not in others]
        subject = dict(SUBJECT, depth="max", exclude_ids=excluded)
        # Four adversarial seats, one metatextual and one of two mutually
        # exclusive constructive seats cannot fill a seven-person panel.
        with self.assertRaisesRegex(ValueError, "no panel"):
            tool["run"](subject)
        valid = tool["run"](dict(subject, intentional_contrast=["leverage-vs-sovereignty"]))
        self.assertEqual(valid["constraint_violations"], [])
        self.assertTrue(others <= {e["id"] for e in valid["selection"]["evaluators"]})

    def test_cli_refuses_conflict_and_preserves_earlier_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            subject = Path(directory) / "subject.json"
            out = Path(directory) / "selection.json"
            out.write_bytes(b"earlier record")
            subject.write_text(json.dumps(dict(SUBJECT, include_ids=["chaos-monkey"],
                                               exclude_ids=["chaos-monkey"])), encoding="utf-8")
            result = subprocess.run([sys.executable, "-IBS", SCRIPT, "--subject", subject, "--out", out],
                                    cwd=directory, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("conflict", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(out.read_bytes(), b"earlier record")

    def test_invalid_cli_input_leaves_no_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            subject = Path(directory) / "subject.json"
            out = Path(directory) / "selection.json"
            for fragment, diagnostic in (
                ('"defensible_priors":"false"', "defensible_priors"),
                ('"operator_values_in_dossier":0', "operator_values_in_dossier"),
                ('"defensible_priors":false,"defensible_priors":true', "DUPLICATE-KEY"),
                ('"depth":"deep"', "DUPLICATE-KEY"),
                ('"metadata":{"x":1,"x":1}', "DUPLICATE-KEY"),
            ):
                with self.subTest(fragment=fragment):
                    subject.write_text(json.dumps(SUBJECT)[:-1] + "," + fragment + "}", encoding="utf-8")
                    result = subprocess.run([sys.executable, "-B", SCRIPT, "--subject", subject, "--out", out],
                                            cwd=directory, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(diagnostic, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
