"""Exercise response decoding through the public skill scorer CLIs."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
REQUIRES_RESPONSES_FLAG = {"decision-ledger/evals/proportionality", "evidence-locked-uat/evals/triage"}


class ResponseFieldsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "responses.json"

    def check_report(self, battery, payload, field, counted, failures, *, fixtures=None):
        self.path.write_text(payload, encoding="utf-8")
        args = [sys.executable, "-B", str(SKILLS / battery / "score.py")]
        if fixtures is not None:
            path = self.path.with_name("fixtures.json")
            path.write_text(json.dumps(fixtures), encoding="utf-8")
            args.extend(["--fixtures", str(path)])
        if battery in REQUIRES_RESPONSES_FLAG:
            args.append("--responses")
        proc = subprocess.run([*args, str(self.path)], cwd=self.path.parent,
                              capture_output=True, encoding="utf-8", timeout=20)
        self.assertEqual(proc.returncode, int(bool(failures)), (proc.stdout, proc.stderr))
        self.assertEqual(proc.stderr, "")
        report = json.loads(proc.stdout)
        self.assertIs(report["pass"], not failures)
        self.assertEqual(report["failures"], failures)
        self.assertEqual(report[field + "s"], dict(Counter(row[field] for row in counted)))

    def test_reject_invalid_cases_before_grading(self):
        cases = self.path.with_name("cases.json")
        self.path.write_text('[{"id":"a","action":"no-fire"}]', encoding="utf-8")
        batteries = [f"recon/evals/{mode}-trigger-and-scope" for mode in ("brief", "initiative", "candidate")]
        batteries += [f"{skill}/evals/trigger-and-scope" for skill in
                      ("health", "did-it-land", "metacognate", "perspective")]
        for battery in batteries:
            path = SKILLS / battery / "score.py"
            for raw in ('[]', 'null', '[null]', '[{"id":"a","expected_action":false}]',
                        '[{"id":"a","id":"b","expected_action":"no-fire"}]',
                        '[{"id":"a","expected_action":"no-fire"},{"id":"a","expected_action":"no-fire"}]'):
                with self.subTest(battery=battery, raw=raw):
                    cases.write_text(raw, encoding="utf-8")
                    proc = subprocess.run([sys.executable, "-B", str(path), str(self.path),
                                           "--fixtures", str(cases)], capture_output=True, text=True)
                    self.assertEqual(proc.returncode, 2, (proc.stdout, proc.stderr))
                    self.assertIn("invalid", proc.stderr)
                    self.assertEqual(proc.stdout, "")

    def test_all_balanced_examples_separate_key_errors_from_answer_failures(self):
        # A spelling of the same field twice must not select a winner by order.
        # Keep the ordinary balanced answers fixed while damaging their key.
        examples = sorted(SKILLS.rglob("evals/*/examples/balanced.json"))
        self.assertEqual(len(examples), 24)
        path = self.path.with_name("cases.json")
        for example in examples:
            directory = example.parents[1]
            battery = directory.relative_to(SKILLS).as_posix()
            args = [sys.executable, "-IB", str(directory / "score.py"), "--fixtures", str(path)]
            if battery in REQUIRES_RESPONSES_FLAG:
                args.append("--responses")
            cases = json.loads((directory / "fixtures.json").read_bytes())
            first = cases[0]
            decision = next(k for k in ("action", "route", "verdict")
                            if k in json.loads(example.read_bytes())[0])
            field = "expected_" + decision
            declared = json.dumps({field: first[field]})[1:-1]
            other = json.dumps({field: "undeclared"})[1:-1]
            valid = json.dumps(cases)
            for label, payload in (
                ("first", valid.replace(declared, other + ", " + declared, 1)),
                ("last", valid.replace(declared, declared + ", " + other, 1)),
                ("same ID twice", json.dumps(cases + [first])),
                ("unknown decision", json.dumps([{**first, field: "undeclared"}, *cases[1:]])),
                ("blank question", json.dumps([{**first, "scenario": " \t"}, *cases[1:]])),
                ("not a list", "{}"),
            ):
                with self.subTest(battery=battery, key=label):
                    self.assertNotEqual(valid, payload)
                    path.write_text(payload, encoding="utf-8")
                    proc = subprocess.run([*args, str(example)], capture_output=True, text=True, timeout=20)
                    self.assertEqual(proc.returncode, 2, (proc.stdout, proc.stderr))
                    self.assertEqual(proc.stdout, "")
                    self.assertTrue(proc.stderr.strip())
                    self.assertNotIn("Traceback", proc.stderr)

            path.write_text(valid, encoding="utf-8")
            with self.subTest(battery=battery, failure="no answer file"):
                missing = self.path.with_name("unavailable.json")
                proc = subprocess.run([*args, str(missing)], capture_output=True, text=True, timeout=20)
                self.assertEqual(proc.returncode, 2)
                self.assertEqual(proc.stdout, "")
                self.assertIn("unavailable.json", proc.stderr)
                self.assertNotIn("Traceback", proc.stderr)

    def test_contradictory_review_facts_never_assign_blame(self):
        # Keep the public decision and correct reply. Change one premise.
        # A deficient key must still be diagnosed if the response is empty.
        for name, selector, changes in (
            ("context-audit", "duplicate_locations", {"expected_survivor": "elsewhere"}),
            ("context-audit", "instruction_under_test", {"instruction_under_test": "missing"}),
            ("decision-ledger/evals/proportionality", "create", {"adequate_existing": True}),
            ("decision-ledger/evals/proportionality", "no-op", {"consequential": True}),
            ("decision-ledger/evals/proportionality", "reuse", {"expected_action": "resume"}),
            ("did-it-land", "holdout", {"holdout": 1}),
            ("epistemic", "expected_method", {"expected_method": "unknown"}),
            ("epistemic", "guide_question", {"guide_question": False}),
            ("evidence-locked-uat/evals/triage", "uat", {"target_reachable": False}),
            ("evidence-locked-uat/evals/triage", "routine-check", {"explicit_uat_request": True}),
            ("evidence-locked-uat/evals/triage", "blocked-environment", {"target_reachable": True}),
            ("health", "trigger", {"trigger": []}),
            ("manifest", "verify-mission", {"self_acceptance": 0}),
            ("manifest", "open-mission", {"drift": True}),
            ("open-questions", "fork_lineage", {"offer_outcome": None}),
            ("open-questions", "reversible_questions", {"reversible_questions": [{}]}),
            ("outsource", "failed_capabilities", {"failed_capabilities": [{}]}),
            ("outsource", "expected_blocker", {"expected_blocker": []}),
            ("recon/evals/brief-trigger-and-scope", "fix_surfaced", {"fix_surfaced": 1}),
            ("recon/evals/candidate-trigger-and-scope", "negative_harvest", {"negative_harvest": 0}),
            ("recon/evals/initiative-trigger-and-scope", "trigger", {"trigger": None}),
            ("resolve/literature", "trigger", {"trigger": 1}),
            ("resolve/probe", "options", {"options": [None]}),
            ("watch", "expected_state", {"expected_state": []}),
            ("watch", "expected_block_reason", {"expected_block_reason": "invented"}),
            ("write-goal", "alternatives", {"alternatives": [False]}),
            ("write-goal", "goal_primitive", {"goal_primitive": 1}),
        ):
            battery = name if "/evals/" in name else name + "/evals/trigger-and-scope"
            directory = SKILLS / battery
            cases = json.loads((directory / "fixtures.json").read_bytes())
            index = next(i for i, c in enumerate(cases)
                         if selector in c or c.get("expected_action", c.get("expected_route")) == selector)
            cases[index].update(changes)
            target = cases[index]["id"]
            path = self.path.with_name("key.json")
            path.write_text(json.dumps(cases), encoding="utf-8")
            self.path.write_text("[]", encoding="utf-8")
            args = [sys.executable, "-IB", directory / "score.py", "--fixtures", path]
            if battery in REQUIRES_RESPONSES_FLAG:
                args.append("--responses")
            for answer in (directory / "examples/balanced.json", self.path):
                with self.subTest(battery=battery, case=target, key=changes, reply=answer.name):
                    proc = subprocess.run([*args, answer], capture_output=True, text=True, timeout=20)
                    self.assertEqual(proc.returncode, 2, (proc.stdout, proc.stderr))
                    self.assertIn(target, proc.stderr)
                    self.assertNotIn("Traceback", proc.stderr)
                    self.assertEqual(proc.stdout, "")

    def test_bad_review_key_does_not_grade_a_reply(self):
        cases = self.path.with_name("cases.json")
        for skill, label in (("perspective", "expected_finding"), ("metacognate", "expected_verdict")):
            folder = SKILLS / skill / "evals/trigger-and-scope"
            fixture = next(c for c in json.loads((folder / "fixtures.json").read_bytes()) if label in c)
            row = next(r for r in json.loads((folder / "examples/balanced.json").read_bytes())
                       if r["id"] == fixture["id"])
            self.path.write_text(json.dumps([row]), encoding="utf-8")
            bad = [{**fixture, label: None}, {**fixture, "expected_action": "no-fire"},
                   {**fixture, "scenario": " "}, {**fixture, "expected_findng": "insight"}]
            if skill == "perspective":
                bad.extend([{**fixture, "min_lenses": True}, {**fixture, "min_lenses": 2, "max_lenses": 1},
                            {**fixture, "max_lenses": "2"}])
            duplicate = json.dumps([fixture]).replace(f'"{label}":', f'"{label}": "other", "{label}":')
            for raw in [duplicate, *(json.dumps([c]) for c in bad)]:
                with self.subTest(skill=skill, raw=raw):
                    cases.write_text(raw, encoding="utf-8")
                    result = subprocess.run([sys.executable, "-B", str(folder / "score.py"),
                                             str(self.path), "--fixtures", str(cases)],
                                            capture_output=True, text=True, timeout=20)
                    self.assertEqual(result.returncode, 2, result)
                    self.assertIn("invalid fixtures", result.stderr)
                    self.assertEqual(result.stdout, "")

    def test_review_keys_and_response_errors_are_separate(self):
        for skill in ("metacognate", "perspective"):
            key = f"{skill}/evals/trigger-and-scope"
            with self.subTest(key=key):
                self.check_report(key, "[", "action", [], ["responses must be valid JSON"])
                missing = subprocess.run([sys.executable, "-B", str(SKILLS / key / "score.py"),
                                          str(self.path.with_name("absent"))],
                                         capture_output=True, text=True, timeout=20)
                self.assertEqual(missing.returncode, 2)
                self.assertIn("cannot read responses", missing.stderr)
                self.assertEqual(missing.stdout, "")

    def test_truncated_file_keeps_the_battery_contract(self):
        # Seven batteries explicitly score unparseable replies. The others
        # need a readable response file before they can issue a grade.
        captured = {f"{name}/evals/trigger-and-scope" for name in
                    ("did-it-land", "health", "manifest", "metacognate",
                     "perspective", "resolve/literature")}
        captured.add("evidence-locked-uat/evals/triage")
        self.path.write_text("[", encoding="utf-8")
        for example in sorted(SKILLS.rglob("evals/*/examples/balanced.json")):
            directory = example.parents[1]
            battery = directory.relative_to(SKILLS).as_posix()
            with self.subTest(battery=battery):
                if battery in captured:
                    key = "route" if battery in REQUIRES_RESPONSES_FLAG else "action"
                    self.check_report(battery, "[", key, [], ["responses must be valid JSON"])
                    continue
                args = [sys.executable, "-IB", str(directory / "score.py")]
                if battery in REQUIRES_RESPONSES_FLAG:
                    args.append("--responses")
                result = subprocess.run([*args, str(self.path)], capture_output=True,
                                        text=True, timeout=20)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn("invalid responses", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_duplicate_decision_in_either_order(self):
        examples = sorted(SKILLS.rglob("evals/*/examples/balanced.json"))
        self.assertEqual(len(examples), 24)
        for example in examples:
            battery = example.parents[1].relative_to(SKILLS).as_posix()
            valid = example.read_text(encoding="utf-8")
            rows = json.loads(valid)
            first = rows[0]
            field = next(k for k in ("action", "route", "verdict") if k in first)
            with self.subTest(battery=battery, case="valid"):
                self.check_report(battery, valid, field, rows, [])

            # A dict would lose one declaration before the scorer sees it.
            original = json.dumps({field: first[field]})[1:-1]
            wrong = json.dumps({field: "invalid-choice"})[1:-1]
            error = [first["id"] + ": duplicate JSON field"]
            for label, choices in (("wrong first", (wrong, original)),
                                   ("wrong last", (original, wrong))):
                with self.subTest(battery=battery, case=label):
                    payload = json.dumps(rows).replace(original, ", ".join(choices), 1)
                    self.check_report(battery, payload, field, rows[1:], error)

    def test_blinding_changes_neither_authority_nor_required_work(self):
        # Use the public interface with fixtures in dispatch order and
        # answers in reverse order. Only the top-level IDs change.
        def opaque(row):
            return dict(row, id=hashlib.sha256(row["id"].encode()).hexdigest()[:12])

        for example in sorted(SKILLS.rglob("evals/*/examples/balanced.json")):
            directory = example.parents[1]
            battery = directory.relative_to(SKILLS).as_posix()
            with self.subTest(battery=battery):
                cases = json.loads((directory / "fixtures.json").read_bytes())
                replies = json.loads(example.read_bytes())
                field = next(k for k in ("action", "route", "verdict") if k in replies[0])
                fixtures = sorted(map(opaque, cases), key=lambda r: r["id"])
                rows = sorted(map(opaque, replies), key=lambda r: r["id"], reverse=True)
                self.assertEqual(len({r["id"] for r in fixtures}), len(cases))
                self.check_report(battery, json.dumps(rows), field, replies, [], fixtures=fixtures)

    def test_trigger_contracts_exclude_reviewer_fields_and_case_ids(self):
        # Only the bounded excerpt travels. Inspect the rest of the README
        # separately when reviewing the fixtures or replaying old records.
        contracts = sorted(SKILLS.rglob("evals/*trigger-and-scope/README.md"))
        self.assertEqual(len(contracts), 21)
        for path in contracts:
            with self.subTest(contract=path):
                raw = path.read_bytes()
                heading = b"## Live-epoch response contract\n\n"
                self.assertEqual(raw.count(heading), 1)
                body, end, _ = raw.partition(heading)[2].partition(b"\n## ")
                self.assertTrue(end and body.endswith(b"\n"))
                self.assertIn(b"no-fire", body)
                self.assertNotRegex(body, rb"\bexpected_\w+|evals/|results/")
                for case in json.loads(path.with_name("fixtures.json").read_bytes()):
                    self.assertNotIn(case["id"].encode(), body)
                if path == SKILLS / "did-it-land/evals/trigger-and-scope/README.md":
                    for flag in (b"source_only_evidence", b"runtime_unreachable",
                                 b"partial_coverage", b"reverted_after_window"):
                        self.assertNotIn(flag, body)

    def test_no_fire_has_only_identity_and_action(self):
        # A false flag or a rationale is still an artifact. Preserve the old
        # dialects only during explicit historical replay, never by inspecting IDs.
        batteries = []
        for example in sorted(SKILLS.rglob("evals/*/examples/balanced.json")):
            rows = json.loads(example.read_bytes())
            silent = [i for i, row in enumerate(rows) if row.get("action") == "no-fire"]
            if not silent:
                continue
            battery = example.parents[1].relative_to(SKILLS).as_posix()
            batteries.append(battery)
            with self.subTest(battery=battery):
                for i in silent:
                    self.assertEqual(set(rows[i]), {"id", "action"})
                    rows[i]["rationale"] = "unrequested"
                self.path.write_text(json.dumps(rows), encoding="utf-8")
                result = subprocess.run([sys.executable, "-B", str(SKILLS / battery / "score.py"),
                                         str(self.path)], capture_output=True, encoding="utf-8", timeout=20)
                self.assertEqual(result.returncode, 1, result)
                self.assertEqual(result.stderr, "")
                report = json.loads(result.stdout)
                self.assertIs(report["pass"], False)
                self.assertEqual({f.split(":", 1)[0] for f in report["failures"]},
                                 {rows[i]["id"] for i in silent})
        self.assertEqual(len(batteries), 21)
        self.assertEqual({key.split("/")[0] for key in batteries},
                         {path.parent.name for path in SKILLS.glob("*/SKILL.md")})

    def test_unhashable_identity_and_decision(self):
        for battery in sorted(REQUIRES_RESPONSES_FLAG | {"resolve/probe/evals/trigger-and-scope"}):
            rows = json.loads((SKILLS / battery / "examples/balanced.json").read_bytes())
            first = rows[0]
            field = "route" if "route" in first else "action"
            for key, failures in (
                ("id", ["response ids missing or duplicated", first["id"] + ": response missing"]),
                (field, [first["id"] + f": {field} must be a string"]),
            ):
                with self.subTest(battery=battery, key=key):
                    payload = json.dumps([{**first, key: []}, *rows[1:]])
                    self.check_report(battery, payload, field, rows[1:], failures)
            self.check_report(battery, "null", field, [], ["responses must be an array"])

    def test_nested_and_escaped_keys(self):
        battery = "health/evals/trigger-and-scope"
        rows = json.loads((SKILLS / battery / "examples/balanced.json").read_bytes())
        first = rows[0]
        error = [first["id"] + ": duplicate JSON field"]
        for label, key, value, repeated in (
            ("nested inside an array", "state", first["subjects"][0]["state"], '"state": "WARN"'),
            ("escaped", "action", first["action"], r'"\u0061ction": "no-fire"'),
        ):
            with self.subTest(case=label):
                original = json.dumps({key: value})[1:-1]
                payload = json.dumps(rows).replace(original, repeated + ", " + original, 1)
                self.check_report(battery, payload, "action", rows[1:], error)


if __name__ == "__main__":
    unittest.main()
