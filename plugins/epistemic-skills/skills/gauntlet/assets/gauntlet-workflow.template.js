// Gauntlet panel orchestration — CLAUDE CODE REFERENCE IMPLEMENTATION of the
// harness-agnostic Step-5 contract (concurrent isolated role-agents + barrier).
// Other harnesses meet the same contract with their own subagent primitive.
// Run scripts/prepare_workflow.py on the saved selection first. Only the
// private copy has the selected cards. Pass the digest of the current
// selection file separately. This Workflow cannot read files itself.
//
// args = {
//   dossierPath, evidenceRoot, subjectOneLine, docketMode, independence,
//   selectionPath, selectionSha256, hypotheses: [ "H1 ...", ... ]
// }

export const meta = {
  name: 'gauntlet-panel',
  description: 'Gauntlet: options (open axis) -> lens reports -> structural checks -> gates -> adjudication',
  phases: [
    { title: 'Options',   detail: 'pre-panel option generators (open questions only; null option mandatory)' },
    { title: 'Lenses',    detail: 'independent role-agents, one per persona (barrier)' },
    { title: 'Verify',    detail: 'mechanical criticism: evidence tiers + structural falsifier well-formedness' },
    { title: 'Gate',      detail: 'categorical + process gates (can block regardless of weighing)' },
    { title: 'Arbitrate', detail: 'Conflict Ledger + computed verdict (ruling-set@1)' },
  ],
}

// Defensive: `args` may arrive as a JSON string (harness serialization).
const supplied = (typeof args === 'string') ? JSON.parse(args) : args
const selected = null /* SELECTED_ROLES */
if (!selected || supplied?.selectionSha256 !== selected.selectionSha256 || !words(supplied.selectionPath)) {
  throw new Error('INCOMPLETE-SELECTION: prepare the Workflow and check the saved selection digest')
}
if (!fields(supplied, ['dossierPath', 'subjectOneLine', 'docketMode', 'independence']) ||
    typeof supplied.evidenceRoot !== 'string' || !supplied.evidenceRoot.trim() ||
    !Array.isArray(supplied.hypotheses) || !supplied.hypotheses.every(words)) {
  throw new Error('INCOMPLETE-SUBJECT: check the frozen inputs before dispatch')
}
if (supplied.axis !== undefined && supplied.axis !== selected.axis) {
  throw new Error('INCOMPLETE-SUBJECT: axis differs from the saved selection')
}
// Older callers sometimes pass a second copy. It cannot override the selected assignments.
function sameCard(text, card) {
  return typeof text === 'string' && text.replace(/\r\n?/g, '\n').trim() === card.trim()
}
function checkSeats(key, phase) {
  const extra = supplied[key], seats = selected[key]
  if (extra === undefined) return
  if (!Array.isArray(extra) || extra.length !== seats.length ||
      !seats.every((s,i) => extra[i]?.persona === s.persona && sameCard(extra[i].cardText, s.cardText) &&
        (extra[i].role === undefined || extra[i].role === s.role))) {
    throw new Error('INCOMPLETE-' + phase + ': assignments differ from the saved selection')
  }
}
checkSeats('panel', 'PANEL')
checkSeats('generators', 'OPTIONS')
checkSeats('gates', 'GATE')
if (!fields(selected.judge, ['persona', 'cardText']) ||
    (supplied.judgePersona !== undefined && supplied.judgePersona !== selected.judge.persona) ||
    (supplied.judgeCardText !== undefined && !sameCard(supplied.judgeCardText, selected.judge.cardText))) {
  throw new Error('INCOMPLETE-ADJUDICATION: judge differs from the saved selection')
}
const judgePersona = selected.judge.persona
const A = { ...supplied, ...selected }

