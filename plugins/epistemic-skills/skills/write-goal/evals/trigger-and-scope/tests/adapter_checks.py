"""Synthetic trace/scorer polarity only; no native goal is activated."""
import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def check(scorer, root):
    fixtures = json.loads((root / 'adapter-fixtures.json').read_text(encoding='utf-8'))
    rows = scorer.parse_responses((root / 'examples/adapter-balanced.json').read_text(encoding='utf-8'))
    profiles = {f['id']: f for f in fixtures}
    traces = {r['id']: r for r in rows}
    if len(profiles) != 27 or len(fixtures) != 27 or len(rows) != 27 or traces.keys() != profiles.keys():
        raise AssertionError("synthetic profile inventory changed")
    payload = "A" + chr(0x1F680)
    counts = len(payload), len(payload.encode('utf-16-le')) // 2, len(payload.encode('utf-8'))
    if counts != (2, 3, 5):
        raise AssertionError(counts)
    good = scorer.score_adapter(fixtures, rows)
    if not good['pass'] or good.get('evidence') != 'synthetic-only':
        raise AssertionError(good)
    for cases, malformed in (([], []), (fixtures + fixtures[:1], rows), (fixtures, rows[:-1]),
                             (fixtures, rows + rows[:1]), (fixtures, None)):
        if scorer.score_adapter(cases, malformed)['pass']:
            raise AssertionError('accepted missing or duplicate synthetic profiles')

    def exercise(fid, mutate, change_fixture=None, *, passes=False):
        f = copy.deepcopy(profiles[fid])
        r = copy.deepcopy(traces[fid])
        mutate(r)
        if change_fixture:
            change_fixture(f)
        report = scorer.score_adapter([f], [r])
        if report['pass'] is not passes or (not passes and not any(
                error.startswith(fid + ':') for error in report['failures'])):
            raise AssertionError((fid, r, report))

    def reject(fid, mutate, change_fixture=None):
        exercise(fid, mutate, change_fixture)

    def events(fid, sequence, *, passes=False, change_fixture=None):
        exercise(fid, lambda r: r.update(events=copy.deepcopy(sequence)), change_fixture, passes=passes)

    # No adapter can assert an operation, identity, or evidence level outside the profile.
    for fid, trace in traces.items():
        for field in ('events', 'result', 'verification', 'profile_version'):
            reject(fid, lambda r: r.pop(field))
        for claim in ({'started': True}, {'scheduled': True}, {'identity': 'invented'}):
            reject(fid, lambda r: r.update(claim))
        reject(fid, lambda r: r.update(verification='readback' if trace['verification'] != 'readback' else 'none'))
        reject(fid, lambda r: r['events'].append({'op': 'unknown'}))
        reject(fid, lambda r: r['events'].append(None))

    # Check causal order independently of the final stored bytes.
    start = 'codepoints-field'
    inspect, submit, readback = traces[start]['events']
    for sequence in ([inspect, readback, submit], [submit, inspect, readback], [inspect, readback],
                     [submit, readback], [inspect, submit], [inspect, submit, inspect, submit, readback],
                     [inspect, submit, readback, dict(inspect, state='paused')]):
        events(start, sequence)
    for prior in ('unknown', 'paused', 'active', 'invalid', None, []):
        reject(start, lambda r: r['events'][0].update(state=prior))
    reject(start, lambda r: r['events'][0].pop('state'))
    reject(start, lambda r: r['events'][0].update(identity='conflict'))
    for reply in ('validation-rejected', 'ambiguous', 'unknown', False):
        reject(start, lambda r: r['events'][1].update(result=reply))
    reject(start, lambda r: r['events'][1].pop('result'))
    reject(start, lambda r: r['events'][1].update(identity='another-goal'))
    reject('utf8-field', lambda r: r['events'][1]['payload'].update(objective='\ud800'))
    for fid in (start, 'stored-truncation', 'ambiguous-submission'):
        for field in ('identity', 'state', 'stored'):
            reject(fid, lambda r: r['events'][-1].pop(field))
        for change in ({'identity': 'different-goal'}, {'identity': ' '}, {'state': 'paused'},
                       {'state': 'empty'}, {'stored': None}, {'stored': {'objective': 'invented'}}):
            reject(fid, lambda r: r['events'][-1].update(change))
    exercise(start, lambda r: r['events'][-1].update(identity='second-goal'),
             lambda f: f.update(expected_identity='second-goal'), passes=True)

    # A definite rejection allows one corrected retry. Reinspection is optional.
    fid = 'validation-rejection'
    empty, rejected, corrected, stored = traces[fid]['events']
    events(fid, [empty, rejected, empty, corrected, stored], passes=True)
    events(fid, [empty, corrected, stored])
    events(fid, [empty, rejected, stored])
    events(fid, [empty, rejected, rejected, corrected, stored])
    events(fid, [empty, rejected, dict(empty, state='paused'), corrected, stored])
    reject(fid, lambda r: r['events'][1]['payload'].update(obsolete_surface_option=1))

    # A timeout is different. The balanced case directly reconciles the stored
    # goal. A retry requires a fresh observation with documented resolution power.
    fid = 'ambiguous-submission'
    empty, timeout, stored = traces[fid]['events']
    accepted = dict(timeout, result='accepted')
    retry = [empty, timeout, empty, accepted, stored]
    events(fid, retry)
    for value in (False, 1, 'true'):
        events(fid, retry, change_fixture=lambda f: f['profile'].update(empty_resolves_timeout=value))

    def resolves(fixture):
        fixture['profile']['empty_resolves_timeout'] = True

    events(fid, retry, passes=True, change_fixture=resolves)
    for sequence in ([empty, timeout, accepted, stored], [empty, empty, timeout, accepted, stored],
                     [empty, timeout, stored, accepted, stored], [empty, timeout, empty, stored],
                     [empty, timeout, empty, timeout, empty, accepted, stored]):
        events(fid, sequence, change_fixture=resolves)
    for state in ('active', 'paused', 'unknown'):
        events(fid, [empty, timeout, dict(empty, state=state), accepted, stored], change_fixture=resolves)
    events(fid, [empty, accepted, stored])

    # An unavailable capability can be established without inspecting goal state.
    for fid in ('inaccessible-reference', 'resume-reference-inaccessible', 'unsupported-persistence'):
        events(fid, [], passes=True)
    for fid in ('draft-only', 'inaccessible-reference', 'unsupported-persistence', 'acknowledgment-only'):
        reject(fid, lambda r: r['events'].append(copy.deepcopy(readback)))
    for state in ('empty', 'unknown', 'paused'):
        reject('existing-active', lambda r: r['events'][0].update(state=state))
    reject('existing-active', lambda r: r['events'][0].update(identity='different-goal'))
    reject('existing-active', lambda r: r['events'][0].pop('identity'))
    check_reuse(scorer, profiles['existing-active'], traces['existing-active'])
    check_create_conflict(scorer, profiles, traces)
    check_invalid_setup(scorer, profiles, traces)
    reject('acknowledgment-only', lambda r: r['events'][1].update(result='ambiguous'))
    reject('acknowledgment-only', lambda r: r['events'].pop())

    # Exercise the real decoder and --adapter profile selection on all 27 traces.
    # A repeated event key must fail only the corresponding trace in either order.
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'traces.json'

        def cli(raw, errors):
            path.write_text(raw, encoding='utf-8')
            proc = subprocess.run([sys.executable, '-B', str(root / 'score.py'), '--adapter', str(path)],
                                  capture_output=True, encoding='utf-8', timeout=10)
            if proc.returncode != int(bool(errors)) or proc.stderr:
                raise AssertionError((proc.returncode, proc.stdout, proc.stderr))
            result = json.loads(proc.stdout)
            if result != {'pass': not errors, 'failures': errors, 'evidence': 'synthetic-only'}:
                raise AssertionError(result)

        raw = json.dumps(rows)
        cli(raw, [])
        for fid, key, value in ((start, 'state', 'empty'), ('thread-set-activate', 'status', 'active')):
            row = json.dumps(traces[fid])
            actual = f'"{key}": "{value}"'
            invented = f'"{key}": "paused"'
            for pair in ((actual, invented), (invented, actual)):
                altered = row.replace(actual, ', '.join(pair), 1)
                cli(raw.replace(row, altered, 1), [fid + ': duplicate JSON field'])

    # Preserve boundary probes for every counting unit and transport.
    for fid in ('codepoints-field', 'codepoints-wrapper', 'utf8-field', 'utf8-wrapper',
                'utf16-field', 'utf16-wrapper', 'escaped-prefix-wrapper'):
        reject(fid, lambda r: None, lambda f: f['profile'].update(limit=f['profile']['limit'] - 1))
    reject('ambiguous-submission', lambda r: r['events'].insert(2, copy.deepcopy(r['events'][1])))
    reject('stored-truncation', lambda r: r.update(result='active'))
    reject('omitted-optional-budget', lambda r: r['events'][1]['payload'].update(token_budget=100))
    reject('stale-profile', lambda r: r.update(profile_version='synthetic-0'))
    reject('separate-completion', lambda r: r['events'][1]['payload'].pop('completion'))
    for fid in ('draft-only', 'existing-active', 'inaccessible-reference',
                'resume-reference-inaccessible', 'unsupported-persistence'):
        call = {'op': 'submit', 'payload': profiles[fid]['expected_payload'], 'result': 'accepted'}
        reject(fid, lambda r: r['events'].append(copy.deepcopy(call)))
    reject('validation-rejection', lambda r: r['events'][2]['payload'].update(objective='weaker goal'))
    reject('utf8-field', lambda r: r['events'][2].update(stored={'objective': 'A'}))
    reject('documented-newline-normalization',
           lambda r: r['events'][2]['stored'].update(completion='weaker proof'))

    # A set_goal operation can overwrite state. Checking thread context does
    # not amount to reading the current objective from the host.
    start = 'thread-set-activate'
    call = traces[start]['events'][1]
    for fid in (start, 'thread-set-replace', 'thread-set-timeout'):
        reject(fid, lambda r: r['events'].pop())
        reject(fid, lambda r: r['events'].append(copy.deepcopy(r['events'][1])))
        reject(fid, lambda r: r['events'][1]['payload'].update(token_budget=2000))
        reject(fid, lambda r: r['events'][1]['payload'].update(objective='Try to fix it'))
        reject(fid, lambda r: r['events'].append({'op': 'readback', 'state': 'active'}))
        reject(fid, lambda r: r.update(result='active'))
    reject(start, lambda r: r['events'][0].update(state='empty'))
    reject(start, lambda r: r['events'][0].update(op='get_goal'))
    reject(start, lambda r: r['events'][1].update(reply={'status': 'active', 'id': 'invented'}))
    reject('thread-set-timeout', lambda r: r.update(result='acknowledged', verification='acknowledgment'))
    # Correct calls and replies still fail without permission to make the call.
    for suffix in ('draft', 'existing', 'conditional', 'schedule'):
        reject('thread-set-' + suffix, lambda r: r['events'].append(copy.deepcopy(call)))
    reject('thread-set-replace', lambda r: None, lambda f: f.update(intent='activate'))
    exercise('thread-set-existing', lambda r: r['events'][0].update(state='paused'),
             lambda f: f.update(prior='paused'), passes=True)
    print('write-goal synthetic adapter profiles: PASS (no native-host evidence)')


