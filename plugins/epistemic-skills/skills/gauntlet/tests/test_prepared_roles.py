"""Execute the local selector and prepared Workflow with deterministic role replies."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'scripts'
TEMPLATE = ROOT / 'assets/gauntlet-workflow.template.js'
SUBJECT = dict(subject="Restore the reading room catalogue", axis="fixed", depth="quick",
               domains=["operations"], risk_classes=["irreversible"], operator_values_in_dossier=True)
JUDGE = 'pragmatic-judge'
ALT = 'bayesian-adjudicator'
GATE = 'red-lines-arbitrator'

NODE = r"""
const fs = require('fs')
const src = fs.readFileSync(process.argv[1],'utf8').replace('export const meta', 'const meta')
const run = new (Object.getPrototypeOf(async function(){}).constructor)(
  'args','phase','agent','parallel','log','budget',src)
const calls=[]
const reply = async (prompt,{phase,label,agentType})=>{
  calls.push({prompt,phase,label,agentType})
  if(phase==='Options') return {options:['keep','reduce','replace'].map((option,i)=>({
    option, is_null_option:i===0, assumptions:['available workers'], evidence_status:'hypothesis',
    differentiators:option, upside:'availability', risks:'delay', cheapest_discriminator_test:'local replay',
    kill_criterion:'misses recovery deadline'
  }))}
  if(phase==='Lenses') return {findings:[],verdict:'checked',hypothesis_supported:'one'}
  if(phase==='Gate') return {gate:label.slice(5),result:'PASS',findings:['gate observation']}
  if(phase==='Arbitrate') return {verdict:'GO',conflict_ledger:[],decisions:[],next_action:'report'}
  throw Error('unexpected phase')
}
run(fs.readFileSync(0,'utf8'),()=>{},reply,jobs=>Promise.all(jobs.map(j=>j())),()=>{},{spent:()=>0})
  .then(result=>console.log(JSON.stringify({calls,result})))
  .catch(e=>console.log(JSON.stringify({calls,error:e.message})))
