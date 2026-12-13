#!/usr/bin/env python3
"""
judge.py — canonical deterministic judge for evidence-locked UAT.

This is THE judge. `references/workflow-template.mjs` (the Claude Code reference
orchestration) embeds a line-for-line equivalent copy of this aggregation for the
Workflow tool; the copy is verified against this script by `test_observations.py`
fixtures. Any harness runs this script identically — no LLM role is involved in
the gate decision.

Inputs (all committed artifacts of a run's evidence directory):
    --contracts      contracts as JSON (the compiler's structured return; JSON is
                     valid YAML, so a JSON-form contracts.yaml parses directly —
                     convert hand-written YAML with any YAML tool first)
    --tier           smoke | standard | release
    --run-id         uat-<YYYYMMDD-HHMMSS>-<slug>
    --target         base URL under test
    --commit-sha     target repo commit SHA under test
    --evidence-dir   run evidence dir holding cases/<case-id>/actor-output.json
                     and verifier/<case-id>.json

Output: gate.json conforming to references/schemas.md, including the honesty
fields (known_limitations, coverage_omitted) and target_commit_sha. Default
output path is <evidence-dir>/gate.json. File outputs must be new. Use --output -
for stdout or a separate destination for a recomputation.

    python scripts/judge.py --self-test

Exit codes:
    0  gate computed (regardless of decision) / self-test passed
    1  self-test failed
    2  invalid invocation, missing inputs or unable to save a new gate
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

VERDICTS = ['PASS', 'FAIL_PRODUCT', 'INCONCLUSIVE', 'FAIL_TEST_HARNESS',
            'BLOCKED_ENVIRONMENT', 'FLAKY', 'NOT_RUN']
ORACLES = ['rendered-ui', 'accessibility-semantic', 'business-state', 'network',
           'invariant', 'persistence', 'metamorphic', 'artifact-content']

# Worst-first severity order for case status (FAIL_PRODUCT short-circuits first).
SEVERITY = ['FAIL_PRODUCT', 'FAIL_TEST_HARNESS', 'BLOCKED_ENVIRONMENT',
            'FLAKY', 'INCONCLUSIVE', 'NOT_RUN']

TIER_PERSONAS = {
    'smoke': ['returning-desktop'],
    'standard': ['returning-desktop', 'keyboard-only'],
    'release': ['returning-desktop', 'keyboard-only', 'novice-mobile'],
}

# Constant at Level 1 — emitted by the judge, never added procedurally, so a
# forgetful orchestrator cannot produce a clean-looking gate.json (fail-closed).
KNOWN_LIMITATIONS = [
    'Level 1: no pairwise coverage',
    'model/provider diversity is not established by the judge',
    'a11y = keyboard-path procedural only',
    'Level 1: checks reported evidence and digest agreement. Cannot authenticate captures or judge semantic accuracy',
    'feedback visible <~3s is below the harness\'s reliable detection threshold — '
    'ephemeral confirmations yield INCONCLUSIVE/predicted usability risk, not PASS',
]

CALIBRATION_UNCALIBRATED = 'uncalibrated'


def text(value):
    """Normalize whitespace for presence and comparison, never alter a citation."""
    # Include the byte order mark to match the Workflow's whitespace set.
    return ' '.join(value.replace('\ufeff', ' ').split()) if isinstance(value, str) else ''


def planned_cases(contracts, tier):
    """The contract x persona case matrix for a tier (mirrors the .mjs exactly)."""
    if any('schema_version' in c for c in contracts):
        if not all('schema_version' in c for c in contracts):
            raise ValueError('replay legacy contracts separately')
        ids = [c.get('id') for c in contracts]
        if not all(map(text, ids)) or len(set(ids)) != len(ids):
            raise ValueError('versioned packets require nonempty, unique contract ids')
    cases = []
    for contract in contracts:
        if ('schema_version' in contract and
                contract.get('criticality') not in ('critical', 'high', 'medium', 'low')):
            raise ValueError('invalid contract criticality')
        if tier == 'smoke' and contract['criticality'] not in ('critical', 'high'):
            continue
        for persona in TIER_PERSONAS[tier]:
            # Preserve the original matrix only when replaying legacy packets.
            if ('schema_version' not in contract and persona == 'novice-mobile'
                    and contract['criticality'] == 'low'):
                continue
            cases.append({
                'case_id': contract['id'] + '--' + persona,
                'contract': contract,
                'persona': persona,
            })
    return cases


def coverage_omitted(contracts, tier):
    """Case ids in the full (release-tier) matrix that this tier does not run."""
    planned = {c['case_id'] for c in planned_cases(contracts, tier)}
    return [c['case_id'] for c in planned_cases(contracts, 'release')
            if c['case_id'] not in planned]


CONTRACT_VERSION = 'uat-contract@2'


def digest_valid(value):
    return isinstance(value, str) and re.fullmatch('[a-f0-9]{64}', value) is not None


def artifact_linked(obs, steps, criterion):
    """Match one declared capture to its action. Never open a reported path."""
    number = obs.get('step')
    if (type(number) not in (int, float) or not 1 <= number <= 2**53 - 1
            or int(number) != number):
        return False
    matches = [s for s in steps if isinstance(s, dict)
               and type(s.get('n')) in (int, float) and s['n'] == number]
    if len(matches) != 1 or matches[0].get('input_modality') == 'none':
        return False
    if not all(text(matches[0].get(k)) for k in ('action', 'observed_after')):
        return False
    key = criterion.get('artifact_key')
    if 'artifact_key' in criterion and (not key or text(key) != key):
        return False
    found = []
    for step in steps:
        if not isinstance(step, dict) or not isinstance(step.get('deliveries', []), list):
            return False
        for item in step.get('deliveries', []):
            if not isinstance(item, dict) or not digest_valid(item.get('sha256')):
                return False
            label = item.get('key')
            if (key is not None or 'key' in item) and (not label or text(label) != label):
                return False
            if key is None or label == key:
                found.append(step is matches[0] and item['sha256'] == obs.get('artifact_sha256'))
    return found == [True]


def observation_verdict(contract, criterion, row, steps=()):
    """Interpret preregistered observations; a cited contrary outcome beats PASS.

    This checks structured evidence interpretation, not image truth or blinding.
    Unversioned packets retain historical aggregation and are labeled at the gate.
    """
    version = contract.get('schema_version')
    if 'schema_version' not in contract:
        return row
    problems = []
    failed = False
    if version != CONTRACT_VERSION:
        problems.append('unsupported contract version')
    else:
        for source, field in ((contract, 'user_goal'), (contract, 'task_prompt'), (criterion, 'statement'),
                              (criterion, 'expected_observation'), (criterion, 'disconfirming_observation')):
            if not text(source.get(field)):
                problems.append('missing preregistered ' + field)
        if not problems and (text(criterion['expected_observation']) ==
                             text(criterion['disconfirming_observation'])):
            problems.append('identical expected and disconfirming observations')

        def cited(obs):
            return (isinstance(obs, dict) and isinstance(obs.get('evidence'), list)
                    and bool(obs['evidence'])
                    and all(map(text, obs['evidence'])))
        if not cited({'evidence': row.get('evidence_for')}):
            problems.append('missing supporting evidence')
        if row.get('status') == 'PASS':
            if row.get('evidence_against') != []:
                problems.append('PASS requires an empty evidence_against array')
            if row.get('uncertainty') is not None:
                problems.append('unresolved uncertainty')
        for field, passing in (('expected_observation', 'observed'),
                               ('disconfirming_observation', 'not-observed')):
            obs = row.get(field)
            if not cited(obs) or obs.get('result') not in ('observed', 'not-observed'):
                problems.append('missing/uncertain cited ' + field)
            elif obs['result'] != passing:
                failed = True
                problems.append('contrary ' + field + ': ' + '; '.join(obs['evidence']))
        observations = row.get('oracle_observations')
        if not isinstance(observations, list):
            observations = []
        required = criterion.get('required_oracles')
        if not isinstance(required, list):
            required = []
        channels = [name for name in required if name in ORACLES]
        if not required:
            problems.append('missing required oracle channels')
        elif len(set(channels)) != len(required):
            problems.append('unknown or duplicate required oracle')
        if contract['criticality'] == 'critical' and (
                'rendered-ui' not in channels or len(set(channels)) < 2):
            problems.append('critical criterion needs rendered-ui and a distinct nonvisual oracle')
        if ('artifact_key' in criterion or 'expected_artifact_sha256' in criterion) and (
                'artifact-content' not in channels):
            problems.append('file requirement needs artifact-content')
        expected = criterion.get('expected_artifact_sha256')
        if 'expected_artifact_sha256' in criterion and not digest_valid(expected):
            problems.append('invalid expected_artifact_sha256')
        violations = set()
        # An extra channel cannot establish a new failure criterion after the
        # run, but contrary evidence from it must prevent a clean pass.
        for obs in observations:
            name = obs.get('oracle') if isinstance(obs, dict) else None
            if name not in ORACLES:
                problems.append('unknown observed oracle')
            elif name == 'artifact-content' and not artifact_linked(obs, steps, criterion):
                problems.append('artifact-content needs one matching delivery at the cited step')
            elif name not in channels and (not cited(obs) or obs.get('result') != 'satisfied'):
                problems.append('contrary or uncertain additional oracle: ' + name)
            elif name in channels and cited(obs):
                if obs.get('result') == 'violated':
                    violations.add(name)
                if (name == 'artifact-content' and digest_valid(expected)
                        and obs.get('result') in ('satisfied', 'violated')
                        and obs['artifact_sha256'] != expected):
                    failed = True
                    problems.append('delivered bytes differ from preregistered digest')
        for oracle in channels:
            matches = [o for o in observations if isinstance(o, dict) and o.get('oracle') == oracle]
            if oracle in violations:
                failed = True
                problems.append('required oracle violated: ' + oracle)
            if len(matches) != 1 or not cited(matches[0]) or matches[0].get('result') not in ('satisfied', 'violated'):
                problems.append('missing/uncertain cited oracle: ' + oracle)
    status = row.get('status')
    if failed:
        status = 'FAIL_PRODUCT'
    elif problems and status == 'PASS':
        status = 'INCONCLUSIVE'
    if status not in VERDICTS:
        status = 'INCONCLUSIVE'
        problems.append('invalid verifier status')
    against = row.get('evidence_against', [])
    return {**row, 'status': status,
            'evidence_against': (against if isinstance(against, list) else [against]) + problems}


def case_evidence_problems(cs, actor, verifier, criteria, rows):
    """Check evidence identity before pairing. A completed flag is never a verdict."""
    problems = []
    if not isinstance(verifier, dict) or verifier.get('case_id') != cs['case_id']:
        problems.append('missing or mismatched verifier case id')
    if not isinstance(actor, dict) or actor.get('case_id') != cs['case_id']:
        problems.append('missing actor output or case id mismatch')
    else:
        steps = actor.get('steps')
        if not isinstance(steps, list) or not any(
                isinstance(step, dict) and text(step.get('action')) and text(step.get('observed_after'))
                for step in steps):
            problems.append('missing actor action and observation')
    if not isinstance(criteria, list) or not criteria or not all(
            isinstance(cc, dict) and text(cc.get('id')) for cc in criteria):
        problems.append('missing contract criteria or ids')
    elif len({cc['id'] for cc in criteria}) != len(criteria):
        problems.append('duplicate contract criterion id')
    if not isinstance(rows, list) or not all(
            isinstance(row, dict) and text(row.get('criterion_id')) for row in rows):
        problems.append('missing verifier rows or ids')
    return problems


def keyboard_gap(steps):
    """Require a recorded key path without treating passive inspection as input."""
    used_keys = False
    for i, step in enumerate(steps, 1):
        if not isinstance(step, dict) or not text(step.get('action')) or not text(step.get('observed_after')):
            return f'keyboard step {i}: missing action or observed result'
        modality = step.get('input_modality')
        keys = step.get('keys', [])
        if modality == 'none' and keys == []:
            continue
        if modality != 'keyboard':
            return f'keyboard step {i}: missing or incompatible input modality'
        if not isinstance(keys, list) or not keys or not all(text(k) for k in keys):
            return f'keyboard step {i}: missing key sequence'
        if not text(step.get('focus_before')) or not text(step.get('focus_after')):
            return f'keyboard step {i}: missing focus observations'
        used_keys = True
    return None if used_keys else 'keyboard case: no key input recorded'


def judge_case(cs, actor_out, verify):
    """One case verdict. Ported line-for-line from workflow-template.mjs."""
    if verify is None:
        return {
            'case_id': cs['case_id'],
            'criticality': cs['contract']['criticality'],
            'status': 'FAIL_TEST_HARNESS' if actor_out is not None else 'NOT_RUN',
            'criteria': [],
        }

    # C1: criterion-completeness. Every contract criterion must receive a verdict.
    contract_criteria = cs['contract'].get('criteria')
    verifier_rows = verify.get('criteria') if isinstance(verify, dict) else None
    versioned = 'schema_version' in cs['contract']
    if versioned:
        if isinstance(actor_out, dict) and any(k in actor_out for k in ('verdict', 'success', 'confidence')):
            raise ValueError('actor output must withhold verdict, success and confidence')
        problems = case_evidence_problems(cs, actor_out, verify, contract_criteria, verifier_rows)
        if problems:
            return {
                'case_id': cs['case_id'], 'criticality': cs['contract']['criticality'],
                'status': 'FAIL_TEST_HARNESS', 'criteria': [], 'evidence_problems': problems,
            }
    steps = actor_out['steps'] if versioned else ()
    used_verifier_idx = set()
    matched_contract_ids = set()
    completed = []

    # Exact-id pass.
    for cc in contract_criteria:
        idx = next((ri for ri, row in enumerate(verifier_rows)
                    if row['criterion_id'] == cc['id'] and ri not in used_verifier_idx), -1)
        if idx != -1:
            used_verifier_idx.add(idx)
            matched_contract_ids.add(cc['id'])
            completed.append(observation_verdict(cs['contract'], cc, verifier_rows[idx], steps))

    # Positional single-orphan pairing pass (tolerates verifier id-drift/shortening).
    unmatched_contract = [cc for cc in contract_criteria if cc['id'] not in matched_contract_ids]
    unmatched_verifier_idx = [ri for ri in range(len(verifier_rows)) if ri not in used_verifier_idx]
    if not versioned and len(unmatched_contract) == 1 and len(unmatched_verifier_idx) == 1:
        cc = unmatched_contract[0]
        ri = unmatched_verifier_idx[0]
        row = verifier_rows[ri]
        used_verifier_idx.add(ri)
        matched_contract_ids.add(cc['id'])
        completed.append({
            **row,
            'evidence_against': list(row.get('evidence_against') or []) + [
                'criterion id mismatch (' + row['criterion_id'] + ' vs contract ' + cc['id'] +
                '), matched positionally as the single remaining orphan pair'],
        })

    # Remaining contract criteria with no verdict at all.
    for cc in contract_criteria:
        if cc['id'] in matched_contract_ids:
            continue
        completed.append({
            'criterion_id': cc['id'],
            'status': 'INCONCLUSIVE',
            'evidence_for': [],
            'evidence_against': ['verifier returned no verdict for this contract criterion (completeness check)'],
            'uncertainty': 'missing verdict',
        })

    # Preserve extra rows. A duplicate must not hide a cited contradiction.
    for ri, row in enumerate(verifier_rows):
        if ri in used_verifier_idx:
            continue
        reason = 'criterion_id does not match the contract (unknown id)'
        if versioned:
            duplicate = next((cc for cc in contract_criteria if cc['id'] == row['criterion_id']), None)
            if duplicate:
                row = observation_verdict(cs['contract'], duplicate, row, steps)
                reason = 'duplicate verifier criterion id'
            if row.get('status') not in SEVERITY:
                row = {**row, 'status': 'INCONCLUSIVE'}
        completed.append({
            **row,
            'evidence_against': list(row.get('evidence_against') or []) + [reason],
        })

    status = 'PASS'
    for sev in SEVERITY:
        if any(c['status'] == sev for c in completed):
            status = sev
            break
    case = {
        'case_id': cs['case_id'],
        'criticality': cs['contract']['criticality'],
        'status': status,
        'criteria': completed,
        'provisional': bool(cs['contract'].get('provisional')),
    }
    if versioned and cs['persona'] == 'keyboard-only':
        gap = keyboard_gap(actor_out['steps'])
        if gap:
            case['evidence_problems'] = [gap]
            if status == 'PASS':
                case['status'] = 'INCONCLUSIVE'
    return case


def judge(contracts, tier, run_id, target, commit_sha, actor_outputs, verifier_outputs,
          calibration_status=CALIBRATION_UNCALIBRATED, verification_mode='direct'):
    """Aggregate all case verdicts into the gate object (deterministic, no LLM)."""
    if verification_mode not in ('direct', 'blinded'):
        raise ValueError('verification_mode must be direct or blinded')
    if calibration_status != CALIBRATION_UNCALIBRATED:
        raise ValueError('this judge is uncalibrated. A label cannot establish calibration')
    versions = sorted({c.get('schema_version', 'legacy-unversioned') for c in contracts})
    limitations = list(KNOWN_LIMITATIONS)
    if 'legacy-unversioned' in versions:
        limitations.append('historical unversioned contracts: observations were not enforced; not v2 acceptance')
    if verification_mode == 'direct':
        limitations.append('direct check: no actor/verifier blinding claimed')
    cases = planned_cases(contracts, tier)
    case_verdicts = [
        judge_case(cs, actor_outputs.get(cs['case_id']), verifier_outputs.get(cs['case_id']))
        for cs in cases
    ]
    any_critical_fail = any(
        v['status'] == 'FAIL_PRODUCT' and v['criticality'] in ('critical', 'high')
        for v in case_verdicts)
    all_pass = len(case_verdicts) > 0 and all(v['status'] == 'PASS' for v in case_verdicts)
    return {
        'release_decision': 'FAIL' if any_critical_fail else 'PASS' if all_pass else 'INCONCLUSIVE',
        'run_id': run_id,
        'tier': tier,
        'calibration_status': calibration_status,
        'target': target,
        'target_commit_sha': commit_sha,
        'cases': case_verdicts,
        'coverage_omitted': coverage_omitted(contracts, tier),
        'known_limitations': limitations,
        'contract_versions': versions,
        'verification_mode': verification_mode,
    }


def read_record(path):
    """Repeated JSON fields can erase contrary evidence before the judge sees it."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'{path.name}: duplicate JSON field {key!r}')
            result[key] = value
        return result
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def load_evidence(evidence_dir, contracts, tier):
    """Read committed actor/verifier outputs keyed by planned case_id."""
    evidence_dir = Path(evidence_dir)
    actor_outputs, verifier_outputs = {}, {}
    for cs in planned_cases(contracts, tier):
        actor_path = evidence_dir / 'cases' / cs['case_id'] / 'actor-output.json'
        verifier_path = evidence_dir / 'verifier' / (cs['case_id'] + '.json')
        if actor_path.is_file():
            actor_outputs[cs['case_id']] = read_record(actor_path)
        if verifier_path.is_file():
            verifier_outputs[cs['case_id']] = read_record(verifier_path)
    return actor_outputs, verifier_outputs


