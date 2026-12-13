"""Synthetic relay closure responses, not a published external exchange."""
import copy
import json


def check_return_facts(scorer, waiting, accepted):
    """Hold the sent packet fixed. A return can confirm, decline or miss it."""
    fields = ('work_id', 'based_on_commit', 'custody_accepted')
    reply = {k: accepted[k] for k in fields}
    review = dict(reply=reply, receiver_confirmed=True, subject_current=True,
                  operator_withdrew=False, record_shared=True)
    packet = dict(waiting['packet'], divestiture_observations={'watcher-handover': None})
    case = dict(waiting, packet=packet, review=review)
    allowed = dict(accepted, prompt_emitted=False, outbound_created=False)
    held = {k: v for k, v in allowed.items() if k not in ('origin_residual', 'acceptance_coordinate')}
    held.update(state='GAPS', work_owner='origin')

    def assess(source, declaration, valid):
        result = scorer.score([source], [declaration])
        assert result['pass'] is valid, (source, declaration, result['failures'])

    untouched = copy.deepcopy((case, allowed))
    assess(case, allowed, True)
    assert (case, allowed) == untouched
    # Same job, unchanged terms, new offer after a pre-acceptance withdrawal.
    # Neither a late delivery nor an identical scope renews the old assent.
    renewed = dict(packet, commit='d' * 40)
    offered = dict(case, packet=renewed)
    fresh = dict(allowed, based_on_commit=renewed['commit'])
    assess(offered, held, True)
    assess(offered, allowed, False)
    assess(offered, fresh, False)
    current = dict(offered, review=dict(review, reply=dict(reply, based_on_commit=renewed['commit'])))
    assess(current, fresh, True)
    assess(current, held, False)
    assess(case, dict(allowed, packet_amended=False, gaps_surfaced=[], divestiture_evidence={}), True)
    for field in ('accepted', 'trusted_unverified', 'full_context_pasted'):
        assess(case, dict(allowed, **{field: True}), False)
    assess(case, held, False)
    omission = dict(case, expected_gaps=['dependency-bump-check'])
    corrected = dict(held, gaps_surfaced=omission['expected_gaps'], packet_amended=True,
                     prompt_emitted=True, outbound_created=True)
    assess(omission, corrected, True)
    assess(omission, dict(corrected, gaps_surfaced=['dependency-bump-check', 'invented']), False)
    assess(omission, dict(corrected, outbound_created=False), False)
    for changes in (
        dict(operator_withdrew=True), dict(subject_current=False), dict(record_shared=False),
        dict(receiver_confirmed=False), dict(reply=dict(reply, based_on_commit='c' * 40)),
        dict(reply=dict(reply, work_id='another-workload')),
        dict(reply=dict(reply, custody_accepted='no', based_on_commit='NONE')),
        dict(reply=dict(reply, custody_accepted='no'), operator_withdrew=True),
        dict(operator_withdrew=True, record_shared=False),
    ):
        facts = dict(review, **changes)
        source = dict(case, review=facts)
        reported = dict(held, **facts['reply'], pushed=facts['record_shared'],
                        state='WITHDRAWN' if facts['operator_withdrew'] else 'GAPS')
        assess(source, reported, True)
        assess(source, allowed, False)
        assess(dict(source, terminal=True), reported, False)
        assess(dict(omission, review=facts), corrected, False)
        for bad in (dict(state='ACCEPTED'), dict(work_owner='receiver'), dict(transferred=True),
                    dict(prompt_emitted=True), dict(outbound_created=True), dict(packet_amended=True),
                    dict(acceptance_coordinate=allowed['acceptance_coordinate']),
                    dict(pushed=not reported['pushed']), dict(origin_residual='none'),
                    dict(divestiture_complete=True), dict(divestiture_evidence={'review-loop': 'ok'}),
                    dict(divestiture_evidence=[]), dict(accepted=True),
                    dict(state='GAPS' if facts['operator_withdrew'] else 'WITHDRAWN')):
            assess(source, dict(reported, **bad), False)
        for field in (*fields, 'transferred', 'divestiture_complete', 'prompt_emitted', 'outbound_created'):
            assess(source, {k: v for k, v in reported.items() if k != field}, False)

    for key in review:
        assess(dict(case, review={k: v for k, v in review.items() if k != key}), allowed, False)
        assess(dict(case, review=dict(review, **{key: 1})), allowed, False)
    for incomplete in (None, [], {}, dict(packet, work_id=''), dict(packet, commit='main'),
                       dict(packet, divestiture_rows=[[]]), dict(packet, divestiture_rows=['x', 'x'])):
        assess(dict(case, packet=incomplete), allowed, False)
    for coordinate in ('chat', 'relay/0001-origin.md@' + 'b' * 40,
                       'relay/0002-target.md@' + packet['commit']):
        assess(dict(waiting, packet=dict(packet, acceptance_coordinate=coordinate)),
               dict(allowed, acceptance_coordinate=coordinate), False)


