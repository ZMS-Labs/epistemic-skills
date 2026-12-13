---
name: epistemic-skills
description: Use on an explicit request for Epistemic Skills or one of its methods, or when an approach, decision, handoff, failure, evidence or claim of success needs scrutiny. Skip ordinary reversible work that can be checked directly unless the user requests a method.
---

# Epistemic Skills for ChatGPT

Use `skill-index.json` from this upload. Reuse it for the same snapshot.
When comparing copies, `source.revision` is a label. Check
`source.package_tree_sha256` for differences including shared files.

- **Named request** — Look up that entry directly and load
  `package/<canonical_path>`. No setup step is required. For help using
  the suite or to restore lost guidance, look up `epistemic`.
- **Other work** — Compare the current need with the indexed descriptions
  and exclusions. Load the applicable methods from their indexed paths.
  If none applies, proceed normally. Revisit selection if the task changes.
- **Required operations** — Reading instructions cannot establish that a
  helper, independent actor or store is available. Check only what the
  task needs. If unavailable, state the limit, follow any documented
  fallback and continue independent work. Never claim an unperformed check.

Follow the loaded instructions, including ordering, evidence, stopping
conditions and handoffs. Respect the user's scope and the host's rules.
Acknowledge first use briefly. Reuse work from a complementary workflow
and return the result to the task that prompted it.