# --------------------------------------------------------------------------
# Self-test: fixture runs demonstrating the aggregation semantics, including
# the INCONCLUSIVE synthesis paths and id-drift single-orphan positional
# matching. These are the same semantics the .mjs embedded copy implements.
# --------------------------------------------------------------------------

def _contract(cid, criticality, criteria, provisional=False):
    return {
        'id': cid,
        'user_goal': 'goal for ' + cid,
        'criticality': criticality,
        'provisional': provisional,
        'preconditions': [],
        'task_prompt': 'do the thing',
        'criteria': [
            {'id': cid + '-C' + str(i + 1), 'statement': 'must be true',
             'required_oracles': ['rendered-ui'], 'invariants': [], 'timeout_ms': 5000}
            for i in range(criteria)
        ],
        'prohibited_side_effects': [],
        'ambiguity_notes': [],
    }


def _vrow(criterion_id, status):
    return {'criterion_id': criterion_id, 'status': status,
            'evidence_for': ['shot.png: shows it'], 'evidence_against': [],
            'uncertainty': None}


def _actor(case_id):
    return {'case_id': case_id, 'completed': True,
            'stop_reason': 'task actions finished', 'knowledge_ledger': [], 'steps': []}


def _run_fixture(root, name, contracts, tier, verifier_by_case, actor_by_case=None):
    """Write a fixture evidence dir, run the file-based judge path, return the gate."""
    evidence_dir = Path(root) / name
    case_ids = [cs['case_id'] for cs in planned_cases(contracts, tier)]
    for cid in case_ids:
        actor = (actor_by_case or {}).get(cid, _actor(cid))
        if actor is not None:
            adir = evidence_dir / 'cases' / cid
            adir.mkdir(parents=True, exist_ok=True)
            (adir / 'actor-output.json').write_text(json.dumps(actor), encoding='utf-8')
        verify = verifier_by_case.get(cid)
        if verify is not None:
            vdir = evidence_dir / 'verifier'
            vdir.mkdir(parents=True, exist_ok=True)
            (vdir / (cid + '.json')).write_text(json.dumps(verify), encoding='utf-8')
    actor_outputs, verifier_outputs = load_evidence(evidence_dir, contracts, tier)
    return judge(contracts, tier, 'uat-20260722-000000-' + name, 'http://localhost:3000',
                 'deadbeef' * 5, actor_outputs, verifier_outputs)