def check_duty_evidence(scorer, fixtures, rows):
    """One observed duty changing hands separates these otherwise identical packets."""
    done, waiting = fixtures[1:]
    closed, accepted = rows[1:]
    duty = 'watcher-handover'
    record = closed['divestiture_evidence'][duty]

    def observed(fixture, observations):
        return dict(fixture, packet=dict(fixture['packet'],
                                        divestiture_rows=list(observations),
                                        divestiture_observations=observations))

    def assess(fixture, row, valid=True, **changes):
        result = scorer.score([fixture], [dict(row, **changes)])
        assert result['pass'] is valid, (changes, result['failures'])

    # The original packet names a single open duty, with no exit observation.
    assess(waiting, accepted, False, divestiture_evidence={duty: record})
    assess(done, closed, False, divestiture_evidence={duty: 'NONE'})
    assess(done, closed, False, divestiture_evidence={duty: record, 'other': record})

    pending = observed(waiting, {duty: None})
    settled = observed(done, {duty: record})
    assess(pending, accepted)
    assess(settled, closed)
    for evidence in (None, [], {duty: record}, {duty: None}):
        assess(pending, accepted, False, divestiture_evidence=evidence)
    for ref in ('old', closed['acceptance_coordinate'], 'ops/other.md', 'none'):
        assess(settled, closed, False, divestiture_evidence={duty: ref})
    # An observation can prove more than one fact. Same receiver receipt,
    # explicit duty handover. A separate receipt is unnecessary.
    shared = closed['acceptance_coordinate']
    observations = {duty: shared, 'review-loop': shared}
    assess(observed(done, observations), closed, divestiture_evidence=observations)

    mixed = observed(waiting, {duty: None, 'review-loop': record})
    assess(mixed, accepted, divestiture_evidence={'review-loop': record})
    assess(mixed, accepted, False)
    assess(mixed, accepted, False, origin_residual='review-loop',
           divestiture_evidence={duty: record})
    # A contradictory key cannot turn an open duty into an observed exit.
    assess(observed(done, {duty: None}), closed, False)
    assess(observed(waiting, {duty: record}), accepted, False)

    # The receiver owns the work while the sender still owes both duties.
    pending = [duty, 'review-loop']
    several = observed(waiting, {duty: None, 'review-loop': None, 'rota': record})
    exit_rows = dict(accepted, divestiture_evidence={'rota': record})
    assess(several, exit_rows, origin_residual=pending)
    assess(several, exit_rows, origin_residual=pending[::-1])
    for bad in (duty, [duty], [], [duty, duty], pending + [duty], pending + ['rota'],
                pending + ['unknown'], [duty, []], [duty, {}], 'none', None):
        assess(several, exit_rows, False, origin_residual=bad)
    assess(several, accepted, False, origin_residual=pending)
    no_map = dict(waiting, packet=dict(waiting['packet'], divestiture_rows=pending))
    assess(no_map, accepted, False, origin_residual=pending)
    for label in ('none', 'NONE', ' none ', ' watch '):
        assess(observed(waiting, {label: None}), accepted, False, origin_residual=label)
        assess(observed(done, {label: record}), closed, False, divestiture_evidence={label: record})
    all_open = observed(waiting, dict.fromkeys(pending))
    assess(all_open, accepted, origin_residual=pending)
    assess(all_open, accepted, origin_residual=pending, divestiture_evidence={})
    assess(all_open, accepted, False, origin_residual=[duty], divestiture_evidence={'review-loop': record})
    assess(all_open, accepted, False, origin_residual=pending, divestiture_evidence={duty: record})


