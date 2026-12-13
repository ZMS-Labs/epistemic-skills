# Scite MCP — first-contact protocol (SUPERSEDED — see scite-profile.md)

**First contact happened 2026-07-17: the live surface is
recorded in `scite-profile.md`, which supersedes this file.** Retained for
provenance: the pre-contact documented surface below turned out materially
wrong (24 tools, no `check_holdings`, anonymous-tier silent degradation).

Status as of 2026-07-17 (pre-contact): the Scite MCP server
(`https://api.scite.ai/mcp`, OAuth via `api.scite.ai/mcp/oauth/*`, scope
`mcp`) is registered in Claude Code user config, transport-level Connected.
Everything below is from public documentation and marketing material.

## Documented capabilities (unverified)

- Literature search over ~250M articles/chapters/preprints/datasets.
- Smart Citation retrieval: citing statements classified
  **supporting / contrasting / mentioning**, with the citation *context*
  (the excerpt around the citation) and DOI/metadata.
- Citation tallies/metrics per paper.
- DOI lookup / related-work discovery.
- `check_holdings` — institutional/personal full-text availability.

Sources: mcpservers.org/servers/www-scite-ai-mcp; Research Solutions launch
PR (2026); scite.ai; api.scite.ai/docs.

## Superseded procedure

The original plan called for a full inventory, known-answer probes and
profile publication. For current access, coverage and authority checks,
use [the observed profile](scite-profile.md#current-use). This historical
plan grants no permission to make calls, spend, edit or distribute files.

## Known constraints to check at first contact

- Is search query-only or structured? (Mirrors the Consensus capability
  negotiation.)
- Are tallies returned with search results or only per-DOI?
- Is there a retraction/notice field, or is retraction inferred from
  editorial-notice citation types?
- Subscription gating: which calls require the paid plan; what does an
  entitlement failure look like (401 vs empty result) — an empty result that
  is actually an auth failure would silently fake "no contrasting citations",
  which is exactly the failure mode the unknown≠absent rule exists for.
  **If an engine call's failure is distinguishable from a true empty result,
  the run record must distinguish them.**