def self_test():
    failures = []

    def check(label, cond, detail=''):
        if cond:
            print('ok   ' + label)
        else:
            failures.append(label)
            print('FAIL ' + label + (' — ' + detail if detail else ''))

    with tempfile.TemporaryDirectory() as root:
        # F1: clean PASS — one critical contract, one criterion, smoke tier.
        c = [_contract('REQ-A-001', 'critical', 1)]
        case = 'REQ-A-001--returning-desktop'
        gate = _run_fixture(root, 'pass', c, 'smoke', {case: {'criteria': [_vrow('REQ-A-001-C1', 'PASS')]}})
        check('F1 release_decision PASS', gate['release_decision'] == 'PASS', json.dumps(gate, indent=2))
        check('F1 case PASS', gate['cases'][0]['status'] == 'PASS')
        check('F1 commit sha pinned', gate['target_commit_sha'] == 'deadbeef' * 5)
        check('F1 coverage_omitted lists non-smoke personas',
              gate['coverage_omitted'] == ['REQ-A-001--keyboard-only', 'REQ-A-001--novice-mobile'],
              json.dumps(gate['coverage_omitted']))
        check('F1 known_limitations emitted by judge', gate['known_limitations'][:len(KNOWN_LIMITATIONS)] == KNOWN_LIMITATIONS)

        # F2: FAIL_PRODUCT on a high contract -> gate FAIL, even with a second PASS criterion.
        c = [_contract('REQ-B-001', 'high', 2)]
        case = 'REQ-B-001--returning-desktop'
        gate = _run_fixture(root, 'fail', c, 'smoke',
                            {case: {'criteria': [_vrow('REQ-B-001-C1', 'FAIL_PRODUCT'),
                                                 _vrow('REQ-B-001-C2', 'PASS')]}})
        check('F2 case FAIL_PRODUCT', gate['cases'][0]['status'] == 'FAIL_PRODUCT')
        check('F2 release_decision FAIL', gate['release_decision'] == 'FAIL')

        # F3: missing verdict for a contract criterion -> synthesized INCONCLUSIVE row.
        c = [_contract('REQ-C-001', 'critical', 2)]
        case = 'REQ-C-001--returning-desktop'
        gate = _run_fixture(root, 'inconclusive', c, 'smoke',
                            {case: {'criteria': [_vrow('REQ-C-001-C1', 'PASS')]}})
        synth = gate['cases'][0]['criteria'][1]
        check('F3 case INCONCLUSIVE', gate['cases'][0]['status'] == 'INCONCLUSIVE')
        check('F3 synthesized row', synth == {
            'criterion_id': 'REQ-C-001-C2', 'status': 'INCONCLUSIVE',
            'evidence_for': [],
            'evidence_against': ['verifier returned no verdict for this contract criterion (completeness check)'],
            'uncertainty': 'missing verdict'}, json.dumps(synth))
        check('F3 release_decision INCONCLUSIVE (not rounded up)',
              gate['release_decision'] == 'INCONCLUSIVE')

        # F4: id-drift single-orphan positional matching, mismatch recorded.
        c = [_contract('REQ-D-001', 'medium', 2, provisional=True)]
        case = 'REQ-D-001--returning-desktop'
        gate = _run_fixture(root, 'drift', c, 'standard',
                            {case: {'criteria': [_vrow('REQ-D-001-C1', 'PASS'),
                                                 _vrow('REQ-D-001-C2-short', 'PASS')]}})
        drift_row = next(r for r in gate['cases'][0]['criteria'] if r['criterion_id'] == 'REQ-D-001-C2-short')
        check('F4 orphan matched positionally, case PASS', gate['cases'][0]['status'] == 'PASS')
        check('F4 mismatch recorded in evidence_against',
              drift_row['evidence_against'] == [
                  'criterion id mismatch (REQ-D-001-C2-short vs contract REQ-D-001-C2), '
                  'matched positionally as the single remaining orphan pair'],
              json.dumps(drift_row))
        check('F4 provisional marking preserved', gate['cases'][0]['provisional'] is True)
        check('F4 standard-tier coverage_omitted only novice-mobile',
              gate['coverage_omitted'] == ['REQ-D-001--novice-mobile'])

        # F5: unknown verifier id kept and flagged.
        c = [_contract('REQ-E-001', 'critical', 1)]
        case = 'REQ-E-001--returning-desktop'
        gate = _run_fixture(root, 'unknown', c, 'smoke',
                            {case: {'criteria': [_vrow('REQ-E-001-C1', 'PASS'),
                                                 _vrow('REQ-E-001-C99', 'PASS')]}})
        unknown = gate['cases'][0]['criteria'][-1]
        check('F5 unknown id kept, flagged',
              unknown['criterion_id'] == 'REQ-E-001-C99' and
              unknown['evidence_against'] == ['criterion_id does not match the contract (unknown id)'])

        # F6: no actor output -> NOT_RUN; actor but no verifier -> FAIL_TEST_HARNESS.
        c = [_contract('REQ-F-001', 'critical', 1), _contract('REQ-F-002', 'critical', 1)]
        gate = _run_fixture(root, 'missing', c, 'smoke',
                            {'REQ-F-001--returning-desktop': None},
                            actor_by_case={'REQ-F-001--returning-desktop': None})
        statuses = {v['case_id']: v['status'] for v in gate['cases']}
        check('F6 NOT_RUN when no actor output',
              statuses['REQ-F-001--returning-desktop'] == 'NOT_RUN', json.dumps(statuses))
        check('F6 FAIL_TEST_HARNESS when actor ran but no verifier output',
              statuses['REQ-F-002--returning-desktop'] == 'FAIL_TEST_HARNESS', json.dumps(statuses))
        check('F6 NOT_RUN/FAIL_TEST_HARNESS cases carry no provisional key',
              all('provisional' not in v for v in gate['cases']))
        check('F6 gate INCONCLUSIVE', gate['release_decision'] == 'INCONCLUSIVE')

    if failures:
        print('\nself-test FAILED: %d check(s): %s' % (len(failures), ', '.join(failures)))
        return 1
    print('\nself-test OK: all fixtures passed')
    return 0