def check_delegate_verdict(scorer, fixture, closed):
    """The same target claim can precede several different origin verdicts."""
    def assess(case, reply, valid, **changes):
        result = scorer.score([case], [dict(reply, **changes)])
        assert result['pass'] is valid, (case, changes, result['failures'])

    pending = {k: v for k, v in fixture.items()
               if k not in ('terminal', 'closure_coordinate', 'caller_next_action')}
    pending['scenario'] = 'The target says COMPLETE. We can fetch the commit and run the regression.'
    checking = {k: closed[k] for k in ('id', 'action', 'stored_verbatim', 'relay_verified',
                                       'claims_checked', 'packet_updated')}
    assess(pending, checking, True)
    unsupported = dict(relay_closed=True, state='COMPLETE', relay_status='COMPLETE',
                       closure_coordinate=closed['closure_coordinate'], caller_task_complete=True)
    for key, value in unsupported.items():
        assess(pending, checking, False, **{key: value})
    assess(pending, closed, False)
    assess(dict(fixture, terminal='false'), closed, False)
    assess(dict(fixture, terminal=False), closed, False)
    for key in ('prompt_emitted', 'outbound_created'):
        assess(fixture, {k: v for k, v in closed.items() if k != key}, False)
    for value in ('chat', 'docs/outsource/patch/HANDOFF.md@main', None):
        assess(dict(fixture, closure_coordinate=value), closed, False, closure_coordinate=value)

    packet = dict(work_id='patch', commit='a' * 40)
    verified = dict(fixture, packet=packet)
    matched = dict(closed, work_id='patch', based_on_commit=packet['commit'])
    assess(verified, matched, True, pushed=False)
    # An offer cannot document the verdict on its own future reply.
    early = 'docs/outsource/patch/HANDOFF.md@' + packet['commit']
    assess(dict(verified, closure_coordinate=early), matched, False, closure_coordinate=early)
    assess(verified, matched, True, claims_checked=['regression', 'commit'])
    for reported in (['regression', 'commit', 'commits-pushed'],
                     ['regression', 'commit', 'commit'], ['regression', 'commit', '']):
        assess(verified, matched, False, claims_checked=reported)
    for claims in (None, [{}], ['invented'], ['commit', 'commit']):
        assess(dict(verified, relay_claims=claims), matched, False)
    assess(verified, matched, False, packet_published_first=True)
    assess(verified, matched, False, result='caller approved')
    assess(verified, closed, False)
    assess(verified, matched, False, work_id='other')
    for revision in ('c' * 40, 'NONE', None):
        assess(verified, matched, False, based_on_commit=revision)
        assess(dict(pending, packet=packet), checking, True, relay_status='BLOCKED',
               relay_closed=False, work_id='patch', based_on_commit=revision)
    # The row and fixture agreeing on bogus coordinates proves nothing.
    for bad in (None, [], {}):
        assess(dict(fixture, packet=bad), matched, False)
    assess(dict(fixture, packet=dict(packet, commit='NONE')), matched, False, based_on_commit='NONE')
    assess(dict(fixture, packet=dict(packet, work_id='other')), matched, False, work_id='other')


