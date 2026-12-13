"""Synthetic contract regressions; no rendered UAT or calibration claims."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import judge

ROOT = Path(__file__).resolve().parents[1]


def fixture():
    c = judge._contract('REQ-SAVE', 'critical', 1)
    c['schema_version'] = 'uat-contract@2'
    cc = c['criteria'][0]
    cc.update(expected_observation='New name remains after reload',
              disconfirming_observation='Old name returns after reload',
              required_oracles=['rendered-ui', 'persistence'])
    row = judge._vrow(cc['id'], 'PASS')
    row.update(expected_observation={'result': 'observed', 'evidence': ['after.png: new name']},
               disconfirming_observation={'result': 'not-observed', 'evidence': ['reload.png: new name']},
               oracle_observations=[{'oracle': o, 'result': 'satisfied', 'evidence': ['reload.png: new name']} for o in cc['required_oracles']])
    return c, row


class ObservationTests(unittest.TestCase):
    def gate(self, c, row, *, tier='smoke', actor_patch=None, omit_actor=False, repeat=False,
             planning_error=None, swap_verifiers=False, omit_verifier_id=False,
             workflow_mode='blinded', actor_error=False, mix_legacy=False):
        actors, verifiers = {}, {}
        for persona in judge.TIER_PERSONAS[tier]:
            cid = c['id'] + '--' + persona
            if not omit_actor:
                actor = judge._actor(cid)
                actor['steps'] = [{'n': 1, 'subgoal': 'Save', 'action': 'click Save',
                                   'precommit': {'target_visible_label': 'Save',
                                                 'expected_immediate': 'Saving',
                                                 'expected_stable': 'Saved'},
                                   'observed_after': 'New name visible'}]
                if persona == 'keyboard-only' and 'schema_version' in c:
                    actor['steps'][0].update(
                        action='Activate Save', input_modality='keyboard', keys=['Enter'],
                        focus_before='Save button', focus_after='Save button')
                actor.update(actor_patch or {})
                actors[cid] = actor
            verifiers[cid] = {'criteria': row if isinstance(row, list) else [row]}
            if 'schema_version' in c and not omit_verifier_id:
                verifiers[cid]['case_id'] = cid
        if swap_verifiers:
            first, second = verifiers
            verifiers[first], verifiers[second] = verifiers[second], verifiers[first]
        contracts = [c, c] if repeat else [c]
        if mix_legacy:
            contracts.append(judge._contract('OLD', 'low', 1))
        gate_args = (contracts, tier, 'synthetic', 'http://localhost', 'synthetic', actors, verifiers)
        # Execute the actual Workflow template with deterministic mocked role returns.
        # No model/browser call occurs; this proves embedded judge parity, not UAT.
        js = r"""