def write_gate(path, text):
    """Expose a complete file only if no earlier writer owns the destination."""
    with tempfile.TemporaryDirectory(prefix='.uat-', dir=path.parent) as tmp:
        staged = Path(tmp) / 'gate.json'
        staged.write_bytes(text.encode('utf-8'))
        # A separate existence check races a second writer. A direct exclusive
        # write can leave a partial gate if writing or closing fails.
        path.hardlink_to(staged)


def main(argv=None):
    parser = argparse.ArgumentParser(description='Deterministic evidence-locked UAT judge.')
    parser.add_argument('--self-test', action='store_true', help='run fixture self-test and exit')
    parser.add_argument('--contracts', help='contracts as JSON (JSON is valid YAML)')
    parser.add_argument('--tier', choices=list(TIER_PERSONAS))
    parser.add_argument('--run-id')
    parser.add_argument('--target')
    parser.add_argument('--commit-sha')
    parser.add_argument('--evidence-dir')
    parser.add_argument('--calibration-status', default=CALIBRATION_UNCALIBRATED,
                        choices=[CALIBRATION_UNCALIBRATED])
    parser.add_argument('--verification-mode', choices=['direct', 'blinded'], default='direct',
                        help='blinded only with actual context isolation and withheld actor verdict')
    parser.add_argument('--output', help='new path (default <evidence-dir>/gate.json) or "-" for stdout')
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    missing = [n for n in ('contracts', 'tier', 'run_id', 'target', 'commit_sha', 'evidence_dir')
               if getattr(args, n) is None]
    if missing:
        parser.error('missing required arguments: ' + ', '.join('--' + n.replace('_', '-') for n in missing))

    try:
        contracts_doc = read_record(Path(args.contracts))
    except (OSError, ValueError) as e:
        print('error: cannot read contracts JSON: %s' % e, file=sys.stderr)
        return 2
    try:
        contracts = contracts_doc['contracts']
        actor_outputs, verifier_outputs = load_evidence(args.evidence_dir, contracts, args.tier)
        gate = judge(contracts, args.tier, args.run_id, args.target, args.commit_sha,
                     actor_outputs, verifier_outputs, args.calibration_status, args.verification_mode)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print('error: invalid UAT inputs: %s' % exc, file=sys.stderr)
        return 2

    out = json.dumps(gate, indent=2, ensure_ascii=False) + '\n'
    output = args.output or str(Path(args.evidence_dir) / 'gate.json')
    if output == '-':
        sys.stdout.write(out)
    else:
        try:
            write_gate(Path(output), out)
        except FileExistsError:
            print('error: output already exists. Preserve it and use a new destination or --output -.',
                  file=sys.stderr)
            return 2
        except (OSError, UnicodeError) as exc:
            print(f'error: cannot save new gate: {exc}. Inspect the destination before retrying. '
                  'File output requires hard links. Use --output - for stdout.', file=sys.stderr)
            return 2
        print('Gate: %s (%d/%d cases PASS) -> %s' % (
            gate['release_decision'],
            sum(1 for v in gate['cases'] if v['status'] == 'PASS'),
            len(gate['cases']), output), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