"""


class PreparedRoles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.record = self.work / "selection.json"
        self.workflow = self.work / "run.js"
        self.packet = self.work / "packet.md"
        self.packet.write_text("Synthetic reports and gate results.", encoding="utf-8")
        self.select()

    def cli(self, name, *args, code=0):
        r = subprocess.run([sys.executable, '-I', '-B', SCRIPTS / name, *args], cwd=self.work,
                           capture_output=True, encoding='utf-8', timeout=15)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        self.assertNotIn('Traceback', r.stderr)
        if code:
            self.assertIn("prepare_workflow.py: error:" if name == "prepare_workflow.py" else
                          "materialize-role:", r.stderr)
        return r.stdout if code == 0 else r.stderr

    def select(self, **changes):
        subject = self.work / 'subject.json'
        subject.write_text(json.dumps(SUBJECT | changes), encoding='utf-8')
        self.cli('select_lenses.py', '--subject', subject, '--out', self.record)
        self.data = json.loads(self.record.read_bytes())
        self.digest = sha256(self.record.read_bytes()).hexdigest()

    def prepare(self, **kwargs):
        return self.cli('prepare_workflow.py', '--selection', self.record, '--out', self.workflow, **kwargs)

    def observe(self, template=None, **changes):
        args = dict(dossierPath='frozen.md', evidenceRoot='evidence', subjectOneLine=SUBJECT['subject'],
                    selectionPath='selection.json', selectionSha256=self.digest, hypotheses=['one'],
                    docketMode='manual-docket', independence='synthetic')
        out = subprocess.check_output(['node', '-e', NODE, template or self.workflow], cwd=self.work,
                                      input=json.dumps(args | changes), encoding='utf-8', timeout=15)
        return json.loads(out)

    def card(self, key):
        return self.cli('render_roster.py', '--lens', key).strip()

    def test_both_judges_and_ordered_gate(self):
        for eligible, judge in ((False, JUDGE), (True, ALT)):
            self.select(defensible_priors=eligible)
            self.workflow = self.work / (judge + '.js')
            self.assertIn(self.digest, self.prepare())
            code = self.workflow.read_text(encoding='utf-8')
            self.assertNotIn(SUBJECT["subject"], code)
            self.assertNotIn(self.card('sovereign-ruler'), code)
            result = self.observe()
            self.assertEqual(result['result']['verdict']['verdict'], 'GO')
            self.assertEqual(result['result']['selectionSha256'], self.digest)
            self.assertEqual(result['result']['judgePersona'], judge)
            calls = result['calls']
            self.assertEqual([c['phase'] for c in calls], ['Lenses']*3 + ['Gate','Arbitrate'])
            names = [x['id'] for x in self.data['selection']['evaluators']] + [GATE,judge]
            for i, lens in enumerate(names):
                card = self.card(lens)
                self.assertEqual([c['prompt'].count(card) for c in calls],
                                 [int(j==i) for j in range(5)])
            self.assertIn("gate observation", calls[-1]['prompt'])
            self.assertEqual(sha256(self.record.read_bytes()).hexdigest(), self.digest)

    def test_conflict_before_first_call(self):
        self.prepare()
        for inputs in ({'template':TEMPLATE}, {'selectionSha256':None}, {'axis':'open'},
                       {'judgePersona':ALT, 'judgeCardText':self.card(ALT)}, {'panel':[]},
                       {'gates':[]}, {'generators':[{}]}, {'judgeCardText':self.card(GATE)},
                       {'judgeCardText':self.card(JUDGE).splitlines()[0]+'\nWrong instructions'}):
            with self.subTest(fields=list(inputs)):
                result = self.observe(**inputs)
                self.assertEqual(result['calls'], [])
                self.assertIn('INCOMPLETE-', result['error'])
        self.select(defensible_priors=True)
        self.assertIn('INCOMPLETE-SELECTION', self.observe()['error'])

    def test_preparation_checks_existing_bytes_and_paired_selection(self):
        receipt = json.loads(self.prepare())
        check = ['prepare_workflow.py','--selection', self.record, '--check', self.workflow]
        self.assertEqual(receipt, dict(selectionPath=str(self.record), selectionSha256=self.digest))
        self.assertEqual(json.loads(self.cli(*check)), receipt)
        initial = self.workflow.read_bytes()
        self.workflow.write_bytes(initial + b"\n")
        self.assertIn("WORKFLOW-MISMATCH", self.cli(*check, code=2))
        self.workflow.write_bytes(initial)
        self.select(defensible_priors=True)
        self.assertIn("WORKFLOW-MISMATCH", self.cli(*check, code=2))
        self.assertEqual(self.workflow.read_bytes(), initial)

    def test_open_review_keeps_generators_and_gates_outside_the_panel(self):
        self.select(axis="open", depth="deep", domains=["synthesis"])
        self.prepare()
        observed = self.observe()
        selected = self.data['selection']
        phases = [row['phase'] for row in observed['calls']]
        self.assertEqual(phases, ['Options']*2 + ['Lenses']*5 + ['Gate']*2 + ['Arbitrate'])
        self.assertEqual([o['persona'] for o in observed['result']['optionSets']], selected['generators'])
        self.assertEqual([g['gate'] for g in observed['result']['gates']], selected['gates'])
        self.assertEqual([r['persona'] for r in observed['result']['reports']],
                         [r['id'] for r in selected['evaluators']])
        self.assertTrue(all(c['agentType']=='gauntlet-generator' for c in observed['calls'][:2]))
        self.assertTrue(all(c['agentType']=='gauntlet-arbitrator' for c in observed['calls'][-3:]))

    def test_missing_inputs_stop_before_option_generation(self):
        self.select(axis="open", depth="deep", domains=["synthesis"])
        self.prepare()
        for key in ("dossierPath", "subjectOneLine", "evidenceRoot", "hypotheses"):
            with self.subTest(missing=key):
                result = self.observe(**{key:None})
                self.assertIn('INCOMPLETE-SUBJECT', result['error'])
                self.assertEqual(result['calls'], [])

    def test_bad_replay_never_writes_workflow(self):
        for key, path, change in [
            ('judge', 'selection', ALT), ('registry_sha256', 'replay', '0'*64),
            ('selected_ids', 'replay', []), ('gates', 'selection', []),
        ]:
            altered = json.loads(json.dumps(self.data))
            altered[path][key] = change
            self.record.write_text(json.dumps(altered), encoding='utf-8')
            self.prepare(code=2)
            self.assertFalse(self.workflow.exists())
        self.record.write_text('{"selection":{},'+json.dumps(self.data)[1:], encoding='utf-8')
        self.prepare(code=2)
        self.assertFalse(self.workflow.exists())

    def test_reused_output_stays_intact(self):
        self.workflow.write_bytes(b'earlier run')
        self.prepare(code=2)
        self.assertEqual(self.workflow.read_bytes(), b'earlier run')

    def test_materialized_selection(self):
        output = self.work / 'binding.json'
        args = ['--role','gauntlet-arbitrator','--selection',self.record,'--dossier',self.packet,
                '--out',output]
        for lens in (JUDGE, GATE):
            self.cli('materialize_role.py', *args, *(['--lens',lens] if lens==GATE else []))
            record = json.loads(output.read_bytes())
            self.assertEqual(record['selection_sha256'], self.digest)
            self.assertEqual(record['persona_id'], lens)
            self.assertEqual(record['prompt'].count(self.card(lens)), 1)
            self.assertEqual(record['persona_sha256'], sha256(self.card(lens).encode()).hexdigest())
            output.unlink()
        self.cli('materialize_role.py', *args, '--lens', ALT, code=2)
        self.cli('materialize_role.py', *args, '--persona', self.packet, code=2)
        self.assertFalse(output.exists())


if __name__=='__main__':
    unittest.main()