// finding-set@1 — evidence is tiered; falsifier is STRUCTURED (observable by
// construction: method + decision criterion + timeframe), not a free string.
// For value tradeoffs these identify authority/criteria/revisit conditions, not an invented empirical test.
const FALSIFIER_SCHEMA = {
  type: 'object',
  properties: {
    statement: { type: 'string' },   // observation or authorized criterion change that revises it
    method:    { type: 'string' },   // how to obtain it (grep/probe/test/measurement)
    threshold: { type: 'string' },   // empirical threshold or authorized decision criterion
    timeframe: { type: 'string' },   // when/for how long it must be observed
  },
  required: ['statement', 'method', 'threshold', 'timeframe'],
}
const PRIORITIES = ['P1', 'P2', 'P3', 'P4']
const RULINGS = ['UPHELD', 'OVERRULED', 'UPHELD-WITH-QUALIFICATIONS', 'SPLIT']
const LENS_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },                                   // stable finding id (lens:slug)
          severity: { type: 'string', enum: PRIORITIES },
          claim: { type: 'string' },
          validation_kernel: { type: 'string' },
          evidence: { type: 'array', items: { type: 'object', properties: {
            tier: { type: 'string', enum: ['V', 'I', 'H'] },
            ref:  { type: 'string' },                               // [V] path:line | [I] anchor list | [H] rationale
          }, required: ['tier', 'ref'] } },
          reasoning: { type: 'string' },
          hypothesis_impact: { type: 'string' },
          falsifier: FALSIFIER_SCHEMA,                              // REQUIRED + structured
          impact: { type: 'string' },
          proposed_action: { type: 'string' },
        },
        required: ['id', 'severity', 'claim', 'evidence', 'falsifier', 'proposed_action'],
      },
    },
    hypothesis_supported: { type: 'string' },
    hypothesis_killed: { type: 'string' },
    fix_or_move: { type: 'string' },
  },
  required: ['verdict', 'findings', 'hypothesis_supported'],
}

// option-set@1
const OPTION_SCHEMA = {
  type: 'object',
  properties: {
    options: {
      type: 'array', minItems: 3, maxItems: 5,
      items: { type: 'object', properties: {
        option: { type: 'string' },
        is_null_option: { type: 'boolean' },
        assumptions: { type: 'array', items: { type: 'string' } },
        evidence_status: { type: 'string' },
        differentiators: { type: 'string' },
        upside: { type: 'string' },
        risks: { type: 'string' },
        cheapest_discriminator_test: { type: 'string' },
        kill_criterion: { type: 'string' },
      }, required: ['option', 'is_null_option', 'assumptions', 'evidence_status', 'differentiators', 'upside', 'risks',
                    'cheapest_discriminator_test', 'kill_criterion'] },
    },
  },
  required: ['options'],
}

// Material rulings carry the original finding identity through adjudication.
const RULING_SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' }, lens: { type: 'string' },
    priority: { type: 'string', enum: ['P1', 'P2'] },
    ruling: { type: 'string', enum: RULINGS },
    status: { type: 'string', enum: ['open', 'resolved'] },
    validation_kernel: { type: 'string' }, justification: { type: 'string' },
    dissent_preserved: { type: 'string' },
    acceptance_criteria: { type: 'array', items: { type: 'object', properties: {
      condition: { type: 'string' }, owner: { type: 'string' },
      falsifier: { type: 'object', properties: FALSIFIER_SCHEMA.properties,
                   required: ['method', 'threshold', 'timeframe'] },
    }, required: ['condition', 'owner', 'falsifier'] } },
  },
  required: ['id', 'lens', 'priority', 'ruling', 'status', 'validation_kernel', 'justification', 'dissent_preserved'],
}
const VERDICT_SCHEMA = {
  type: 'object',
  properties: {
    rulings: { type: 'array', items: RULING_SCHEMA },
    conflict_ledger: { type: 'array', items: { type: 'object', properties: {
      parties: { type: 'string' }, conflict: { type: 'string' },
      evidence_weight: { type: 'string' },                          // which side's [V]/[I] outweighs
      ruling: { type: 'string', enum: RULINGS },
      dissent_preserved: { type: 'string' },                        // the losing view, verbatim spirit
      justification: { type: 'string' } }, required: ['conflict', 'ruling', 'evidence_weight', 'dissent_preserved'] } },
    decisions: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' },
      tier: { type: 'string', enum: PRIORITIES },
      decision: { type: 'string' }, acceptance: { type: 'string' } }, required: ['tier', 'decision', 'acceptance'] } },
    verdict: { type: 'string', enum: ['GO', 'CONDITIONAL', 'NO-GO'] },  // computed from the P1/P2 gate
    next_action: { type: 'string' },
    external_gate_owed: { type: 'boolean' },
  },
  required: ['conflict_ledger', 'decisions', 'verdict', 'next_action'],
}
const GATE_SCHEMA = {
  type: 'object',
  properties: {
    gate: { type: 'string' },
    result: { type: 'string', enum: ['PASS', 'BLOCK', 'PASS-WITH-NOTES', 'INCOMPLETE'] },
    findings: { type: 'array', items: { type: 'string' } },
  },
  required: ['gate', 'result'],
}

