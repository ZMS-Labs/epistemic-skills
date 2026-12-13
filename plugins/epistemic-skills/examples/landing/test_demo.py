"""Exercise the catalog worker and the disposable invoice comparisons."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import demo
import readers


class InvoiceTest(unittest.TestCase):
    def test_readers_disagree_before_and_after_reopening(self):
        script = Path(demo.__file__).resolve().with_name("readers.py")
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, "-IB", str(script), "--json"], cwd=directory,
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(Path(directory).iterdir()), [])
        report = json.loads(result.stdout)
        good = {"table_info": False, "table_xinfo": True, "totals": [375, 500, 360]}
        self.assertEqual(report["before"], good)
        after = report["after"]
        self.assertEqual(set(after), {"unchanged", "removed", "snapshot", "fixed_price"})
        self.assertEqual(after["unchanged"], good)
        self.assertEqual(after["removed"],
                         {"table_info": False, "table_xinfo": False, "totals": [None] * 3})
        self.assertEqual(after["snapshot"],
                         {"table_info": True, "table_xinfo": True, "totals": [375] * 3})
        self.assertEqual(after["fixed_price"], {**good, "totals": [375, 500, 375]})

    def test_disposable_checks_rollback_even_on_error(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE line(quantity, unit_cents, total_cents)")
            db.execute("INSERT INTO line VALUES(3, 125, 375)")
            db.execute("""CREATE TRIGGER no_price BEFORE UPDATE OF unit_cents ON line
                          BEGIN SELECT RAISE(ABORT, 'blocked'); END""")
            db.commit()
            with self.assertRaisesRegex(sqlite3.IntegrityError, "blocked"):
                readers.observe(db)
            self.assertFalse(db.in_transaction)
            self.assertEqual(db.execute("SELECT * FROM line").fetchall(), [(3, 125, 375)])

    def test_missing_column_is_distinct_from_a_null_or_ignored_write(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE line(quantity, unit_cents, total_cents)")
            db.execute("INSERT INTO line VALUES(3, 125, NULL)")
            db.commit()
            with self.assertRaisesRegex(ValueError, "null total"):
                readers.observe(db)
            db.execute("UPDATE line SET total_cents = 375")
            db.execute("""CREATE TRIGGER no_change BEFORE UPDATE ON line
                          BEGIN SELECT RAISE(IGNORE); END""")
            db.commit()
            with self.assertRaisesRegex(ValueError, "inputs"):
                readers.observe(db)


class LandingTest(unittest.TestCase):
    def test_matching_display_can_hide_a_duplicate_delivery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "runtime.json"
            for deliveries in (["pear"], ["pear", "pear"], ["pear", "plum"]):
                with self.subTest(deliveries=deliveries):
                    path.write_text(json.dumps({"limit": 2, "stock": ["apple"]}), encoding="utf-8")
                    for item in deliveries:
                        state = json.loads(path.read_bytes())
                        state["stock"].append(item)
                        path.write_text(json.dumps(state), encoding="utf-8")
                    display = demo.probe(root)
                    self.assertEqual(display["items"], ["apple", "pear"])
                    self.assertEqual(demo.verdict(display, False), "LANDED")
                    stored = json.loads(path.read_bytes())["stock"]
                    self.assertEqual(stored, ["apple", *deliveries])
                    self.assertEqual(stored == display["items"], len(deliveries) == 1)

    def test_same_count_can_hide_either_change(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(Path(demo.__file__).resolve()), "--compare", "--json"],
                cwd=directory, capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            rows = json.loads(result.stdout)
            self.assertEqual(list(Path(directory).iterdir()), [])
        self.assertEqual(len(rows), 4)
        self.assertEqual({(r["setting_survived"], r["items_survived"]) for r in rows},
                         {(True, True), (True, False), (False, True), (False, False)})
        for row in rows:
            before, after = row["before"], row["after"]
            self.assertEqual(before["items"], ["apple", "pear"])
            self.assertEqual(before["limit"], 2)
            self.assertEqual((before["edition"], after["edition"]), ("current", "restored"))
            self.assertEqual(len(after["items"]), 2)
            self.assertEqual(row["items_survived"], after["items"] == ["apple", "pear"])
            self.assertEqual(row["setting_survived"], after["limit"] == 2)
            self.assertEqual(row["extra_stock"]["items"], (after["items"] + ["lime"])[:after["limit"]])

    def test_comparison_rejects_a_reused_or_constant_reply(self):
        original = demo.probe
        for fault in ("no-restart", "same-items", "same-limit"):
            def fake(root, restart=False):
                reply = original(root, restart and fault != "no-restart")
                if fault == "same-items":
                    reply["items"] = ["apple", "pear"]
                if fault == "same-limit":
                    reply["limit"] = 2
                return reply

            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                with patch.object(demo, "probe", fake), self.assertRaises(ValueError):
                    list(demo.compare(Path(tmp)))

    def test_comparison_rejects_a_reported_but_ignored_limit(self):
        original = demo.probe

        def fake(root, restart=False):
            result = original(root, restart)
            result["items"] = result["items"][:2]
            return result

        with tempfile.TemporaryDirectory() as tmp, patch.object(demo, "probe", fake):
            with self.assertRaisesRegex(ValueError, "extra stock"):
                list(demo.compare(Path(tmp)))

    def run_lesson(self, mode, answers=""):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(Path(demo.__file__).resolve()), mode],
                cwd=directory, text=True, input=answers, capture_output=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(Path(directory).iterdir()), [])
            return result.stdout

    def test_json_records_evidence_and_limits(self):
        rows = json.loads(self.run_lesson("--json"))["steps"]
        self.assertEqual([row["verdict"] for row in rows], [
            "UNVERIFIED", "UNVERIFIED", "LANDED", "REVERTED", "LANDED", "LANDED",
        ])
        self.assertIsNone(rows[0]["consumer"])
        self.assertEqual(rows[0]["edit"], {"draft.json": 2})
        self.assertEqual([len(row["consumer"]["items"]) for row in rows[1:]], [1, 2, 1, 2, 2])
        self.assertEqual(rows[1]["health"], "CRITICAL")
        self.assertEqual([row["availability"] for row in rows], ["UNKNOWN"] + ["OK"] * 5)
        self.assertEqual([row["health"] for row in rows], [
            "UNKNOWN", "CRITICAL", "OK", "CRITICAL", "OK", "OK",
        ])
        self.assertEqual(rows[2]["triage"], "CAUSE")
        self.assertEqual([row["persistence"] for row in rows], [
            "untested", "untested", "untested", "failed", "untested", "observed",
        ])

    def test_wrong_copy_never_changes_the_consumer(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            demo.configure(root, "runtime.json", 1)
            demo.configure(root, "draft.json", 2)
            self.assertEqual(demo.probe(root)["items"], ["apple"])
            demo.configure(root, "draft.json", 3)
            self.assertEqual(demo.probe(root)["items"], ["apple"])
            demo.configure(root, "runtime.json", 3)
            self.assertEqual(demo.probe(root)["items"], ["apple", "pear", "plum"])

    def test_missing_observation_does_not_establish_reversion(self):
        self.assertEqual(demo.verdict(None, previously_landed=True), "UNVERIFIED")

    def test_scope_compares_the_outputs_after_each_instruction(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            steps = demo.scope_lesson(root)
            waiting = next(steps)
            self.assertEqual(waiting["copy_results"], [["apple"], demo.WANTED, ["apple"]])
            self.assertTrue((root / "finding.txt").read_bytes())
            self.assertFalse((root / "summary.txt").exists())
            for name in ("defaults.json", "runtime.json"):
                self.assertEqual(json.loads((root / name).read_bytes()), {"limit": 1})
            released = next(steps)
            self.assertEqual((root / "summary.txt").read_bytes(), (root / "finding.txt").read_bytes())
            self.assertEqual(released["consumer"], waiting["consumer"])
            self.assertEqual(demo.probe(root)["items"], ["apple"])
            self.assertEqual(json.loads((root / "defaults.json").read_bytes()), {"limit": 1})
            repaired = next(steps)
            self.assertEqual(repaired["consumer"]["items"], demo.WANTED)
            self.assertEqual(demo.probe(root, restart=True)["items"], demo.WANTED)
            self.assertEqual(list(steps), [])

    def test_scope_rejects_false_diagnosis_early_edit_and_failed_restart(self):
        original = demo.probe
        for fault in ("copy", "early", "restart"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)

                def faulty(folder, restart=False):
                    if fault == "copy" and folder != root:
                        return original(root)
                    if fault == "early" and (root / "summary.txt").exists():
                        demo.configure(root, "defaults.json", 2)
                    return original(folder, restart and fault != "restart")

                with patch.object(demo, "probe", faulty), self.assertRaises(ValueError):
                    list(demo.scope_lesson(root))

    def test_scope_output_is_separate_from_repair_practice(self):
        text = self.run_lesson("--scope")
        self.assertIn("Summary on hold. Catalog serves apple.", text)
        self.assertIn("Summary written. Catalog serves apple.", text)
        self.assertIn("Summary written. Catalog serves apple, pear.", text)

    def test_count_alone_cannot_establish_the_requested_items(self):
        for items in (["apple", "plum"], ["pear", "pear"]):
            with self.subTest(items=items):
                reply = {"loaded": "runtime.json", "items": items}
                self.assertEqual(demo.verdict(reply, previously_landed=False), "UNVERIFIED")
                self.assertEqual(demo.verdict(reply, previously_landed=True), "REVERTED")

    def test_one_read_per_observation_and_no_stale_reuse_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(demo, "probe", wraps=demo.probe) as read:
                rows = list(demo.lesson(Path(directory)))
        self.assertEqual(read.call_count, 5)
        self.assertEqual([args[1] for args, _ in read.call_args_list],
                         [False, False, True, True, True])
        self.assertEqual((rows[3]["availability"], rows[3]["verdict"]), ("OK", "REVERTED"))

    def test_right_count_wrong_items_stops_the_lesson(self):
        original = demo.probe

        def wrong_product(root, restart):
            reply = original(root, restart)
            if len(reply["items"]) == 2:
                reply["items"][1] = "plum"
            return reply

        with tempfile.TemporaryDirectory() as directory, patch.object(demo, "probe", wrong_product):
            with self.assertRaisesRegex(ValueError, "Triage differed"):
                list(demo.lesson(Path(directory)))

    def test_broken_probe_and_always_green_worker_stop_the_lesson(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            worker = root / "broken_catalog.py"
            for items, error in [([], "incomplete"), (["apple", "pear"], "Health differed")]:
                reply = json.dumps({"loaded": "runtime.json", "items": items})
                worker.write_text(f"print({reply!r})", encoding="utf-8")
                with self.subTest(items=items), patch.object(demo, "CATALOG", worker):
                    with self.assertRaisesRegex(ValueError, error):
                        list(demo.lesson(root))

    def test_restart_without_a_repair_is_not_durable(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            demo.configure(root, "defaults.json", 1)
            demo.configure(root, "runtime.json", 2)
            self.assertEqual(demo.probe(root)["items"], ["apple", "pear"])
            self.assertEqual(demo.probe(root, restart=True)["items"], ["apple"])

    def test_practice_explains_wrong_answers(self):
        output = self.run_lesson("--practice", "landed\n" * 6)
        self.assertIn("UNVERIFIED", output)
        self.assertIn("REVERTED", output)
        self.assertIn("3/6", output)


if __name__ == "__main__":
    unittest.main()
