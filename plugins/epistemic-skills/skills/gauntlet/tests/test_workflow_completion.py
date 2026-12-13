"""Synthetic completion controls against the actual Workflow template; no agent trial."""
import json
import subprocess
import unittest
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/gauntlet-workflow.template.js'
NODE = r"""
const fs = require('fs');
let src = fs.readFileSync(process.argv[1], 'utf8').replace('export const meta', 'const meta');
const {scenario, findings, verdict, gate, generators} = JSON.parse(process.argv[2]);
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
const A = {dossierPath:'dossier',evidenceRoot:'evidence',subjectOneLine:'bounded synthetic review',
 axis:generators?'open':'fixed',docketMode:'manual-docket',independence:'synthetic',selectionPath:'selection.json',
 generators:(generators||[]).map((_,i)=>({persona:'generator'+i,cardText:'generator'})),
 hypotheses:['one'],panel:[{role:'adversary',persona:'one',cardText:'one'},
 {role:'constructive',persona:'two',cardText:'two'},{role:'metatextual',persona:'three',cardText:'three'}],
 gates:gate!==undefined?[{persona:'required',cardText:'gate fixture'}]:[],
 judgeCardText:'judge fixture'};
// Fix the assignment for this synthetic dossier before trying per-call overrides.
// test_prepared_roles.py exercises actual preparation from the recorded selector.
A.selectionSha256='a'.repeat(64);
const prepared = {axis:A.axis,selectionSha256:A.selectionSha256,panel:A.panel,
                  gates:A.gates,generators:A.generators,
                  judge:{persona:'pragmatic-judge',cardText:A.judgeCardText}};
if(scenario==='no-judge-card') delete prepared.judge.cardText;
src=src.replace('null /* SELECTED_ROLES */',()=>JSON.stringify(prepared));
if(scenario==='blank-judge-card') A.judgeCardText='  ';
if(scenario==='blank-judge-name') A.judgePersona='  ';
let calls=0, phases=[];
const agent=async (prompt,o)=>{
 phases.push(o.phase);
 if(o.phase==='Options') return generators[A.generators.findIndex(g=>o.label==='gen:'+g.persona)];
 if(o.phase==='Lenses') return {verdict:'review',hypothesis_supported:'one',findings:findings[calls++]||[]};
 if(o.phase==='Gate'){
   if(!o.schema.properties.result.enum.includes('INCOMPLETE')) throw Error('no incomplete response');
   if(!prompt.includes('gate fixture') || prompt.includes('judge fixture')) throw Error('wrong gate card');
   return gate;
 }
 if(!prompt.includes('judge fixture') || prompt.includes('gate fixture') ||
    !prompt.includes('pragmatic-judge')) throw Error('wrong judge card');
 if(gate && !prompt.includes(JSON.stringify(gate.result))) throw Error('missing gate result');
 return verdict;
};
const parallel=async (jobs)=>{if(scenario==='partial-panel' && calls===0) return [];
 return Promise.all(jobs.map(j=>j()));};
(async()=>{try{const result=await new AsyncFunction('args','phase','agent','parallel','log','budget',src)
 (A,()=>{},agent,parallel,()=>{},{spent:()=>32});console.log(JSON.stringify({result,phases}));}
 catch(e){console.log(JSON.stringify({error:e.message,phases}));}})();
"""


