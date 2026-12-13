# Epistemic data collection

Produce the required task result and its supporting evidence first.
An [engagement line](skill-run-ledger.md) describes skill use. A separate
event describes an eligible observation or forecast. Neither substitutes
for the underlying evidence.

## Decide whether to collect

Only collect within an authorized scope. Check the skill's
[eligibility map](../contracts/epistemic-events/skill-event-map.json)
for the event kind, matching condition, collection mode and permitted
outcome sources. A match alone gives no permission to store or transmit
data. Without authority or a matching condition, emit nothing and say
nothing about collection.

For example, an ordinary status check creates no event merely because
Health ran. An authorized sample of a field incident can qualify. If the
collector is missing or fails, keep the primary result unchanged. Report
any required collection gap through the evaluation's own process.

## Keep evidence and interpretation separate

- Use [`epistemic-event@1`](../contracts/epistemic-events/epistemic-event.schema.json).
  An `observational` event carries an observation and no probability.
  Never score it as a forecast. A `calibratable` event needs an outcome
  class, probability and resolution rule. For a `conditional` mapping,
  use the variant the actual evidence supports.
- Preserve when the claim was made. Capture any required preregistration
  before observing the outcome. Label later extraction `post_hoc`. It
  cannot establish preregistration.
- Link a later [`epistemic-outcome@1`](../contracts/epistemic-events/epistemic-outcome.schema.json)
  by event ID. Verify the link, terminal outcome, evidence and independent
  review before counting it. Preserve uncertainty and link corrections
  to the observations they supersede.
  A collection receipt attests only to the recorded envelope. It cannot
  establish the truth of an outcome.

## Minimize private data

Use `portable-minimized` events with hashed references. Keep prompts,
transcripts, user prose, raw outputs, evidence contents, secrets,
private paths, exact model IDs and session IDs out of both record types.
Never copy the skill output into a calibration service. Review the actual
values for privacy before any authorized transfer. The
[validator](../contracts/epistemic-events/verify_epistemic_event.py)
checks structure and prohibited keys. Use `verify_current_event` for new
events and `verify_event` for replay. Only the former checks the current
map. Neither can authenticate evidence, prove independence or authorize
disclosure.