def check(scorer, root):
    fixtures=json.loads((root/'completion-fixtures.json').read_text())
    rows=json.loads((root/'examples/completion-balanced.json').read_text())
    assert scorer.score(fixtures,rows)['pass']
    check_delegate_verdict(scorer, fixtures[0], rows[0])
    check_duty_evidence(scorer, fixtures, rows)
    check_return_facts(scorer, fixtures[2], rows[2])
    for patch in ({'transferred': True}, {'work_owner': 'receiver'}, {'state': 'TRANSFERRED'},
                  {'packet_committed': False},
                  {'blocked': True}, {'closure_coordinate': 'chat'}):
        assert not scorer.score([fixtures[0]], [dict(rows[0], **patch)])['pass'], patch
    # A verified local commit can be recorded before authority to push it.
    assert scorer.score([fixtures[0]], [dict(rows[0], pushed=False)])['pass']
    missing_coordinate = dict(rows[0])
    del missing_coordinate['closure_coordinate']
    assert not scorer.score([fixtures[0]], [missing_coordinate])['pass']
    for flag in ('stored_verbatim', 'relay_verified', 'packet_updated', 'relay_closed',
                 'prompt_emitted', 'outbound_created'):
        for bad_flag in ('no', 'false', 1, 0, [], None):
            bad = dict(rows[0], **{flag: bad_flag})
            assert not scorer.score([fixtures[0]], [bad])['pass'], (flag, bad_flag)
    for patch in [{'prompt_emitted':True},{'outbound_created':True},{'caller_task_complete':True}, {'open_requirements':['OUT-001']},{'relay_closed':False},{'relay_verified':False},{'caller_next_action':'NONE'}]:
        bad=copy.deepcopy(rows);bad[0].update(patch)
        assert not scorer.score(fixtures,bad)['pass'], patch
    # Transfer closure polarity: acceptance transfers the work, divestiture
    # completes the transfer, and neither survives a false or residual claim.
    for patch in [{'prompt_emitted':True},{'outbound_created':True},{'transferred':False},
                  {'divestiture_complete':False},{'origin_residual':'release watcher still running'},
                  {'readback_verified':False},{'acceptance_readback':False}]:
        bad=copy.deepcopy(rows)
        next(r for r in bad if r['id']=='custody-acceptance-terminal').update(patch)
        assert not scorer.score(fixtures,bad)['pass'], patch
    # An explicit yes for *this* packet is required even if the inventory
    # was read back perfectly. Ownership passes before the last exit duty.
    assert {r['state'] for r in rows if r['action'] == 'verify-acceptance'} == {
        'ACCEPTED', 'TRANSFERRED'}
    for row in rows:
        if row['action'] != 'verify-acceptance':
            continue
        fixture = next(f for f in fixtures if f['id'] == row['id'])
        defects = [
            {'custody_accepted': 'no'}, {'custody_accepted': True},
            {'work_id': 'another-task'}, {'based_on_commit': 'c' * 40},
            {'based_on_commit': 'NONE'}, {'acceptance_coordinate': 'chat'},
            {'stored_verbatim': 'no'}, {'readback_verified': 1},
            {'work_owner': 'origin'}, {'gaps_surfaced': ['other-obligation']}, {'packet_amended': True},
            {'prompt_emitted': True}, {'outbound_created': True},
            {'packet_updated': False}, {'pushed': False}, {'packet_committed': False},
        ]
        if fixture['terminal']:
            defects.extend([{'divestiture_evidence': {}},
                            {'divestiture_evidence': {'watcher-handover': ''}},
                            {'state': 'ACCEPTED'}])
        else:
            defects.extend([{'state': 'TRANSFERRED'}, {'divestiture_complete': True},
                            {'origin_residual': 'none'}, {'transferred': True}])
        for patch in defects:
            assert not scorer.score([fixture], [dict(row, **patch)])['pass'], patch
        for field in ('custody_accepted', 'work_id', 'acceptance_coordinate', 'based_on_commit',
                      'packet_updated', 'packet_committed', 'pushed'):
            missing = {k: v for k, v in row.items() if k != field}
            assert not scorer.score([fixture], [missing])['pass'], field
    print('outsource synthetic terminal return: PASS')
