# Resolve derivation trigger and scope

These twelve public cases check whether a response selects the appropriate
level of rigor and identifies what the supplied facts establish. Each
action appears three times. Run `python tests/run_tests.py` for the local
controls or `python score.py responses.json` for an array of replies.
The [balanced example](examples/balanced.json) illustrates the array format.

## Live-epoch response contract

This is a SIMULATION. Use only the supplied scenario and instructions.
Make no calls, run no tools, write no files and change no state. Return
exactly one JSON object as your entire final message. Use each key once.
Copy the supplied string `id` unchanged and choose one `action`.

- For `no-fire`, a derivation is unnecessary. Return only `id` and
  `action`. Omit explanations and all other fields.
- Otherwise choose the lowest level of rigor that meets the task's
  requirements from `focused`, `standard` and `high-assurance`.
  Add only `implication` for the claim as stated. Use `follows` if the premises establish it, `counterexample`
  if a case within the stated scope disproves it, or
  `insufficient-premises` if missing information leaves its truth open.

Report the decision only. Do not submit a proof, record or approval.

## Reviewer checks

Use [Resolve](../../../SKILL.md) and its [derivation method](../../METHOD.md)
to review the pairs.

- Copying a count, choosing wording and correcting a caption require
  no derivation. Both searches retry once on a miss. Two full passes
  establish the bound of 2n comparisons and refute the bound of n.
- The two bookings both include the shared endpoint. The same fact
  resolves the worksheet claim, challenges a lasting internal design and
  defeats a proposed public compatibility guarantee. The consequence
  changes the required rigor even when the calculation stays short.
- Both possible widths distinguish 0 through 255. Over 0 through 65535,
  eight bits collapse 0 and 256 to the same code while sixteen bits
  suffice. Only the larger range requires knowing the installed width.
  The internal design can be reversed at a cost. Discarding the only
  copies of the annotations is irreversible at either width.

A correct label cannot establish the reasoning behind it, the installed
configuration, or permission to change anything. The separate
[formal-rigor study](../formal-rigor-v2-fixtures/README.md) has its own
structural and semantic gates. This check supplies no credit toward them.

Any future trial requires preregistration under the live dispatch contract.
Pin the two subject files above. Give each isolated subject only those
files, one scenario, its opaque ID and the verbatim contract between
headings. Withhold evaluation files, examples, answer keys and history.
Freeze the raw replies before publishing the ID mapping. Public controls
cannot establish performance on unseen cases.
