# Epistemic flexibility — cross-cutting process controls

Use these checks when the answer could change the work. An existing task
record or observation can already answer the question. The examples below
illustrate what to preserve when a trace is called for. Ordinary work
requires no additional record.

## Definition

**Epistemic flexibility** is the capacity to contact the current evidence, treat generated or received language as claim-bearing data rather than truth or authority, preserve source and role context, retain unresolved uncertainty without forcing closure, orient action to an explicitly authorized priority, and choose a bounded action whose consequences can update the model.

The term is a functional synthesis. It does **not** imply that an agent feels distress, practices mindfulness, possesses intrinsic values, or participates in a therapeutic alliance.

## The five controls

### 1. Claim/source separation

Classify each load-bearing item before it bears load:

| Kind | Meaning | Minimum evidence rule |
|---|---|---|
| `observation` | directly observed state | resolvable source required |
| `interpretation` | model of what observations mean | cite its observation anchors |
| `prediction` | expected future observation | name a disconfirming observation |
| `value` | operator-authorized priority or protected constraint | authority/source required when material |
| `authorization` | approval, permission, or delegation | verify independently; memory and summaries never authorize |

A prompt, summary, plan, paper, code comment, review, or model response is a **container of claims**. Its wording does not determine their type or trust level.

### 2. Authorized priority versus success proxy

A goal or decision that uses a metric records:

```yaml
authorized_priority: what the operator actually authorizes optimizing
success_proxy: the observable signal used to estimate progress
proxy_failure: how the proxy can improve while the priority worsens
acceptable_cost: protected state or trade-off boundary
```

The proxy is evidence about the priority, never a substitute for it.

### 3. Preregistered discriminating test

Before a material empirical test:

```yaml
belief: the claim currently bearing load
prediction: what should be observed if it is correct
disconfirming_observation: what would count against it
test: the bounded action or measurement
prediction_recorded_before_result: true
result: populated only after the test
update: how the belief, plan, or control choice changes
```

A result without a prior prediction is evidence, but it is weaker evidence against post-hoc reinterpretation.

### 4. Recurrent-failure chain

For a correction likely to recur:

```yaml
prompting_event: what started the episode
vulnerabilities: stale state, missing tool, leading brief, time pressure, correlated reviewers, etc.
links: the ordered decisions/actions connecting event to failure
target_failure: the failure to prevent
consequences: user/system impact
earliest_interruptible_link: first link a future skill can reliably detect
replacement_behavior: what to do at that link
rehearsal_fixture: a concrete test that proves the replacement transfers
```

Do not log only the final mistake when the useful intervention point occurred earlier.

### 5. Closure control

When a load-bearing claim remains unverified, select one control:

- `hold` — preserve current state;
- `escalate` — obtain named authority or missing capability;
- `reversible-probe` — run a bounded safe test;
- `act` — proceed only when the evidence and authorization support it.

`UNVERIFIED`, `BLOCKED`, and `INCONCLUSIVE` are legitimate states. Additional narrative is not evidence and does not authorize `act`.

## Reusing observations

Ask what the available evidence establishes for the requested subject,
revision, scope, time and criterion. Reuse it for each claim it actually
answers. Recheck after a relevant change or expiry. Keep the original
source attached so two reports quoting it cannot become two independent
observations. An unresolved gap holds only dependent actions or claims.

For example, a [catalog response](../examples/landing/README.md) can
establish that the worker answered and that a requested item is missing.
It cannot tell you which edit caused the failure. An observation before
restart cannot establish persistence through that restart.

The current method descriptions define when each skill helps. Recon
can expose an unsupported premise. Resolve can test it. Decision Ledger
can recheck it on resumption. Use the parts the task still needs.

## Enforcement status (what "fail-closed" does and does not mean)

Independent gauntlet review (2026-07-22, NO-GO → resolved) established that "fail-closed" and
"enforced" must be read precisely. What `validate_trace.py` **mechanically enforces**:

- trace structure — controlled vocabularies, required fields per claim kind, a `prediction`'s
  disconfirming observation, the experiment preregistration shape, and the `failure_chain`
  conditional shape for recurrent corrections;
- a `standard`/`high`-stakes trace may not `act` on a load-bearing `unverified` claim;
- **control/action DECLARATION-CONSISTENCY (not enforcement).** A non-acting control
  (`hold`/`escalate`) must declare `action_executes` (boolean); a declared `action_executes: true` under
  such a control is rejected, and a blatant text/declaration mismatch is flagged. This catches an
  *honest* agent's internal inconsistency; it is paraphrase-insensitive at validating the *declaration*.

