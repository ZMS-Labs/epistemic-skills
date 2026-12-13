import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from usage_context import load_usage_context, render, MAX_BODY_BYTES


class UsageDeliveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.entry = self.root / 'skills/epistemic/SKILL.md'
        self.entry.parent.mkdir(parents=True)
        self.body = '---\nname: epistemic\ndescription: Use the suite.\n---\n\n# Using Epistemic Skills\n\nUnicode: λ 中文 🧭; quotes " and slash \\ end\n'
        self.entry.write_bytes(self.body.encode('utf-8'))

    def tearDown(self):
        self.temp.cleanup()

    def emit(self, source='startup', harness='codex', **kwargs):
        return render(self.root, harness, {'hook_event_name':'SessionStart','source':source}, **kwargs)

    def test_unicode_json_roundtrip(self):
        result = json.loads(json.dumps(self.emit(), ensure_ascii=True))
        self.assertTrue(result['hookSpecificOutput']['additionalContext'].endswith(self.body))
        self.assertEqual(load_usage_context(self.root), self.body)

    def test_lifecycle_replays_preserve_body_after_context_loss(self):
        for harness, sources in [('codex', ['startup','resume','clear','compact']),
                                 ('claude', ['startup','resume','clear','compact','fork'])]:
            for source in sources:
                self.assertTrue(self.emit(source,harness)['hookSpecificOutput']['additionalContext'].endswith(self.body))
        with self.assertRaises(ValueError): self.emit('fork')
        with self.assertRaises(ValueError): render(self.root,'claude',{'hook_event_name':'PreToolUse','source':'startup'})

    def test_duplicates_have_same_fingerprint_and_bounded_identical_output(self):
        self.assertEqual(self.emit(), self.emit())
        digest = hashlib.sha256(self.body.encode()).hexdigest()
        self.assertIn('sha256='+digest, self.emit()['hookSpecificOutput']['additionalContext'])
        self.entry.write_bytes((self.body + 'A revised paragraph.').encode())
        with self.assertRaisesRegex(ValueError, 'fingerprint'): self.emit(expected_sha256=digest)

    def test_missing_empty_and_oversized_are_observable(self):
        self.entry.unlink()
        with self.assertRaises(FileNotFoundError): self.emit()
        self.entry.write_text('',encoding='utf-8')
        with self.assertRaises(ValueError): self.emit()
        self.entry.write_text('x'*(MAX_BODY_BYTES+1),encoding='utf-8')
        with self.assertRaises(ValueError): self.emit()

    def test_manifest_disagreement(self):
        for directory, version in [('.claude-plugin','6.0.0'),('.codex-plugin','7.0.0')]:
            path=self.root/directory/'plugin.json';path.parent.mkdir()
            path.write_text(json.dumps({'name':'epistemic-skills','version':version}),encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'versions disagree'):
            self.emit()

    def cli(self, harness, *, payload=None, pin=None):
        hook = self.root / 'hooks/usage_context.py'
        hook.parent.mkdir(exist_ok=True)
        shutil.copyfile(Path(__file__).with_name('usage_context.py'), hook)
        command = [sys.executable, str(hook), '--harness', harness]
        if pin is not None:
            command.extend(['--expected-sha256', pin])
        if payload is None:
            payload = '{"hook_event_name":"SessionStart","source":"resume"}'
        run = subprocess.run(command, input=payload, capture_output=True, text=True, timeout=10)
        self.assertEqual((run.returncode, run.stderr), (0, ''))
        return json.loads(run.stdout)

    def manifest(self, harness):
        path = self.root / f'.{harness}-plugin/plugin.json'
        path.parent.mkdir(exist_ok=True)
        path.write_text('{"name":"epistemic-skills","version":"8.0.0"}', encoding='utf-8')
        return path

    def assert_fallback(self, result):
        self.assertEqual(set(result), {'systemMessage', 'hookSpecificOutput'})
        self.assertIn('unavailable', result['systemMessage'])
        self.assertIn('unverified', result['systemMessage'])
        output = result['hookSpecificOutput']
        self.assertEqual(set(output), {'hookEventName', 'additionalContext'})
        self.assertEqual(output['hookEventName'], 'SessionStart')
        self.assertIn('skills/epistemic/SKILL.md', output['additionalContext'])
        self.assertNotIn('sha256=', output['additionalContext'])

    def test_cli_requires_selected_manifest_and_uses_optional_pin(self):
        for host in ('claude', 'codex'):
            self.assert_fallback(self.cli(host))
            self.manifest(host)
            self.assert_fallback(self.cli(host, pin=''))
            self.assert_fallback(self.cli(host, pin='0' * 64))
            digest = hashlib.sha256(self.entry.read_bytes()).hexdigest()
            output = self.cli(host, pin=digest)['hookSpecificOutput']['additionalContext']
            self.assertTrue(output.endswith(self.body))
            self.assertIn(digest, output)
            self.assertIn('unpinned', self.cli(host)['hookSpecificOutput']['additionalContext'])

    def test_wrong_identity_missing_text_or_incomplete_document(self):
        for host in ('claude', 'codex'):
            self.manifest(host)
            for bad in ('ordinary text', self.body.replace('name: epistemic', 'name: triage'),
                        self.body.replace('description:', 'name: other\ndescription:'),
                        self.body.replace('description: Use the suite.', 'description:'),
                        self.body.replace('description: Use', 'description: "Use'),
                        self.body.replace('name: epistemic', 'name:epistemic'),
                        self.body.split('# Using')[0], self.body.split('Unicode:')[0],
                        self.body.split('Unicode:')[0] + '## First section\n',
                        self.body.split('Unicode:')[0] + '<!-- unfinished -->\n',
                        self.body.replace('Using Epistemic Skills', 'Another method')):
                with self.subTest(host=host, bad=bad):
                    self.entry.write_bytes(bad.encode())
                    self.assert_fallback(self.cli(host))
            self.entry.unlink()
            self.assert_fallback(self.cli(host))
            self.entry.write_bytes(self.body.encode())

    def test_malformed_manifests_and_envelopes_are_nonblocking(self):
        nested = '[' * 1500 + ']' * 1500
        for host in ('claude', 'codex'):
            path = self.manifest(host)
            for bad in ('invalid', '[]', 'null', '{}', nested,
                        '{"name":"wrong","version":"8.0.0"}',
                        '{"name":"epistemic-skills","version":[]}',
                        '{"name":"epistemic-skills","version":" "}',
                        '{"name":"epistemic-skills","version":"8.0.0","other":NaN}',
                        '{"name":"epistemic-skills","version":"7.0.0","version":"8.0.0"}'):
                with self.subTest(host=host, manifest=bad[:70]):
                    path.write_text(bad, encoding='utf-8')
                    self.assert_fallback(self.cli(host))
            self.manifest(host)
            for bad in ('invalid', '[]', 'null', nested,
                        '{"hook_event_name":"SessionStart","source":[]}'):
                with self.subTest(host=host, payload=bad[:70]):
                    self.assert_fallback(self.cli(host, payload=bad))

    def test_manifest_free_fixtures_never_hide_a_broken_install(self):
        self.emit()
        self.manifest('claude')
        with self.assertRaises(FileNotFoundError):
            self.emit(harness='codex')
        self.manifest('codex')
        self.emit()
        (self.root / '.claude-plugin/plugin.json').unlink()
        self.assert_fallback(self.cli('codex'))

    def test_real_guide_and_line_endings_roundtrip(self):
        real = Path(__file__).resolve().parents[1]
        for host in ('claude', 'codex'):
            output = render(real, host, {'hook_event_name':'SessionStart', 'source':'startup'})
            original = (real / 'skills/epistemic/SKILL.md').read_bytes()
            self.assertTrue(output['hookSpecificOutput']['additionalContext'].encode().endswith(original))
        raw = self.body.replace('\n', '\r\n').encode()
        self.entry.write_bytes(raw)
        output = self.emit(expected_sha256=hashlib.sha256(raw).hexdigest())
        self.assertTrue(output['hookSpecificOutput']['additionalContext'].encode().endswith(raw))


if __name__ == '__main__':
    unittest.main()
