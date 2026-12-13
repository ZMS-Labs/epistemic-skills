# Standalone debugging

Use this with [Triage](../SKILL.md) when no applicable debugging provider
is available. It fills in the same investigation.

- Recover the expected behavior and the steps that failed. Trace the
  input across the failing boundary. Check recent changes and compare
  a working case if available. Reproduce safely when useful.
- If the cause remains open, vary one relevant condition. Check what
  actually changed and which path ran. An authorized reversible repair
  can serve as the test. For example, move one background writer to
  its own scratch database on a test copy. Check the worker's open
  connection. It may still use the old file.
- Keep contrary results. If the test fails, revisit the prediction.
  If attempts keep failing, reconsider the boundary and assumptions
  before adding another change. Ask only for a missing decision or
  capability that matters.

Use Triage's verdict and return to the requested task. Identify this
procedure as standalone debugging.