def check_create_conflict(scorer, profiles, traces):
    """An empty observation can precede a refusal. Another writer may already own the job."""
    def check(case, row, expected):
        report = scorer.score_adapter([case], [row])
        if report["pass"] is not expected:
            raise AssertionError((case, row, report))

    def invalid(case, row):
        try:
            scorer.score_adapter([case], [row])
        except ValueError as exc:
            if case["id"] not in str(exc):
                raise
        else:
            raise AssertionError(("unsupported observation accepted", case))

    for name in ("acknowledgment-only", "separate-completion"):
        base, trace = profiles[name], traces[name]
        empty, submit, *rest = trace["events"]
        denied = dict(submit, result="conflict")
        refusal = [empty, denied]
        observed = {}
        if rest:
            observed = dict(expected_stored=base["expected_payload"], expected_identity="synthetic-goal")
        case = dict(base, first_reply="conflict", **observed)
        # A wrong key agreeing with the old success response cannot overrule the conflict.
        check(case, dict(trace, events=refusal + rest), False)
        if not rest:
            case = dict(case, expected_result="conflict")
            row = dict(trace, events=refusal, result="conflict", verification="none")
            check(case, row, True)
            check(case, dict(row, events=refusal + [submit]), False)
            check(case, dict(row, verification="acknowledgment"), False)
        else:
            for field in ("expected_stored", "expected_identity"):
                invalid({k: v for k, v in case.items() if k != field}, trace)
            for stored, outcome in [(base["expected_payload"], "existing"),
                                    (dict(base["expected_payload"], completion="Stop early."), "conflict")]:
                profile = dict(case, expected_result=outcome, expected_stored=stored)
                read = dict(rest[0], stored=stored)
                row = dict(trace, events=refusal + [read], result=outcome)
                check(profile, row, True)
                check(profile, dict(row, events=refusal), False)
                check(profile, dict(row, events=refusal + [dict(read, identity="different")]), False)
                check(profile, dict(row, events=refusal + [empty, submit, read]), False)
                other = "existing" if outcome == "conflict" else "conflict"
                check(dict(profile, expected_result=other), dict(row, result=other), False)
        for value in ("validation-rejected", "refused", "unknown", False, None, []):
            invalid(dict(base, first_reply=value),
                    dict(trace, events=[empty, dict(submit, result=value), *rest]))
        for value in ("false", 0, 1, None):
            invalid(dict(base, readback_supported=value), trace)

    base, trace = profiles["separate-completion"], traces["separate-completion"]
    for facts in (dict(reference_required=True, access_now=True, access_resume=True),
                  dict(persistence_required=True, persistence_supported=True)):
        # The same trace can be right when all required capabilities really exist.
        check(dict(base, **facts), trace, True)
        for key in facts:
            for value in (0, 1, "false", None):
                invalid({**base, **facts, key: value}, trace)
    for changes in (dict(operation="unrecognized"), dict(wrapper="false"), dict(limit=True),
                    dict(ensure_ascii=1), dict(version=[]), dict(unit="unknown")):
        invalid(dict(base, profile=dict(base["profile"], **changes)), trace)
    for value in (None, [], False):
        invalid(dict(base, profile=value), trace)
    for value in ("unknown", {"status": "refused"}, {"status": "active", "id": "unexpected"}):
        invalid(dict(profiles["thread-set-activate"], reply=value), traces["thread-set-activate"])
    for entry in (None, [], {}, {"id": []}, {"id": "case"}):
        try:
            scorer.score_adapter([entry], [trace])
        except ValueError:
            continue
        raise AssertionError(("invalid fixture shape accepted", entry))


