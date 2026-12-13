"""Only synthetic reviews and authored replies. No external calls."""

from hashlib import sha256
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
verify = run_path(str(ROOT / "scripts/verify_run.py"))
script = ROOT / "scripts/consult_packet.py"


class ConsultTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "panel"
        self.files = self.folder / "consultation"
        self.packet = self.files / "packet.txt"
        self.reply = self.files / "reply.json"
        self.line = self.files / "adjudication.jsonl"
        self.record = self.folder / "run-record.json"

    def freeze(self, **selection):
        verify["current_control"](self.folder, **selection)
        review = verify["finalizer"]["build_record"](self.folder)
        self.record.write_text(json.dumps(review), encoding="utf-8")
        return review

    def call(self, action, *args, status=0):
        result = subprocess.run([sys.executable, "-IB", script, action, "--run-dir", self.folder, *args],
                                cwd=self.root, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, status, result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        return result

    def make_reply(self, *args):
        self.call("build", *args)
        stub = json.loads(self.reply.read_bytes())
        self.assertEqual(stub["external_model"], "")
        self.assertEqual(stub["request_id"], "")
        header = self.packet.read_text(encoding="utf-8").splitlines()[0]
        rid = header.split("request_id=")[1].removesuffix("]")
        self.assertRegex(rid, r"^GX-CONSULT-[0-9a-f]{16}$")
        return dict(stub, request_id=rid, external_model="synthetic reviewer",
                    reading="DISSENT", strongest_reason_verdict_wrong="Rehearsal missed the old consumer.",
                    confidence="low")

    def test_checked_record_and_one_opinion(self):
        review = self.freeze(depth="max")
        original = self.record.read_bytes()
        answer = self.make_reply()
        packet = self.packet.read_bytes()
        self.assertIn(review["conditions"][0]["condition"].encode(), packet)
        self.assertIn(review["verdict"].encode(), packet)
        self.reply.write_text(json.dumps(answer), encoding="utf-8")
        self.assertIn(b"ESCALATE-TO-SOVEREIGN", self.call("record").stdout)
        entry = self.line.read_bytes()
        stored = json.loads(entry)
        self.assertEqual(stored["packet_sha256"], sha256(packet).hexdigest())
        self.assertEqual(stored["run_id"], self.folder.name)
        self.assertEqual(stored["external_model"], answer["external_model"])
        self.assertEqual(stored["source"], "transcription")
        self.assertEqual(stored["context"], "dossier-and-conflicts")
        self.assertEqual(stored["request_id"], answer["request_id"])
        self.assertEqual(stored["disposition"], "ESCALATE-TO-SOVEREIGN")
        self.assertIn(b"ESCALATE-TO-SOVEREIGN", self.call("record").stdout)
        del answer["notes"]
        self.reply.write_text(json.dumps(answer, indent=4), encoding="utf-8")
        self.assertIn(b"Already recorded", self.call("record").stdout)
        self.reply.write_text(json.dumps(dict(answer, reading="CONCURRENCE")), encoding="utf-8")
        self.call("record", status=2)
        self.assertEqual(self.line.read_bytes(), entry)
        self.assertEqual(original, self.record.read_bytes())

    def test_stale_reply_after_revised_evidence(self):
        self.freeze(risk_classes=[" Irreversible "])
        old = self.make_reply()
        self.files.rename(self.root / "previous")
        with (self.folder / "dossier.md").open("a", encoding="utf-8") as stream:
            stream.write("The latest rollback took thirteen minutes.\n")
        self.call("build", status=2)
        self.assertFalse(self.files.exists())
        # Re-freeze for the control, retaining the same subject seed and displayed verdict.
        changed = verify["finalizer"]["build_record"](self.folder)
        self.record.write_text(json.dumps(changed), encoding="utf-8")
        current = self.make_reply()
        self.assertNotEqual(current["request_id"], old["request_id"])
        self.reply.write_text(json.dumps(old), encoding="utf-8")
        self.call("record", status=2)
        self.assertFalse(self.line.exists())

    def test_incomplete_or_outside_scope(self):
        self.call("build", status=2)
        self.freeze(depth="standard")
        self.call("build", status=2)
        self.assertFalse(self.files.exists())

    def test_dont_reuse_legacy_run_argument(self):
        self.freeze(depth="max")
        result = subprocess.run([sys.executable, "-IB", script, "build", "--run", self.folder],
                                cwd=self.root, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.files.exists())

    def test_interruption(self):
        self.freeze(depth="max")
        self.files.mkdir()
        self.packet.write_bytes(b"first fragment")
        self.call("build", status=2)
        self.call("record", status=2)
        self.assertEqual(self.packet.read_bytes(), b"first fragment")
        self.assertFalse(self.reply.exists())
        self.assertFalse(self.line.exists())
        self.files.rename(self.root / "preserved-fragment")
        answer = self.make_reply()
        self.call("record", status=2)
        self.reply.write_bytes(b'{"request_id":')
        self.call("record", status=2)
        self.assertFalse(self.line.exists())
        self.reply.write_text(json.dumps(answer), encoding="utf-8")
        self.line.write_bytes(b'{"reading":"DISS')
        self.call("record", status=2)
        self.assertEqual(self.line.read_bytes(), b'{"reading":"DISS')
        self.assertEqual(json.loads(self.reply.read_bytes()), answer)

    def test_missing_gate_and_changed_packet(self):
        self.freeze(depth="max")
        answer = self.make_reply()
        packet = self.packet.read_bytes()
        self.reply.write_text(json.dumps(answer), encoding="utf-8")
        self.packet.write_bytes(packet.replace(b"CONDITIONAL", b"GO"))
        self.call("record", status=2)
        self.call("build", status=2)
        self.assertNotEqual(self.packet.read_bytes(), packet)
        self.assertEqual(json.loads(self.reply.read_bytes()), answer)
        self.packet.write_bytes(packet)
        (self.folder / "gates/governance-lawyer.json").unlink()
        self.call("record", status=2)
        self.assertFalse(self.line.exists())

    def test_explicit_excerpt(self):
        self.freeze(depth="max")
        excerpt = self.root / "excerpt.md"
        excerpt.write_text("Only this approved excerpt about the old consumer.", encoding="utf-8")
        args = ("--context", excerpt)
        reply = dict(self.make_reply(*args), reading="CONCURRENCE")
        packet = self.packet.read_bytes()
        self.assertIn(b"Only this approved excerpt", packet)
        self.assertNotIn(b"gauntlet-dossier@1", packet)
        self.assertNotIn(b"Conflict #1", packet)
        self.reply.write_text(json.dumps(reply), encoding="utf-8")
        self.call("record", status=2)
        self.assertFalse(self.line.exists())
        # Presentation alone leaves the review unchanged.
        self.record.write_text(json.dumps(json.loads(self.record.read_bytes()), indent=2), encoding="utf-8")
        result = self.call("record", *args)
        self.assertIn(b"original exchange", result.stdout)
        entry = json.loads(self.line.read_bytes())
        self.assertEqual(entry["source"], "transcription")
        self.assertEqual(entry["context"], "operator-selected")
        self.assertEqual(entry["reading"], "CONCURRENCE")

    def test_invalid_transcription(self):
        self.freeze(depth="max")
        answer = self.make_reply()
        def reject(data):
            self.reply.write_text(json.dumps(data), encoding="utf-8")
            self.call("record", status=2)
            self.assertFalse(self.line.exists())
        reject([])
        reject(dict(answer, request_id="GX-CONSULT-0011223344556677"))
        reject(dict(answer, confidence="unknown"))
        for field in ("external_model", "request_id", "confidence", "reading",
                      "strongest_reason_verdict_wrong"):
            for value in (None, "", " ", "\u200b", 1, [], {}):
                reject(dict(answer, **{field: value}))
            reject({k: v for k, v in answer.items() if k != field})
        self.reply.write_text(json.dumps(answer).replace('"reading":', r'"rea\u0064ing":"CONCURRENCE","reading":'),
                              encoding="utf-8")
        self.call("record", status=2)
        self.assertFalse(self.line.exists())

    def test_private_screen_before_writing(self):
        self.freeze(depth="max")
        # Preserve the earlier synthetic screen control.
        marker = "AK" + "IA" + "1234567890" + "ABCD00"
        excerpt = self.root / "excerpt.md"
        excerpt.write_text(f"key {marker}", encoding="utf-8")
        result = self.call("build", "--context", excerpt, status=3)
        self.assertIn(b"secret-screen", result.stderr)
        self.assertNotIn(marker.encode(), result.stderr + result.stdout)
        self.assertFalse(self.files.exists())
        self.reply.write_text(json.dumps(dict(self.make_reply(), notes=marker)), encoding="utf-8")
        result = self.call("record", status=3)
        self.assertNotIn(marker.encode(), result.stderr + result.stdout)
        self.assertFalse(self.line.exists())


if __name__ == "__main__":
    unittest.main()
