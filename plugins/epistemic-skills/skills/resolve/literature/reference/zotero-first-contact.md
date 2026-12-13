# Zotero — durable library substrate (first contact)

> **Not permanent configuration — re-check live.** This records the *epistemic
> role* of the durable library layer and the access modes agents may find.
> Live schema / LOCAL.md bindings win. Capabilities and auth state drift.

## What the library can establish

| Layer | Question | Unit | Lifetime |
|---|---|---|---|
| Consensus | What does the literature say? | paper | session-bound discovery |
| Scite | How was this paper received? | citation statement | session-bound interrogation |
| **Zotero (library)** | What do *we* already hold, and what must this run leave behind? | library item (DOI-keyed) | **durable across sessions** |

Use Zotero when existing holdings matter or a deposit is requested.
A library item establishes storage. Another copy of the same paper adds
no independent scientific support. An ordinary citation check can finish
without a library operation.

## Access modes (negotiate every run)

Use an authorized route to the intended library. Confirm the account and
scope before access. Read access, write access and permission to spend are
separate. Possession of a credential grants no task authority.

1. **Zotero Web API** (`api.zotero.org`) with a scoped API key + user/group
   library id — machine-readable holdings search and DOI deposit when
   configured and permitted.
2. **Library MCP** (if a harness registers one) — inspect live tool schema;
   same holdings/deposit contract.
3. **Operator-mediated GUI** — desktop or web-desktop Zotero behind SSO.
   For an authorized deposit that needs operator action, supply the DOI
   list and collection name and record `deposit: OPERATOR_PENDING`.

Never invent a silent GUI drive. A KasmVNC / remote-desktop canvas is often
**operator-only** (browser automation extensions frequently cannot inject into
an active VNC canvas).

## Holdings / deposit contract

**Holdings check (when relevant and authorized, before rediscovery):**
- Search by DOI first; fall back to exact title.
- Record the item key, DOI and relevant permitted details. Keep private
  notes and collection information within the authorized audience.
- Use `holdings: empty` only for a successful search with no matches in
  the checked scope. A failed lookup leaves holdings unknown.

**Deposit (only when authorized):**
- Confirm the intended library, selected items and allowed changes.
  Reuse existing records. Create a collection, add items or change tags
  only within that scope. A research request alone authorizes none of
  those writes.
- Prefer DOI matching. For a new run collection, one naming convention is
  `evidence-research/<claim-or-decision-id>/<YYYY-MM-DD>`.
- Verify item keys in the intended library or record dated operator
  confirmation before reporting a deposit. Report unconfirmed items
  separately. Preserve the task's own evidence record independently.

**At-rest Scite plugin (optional, complementary to Scite MCP):**
- Plugin fetches public Smart Citation data **by DOI** — no Scite account
  required for the plugin (do not conflate with Scite *MCP* OAuth).
- Columns are often off by default; empty library ⇒ blank columns (not
  "zero contrasting").
- Label any plugin-sourced reception as
  `reception: zotero-plugin-at-rest (no MCP contexts)` — never as a live
  Scite MCP pass.

## Degradation labels (copy verbatim into the matrix)

| Condition | Stamp |
|---|---|
| Required library unavailable | `holdings: UNVERIFIED (Zotero unavailable)` |
| Deposit outside scope or deliberately skipped | `deposit: SKIPPED` |
| Operator must finish an authorized GUI deposit | `deposit: OPERATOR_PENDING` |
| Library reachable but has zero items for the claim | `holdings: empty` |
| Item already in library | `holdings: held` |
| Item added this run | `holdings: deposited-this-run` |

## Anti-patterns

| Thought | Reality |
|---|---|
| "I listed the DOIs in the chat — that's a deposit" | No. Deposit means a library item with a durable key. |
| "Zotero GUI loaded a 200 — library is usable" | Auth walls and empty sync states still count as unavailable / empty. |
| "Scite plugin columns are blank ⇒ no retractions" | Empty library or disabled columns look identical — verify DOI item + columns enabled. |
| "The library is unavailable, so stop the research" | State which library work remains unverified and continue independent authorized checks. |

## Fleet binding

Concrete host, SSO, sync account status, and operator GUI steps live in
`LOCAL.md` — never hardcode a host into this file.