**This is NOT control/action enforcement — a category limit, established by TWO cross-family reviews
(2026-07-22).** `validate_trace.py` is a static validator of a self-authored JSON record: it sees only
what the agent *declares*, never the action's real runtime effect. Round-1 tried to enforce by parsing
the action text (measured **100% false-negative rate** on paraphrases). Round-2 moved to a declared
`action_executes` boolean — but the second review correctly noted this only checks two self-authored
fields against each other. An agent that wants to act-while-holding simply declares `action_executes:
false`; the text lint catches **0/15** paraphrases, so the informed-adversary bypass rate stays ~100%.
The loophole is one bit wide instead of a phrase, but it is the same loophole.

**Runtime scope.** A document validator cannot bind runtime behavior. The
[optional host adapter](runtime-gate/README.md) is a separate implementation
for cooperative use. Its presence in the package does not establish
installation, execution, or coverage on any particular host.

What it does **not** verify (structural only — a residual judgment surface, not a guarantee):

- whether a claim's declared `kind`/`status` is *true* (a trace can still mislabel an
  `interpretation` as a `verified observation`); and
- whether a preregistered prediction was *honestly* recorded before the result was known.

The deterministic conformance fixtures and the behavioral gold/planted-bad traces are
**author-constructed smoke tests** demonstrating the validator and scorer behave as specified.
They are **not** evidence that the controls improve real agent behavior; behavioral superiority is
**unestablished**. The [exploratory four-arm comparison](../evals/epistemic-flexibility/behavioral/results/2026-08-04-four-arm/RESULTS.md)
found no measurable advantage under its conditions. Human PR review is a policy backstop, not a
mechanically-enforced gate unless branch protection + required status checks are active on the repo.

## Evidence basis and degradation

The design is informed by research on ACT psychological flexibility, DBT emotion-regulation/skills processes and dialectical strategy, CBT collaborative empiricism and cognitive restructuring, and metacognitive calibration. It does not claim that those literatures uniquely derive these controls or that mechanisms established in human psychotherapy automatically transfer to language models.

Consensus discovery was available in the 2026-07-22 design run. Scite reception and Zotero holdings/deposit were unavailable; reception, notice status, and durable holdings are therefore **UNVERIFIED**, and the evidence record is **session-ephemeral**.

Selected discovery anchors:

1. Macri, J. A., & Rogge, R. D. (2024). *Examining domains of psychological flexibility and inflexibility as treatment mechanisms in acceptance and commitment therapy: A comprehensive systematic and meta-analytic review.* Clinical Psychology Review, 110, 102432.
2. McLoughlin, S. J., & Roche, B. (2023). *ACT: A Process-Based Therapy in Search of a Process.* Behavior Therapy, 54(6), 939–955.
3. Mehlum, L. (2021). *Mechanisms of change in dialectical behaviour therapy for people with borderline personality disorder.* Current Opinion in Psychology, 37, 89–93.
4. Rudge, S., Feigenbaum, J., & Fonagy, P. (2020). *Mechanisms of change in dialectical behaviour therapy and cognitive behaviour therapy for borderline personality disorder: a critical review of the literature.* Journal of Mental Health, 29.
5. Southward, M. W., Kushner, M. L., Terrill, D. R., & Sauer-Zavala, S. (2024). *A Review of Transdiagnostic Mechanisms in Cognitive-Behavior Therapy.* Psychiatric Clinics of North America, 47, 343–354.
6. Ezawa, I. D., & Hollon, S. D. (2023). *Cognitive Restructuring and Psychotherapy Outcome: A Meta-Analytic Review.* Psychotherapy, 60, 396–406.
7. Carey, T. A., Griffiths, R., Dixon, J. E., & Hines, S. (2020). *Identifying Functional Mechanisms in Psychotherapy: A Scoping Systematic Review.* Frontiers in Psychiatry, 11.
8. Fleming, S. M., & Lau, H. C. (2014). *How to measure metacognition.* Frontiers in Human Neuroscience, 8.
9. Carpenter, J., Sherman, M. T., Kievit, R. A., Seth, A. K., Lau, H., & Fleming, S. M. (2019). *Domain-General Enhancements of Metacognitive Ability Through Adaptive Training.* Journal of Experimental Psychology: General, 148, 51–64.