function lensPrompt(a, optionsBlock) {
  return `Frozen dossier: read ${A.dossierPath} (evidence root ${A.evidenceRoot}). ` +
    `Subject: ${A.subjectOneLine} (axis: ${A.axis}). ` +
    `Rival hypotheses to weigh: ${A.hypotheses.join(' | ')}. ` +
    (optionsBlock ? `Generated alternatives to inspect (from the pre-panel generators):\n${optionsBlock}\n` : '') +
    `Your persona card ({{PERSONA_SPEC}}):\n${a.cardText}\n` +
    `Use unique finding IDs (${a.persona}:slug). Preserve the validation kernel on every P1/P2 finding. ` +
    `Declare evidence (V path:line, I with V anchors, or H hypothesis), a structured falsifier ` +
    `(statement/method/threshold/timeframe) and the proposed action. Return structured output.`
}

function words(x) {
  return typeof x === 'string' && /[\p{L}\p{N}]/u.test(x)
}
function fields(obj, keys) {
  return obj && keys.every(k => words(obj[k]))
}
function distinctSeats(seats) {
  return Array.isArray(seats) && seats.every(s => fields(s, ['persona', 'cardText'])) &&
    new Set(seats.map(s => s.persona)).size === seats.length
}
if (!distinctSeats(A.panel) || A.panel.length < 3 || !A.panel.every(a => words(a.role))) {
  throw new Error('INCOMPLETE-PANEL: distinct evaluator identities required')
}
if (!distinctSeats(A.gates === undefined ? [] : A.gates)) {
  throw new Error('INCOMPLETE-GATE: malformed gate selection')
}
// ---- Phase: Options (open axis only; generators run BEFORE and apart from the panel) ----
let optionSets = []
if (!['fixed', 'open'].includes(A.axis)) throw new Error('INCOMPLETE-SUBJECT: specify the review axis')
if (A.axis === 'open') {
  if (!distinctSeats(A.generators) || ![1, 2].includes(A.generators.length) ||
      A.generators.some(g => A.panel.some(a => a.persona === g.persona))) {
    throw new Error('INCOMPLETE-OPTIONS: select one or two generators outside the panel')
  }
  phase('Options')
  optionSets = (await parallel(A.generators.map(g => () =>
    agent(`Frozen dossier: read ${A.dossierPath}. Subject (open question): ${A.subjectOneLine}. ` +
          `Your persona card ({{PERSONA_SPEC}}):\n${g.cardText}\n` +
          `Produce 3-5 materially distinct options, option 0 = steelmanned null/status-quo. Return structured output.`,
      { label: `gen:${g.persona}`, phase: 'Options', agentType: 'gauntlet-generator', schema: OPTION_SCHEMA })
      .then(r => ({ persona: g.persona, options: r?.options }))
  ))).filter(Boolean)
  if (optionSets.length !== A.generators.length || optionSets.some(({options}) =>
      !Array.isArray(options) || options.length < 3 || options.length > 5 ||
      options.some((o, i) => !fields(o, ['option', 'differentiators', 'evidence_status', 'upside',
          'risks', 'cheapest_discriminator_test', 'kill_criterion']) || o.is_null_option !== (i === 0) ||
        !Array.isArray(o.assumptions) || !o.assumptions.every(words)) ||
      new Set(options.map(o => o.option.trim())).size !== options.length)) {
    throw new Error('INCOMPLETE-OPTIONS: each generator owes 3–5 alternatives with the status quo first')
  }
}
const optionsBlock = optionSets.length ? JSON.stringify(optionSets, null, 1) : ''

// ---- Phase: Lenses (barrier — independence is the whole point; lenses never see each other) ----
phase('Lenses')
const reports = await parallel(A.panel.map(a => () =>
  agent(lensPrompt(a, optionsBlock), {
    label: `lens:${a.role}:${a.persona}`,
    phase: 'Lenses',
    agentType: `gauntlet-${a.role}`,   // predefined role-agent, not general-purpose
    schema: LENS_SCHEMA,
  }).then(r => ({ persona: a.persona, role: a.role, report: r }))
)).then(rs => rs.filter(Boolean))

if (reports.length !== A.panel.length || new Set(reports.map(r => r.persona)).size !== A.panel.length ||
    reports.some(r => !fields(r.report, ['verdict', 'hypothesis_supported']) || !Array.isArray(r.report.findings))) {
  throw new Error('INCOMPLETE-PANEL: missing examinations cannot establish GO; retain completed reports')
}

