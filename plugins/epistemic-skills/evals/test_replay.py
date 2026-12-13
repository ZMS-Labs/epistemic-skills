"""End-to-end controls for evidence.py, using an isolated slice of the package."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReplayTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.key = "perspective/evals/trigger-and-scope"
        self.battery = self.root / "skills" / self.key
        self.epoch = self.battery / "results/2026-10-24"
        shutil.copytree(ROOT / "skills/perspective", self.root / "skills/perspective",
                        ignore=shutil.ignore_patterns("runs", "__pycache__"))
        shutil.copyfile(ROOT / "evidence.py", self.root / "evidence.py")
        (self.root / "reference").mkdir()
        for name in ("lenses.md", "lens-methods.md"):
            shutil.copyfile(ROOT / "reference" / name, self.root / "reference" / name)
        event_map = self.root / "contracts/epistemic-events/skill-event-map.json"
        event_map.parent.mkdir(parents=True)
        event_map.write_text('{"skills":[{"skill":"perspective"}]}', encoding="utf-8")
        self.index = self.root / "evals/replay-index.json"
        self.index.parent.mkdir()
        shutil.copyfile(ROOT / "evals/review_rows.py", self.index.parent / "review_rows.py")
        data = json.loads((ROOT / "evals/replay-index.json").read_bytes())
        data["batteries"] = {self.key: data["batteries"][self.key]}
        self.index.write_text(json.dumps(data), encoding="utf-8")

    def invoke(self, code, *args):
        proc = subprocess.run([sys.executable, "evidence.py", "--json", *args],
                              cwd=self.root, capture_output=True, encoding="utf-8", timeout=25)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        self.assertEqual(proc.stderr, "")
        result = json.loads(proc.stdout)
        self.assertEqual(result["checks_passed"], code == 0)
        return result

    def test_historical_failure_can_be_reproduced_without_passing_the_trial(self):
        result = self.invoke(0, "--skill", "perspective")
        trial = result["batteries"][0]["trial"]
        self.assertEqual(trial["original"], trial["replay"])
        self.assertEqual(trial["original"]["verdict"], "FAIL")
        self.assertEqual(trial["original"]["passed"], 12)
        self.assertIn("core", trial["changed_since_record"])
        self.assertIn("battery-defined", result["scope"])

    def test_new_scenario_cannot_rewrite_a_historical_answer(self):
        path = self.battery / "fixtures.json"
        cases = json.loads(path.read_bytes())
        case = next(c for c in cases if c["id"] == "metric-fitness-lens-fires")
        case["scenario"] += " The dashboard includes identifiable monitoring traffic."
        path.write_text(json.dumps(cases), encoding="utf-8")
        trial = self.invoke(0)["batteries"][0]["trial"]
        self.assertIn("fixtures", trial["changed_since_record"])
        self.assertEqual(trial["original"], trial["replay"])
        self.assertEqual(trial["replay"]["failed_ids"], [case["id"]])

    def test_question_swap_visible_without_a_trial(self):
        key = "evidence-locked-uat/evals/trigger-and-scope"
        battery = self.root / "skills" / key
        shutil.copytree(ROOT / "skills" / key, battery)
        core = "skills/evidence-locked-uat/SKILL.md"
        shutil.copyfile(ROOT / core, self.root / core)
        for name in ("selection.py", "test_selection.py"):
            shutil.copyfile(ROOT / "evals" / name, self.index.parent / name)
        event_map = self.root / "contracts/epistemic-events/skill-event-map.json"
        event_map.write_text('{"skills":[{"skill":"perspective"},{"skill":"evidence-locked-uat"}]}',
                             encoding="utf-8")
        data = json.loads(self.index.read_bytes())
        data["batteries"][key] = None
        self.index.write_text(json.dumps(data), encoding="utf-8")
        before = self.invoke(0)
        row = before["batteries"][0]
        self.assertEqual(row["battery"], key)
        path = battery / "fixtures.json"
        cases = json.loads(path.read_bytes())
        a, b = cases[:2]
        self.assertEqual((a["expected_action"], b["expected_action"]), ("no-fire", "uat"))
        a["scenario"], b["scenario"] = b["scenario"], a["scenario"]
        path.write_text(json.dumps(cases), encoding="utf-8")
        now = self.invoke(0)["batteries"][0]
        self.assertIsNone(now["trial"])
        self.assertEqual(row["materials"], now["materials"])
        self.assertNotEqual(row, now)
        for name in (f"skills/{key}/fixtures.json", f"skills/{key}/score.py",
                     f"skills/{key}/tests/run_tests.py", "evals/test_selection.py"):
            self.assertEqual(now["control_sha256"][name],
                             hashlib.sha256((self.root / name).read_bytes()).hexdigest())
        saved = self.root / "previous.json"
        saved.write_text(json.dumps(before), encoding="utf-8")
        change = self.invoke(1, "--compare-inputs", saved)
        self.assertEqual(change["input_changes"], {key: [f"skills/{key}/fixtures.json"]})
        self.assertEqual(change["batteries"][0], now)
        unchanged = self.invoke(0, "--skill", "perspective", "--compare-inputs", saved)
        self.assertEqual(unchanged["input_changes"], {})
        # A local failure in a neighbor must not hide the changed question.
        runner = self.battery / "tests/run_tests.py"
        runner.write_bytes(b"")
        mixed = self.invoke(1, "--compare-inputs", saved)
        self.assertEqual(mixed["input_changes"], {
            key: [f"skills/{key}/fixtures.json"], self.key: [f"skills/{self.key}/tests/run_tests.py"]})
        self.assertEqual([r["checks"] for r in mixed["batteries"]], ["OK", "ERROR"])
        runner.unlink()
        incomplete = self.invoke(1, "--compare-inputs", saved)
        self.assertEqual(incomplete["input_changes"], change["input_changes"])
        self.assertEqual(incomplete["inputs_unavailable"], [self.key])

    def test_compare_reports_affected_inputs_without_changing_local_verdicts(self):
        before = self.invoke(0)
        saved = self.root / "previous.json"
        saved.write_text(json.dumps(before), encoding="utf-8")
        (self.battery / "notes.txt").write_text("draft", encoding="utf-8")
        (self.battery / "examples/notes.txt").write_text("draft", encoding="utf-8")
        (self.battery / "tests/__pycache__").mkdir(exist_ok=True)
        (self.battery / "tests/__pycache__/test.pyc").write_bytes(b"cache")
        match = self.invoke(0, "--compare-inputs", saved)
        self.assertEqual(match["comparison_sha256"], hashlib.sha256(saved.read_bytes()).hexdigest())
        self.assertEqual(match["input_changes"], {})
        files = ["reference/lenses.md", "evals/review_rows.py",
                 *(f"skills/{self.key}/{f}" for f in ("tests/run_tests.py", "score.py", "v8-cases.json"))]
        for name in files:
            path = self.root / name
            path.write_bytes(path.read_bytes() + b"\n")
        example = self.battery / "examples/balanced.json"
        example.write_bytes(example.read_bytes() + b"\n")
        readme = self.battery / "README.md"
        heading = b"## Live-epoch response contract\n\n"
        readme.write_bytes(readme.read_bytes().replace(heading, heading + b"Review.\n"))
        changed = self.invoke(1, "--compare-inputs", saved)
        self.assertEqual(changed["input_changes"], {self.key: sorted(files + [
            f"skills/{self.key}/examples/", f"skills/{self.key}/README.md (response section)"])})
        self.assertEqual(changed["batteries"][0]["checks"], "OK")
        self.assertEqual(changed["batteries"][0]["trial"]["replay"], before["batteries"][0]["trial"]["replay"])
        (self.battery / "tests/run_tests.py").write_bytes(b"")
        failed = self.invoke(1, "--compare-inputs", saved)
        self.assertEqual(failed["input_changes"], changed["input_changes"])
        self.assertIn("self-test failed", failed["batteries"][0]["error"])

    def test_comparison_needs_complete_prior_coverage(self):
        doc = self.invoke(0)
        saved = self.root / "previous.json"
        row = doc["batteries"][0]
        legacy = {k: v for k, v in row.items() if k != "control_sha256"}
        for bad in (dict(doc, checks_passed=False), dict(doc, schema="earlier"),
                    dict(doc, batteries=[legacy]), dict(doc, batteries=[]),
                    dict(doc, batteries=[dict(row, checks="ERROR")]), dict(doc, batteries=[row, row]),
                    dict(doc, batteries=[dict(row, control_sha256={"file": 1})])):
            saved.write_text(json.dumps(bad), encoding="utf-8")
            self.assertIn("error", self.invoke(2, "--compare-inputs", saved))
        saved.write_text('{"batteries":[],"batteries":[]}', encoding="utf-8")
        self.assertIn("duplicate", self.invoke(2, "--compare-inputs", saved)["error"])

    def test_every_battery_has_reviewable_controls(self):
        import runpy
        evidence = runpy.run_path(str(ROOT / "evidence.py"))
        index = evidence["inventory"](ROOT)
        self.assertLessEqual(evidence["SUPPLEMENTS"].keys(), index.keys())
        for key in index:
            hashes = evidence["controls"](ROOT, key)
            base = f"skills/{key}/"
            self.assertIn(base + "score.py", hashes)
            self.assertIn(base + "tests/run_tests.py", hashes)
            for name in ("fixtures.json", "examples/", "fixtures/"):
                if (ROOT / base / name).exists():
                    self.assertIn(base + name, hashes)
            if key.startswith("triage/"):
                self.assertIn("skills/triage/evals/test_verdict_contract.py", hashes)

    def test_replay_checks_cannot_lose_a_passing_pin_or_a_question(self):
        path = self.battery / "fixtures.json"
        original = path.read_bytes()
        for key in ("expected_finding", "scenario"):
            with self.subTest(key=key):
                cases = json.loads(original)
                case = next(c for c in cases if c["id"] == "evidence-unavailable-limit-fires")
                del case[key]
                path.write_text(json.dumps(cases), encoding="utf-8")
                self.assertIn("self-test failed", self.invoke(1)["batteries"][0]["error"])

    def test_historical_no_fire_is_explicit_and_cannot_carry_into_new_epochs(self):
        data = json.loads((ROOT / "evals/replay-index.json").read_bytes())["batteries"]
        self.assertEqual({name for name, item in data.items() if item and item.get("legacy_no_fire")}, {
            "recon/evals/candidate-trigger-and-scope", "recon/evals/initiative-trigger-and-scope",
            "resolve/probe/evals/trigger-and-scope",
        })
        changed = json.loads(self.index.read_bytes())
        for flag in (True, 1, "false"):
            changed["batteries"][self.key]["legacy_no_fire"] = flag
            self.index.write_text(json.dumps(changed), encoding="utf-8")
            self.assertIn("historical no-fire", self.invoke(2)["error"])

    def test_core_change_is_visible_without_changing_scores(self):
        core = self.root / "skills/perspective/SKILL.md"
        core.write_bytes(core.read_bytes() + b"\n# Modified\n")
        trial = self.invoke(0)["batteries"][0]["trial"]
        self.assertEqual(trial["sha256"]["core"], hashlib.sha256(core.read_bytes()).hexdigest())
        self.assertIn("core", trial["changed_since_record"])

    def test_shared_instructions_change_even_when_the_trial_does_not(self):
        name = "reference/lenses.md"
        guide = self.root / name
        before = self.invoke(0)["batteries"][0]
        guide.write_bytes(guide.read_bytes() + b"\nNew direction.\n")
        after = self.invoke(0)["batteries"][0]
        self.assertNotEqual(before, after)
        self.assertEqual(before["trial"], after["trial"])
        materials = after["materials"]
        self.assertEqual(materials["instructions_sha256"][name], hashlib.sha256(guide.read_bytes()).hexdigest())
        self.assertEqual(materials["guides_changed"], [name])
        self.assertEqual(materials["guides_absent_at_record"], ["reference/lens-methods.md"])
        guide.write_bytes(b"   \n")
        self.assertIn(name, self.invoke(1)["batteries"][0]["error"])
        guide.unlink()
        self.assertIn(name, self.invoke(1)["batteries"][0]["error"])

    def test_only_the_response_section_is_fingerprinted(self):
        path = self.battery / "README.md"
        heading = b"## Live-epoch response contract\n\n"
        path.write_bytes(heading + b"First.\n\n## History\n")
        before = self.invoke(0)["batteries"][0]
        self.assertEqual(before["materials"]["response_section_sha256"], hashlib.sha256(b"First.\n").hexdigest())
        path.write_bytes(path.read_bytes() + b"Correction.\n")
        self.assertEqual(before, self.invoke(0)["batteries"][0])
        path.write_bytes(path.read_bytes().replace(b"First", b"Second"))
        after = self.invoke(0)["batteries"][0]
        self.assertEqual(before["trial"], after["trial"])
        self.assertNotEqual(before["materials"], after["materials"])
        for raw in (b"", heading + b"Unbounded.\n", heading + b"\n\n## History\n",
                    heading + b"## History\nNotes.\n\n## Later\n",
                    heading + b"One.\n\n" + heading.rstrip() + b"  \n\nTwo.\n\n## Later\n",
                    heading + b"One.\n\n" + heading + b"Two.\n\n## History\n"):
            path.write_bytes(raw)
            self.assertIn("response section", self.invoke(1)["batteries"][0]["error"])

    def test_guide_pins_must_match_the_reviewed_paths(self):
        data = json.loads(self.index.read_bytes())
        entry = data["batteries"][self.key]
        pins = entry.pop("guide_sha256")
        for bad in (None, {}, {**pins, "../other": None}, {**pins, "reference/lenses.md": "x"},
                    {**pins, "reference/lens-methods.md": False}):
            if bad is not None:
                entry["guide_sha256"] = bad
            self.index.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("guide", self.invoke(2)["error"])

    def test_guide_replay_tracks_shared_validation(self):
        key = "epistemic/evals/trigger-and-scope"
        shutil.copytree(ROOT / "skills/epistemic", self.root / "skills/epistemic",
                        ignore=shutil.ignore_patterns("runs", "__pycache__"))
        event_map = self.root / "contracts/epistemic-events/skill-event-map.json"
        event_map.write_text('{"skills":[{"skill":"perspective"},{"skill":"epistemic"}]}',
                             encoding="utf-8")
        data = json.loads(self.index.read_bytes())
        data["batteries"][key] = json.loads((ROOT / "evals/replay-index.json").read_bytes())["batteries"][key]
        self.index.write_text(json.dumps(data), encoding="utf-8")
        result = self.invoke(0, "--skill", "epistemic")["batteries"][0]
        name = "evals/review_rows.py"
        self.assertEqual(result["shared_rule_sha256"][name],
                         hashlib.sha256((self.root / name).read_bytes()).hexdigest())
        self.assertEqual(result["trial"]["original"], result["trial"]["replay"])

    def test_shared_rules_are_visible_even_when_scores_do_not_change(self):
        name = "evals/review_rows.py"
        helper = self.root / name
        before = self.invoke(0)["batteries"][0]
        helper.write_bytes(helper.read_bytes() + b"\n# another revision\n")
        after = self.invoke(0)["batteries"][0]
        self.assertNotEqual(before["shared_rule_sha256"], after["shared_rule_sha256"])
        self.assertEqual(after["shared_rule_sha256"][name], hashlib.sha256(helper.read_bytes()).hexdigest())
        self.assertEqual(before["trial"], after["trial"])
        helper.unlink()
        self.assertIn("review_rows.py", self.invoke(1)["batteries"][0]["error"])

    def test_mode_guides_and_separate_exercises(self):
        import runpy
        evidence = runpy.run_path(str(ROOT / "evidence.py"))
        index = evidence["inventory"](ROOT)
        self.assertEqual(set(index), set(evidence["GUIDES"]))
        rows = {k: evidence["materials"](ROOT, k, v) for k, v in index.items()}
        self.assertEqual({k for k, row in rows.items() if row is None}, {
            "decision-ledger/evals/proportionality", "decision-ledger/evals/resume-fixtures",
            "gauntlet/evals/arbitrator-certification", "resolve/derivation/evals/formal-rigor-v2-fixtures"})
        for mode in ("brief", "candidate", "initiative"):
            path = f"skills/recon/reference/mode-{mode}.md"
            self.assertEqual([k for k, row in rows.items() if row and path in row["instructions_sha256"]],
                             [f"recon/evals/{mode}-trigger-and-scope"])

    def test_ledger_entry_validation_is_visible_without_a_replay(self):
        import runpy
        evidence = runpy.run_path(str(ROOT / "evidence.py"))
        key = "decision-ledger/evals/proportionality"
        self.assertEqual(list(evidence["shared_rules"](ROOT, key, None)),
                         ["evals/review_rows.py", "skills/decision-ledger/reference/validate_examples.py"])

    def test_selection_reports_both_shared_inputs_without_a_trial(self):
        import runpy
        evidence = runpy.run_path(str(ROOT / "evidence.py"))
        index = evidence["inventory"](ROOT)
        for name in ("decision-ledger", "gauntlet", "evidence-locked-uat", "resolve/derivation"):
            key = name + "/evals/trigger-and-scope"
            self.assertIsNone(index[key])
            materials = evidence["materials"](ROOT, key, None)
            self.assertIn("skills/" + name.split("/")[0] + "/SKILL.md", materials["instructions_sha256"])
            self.assertNotIn("guides_changed", materials)
            self.assertEqual(list(evidence["shared_rules"](ROOT, key, None)),
                             ["evals/review_rows.py", "evals/selection.py"])

    def test_derivation_inputs_are_visible_without_a_replay(self):
        import runpy
        evidence = runpy.run_path(str(ROOT / "evidence.py"))
        key = "resolve/derivation/evals/formal-rigor-v2-fixtures"
        package = ROOT / "skills/resolve/derivation"
        paths = [package / "validate_record.py", *sorted((package / "reference/modules").glob("*.md"))]
        self.assertGreater(len(paths), 1)
        self.assertEqual(list(evidence["shared_rules"](ROOT, key, None)),
                         [p.relative_to(ROOT).as_posix() for p in paths])

    def test_unavailable_selection_and_missing_scorer(self):
        self.assertIn("no such skill", self.invoke(2, "--skill", "typo")["error"])
        (self.battery / "score.py").unlink()
        self.assertIn("disagree", self.invoke(2)["error"])

    def test_missing_skill_source(self):
        (self.root / "skills/perspective/SKILL.md").unlink()
        self.assertIn("disagree", self.invoke(2)["error"])

    def test_empty_core_is_not_a_method(self):
        (self.root / "skills/perspective/SKILL.md").write_bytes(b"")
        self.assertIn("empty", self.invoke(2)["error"])

    def test_invalid_reference_metadata(self):
        data = json.loads(self.index.read_bytes())
        for field in ("revision", "core_sha256", "scorer_sha256", "record_sha256"):
            entry = data["batteries"][self.key]
            original = entry[field]
            entry[field] = "unknown"
            self.index.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn("invalid", self.invoke(2)["error"])
            entry[field] = original

    def test_empty_test_fails(self):
        (self.battery / "tests/run_tests.py").write_bytes(b"")
        self.assertIn("self-test", self.invoke(1)["batteries"][0]["error"])

    def test_direct_children_use_isolated_python_with_checks_enabled(self):
        recorded = json.loads((self.epoch / "scorer-report.json").read_bytes())["report"]
        self.synthetic_scorer(recorded)
        for path in ("tests/run_tests.py", "score.py"):
            script = self.battery / path
            script.write_text(
                "import sys\n"
                "if not (sys.flags.isolated and sys.flags.utf8_mode and __debug__):\n"
                "    raise RuntimeError('expected isolated UTF-8 interpreter with assertions')\n"
                + script.read_text(encoding="utf-8"), encoding="utf-8")
        self.invoke(0)

    def test_missing_test_fails(self):
        (self.battery / "tests/run_tests.py").unlink()
        self.assertIn("self-test failed", self.invoke(1)["batteries"][0]["error"])

    def test_edits_to_original_record_fail_even_when_json_unchanged(self):
        for name in ("responses.json", "scorer-report.json", "RESULTS.md"):
            path = self.epoch / name
            saved = path.read_bytes()
            path.write_bytes(saved + b"\n")
            self.assertIn("frozen evidence", self.invoke(1)["batteries"][0]["error"])
            path.write_bytes(saved)

    def test_new_trial_needs_review(self):
        extra = self.battery / "results/2030-01-01"
        extra.mkdir()
        (extra / "responses.json").write_text("[]", encoding="utf-8")
        self.assertIn("out of date", self.invoke(2)["error"])

    def synthetic_scorer(self, report, end="raise SystemExit(1)"):
        # Isolate replay from the battery controls and the implementation of its CLI.
        (self.battery / "tests/run_tests.py").write_text("print('synthetic test: PASS')", encoding="utf-8")
        (self.battery / "score.py").write_text(f"print({json.dumps(report)!r})\n{end}\n", encoding="utf-8")

    def test_post_report_crash_cannot_impersonate_expected_failure(self):
        recorded = json.loads((self.epoch / "scorer-report.json").read_bytes())["report"]
        self.synthetic_scorer(recorded)
        self.invoke(0)
        self.synthetic_scorer(recorded, 'raise RuntimeError("late crash")')
        self.assertIn("late crash", self.invoke(1)["batteries"][0]["error"])

    def test_boolean_does_not_match_numeric_count(self):
        # Tweak both count values in this synthetic comparison to distinguish
        # Python's True == 1 from JSON's separate types.
        data = json.loads(self.index.read_bytes())
        expected = json.loads((self.epoch / "scorer-report.json").read_bytes())["report"]
        data["batteries"][self.key].update(expected_replay=dict(expected, count=1), reason="type test")
        self.index.write_text(json.dumps(data), encoding="utf-8")
        self.synthetic_scorer(dict(expected, count=1))
        self.invoke(0)
        self.synthetic_scorer(dict(expected, count=True))
        self.assertIn("unexpected replay", self.invoke(1)["batteries"][0]["error"])

    def test_crash_wrong_exit_fake_green_and_changed_failures(self):
        # Bypass controls for this mutation. The replay must catch drift on its own.
        (self.battery / "tests/run_tests.py").write_text("print('synthetic test: PASS')", encoding="utf-8")
        for script, error in (
            ("raise RuntimeError('bad scorer')", "scorer failed"),
            ("""print('{"pass":false,"pass":true,"failures":[]}')""", "duplicate JSON field"),
            ("""print('{"pass":true,"failures":[]}'); exit(1)""", "disagrees"),
            ("""print('{"pass":true,"failures":[]}')""", "unexpected replay"),
            ("""print('{"pass":false,"failures":["metric-fitness-lens-fires: changed"]}'); exit(1)""",
             "unexpected replay"),
        ):
            with self.subTest(script=script):
                (self.battery / "score.py").write_text(script, encoding="utf-8")
                self.assertIn(error, self.invoke(1)["batteries"][0]["error"])


if __name__ == "__main__":
    unittest.main()
