"""Synthetic records only. Exercise the CLI on fresh copies and temporary files."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
EXAMPLE = (ROOT / "runs" / "ledger.example.jsonl").read_text(encoding="utf-8").strip()


def row(**changes):
    # Represent the shape of an ordinary record without using any actual run.
    record = json.loads(EXAMPLE)
    del record["example"]
    return dict(record, run_dir="q", subject="q", eligible=True, dossier_sha256="1" * 64) | changes


class Ledger(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def call(self, script, *args, code=0):
        proc = subprocess.run([sys.executable, "-IBS", SCRIPTS / script, *args],
                              capture_output=True, text=True, cwd=self.work, timeout=15)
        self.assertEqual(proc.returncode, code, proc.stderr)
        self.assertNotIn("Traceback", proc.stderr)
        self.assertNotIn("private-marker", proc.stderr)
        return proc

    def stats(self, *lines, code=0):
        path = self.work / "input"
        raw = b"".join((s if isinstance(s, bytes) else
                        (s if isinstance(s, str) else json.dumps(s)).encode()) + b"\n" for s in lines)
        path.write_bytes(raw)
        proc = self.call("lens_stats.py", "--ledger", path, "--json", code=code)
        self.assertEqual(path.read_bytes(), raw)
        if code:
            self.assertIn("line", proc.stderr)
        return json.loads(proc.stdout)

    def test_example_needs_no_flag(self):
        target = self.work / "renamed"
        shutil.copytree(ROOT / "examples" / "example-run", target)
        old = (target / "run-record.json").read_bytes()
        out = self.work / "projection"
        self.call("finalize_run.py", "--run-dir", target, "--ledger-out", out)
        line = json.loads(out.read_bytes())
        self.assertIs(line.get("example"), True)
        self.assertIs(line["eligible"], False)
        self.assertEqual(self.stats(line)["runs"], 0)
        out.write_bytes(b"existing ledger\n")
        self.call("finalize_run.py", "--run-dir", target, "--ledger-out", out, code=1)
        self.assertEqual(out.read_bytes(), b"existing ledger\n")
        self.assertEqual(json.loads((target / "run-record.json").read_bytes()),
                         dict(json.loads(old), run_id="renamed"))

    def test_synthetic_source_survives_projection(self):
        # Change the dossier and remove other indicators to isolate each signal.
        target = self.work / "example-run"
        runpy.run_path(str(SCRIPTS / "verify_run.py"))["current_control"](target)
        dossier = target / "dossier.md"
        dossier.write_bytes(dossier.read_bytes() + b"\n")
        arb = target / "arbitration.md"
        summary = target / "GAUNTLET-SUMMARY.md"
        mode = summary.read_text(encoding="utf-8")
        seats = target / "prompts" / "seats.json"
        people = json.loads(seats.read_bytes())
        binding = target / "prompts" / "role-binding.json"
        base = json.loads(binding.read_bytes())
        original = arb.read_text(encoding="utf-8")
        for source in ("rulings", "seats", "binding", "mode", "flag", "ordinary", "malformed"):
            with self.subTest(source=source):
                arb.write_text(original.replace('"synthetic": true', '"synthetic": ' + json.dumps(
                    "false" if source == "malformed" else source == "rulings")), encoding="utf-8")
                summary.write_text(mode if source == "mode" else mode.replace(
                    "binding:** synthetic", "binding:** native"), encoding="utf-8")
                seats.write_text(json.dumps(dict(people, synthetic=source == "seats")), encoding="utf-8")
                binding.write_text(json.dumps(dict(base, synthetic=source == "binding")), encoding="utf-8")
                args = ["--run-dir", target, "--ledger-line"]
                if source == "flag":
                    args.append("--example")
                if source == "malformed":
                    self.call("finalize_run.py", *args, code=1)
                    continue
                line = json.loads(self.call("finalize_run.py", *args).stdout.splitlines()[-1])
                if source == "ordinary":
                    self.assertNotIn("example", line)
                    self.assertIs(line["eligible"], True)
                    self.assertEqual(self.stats(line)["runs"], 1)
                else:
                    self.assertIs(line.get("example"), True)
                    self.assertIs(line["eligible"], False)

    def test_old_projection_and_legacy(self):
        old = dict(json.loads(EXAMPLE), eligible=True, run_dir="renamed")
        del old["example"]
        legacy = dict(ts="t", subject="q", depth="quick", eligible=False,
                      lenses=[dict(id="retained", upheld_unique=0)])
        data = self.stats(EXAMPLE, old, legacy, legacy)
        self.assertEqual(data["runs"], 2)
        self.assertEqual(data["lenses"]["retained"]["eligible_runs"], 0)
        self.assertEqual(data["excluded"], {"examples": 2})

    def test_changed_inputs_cannot_supply_counts_for_an_older_record(self):
        target = self.work / "review"
        check = runpy.run_path(str(SCRIPTS / "verify_run.py"))
        check["current_control"](target)
        build = check["finalizer"]
        record = build["build_record"](target)
        for name in ("arbitration.md", "prompts/selection.json", "prompts/role-binding.json"):
            with self.subTest(name=name):
                path = target / name
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                with self.assertRaises(build["FinalizeError"]):
                    build["build_ledger_line"](record, target, build["load_registry_entries"]())
                path.write_bytes(original)

    def test_identity_and_conflict(self):
        original = row()
        same = dict(reversed(list(original.items())))
        other = row(dossier_sha256="2" * 64)
        separate = row(run_dir="second")
        data = self.stats(original, other, same, separate)
        self.assertEqual(data["runs"], 3)
        self.assertEqual(data["excluded"], {"duplicates": 1})
        marked = row(example=True, eligible=False)
        for pair in ((original, row(verdict="GO")), (row(verdict="GO"), original),
                     (marked, original), (original, marked)):
            data = self.stats(*pair, other, same, code=1)
            self.assertEqual(data["runs"], 1)
            self.assertEqual(data["excluded"], {"conflicts": 3})
            self.assertEqual(data["lenses"], self.stats(other)["lenses"])

    def test_torn_or_malformed_lines(self):
        valid = row()
        lens = valid["lenses"][0]
        encoded = json.dumps(row(run_dir="private-marker"))
        bad = [
            EXAMPLE[:-1] + r', "\u0065xample": false}', encoded[:-1] + ', "eligible": true}',
            encoded.replace('"id":', r'"\u0069d":"x", "id":', 1),
            encoded[:-1] + ', "other":NaN}', b'{"missing":', b"\xff", None, 3,
            row(eligible="false"), row(eligible=1), row(depth="quick"), row(example=0),
            row(schema="unknown"), row(run_dir=" "), row(dossier_sha256=""),
            row(lenses=[lens, lens]), row(lenses=[]), row(lenses=[None]), row(lenses=[dict(lens, id=[])]),
            row(lenses=[dict(lens,overruled=2)]), row(lenses=[dict(lens,lifecycle={})]),
        ]
        for value in (False, "1", -1, 0.5, [], None, 10 ** 500):
            bad.append(row(lenses=[lens, dict(valid["lenses"][1], upheld_unique=value)]))
        data = self.stats(*bad, valid, code=1)
        self.assertEqual(data["runs"], 1)
        self.assertEqual(data["excluded"], {"invalid": len(bad)})
        self.assertEqual(data["lenses"], self.stats(valid)["lenses"])

    def test_split_does_not_need_an_outcome_count(self):
        split = dict(row()["lenses"][0], overruled=0)
        data = self.stats(row(lenses=[split]))
        self.assertEqual(data["lenses"][split["id"]]["unique_yield_per_run"], 0)

    def test_empty_report_and_unavailable_file(self):
        self.assertEqual(self.stats(), dict(runs=0, lenses={}, excluded={}))
        path = self.work / "unavailable"
        result = self.call("lens_stats.py", "--ledger", path, "--json", code=1)
        self.assertFalse(result.stdout)
        self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