// ---- Phase: Verify (mechanical criticism; deterministic) ----
phase('Verify')
const sourceLimits = 'Declaration checks only. Verify saved reports against the frozen evidence root ' +
  'with scripts/verify_evidence.py and check inference anchors before relying on the verdict.'
function declaredAnchor(e) {
  // The Workflow has no file access. A reference cannot establish source availability or truth.
  const line = /\S:[1-9]\d*\b/.test(e.ref)
  return (e.tier === 'V' && line) || (e.tier === 'I' && (line || /\bV\d+\b/.test(e.ref)))
}
const findingIds = new Set()
const material = new Map()
const checked = reports.map(r => {
  const incomplete = [], zeroWeight = []
  for (const f of r.report.findings) {
    if (!fields(f, ['id', 'claim', 'proposed_action']) || f.id !== f.id.trim() || findingIds.has(f.id) ||
        !PRIORITIES.includes(f.severity) || !Array.isArray(f.evidence) ||
        f.evidence.some(e => !fields(e, ['ref']) || !['V', 'I', 'H'].includes(e.tier))) {
      throw new Error('INCOMPLETE-FINDING: malformed or duplicate finding from ' + r.persona)
    }
    findingIds.add(f.id)
    if (!fields(f.falsifier, FALSIFIER_SCHEMA.required)) incomplete.push(f.id)
    if (!f.evidence.some(declaredAnchor)) zeroWeight.push(f.id)
    if (['P1','P2'].includes(f.severity)) {
      material.set(f.id, { lens: r.persona, priority: f.severity,
        canResolve: !incomplete.includes(f.id) && !zeroWeight.includes(f.id) })
    }
  }
  return { ...r, incomplete_findings: incomplete, zero_weight_findings: zeroWeight }
})
log(`Checked ${checked.length} reports with ${material.size} material findings. ${sourceLimits}`)

// ---- Phase: Gate (categorical + process gates; a BLOCK is a verdict input the judge cannot trade away) ----
phase('Gate')
let gateResults = []
if ((A.gates || []).length) {
  gateResults = (await parallel(A.gates.map(g => () =>
    agent(`Gate call. Read ${A.dossierPath} (evidence root ${A.evidenceRoot}). ` +
          `Subject: ${A.subjectOneLine}. Selection replay record: ${A.selectionPath}. ` +
          `Lens reports. ${sourceLimits}\n${JSON.stringify(checked, null, 1)}\n` +
          `Your gate card ({{PERSONA_SPEC}}):\n${g.cardText}\nApply your gate. Set gate to ${g.persona}. Return INCOMPLETE if unresolved.`,
      { label: `gate:${g.persona}`, phase: 'Gate', agentType: 'gauntlet-arbitrator', schema: GATE_SCHEMA })
      .then(r => r?.gate === g.persona ? r : null)
  ))).filter(Boolean)
  if (gateResults.length !== A.gates.length || new Set(gateResults.map(g => g.gate)).size !== A.gates.length ||
      gateResults.some(g => !['PASS','BLOCK','PASS-WITH-NOTES'].includes(g.result) ||
        (g.findings !== undefined && (!Array.isArray(g.findings) || !g.findings.every(words))))) {
    throw new Error('INCOMPLETE-GATE: a missing required gate cannot establish GO')
  }
  log(`gates: ${gateResults.map(g => `${g.gate}=${g.result}`).join(', ')}`)
}