class CompletionTests(unittest.TestCase):
    def setUp(self):
        self.finding = dict(id='one:material', severity='P1', claim='Recovery may fail',
                            validation_kernel='Retain rollback', proposed_action='Test recovery',
                            evidence=[dict(tier='V', ref='plan:1')],
                            falsifier=dict(statement='Recovery succeeds', method='replay rollback',
                                           threshold='all rows restored', timeframe='before release'))
        self.ruling = dict(id='one:material', lens='one', priority='P1', ruling='OVERRULED',
                           status='resolved', validation_kernel='Retain rollback',
                           justification='The frozen replay restored all rows',
                           dissent_preserved='A larger dataset could expose a timeout')
        self.criterion = dict(condition='Demonstrate a complete rollback', owner='maintainer',
                              falsifier=dict(method='replay rollback', threshold='all rows restored',
                                             timeframe='before release'))

    def run_case(self, findings=(), **changes):
        case = dict(findings=findings, verdict=dict(verdict='GO', conflict_ledger=[],
                                                     decisions=[], next_action='continue'))
        for key in ('scenario', 'gate', 'generators'):
            if key in changes:
                case[key] = changes.pop(key)
        case['verdict'].update(changes)
        result = subprocess.run(['node', '-e', NODE, str(TEMPLATE), json.dumps(case)], capture_output=True,
                                encoding='utf-8', check=True, timeout=10)
        return json.loads(result.stdout)

    def assert_error(self, code, result):
        self.assertIn(code, result.get('error', ''), result)

    def test_complete_clean_control(self):
        self.assertEqual(self.run_case()['result']['verdict']['verdict'], 'GO')
        minor = dict(self.finding, severity='P3')
        self.assertEqual(self.run_case([[minor]], rulings=[])['result']['verdict']['verdict'], 'GO')

    def test_partial_panel_cannot_be_go(self):
        self.assert_error('INCOMPLETE-PANEL', self.run_case(scenario='partial-panel'))

    def test_judge_ready_before_any_calls(self):
        for scenario in ('no-judge-card', 'blank-judge-card', 'blank-judge-name'):
            with self.subTest(scenario=scenario):
                result = self.run_case(scenario=scenario)
                self.assert_error('INCOMPLETE-ADJUDICATION', result)
                self.assertEqual(result['phases'], [])
        result = self.run_case(gate=dict(gate='required', result='PASS'))
        self.assertEqual(result['result']['verdict']['verdict'], 'GO')
        self.assertEqual(result['phases'][-2:], ['Gate', 'Arbitrate'])

    def test_missing_gate_cannot_be_go(self):
        for gate in (None, dict(gate='other', result='PASS'), dict(gate='required', result='maybe'),
                     dict(gate='required', result='INCOMPLETE')):
            with self.subTest(gate=gate):
                result = self.run_case(gate=gate)
                self.assert_error('INCOMPLETE-GATE', result)
                self.assertNotIn('Arbitrate', result['phases'])

    def test_open_question_requires_the_status_quo_before_other_options(self):
        options = [
            dict(option=name, is_null_option=i == 0, assumptions=['Queue remains active'],
                 evidence_status='hypothesis', differentiators=policy, upside=benefit, risks=risk,
                 cheapest_discriminator_test='Replay peak queue load', kill_criterion='Backlog rises')
            for i, (name, policy, benefit, risk) in enumerate((
                ('Keep existing workers', 'Fixed cost', 'No rollout', 'Backlog at peak'),
                ('Add workers', 'Scale by demand', 'Lower delay', 'Higher cost'),
                ('Batch requests', 'Reduce work', 'Fewer calls', 'Longer waits'),
            ))
        ]
        full = dict(options=options)
        review = self.run_case(generators=[full])['result']
        self.assertEqual(review['optionSets'][0]['options'], options)
        for replies in ([], [None], [full, None], [full] * 3, [dict(options=options[1:])],
                        [dict(options=[dict(options[0], is_null_option=False), *options[1:]])],
                        [dict(options=[dict(options[0], upside=''), *options[1:]])]):
            with self.subTest(replies=replies):
                self.assert_error('INCOMPLETE-OPTIONS', self.run_case(generators=replies))

    def test_incomplete_material_finding_cannot_disappear(self):
        for change in (dict(falsifier={}), dict(falsifier=dict(self.finding['falsifier'], method=7)),
                       dict(evidence=[]), dict(evidence=[dict(tier='H', ref='speculation')]),
                       dict(evidence=[dict(tier='V', ref='missing line')]),
                       dict(evidence=[dict(tier='I', ref='unanchored')])):
            with self.subTest(change=change):
                self.assert_error('INCOMPLETE-MATERIAL', self.run_case(
                    [[dict(self.finding, **change)]], rulings=[self.ruling]))

    def test_complete_objection_must_be_answered_once(self):
        for change in ({}, dict(rulings=[]), dict(rulings=None), dict(rulings=[self.ruling]*2),
                       dict(rulings=[dict(self.ruling, id='other')])):
            with self.subTest(change=change):
                self.assert_error('INCOMPLETE-ADJUDICATION', self.run_case([[self.finding]], **change))
        self.assert_error('INCOMPLETE-ADJUDICATION', self.run_case(rulings=[self.ruling]))
        self.assert_error('INCOMPLETE-FINDING', self.run_case([[self.finding], [self.finding]],
                                                              rulings=[self.ruling]))
        self.assert_error('INCOMPLETE-FINDING', self.run_case([[dict(self.finding, severity='p1')]]))

    def test_justified_dismissal_retains_provenance_and_dissent(self):
        result = self.run_case([[self.finding]], rulings=[self.ruling])['result']
        self.assertEqual(result['verdict']['verdict'], 'GO')
        self.assertEqual(result['verdict']['rulings'], [self.ruling])
        self.assertEqual(result['reports'][0]['persona'], 'one')
        self.assertEqual(result['reports'][0]['report']['findings'], [self.finding])
        self.assertIn('Declaration checks only', result['source_limits'])

    def test_decision_cannot_relabel_the_original_finding(self):
        decision = dict(id=self.finding['id'], tier='P1', decision='Retain plan', acceptance='Replay passed')
        result = self.run_case([[self.finding]], rulings=[self.ruling], decisions=[decision])
        self.assertEqual(result['result']['verdict']['decisions'], [decision])
        for change in (dict(tier='P3'), dict(id='unknown')):
            self.assert_error('INCOMPLETE-ADJUDICATION', self.run_case(
                [[self.finding]], rulings=[self.ruling], decisions=[dict(decision, **change)]))

    def test_unjustified_or_mismatched_ruling(self):
        for change in (dict(lens='two'), dict(priority='P2'), dict(status='OPEN'),
                       dict(ruling='dismiss'), dict(justification='?'), dict(dissent_preserved=''),
                       dict(validation_kernel=None), dict(status='open')):
            with self.subTest(change=change):
                self.assert_error('INCOMPLETE-ADJUDICATION', self.run_case(
                    [[self.finding]], rulings=[dict(self.ruling, **change)]))

    def test_open_p1_precedes_p2_and_honors_conditions(self):
        p1 = dict(self.ruling, ruling='UPHELD', status='open', justification='Replay still required')
        p2 = dict(p1, id='two:other', lens='two', priority='P2', acceptance_criteria=[self.criterion])
        other = dict(self.finding, id=p2['id'], severity='P2')
        findings = [[self.finding], [other]]
        for rulings, expected in (([p1, p2], 'NO-GO'), ([self.ruling, p2], 'CONDITIONAL')):
            for verdict in ('GO', 'CONDITIONAL', 'NO-GO'):
                with self.subTest(expected=expected, verdict=verdict):
                    result = self.run_case(findings, rulings=rulings, verdict=verdict)
                    if verdict == expected:
                        self.assertEqual(result['result']['verdict']['rulings'], rulings)
                    else:
                        self.assert_error('VERDICT-MISMATCH', result)
        for criteria in ([], [dict(self.criterion, owner='')], [dict(self.criterion, falsifier={})]):
            self.assert_error('INCOMPLETE-ADJUDICATION', self.run_case(
                findings, rulings=[self.ruling, dict(p2, acceptance_criteria=criteria)], verdict='CONDITIONAL'))

    def test_gate_block_overrides_clean_review(self):
        gate = dict(gate='required', result='BLOCK')
        self.assert_error('GATE-CONFLICT', self.run_case(gate=gate))
        self.assertEqual(self.run_case(gate=gate, verdict='NO-GO')['result']['verdict']['verdict'], 'NO-GO')
        self.assert_error('VERDICT-MISMATCH', self.run_case(verdict='NO-GO'))


if __name__ == '__main__':
    unittest.main()
