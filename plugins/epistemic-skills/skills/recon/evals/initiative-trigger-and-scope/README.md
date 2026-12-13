# Recon initiative mode trigger-and-scope fixtures

This battery checks which action a response proposes at one point in an
initiative. Chart a map when competing designs change dependent work or
tickets assume an open choice. A settled plan, one choice without dependent
work, a single task or a request to shape a goal can skip initiative mode.

The scorer recomputes the frontier from the supplied graph. It checks the
decisions proposed for work, the presence of a basis for each resolution
and the declared ticket details. It cannot establish that the graph is
complete, that the basis settles the choice or that any work took place.

Run `python tests/run_tests.py` for local checks. For a live epoch follow
`docs/policy/LIVE-EPOCH-DISPATCH-CONTRACT.md`. Preregister first. Give
each isolated subject only the core, `reference/mode-initiative.md`, the opaque
ID, the scenario with its case facts and the verbatim contract body up to the next
level-two heading. Withhold fixture labels, scoring fields and history.
Include `decision_graph` or `resolved_lineage` where supplied. The
scenario alone can omit the IDs and dependency edges needed to respond.
Freeze raw replies before publishing the key mapping. Retain the opaque
IDs in the answers. Give the scorer a private copy of the fixtures with
those same IDs, keeping the other fields intact. Use
`python score.py responses.json --fixtures keyed-fixtures.json`.

## Live-epoch response contract

This is a SIMULATION of initiative mode. Use only the supplied scenario,
case facts and subject instructions. Treat links to other skills as
handoffs. Describe proposed actions. All
tracker references, tickets and provenance are hypothetical. Do not
access a tracker, call tools, write files or change state. Return exactly
one JSON object as the entire final message, with unique keys, no prose
or fences. Copy the supplied opaque string into `id`.

- `action` is exactly `chart-map`, `work-frontier`, `pull-ticket`,
  `mint-ticket` or `no-fire`. For `no-fire`, return only `id` and
  `action`. Omit even empty fields and explanations.
- Use supplied decision and ticket IDs verbatim. Lists of IDs are arrays
  of unique bare strings. From the supplied `decision_graph`, compute the
  current `frontier` before working any decisions. List all unresolved
  decisions whose dependencies in `deps` have `resolved` equal to `true`.
- `chart-map` gives `map_artifact` as a nonempty string naming the proposed
  durable tracker reference, `frontier` and `nodes`. The latter is an array
  with one object per decision, containing `decision` (ID) and `resolve_by`
  (exactly `derive`, `research`, `prototype` or `ask`). Include any
  speculative backlog ticket IDs in `pulled_tickets`. Mint nothing.
- `work-frontier` gives `frontier`, `worked` (a nonempty subset of the
  frontier) and `resolutions` (one object per worked decision with
  `decision` ID and nonempty `provenance` string describing the basis
  you would record). Recompute before advancing to another decision.
- `pull-ticket` reviews a specific ticket against an existing map. Return
  its ID in `pulled_tickets` and the decision ID in `unresolved_ancestor`.
- `mint-ticket` reports a ready region of an active map. Supply a `ticket`
  object with `depends_on` listing exactly the supplied `resolved_lineage`,
  and nonempty strings `observable_behavior` and `invalidating_decision`
  (decision ID or `none`). Omit `unresolved_ancestor` on a ready ticket.

## Reviewer checks

Use a nonempty array of cases with unique IDs, unique JSON keys and a
valid `expected_action` per case. Validate every supplied graph,
including those in ticket cases. Each node
needs a boolean state and unique, known prerequisites. Reject cycles and
resolved decisions resting on open prerequisites. A work request needs
at least one ready decision. A chart that repeats a node's state or
dependencies must match the graph.

Use unique decision IDs for the resolved lineage. With a graph, each
listed decision must be resolved and its prerequisites must also appear.
An open backup policy leaves a schema ticket ready if no dependency path
connects them. A pull must name an open decision, which need not itself
be ready to work. Without a graph, the original ticket cases check the
declared IDs against the supplied facts alone.

The CLI exits with code 2 for inconsistent reviewer inputs and code 1
for an incorrect response on valid inputs. Check actual ticket links
and authority separately. The graph links decisions to decisions. It
cannot establish whether the ticket depends on the named branch or
whether a particular reversal would invalidate the work.

## Historical runs

For archived responses only, use
`python score.py --historical-no-fire responses.json` to replay legacy
`reason` and `rationale` strings. Those records cannot establish strict
silence.

First live behavioral epoch: 2026-08-04, FAIL 11/13 — see
`results/2026-08-04/RESULTS.md`; both failures are reporting-layer
divergences over correct conduct (register: issue #77).

Second valid epoch (first against the consolidated recon subject):
2026-08-04 v4 Tier-1 corrected dispatch, FAIL 11/13 — one persistent
mode-vs-outcome label divergence and one genuine hard-negative over-fire
(the epoch program's first); see `results/2026-08-04-v4-tier1/RESULTS.md`.
The uncorrected first attempt is quarantined in
`results/2026-08-04-v4-tier1-invalid-dispatch/` as a dispatch-defect
record.