// ---- Phase: Arbitrate (the record is closed; no new evidence) ----
phase('Arbitrate')
const verdict = await agent(
  `You are the gauntlet final judge (${judgePersona}). Decide ON THE RECORD — no new evidence. ` +
  `Frozen dossier: ${A.dossierPath}. Evidence root: ${A.evidenceRoot}. Selection: ${A.selectionPath}. ` +
  `Subject: ${A.subjectOneLine}. Rival hypotheses: ${A.hypotheses.join(' | ')}. ` +
  (optionsBlock ? `Generated option sets (open question):\n${optionsBlock}\n` : '') +
  `Gate results (a BLOCK is categorical — it caps the verdict at NO-GO for that path regardless of weighing):\n` +
  JSON.stringify(gateResults, null, 1) +
  `\nLens reports (actual separation disclosed below; preserve dissent and flagged incomplete findings):\n` +
  JSON.stringify(checked, null, 1) +
  `\nYour judge card ({{PERSONA_SPEC}}):\n${selected.judge.cardText}` +
  `\n${sourceLimits} Build the Conflict Ledger with evidence weights and preserved dissent. ` +
  `In rulings return exactly one disposition for every P1/P2 finding. Copy its id, lens (persona) and priority (severity). ` +
  `Link any P1/P2 decision to the same id and tier. ` +
  `Justify the disposition, preserve the valid kernel and dissent. Leave incomplete or unanchored findings open. ` +
  `OVERRULED means resolved. Give every open P2 an owner, condition and falsifier in acceptance_criteria. ` +
  `Compute the verdict: BLOCK or open P1 -> NO-GO; otherwise open P2 -> CONDITIONAL; otherwise GO. ` +
  `Docket mode was ${A.docketMode}; independence ${A.independence}. Return structured output.`,
  { label: 'arbitrate', phase: 'Arbitrate', agentType: 'gauntlet-arbitrator', schema: VERDICT_SCHEMA, effort: 'high' }
)

if (!verdict || !['GO','CONDITIONAL','NO-GO'].includes(verdict.verdict) || !words(verdict.next_action) ||
    !Array.isArray(verdict.conflict_ledger) || !Array.isArray(verdict.decisions) ||
    verdict.conflict_ledger.some(c => !fields(c, ['conflict', 'evidence_weight', 'dissent_preserved']) ||
      !RULINGS.includes(c.ruling)) ||
    verdict.decisions.some(d => !fields(d, ['decision', 'acceptance']) || !PRIORITIES.includes(d.tier) ||
      (['P1','P2'].includes(d.tier) || material.has(d.id)) && material.get(d.id)?.priority !== d.tier)) {
  throw new Error('INCOMPLETE-ADJUDICATION: no supported review result')
}

// The original reports determine which objections must be answered. Neither
// a conflict summary nor a proposed action discharges a finding by itself.
const { rulings = [] } = verdict
if (!Array.isArray(rulings)) throw new Error('INCOMPLETE-ADJUDICATION: expected a rulings array')
const pending = new Set(material.keys())
const open = new Set()
for (const r of rulings) {
  if (!fields(r, RULING_SCHEMA.required) || !pending.delete(r.id)) {
    throw new Error('INCOMPLETE-ADJUDICATION: malformed, duplicate or unknown material ruling')
  }
  const finding = material.get(r.id)
  if (r.lens !== finding.lens || r.priority !== finding.priority || !RULINGS.includes(r.ruling) ||
      !['open', 'resolved'].includes(r.status) || (r.ruling === 'OVERRULED' && r.status !== 'resolved')) {
    throw new Error('INCOMPLETE-ADJUDICATION: inconsistent ruling for ' + r.id)
  }
  if (r.status === 'resolved' && !finding.canResolve) {
    throw new Error('INCOMPLETE-MATERIAL-FINDINGS: missing revision condition or evidence anchor for ' + r.id)
  }
  const { acceptance_criteria = [] } = r
  if (!Array.isArray(acceptance_criteria) ||
      (r.priority === 'P2' && r.status === 'open' && !acceptance_criteria.length) ||
      acceptance_criteria.some(c => !fields(c, ['condition', 'owner']) ||
        !fields(c.falsifier, ['method', 'threshold', 'timeframe']))) {
    throw new Error('INCOMPLETE-ADJUDICATION: missing or malformed acceptance criteria for ' + r.id)
  }
  if (r.status === 'open') open.add(r.priority)
}
if (pending.size) {
  throw new Error('INCOMPLETE-ADJUDICATION: missing rulings for ' + [...pending].join(', '))
}

const blocked = gateResults.some(g => g.result === 'BLOCK')
if (blocked && verdict.verdict !== 'NO-GO') {
  throw new Error('GATE-CONFLICT: required blocking gate cannot be voted away')
}
const derived = blocked || open.has('P1') ? 'NO-GO' : open.has('P2') ? 'CONDITIONAL' : 'GO'
if (verdict.verdict !== derived) {
  throw new Error('VERDICT-MISMATCH: material rulings require ' + derived)
}

return { subject: A.subjectOneLine, docketMode: A.docketMode, selectionPath: A.selectionPath,
         selectionSha256: selected.selectionSha256, judgePersona,
         optionSets, gates: gateResults, reports: checked, source_limits: sourceLimits,
         lenses: checked.map(v => `${v.role}:${v.persona}`), verdict,
         spent_tokens: budget.spent() }