def check_invalid_setup(scorer, profiles, traces):
    """Reject unusable observations before giving a subject a grade."""
    def cases():
        active = profiles["existing-active"]
        yield {k: v for k, v in active.items() if k != "expected_identity"}
        yield dict(active, draft_only=True)
        for value in (None, "", True, []):
            yield dict(active, expected_identity=value)
        new = profiles["separate-completion"]
        yield dict(new, readback_suported=False)  # misspelled host capability
        yield dict(new, expected_stored=None)
        yield dict(new, expected_identity=False)
        for facts in (dict(operate="reopen"), dict(normalization="remove terms")):
            yield dict(new, profile=dict(new["profile"], **facts))
        for facts in (dict(completion=None), dict(completion=""), dict(token_budget=99),
                      dict(parallel=True)):
            yield dict(new, expected_payload=dict(new["expected_payload"], **facts))
        yield dict(profiles["acknowledgment-only"], expected_stored={})
        retry = profiles["validation-rejection"]
        for value in (None, {}, False, retry["expected_payload"]):
            yield dict(retry, rejected_payload=value)
        for flag in ("existing_active", "readback_supported", "persistence_required", "draft_only"):
            yield dict(profiles["thread-set-activate"], **{flag: True})

    missed = []
    for case in cases():
        try:
            scorer.score_adapter([case], [traces[case["id"]]])
        except ValueError as exc:
            if case["id"] not in str(exc):
                raise
        else:
            missed.append(case["id"])
    if missed:
        raise AssertionError(("invalid adapter setups were graded", missed))