const fs = require('fs');
const f = JSON.parse(fs.readFileSync(0, 'utf8'));
const source = fs.readFileSync(f.path, 'utf8').replace('export const meta', 'const meta');
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
const run = new AsyncFunction('args', 'phase', 'log', 'agent', 'pipeline', source);
const agent = async (prompt, opts) => {
  if (f.mode !== 'blinded') throw Error('wrong mode reached compiler');
  if (opts.label === 'compile') {
    const contract = opts.schema.properties.contracts.items;
    if (!contract.required.includes('schema_version')) throw Error('compiler must require version');
    const cc = contract.properties.criteria.items;
    if (!cc.properties.artifact_key || !cc.properties.expected_artifact_sha256 ||
        !prompt.includes('expected_artifact_sha256')) throw Error('missing delivery contract');
    for (const field of ['expected_observation', 'disconfirming_observation']) {
      if (!cc.required.includes(field) || !cc.properties[field]) throw Error('compiler missing ' + field);
    }
    return {contracts: f.contracts};
  }
  if (f.reject) throw Error('invalid contract reached the actor');
  if (opts.label.startsWith('act:')) {
    const step = opts.schema.properties.steps.items;
    if (!step.properties.deliveries.items.required.includes('sha256') ||
        !prompt.includes('deliveries')) throw Error('missing capture evidence');
    if (opts.label.endsWith('--keyboard-only')) {
      for (const field of ['input_modality', 'keys', 'focus_before', 'focus_after']) {
        if (!opts.schema.properties.steps.items.properties[field] || !prompt.includes(field)) {
          throw Error('keyboard actor missing ' + field);
        }
      }
    }
    return f.actors[opts.label.slice(4)] || null;
  }
  const cid = opts.label.slice(7);
  if (f.actorError) throw Error('actor verdict reached verifier');
  const obs = opts.schema.properties.criteria.items.properties.oracle_observations.items;
  if (!obs.properties.oracle.enum.includes('artifact-content') || !obs.properties.artifact_sha256 ||
      !obs.properties.step || !prompt.includes('artifact_sha256')) throw Error('missing file content check');
  if (!opts.schema.required.includes('case_id') || !opts.schema.properties.case_id || !prompt.includes('saved JSON: ' + cid)) {
    throw Error('verifier must receive and return the planned case id');
  }
  return f.verifiers[cid];
};
const pipeline = async (cases, act, verify) => Promise.all(cases.map(async cs => {
  const r = await verify(await act(cs));
  // Simulate an orphan verifier result, as when only the actor file is lost.
  return !r.actorOut ? {...r, verify: f.verifiers[cs.case_id]} : r;
}));
run({verification_mode:f.mode,tier:f.tier,run_id:'synthetic',target_url:'http://localhost',commit_sha:'synthetic',evidence_dir:'synthetic',target_repo_dir:'synthetic',requirement_sources:[]}, ()=>{}, ()=>{}, agent, pipeline).then(g=>process.stdout.write(JSON.stringify(g))).catch(e=>{console.error(e);process.exit(1)});
"""
        result = subprocess.run(['node', '-e', js], input=json.dumps({
            'path': str(ROOT / 'references/workflow-template.mjs'), 'contracts': contracts, 'tier': tier,
            'reject': bool(planning_error), 'mode': workflow_mode, 'actorError': actor_error,
            'actors': actors, 'verifiers': verifiers}),
            capture_output=True, text=True, encoding='utf-8')
        if workflow_mode != 'blinded':
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('requires explicit blinded mode', result.stderr)
            return
        if actor_error:
            planning_error = 'actor output must withhold'
        if planning_error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(planning_error, result.stderr)
            with self.assertRaisesRegex(ValueError, planning_error):
                judge.judge(*gate_args)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        gate = judge.judge(*gate_args)
        embedded = json.loads(result.stdout)
        expected = judge.judge(*gate_args, verification_mode='blinded')
        self.assertEqual(embedded, expected)
        return gate

    def test_clean_observations_pass(self):
        c, row = fixture()
        self.assertEqual(self.gate(c, row)['release_decision'], 'PASS')

    def test_workflow_cannot_upgrade_a_direct_check(self):
        for mode in (None, 'direct', 'unknown'):
            self.gate(*fixture(), workflow_mode=mode)
        for key in ('success', 'verdict', 'confidence'):
            self.gate(*fixture(), actor_patch={key: 'PASS'}, actor_error=True)

    def test_duplicate_fields_cannot_erase_failures_when_replaying_json(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'verifier.json'
            path.write_text('{"criteria":[{"status":"FAIL_PRODUCT","status":"PASS"}]}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError, 'duplicate JSON field'):
                judge.read_record(path)

    def test_cli_preserves_initial_gate_and_other_outputs(self):
        c, row = fixture()
        key = c['id'] + '--returning-desktop'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            actor = root / 'cases' / key / 'actor-output.json'
            verifier = root / 'verifier' / (key + '.json')
            for file in (actor, verifier):
                file.parent.mkdir(parents=True)
            (root / 'contracts.json').write_text(json.dumps({'contracts': [c]}), encoding='utf-8')
            actor.write_text(json.dumps({'case_id': key, 'steps': [
                {'action': 'Save', 'observed_after': 'Saved'}]}), encoding='utf-8')

            def run(*extra):
                verifier.write_text(json.dumps({'case_id': key, 'criteria': [row]}), encoding='utf-8')
                return subprocess.run([
                    sys.executable, str(Path(judge.__file__).resolve()), '--contracts', 'contracts.json',
                    '--tier', 'smoke', '--run-id', 'example', '--commit-sha', 'test',
                    '--target', 'demo', '--evidence-dir', '.', *extra,
                ], cwd=root, capture_output=True, text=True, encoding='utf-8')

            row['disconfirming_observation']['result'] = 'observed'
            self.assertEqual(run().returncode, 0)
            gate = root / 'gate.json'
            before = gate.read_bytes()
            self.assertEqual(json.loads(before)['release_decision'], 'FAIL')
            row['disconfirming_observation']['result'] = 'not-observed'
            for args in [(), ('--output', 'gate.json')]:
                result = run(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn('exists', result.stderr)
                self.assertEqual(gate.read_bytes(), before)
            self.assertEqual(run('--output', 'replay.json').returncode, 0)
            replay = json.loads((root / 'replay.json').read_bytes())
            self.assertEqual(replay['release_decision'], 'PASS')
            self.assertEqual(json.loads(run('--output', '-').stdout), replay)
            self.assertEqual(gate.read_bytes(), before)

    def test_failed_write_leaves_no_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / 'gate.json'
            with self.assertRaises(UnicodeError):
                judge.write_gate(dest, 'incomplete\ud800')
            with patch.object(Path, 'hardlink_to', side_effect=OSError('hard links unavailable')):
                with self.assertRaisesRegex(OSError, 'hard links unavailable'):
                    judge.write_gate(dest, 'unpublished\n')
            self.assertEqual(list(dest.parent.iterdir()), [])
            judge.write_gate(dest, 'complete\n')
            self.assertEqual(dest.read_bytes(), b'complete\n')

    def test_missing_claim_or_unresolved_objection_blocks_pass(self):
        for field in ('user_goal', 'task_prompt', 'statement'):
            c, row = fixture()
            target = c if field in c else c['criteria'][0]
            target[field] = '  '
            self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')
        for patch in ({'evidence_for': []}, {'evidence_for': [' ']}, {'evidence_against': None},
                      {'evidence_against': ['Old name after reload']}, {'uncertainty': 'reload not checked'}):
            c, row = fixture()
            row.update(patch)
            gate = self.gate(c, row)
            self.assertEqual(gate['release_decision'], 'INCONCLUSIVE')
            row['disconfirming_observation']['result'] = 'observed'
            self.assertEqual(self.gate(c, row)['release_decision'], 'FAIL')

    def test_file_claim_needs_delivered_artifact_and_one_case_step(self):
        c, row = fixture()
        c.update(user_goal='Export paid orders', task_prompt='Download paid orders')
        c['criteria'][0].update(statement='CSV lists paid orders exactly once',
                                expected_observation='Orders 101 and 103 appear once each',
                                disconfirming_observation='Includes order 104',
                                required_oracles=['rendered-ui', 'artifact-content'])
        row.update(evidence_for=['paid.csv: orders 101 and 103'],
                   expected_observation=dict(result='observed', evidence=['paid.csv: 101 and 103']),
                   disconfirming_observation=dict(result='not-observed', evidence=['paid.csv: no 104']))
        ui = dict(oracle='rendered-ui', result='satisfied', evidence=['notice.png: Exported'])
        file = dict(oracle='artifact-content', result='satisfied', step=1,
                    evidence=['paid.csv: exactly the paid orders'], artifact_sha256='e7' * 32)
        step = dict(n=1, action='click Export', observed_after='Exported')
        receipt = dict(sha256=file['artifact_sha256'])
        steps = [dict(step, deliveries=[receipt])]

        def decision(obs, log=steps):
            row['oracle_observations'] = [ui, *obs]
            return self.gate(c, row, actor_patch={'steps': log})['release_decision']

        self.assertEqual(decision([file]), 'PASS')
        self.assertEqual(decision([]), 'INCONCLUSIVE')
        self.assertEqual(decision([file], steps * 2), 'INCONCLUSIVE')
        self.assertEqual(decision([file], [step]), 'INCONCLUSIVE')
        unlinked = dict(file, result='violated', evidence=['unmatched file: wrong region'])
        self.assertEqual(decision([unlinked], [step]), 'INCONCLUSIVE')
        ui['result'] = 'violated'
        self.assertEqual(decision([unlinked], [step]), 'FAIL')
        ui['result'] = 'satisfied'
        for receipts in ([], {}, None, [None], [receipt, receipt], [dict(sha256='af' * 32)],
                         [dict(sha256='bad')], [dict(receipt, key='  ')]):
            self.assertEqual(decision([file], [dict(step, deliveries=receipts)]), 'INCONCLUSIVE')
        self.assertEqual(decision([file], [dict(steps[0], input_modality='none')]), 'INCONCLUSIVE')
        for patch in ({'step': True}, {'step': 2}, {'artifact_sha256': 'bad'},
                      {'artifact_sha256': None}, {'oracle': 'business-state'}):
            self.assertEqual(decision([dict(file, **patch)]), 'INCONCLUSIVE')
        self.assertEqual(decision([dict(file, result='violated', evidence=['paid.csv: order 104'])]), 'FAIL')

        # A real digest for the wrong output or the wrong action is not a pass.
        first = dict(receipt, key='first')
        second = dict(receipt, key='second')
        pair = [dict(step, deliveries=[first]), dict(step, n=2, deliveries=[second])]
        self.assertEqual(decision([file], pair), 'INCONCLUSIVE')
        criterion = c['criteria'][0]
        criterion['artifact_key'] = 'second'
        current = dict(file, step=2)
        self.assertEqual(decision([current], pair), 'PASS')
        self.assertEqual(decision([file], pair), 'INCONCLUSIVE')
        self.assertEqual(decision([file], [dict(step, deliveries=[second, first])]), 'PASS')
        for other in (receipt, dict(receipt, key='second '), dict(receipt, key='first  step')):
            self.assertEqual(decision([file], [dict(step, deliveries=[second, other])]), 'INCONCLUSIVE')
        self.assertEqual(decision([current], [dict(pair[0], deliveries=[second]), pair[1]]),
                         'INCONCLUSIVE')
        for bad in (None, '', ' ', [], False, '\ufeff', '\x85', ' second'):
            criterion['artifact_key'] = bad
            self.assertEqual(decision([current], pair), 'INCONCLUSIVE')
        criterion.pop('artifact_key')
        criterion['expected_artifact_sha256'] = file['artifact_sha256']
        self.assertEqual(decision([file]), 'PASS')
        for bad in (None, 'invalid', 'af' * 31, 'af' * 32 + '\n', [], False):
            criterion['expected_artifact_sha256'] = bad
            self.assertEqual(decision([file]), 'INCONCLUSIVE')
        criterion['expected_artifact_sha256'] = 'af' * 32
        self.assertEqual(decision([file]), 'FAIL')
        self.assertEqual(decision([file], [step]), 'INCONCLUSIVE')
        self.assertEqual(decision([dict(file, evidence=[])]), 'INCONCLUSIVE')
        self.assertEqual(decision([dict(file, result='unknown')]), 'INCONCLUSIVE')
        # Keep step numbers exactly representable in both judges.
        criterion.pop('expected_artifact_sha256')
        for n in (1.5, 2**53):
            self.assertEqual(decision([dict(file, step=n)], [dict(steps[0], n=n)]), 'INCONCLUSIVE')

    def test_file_specification_requires_content_channel(self):
        for field, value in [('artifact_key', 'paid'), ('expected_artifact_sha256', 'a1' * 32)]:
            c, row = fixture()
            c['criteria'][0][field] = value
            self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_calibration_cannot_be_promoted_by_a_label(self):
        for value in (None, '', 'passing', 'calibrated:missing@2026-12-12'):
            with self.assertRaisesRegex(ValueError, 'uncalibrated'):
                judge.judge([], 'smoke', 'run', 'demo', 'abc', {}, {}, calibration_status=value)

    def test_keyboard_requires_observed_keys_and_focus_without_shortcuts(self):
        c, row = fixture()
        inspect = dict(n=1, subgoal='Find Save', action='Inspect toolbar', input_modality='none',
                       precommit=dict(target_visible_label='Toolbar', expected_immediate='Toolbar',
                                      expected_stable='Save button visible'),
                       observed_after='Save is visible')
        activate = dict(n=2, subgoal='Save', action='Activate Save', input_modality='keyboard',
                        precommit=dict(target_visible_label='Save', expected_immediate='Saving',
                                       expected_stable='Saved'),
                        keys=['Tab', 'Enter'], focus_before='Name field',
                        focus_after='Save button', observed_after='New name visible')
        for steps in ([inspect], [dict(activate, keys=[])], [dict(activate, keys=[' '])],
                      [dict(activate, keys='Enter')], [dict(activate, keys=[False])],
                      [dict(activate, focus_before='')], [dict(activate, focus_after=None)],
                      [inspect, dict(activate, observed_after='')], [dict(inspect, keys=['Tab']), activate],
                      [dict(inspect, action='click Save', input_modality='pointer'), activate],
                      [dict(inspect, input_modality='touch'), activate],
                      [dict(activate, action='click Save', input_modality='pointer')],
                      [{k: v for k, v in activate.items() if k != 'input_modality'}]):
            with self.subTest(steps=steps):
                gate = self.gate(c, row, tier='standard', actor_patch={'steps': steps})
                self.assertEqual(gate['release_decision'], 'INCONCLUSIVE')
                self.assertEqual(gate['cases'][0]['status'], 'PASS')
                self.assertIn('keyboard', gate['cases'][1]['evidence_problems'][0])
        valid = self.gate(c, row, tier='standard', actor_patch={'steps': [inspect, activate]})
        self.assertEqual(valid['release_decision'], 'PASS')

    def test_keyboard_gap_preserves_cited_failure_and_legacy_replay(self):
        c, row = fixture()
        steps = [dict(n=1, subgoal='Save', action='click Save', input_modality='pointer',
                      precommit=dict(target_visible_label='Save', expected_immediate='Saving',
                                     expected_stable='Saved'),
                      observed_after='Old name')]
        row['disconfirming_observation']['result'] = 'observed'
        gate = self.gate(c, row, tier='standard', actor_patch={'steps': steps})
        self.assertEqual(gate['cases'][1]['status'], 'FAIL_PRODUCT')
        del c['schema_version']
        legacy = self.gate(c, row, tier='standard', actor_patch={'steps': steps})
        self.assertEqual(legacy['release_decision'], 'PASS')

    def test_orphan_verifier_cannot_pass(self):
        c, row = fixture()
        cid = c['id'] + '--returning-desktop'
        with tempfile.TemporaryDirectory() as root:
            gate = judge._run_fixture(root, 'orphan', [c], 'smoke',
                                      {cid: {'case_id': cid, 'criteria': [row]}}, {cid: None})
        self.assertEqual(gate['cases'], self.gate(c, row, omit_actor=True)['cases'])
        self.assertEqual(gate['cases'][0]['status'], 'FAIL_TEST_HARNESS')
        self.assertEqual(gate['release_decision'], 'INCONCLUSIVE')

    def test_actor_must_bind_to_case_and_show_an_observation(self):
        c, row = fixture()
        for patch in ({'case_id': 'other'}, {'steps': []}, {'steps': [{}]}):
            with self.subTest(patch=patch):
                gate = self.gate(c, row, actor_patch=patch)
                self.assertEqual(gate['release_decision'], 'INCONCLUSIVE')
                self.assertTrue(gate['cases'][0]['evidence_problems'])

    def test_verifier_must_bind_to_planned_persona(self):
        c, row = fixture()
        for options in ({'swap_verifiers': True}, {'omit_verifier_id': True}):
            with self.subTest(options=options):
                gate = self.gate(c, row, tier='standard', **options)
                self.assertEqual(gate['release_decision'], 'INCONCLUSIVE')
                for case in gate['cases']:
                    self.assertEqual(case['status'], 'FAIL_TEST_HARNESS')
                    self.assertIn('missing or mismatched verifier case id', case['evidence_problems'])

    def test_missing_or_duplicate_criterion_cannot_pass(self):
        for duplicate in (False, True):
            with self.subTest(duplicate=duplicate):
                c, row = fixture()
                c['criteria'] *= 2 if duplicate else 0
                gate = self.gate(c, row if duplicate else [])
                self.assertEqual(gate['release_decision'], 'INCONCLUSIVE')

    def test_extra_verifier_row_cannot_pass(self):
        c, row = fixture()
        for extra in (row, dict(row, criterion_id='unrelated')):
            with self.subTest(extra=extra['criterion_id']):
                self.assertEqual(self.gate(c, [row, extra])['release_decision'], 'INCONCLUSIVE')

    def test_duplicate_with_contrary_evidence_still_fails(self):
        c, row = fixture()
        contrary = dict(row, disconfirming_observation={'result': 'observed', 'evidence': ['reload.png: old name']})
        self.assertEqual(self.gate(c, [row, contrary])['release_decision'], 'FAIL')

    def test_duplicate_contract_id_stops_before_execution(self):
        self.gate(*fixture(), repeat=True, planning_error='unique contract ids')

    def test_no_legacy_bypass_in_a_versioned_run(self):
        self.gate(*fixture(), mix_legacy=True, planning_error='replay legacy contracts separately')

    def test_invalid_criticality_stops_before_filtering_or_execution(self):
        c, row = fixture()
        c['criticality'] = 'Critical'
        c['criteria'][0]['required_oracles'] = ['rendered-ui']
        row['oracle_observations'].pop()
        for tier in ('smoke', 'standard'):
            with self.subTest(tier=tier):
                self.gate(c, row, tier=tier, planning_error='invalid contract criticality')

    def test_identical_preregistered_observations_are_inconclusive(self):
        c, row = fixture()
        criterion = c['criteria'][0]
        for text in (criterion['expected_observation'], '  New name  remains\nafter reload '):
            with self.subTest(text=text):
                criterion['disconfirming_observation'] = text
                self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_judges_agree_on_blank_evidence_and_spacing(self):
        for blank in ('\ufeff', '\x85', '\x1c', '\u202f'):
            c, row = fixture()
            row['evidence_for'] = [blank]
            self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')
            c, row = fixture()
            c['criteria'][0]['disconfirming_observation'] = 'New' + blank + 'name remains after reload'
            self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_additional_oracle_cannot_contradict_required_evidence(self):
        c, row = fixture()
        extra = {'oracle': 'business-state', 'result': 'violated', 'evidence': ['record: old name']}
        row['oracle_observations'].append(extra)
        gate = self.gate(c, row)
        self.assertEqual(gate['release_decision'], 'INCONCLUSIVE')
        self.assertIn('business-state', str(gate['cases'][0]['criteria'][0]['evidence_against']))
        extra.update(result='satisfied', evidence=['record: new name'])
        self.assertEqual(self.gate(c, row)['release_decision'], 'PASS')
        extra.update(result='violated', evidence=[])
        self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')
        row['oracle_observations'][0]['result'] = 'violated'
        self.assertEqual(self.gate(c, row)['release_decision'], 'FAIL')

    def test_legacy_replay_preserves_unenforced_observations(self):
        c, row = fixture()
        del c['schema_version']
        c['criteria'][0]['disconfirming_observation'] = c['criteria'][0]['expected_observation']
        row['oracle_observations'].append(
            {'oracle': 'business-state', 'result': 'violated', 'evidence': ['record: old name']})
        gate = self.gate(c, row)
        self.assertEqual(gate['release_decision'], 'PASS')
        self.assertEqual(gate['contract_versions'], ['legacy-unversioned'])

    def test_critical_channel_minimum_is_enforced(self):
        for channels in (['rendered-ui'], ['persistence'], ['rendered-ui', 'made-up'],
                         ['rendered-ui', 'rendered-ui'], ['rendered-ui', 'persistence', 'persistence']):
            with self.subTest(channels=channels):
                c, row = fixture()
                c['criteria'][0]['required_oracles'] = channels
                row['oracle_observations'] = [
                    dict(row['oracle_observations'][0], oracle=name) for name in dict.fromkeys(channels)
                ]
                self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_release_covers_mobile_even_for_low_priority(self):
        c, row = fixture()
        c['criticality'] = 'low'
        mobile = c['id'] + '--novice-mobile'
        self.assertEqual(self.gate(c, row, tier='standard')['coverage_omitted'], [mobile])
        gate = self.gate(c, row, tier='release')
        self.assertEqual([case['case_id'] for case in gate['cases']],
                         [c['id'] + '--' + p for p in judge.TIER_PERSONAS['release']])
        self.assertEqual(gate['release_decision'], 'PASS')
        del c['schema_version']
        legacy = self.gate(c, row, tier='release')
        self.assertEqual(len(legacy['cases']), 2)
        self.assertEqual(legacy['contract_versions'], ['legacy-unversioned'])

    def test_success_display_failed_persistence(self):
        c, row = fixture()
        row['oracle_observations'][1].update(result='violated', evidence=['reload.png: old name returned'])
        self.assertEqual(self.gate(c, row)['release_decision'], 'FAIL')

    def test_missing_disconfirmation_observation(self):
        c, row = fixture()
        del row['disconfirming_observation']
        self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_missing_compiler_disconfirmation(self):
        c, row = fixture()
        del c['criteria'][0]['disconfirming_observation']
        self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_observed_disconfirmation_fails(self):
        c, row = fixture()
        row['disconfirming_observation']['result'] = 'observed'
        self.assertEqual(self.gate(c, row)['release_decision'], 'FAIL')

    def test_missing_oracle_and_uncited_observation(self):
        for field in ['oracle_observations', 'expected_observation']:
            c, row = fixture()
            if field == 'oracle_observations':
                row[field].pop()
            else:
                row[field]['evidence'] = []
            self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_unknown_version_does_not_use_legacy_pass(self):
        c, row = fixture()
        c['schema_version'] = 'uat-contract@999'
        self.assertEqual(self.gate(c, row)['release_decision'], 'INCONCLUSIVE')

    def test_legacy_recompute_is_explicit(self):
        c, row = fixture()
        del c['schema_version']
        gate = self.gate(c, judge._vrow(row['criterion_id'], 'PASS'))
        self.assertEqual(gate['release_decision'], 'PASS')
        self.assertEqual(gate['contract_versions'], ['legacy-unversioned'])
        self.assertTrue(any('historical' in s for s in gate['known_limitations']))

    def test_direct_is_not_blinded(self):
        c, row = fixture()
        self.assertEqual(self.gate(c, row)['verification_mode'], 'direct')

    def test_routine_copy_only_remains_bounded(self):
        result = subprocess.run(['python', str(ROOT / 'evals/triage/tests/run_tests.py')], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('This path creates no `run_id`', skill)
        self.assertIn('bounded preview/test', skill)


if __name__ == '__main__':
    unittest.main()