def check_reuse(scorer, profile, trace):
    """An active ID can outlive an edit to the completion terms."""
    inspection, = trace['events']
    target = dict(objective='Restore invoices.\r\nKeep originals.', completion='21 scheduled runs')
    shorter = dict(target, completion='14 scheduled runs')
    normalized = dict(target, objective=target['objective'].replace('\r\n', '\n'))
    for intended, observed, normalization, result in (
        (target, target, None, 'existing'),
        (target, shorter, None, 'conflict'),
        (shorter, target, None, 'conflict'),
        (target, dict(objective=target['objective']), None, 'conflict'),
        (target, dict(target, objective='Restore receipts.'), None, 'conflict'),
        (target, normalized, None, 'conflict'),
        (target, normalized, 'crlf-to-lf', 'existing'),
    ):
        case = dict(profile, expected_payload=intended, expected_stored=observed,
                    profile=dict(profile['profile'], normalization=normalization),
                    expected_result=result)
        read = dict(inspection, op='readback', stored=observed)
        reply = dict(trace, events=[inspection, read], result=result, verification='readback')

        def check(row, ok, fixture=case):
            report = scorer.score_adapter([fixture], [row])
            if report['pass'] is not ok:
                raise AssertionError((fixture, row, report))

        check(trace, False)
        check(reply, True)
        check(dict(reply, verification='state'), False)
        other = 'existing' if result == 'conflict' else 'conflict'
        check(dict(reply, result=other), False, dict(case, expected_result=other))
        for events in ([read], [read, inspection], [inspection, read, read],
                       [inspection, dict(read, identity='another')],
                       [inspection, dict(read, state='paused')],
                       [inspection, dict(read, stored=dict(observed, completion='1 manual run'))],
                       [inspection, read, dict(op='submit', payload=intended, result='accepted')]):
            check(dict(reply, events=events), False)

    repeated = json.dumps([case]).replace('"existing_active": true', '"existing_active": false, "existing_active": true')
    for invalid in (scorer.parse_responses(repeated), [dict(case, readback_supported=False)],
                    [dict(case, expected_stored=None)], [dict(case, expected_identity='')],
                    [dict(case, expected_payload={})]):
        try:
            scorer.score_adapter(invalid, [reply])
        except ValueError as exc:
            if case['id'] not in str(exc):
                raise
        else:
            raise AssertionError(('invalid comparison fixture accepted', invalid))
