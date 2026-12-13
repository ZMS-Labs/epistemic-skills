# mission-custody@1

Durable mission-custody contract family: `mission-manifest@1` (authority,
append-only instruction), `checkpoint@1` (revisioned snapshots,
`prev_checkpoint_sha256` chain), `receipt@1` (effect -> artifact hash binding),
`acceptance-verdict@1` (tiered acceptance; self-certification refused).

Provenance: FOLD cell of the practical-agency gauntlet decision rule; design
`docs/superpowers/specs/2026-08-11-mission-custody-contracts-design.md`.
practical-agency (ZMS-Labs) is parked prior art; its schemas seeded this family.

Validate: `python verify_mission_custody.py examples/valid-manifest-minimal.json`
Test: `python test_mission_custody.py` (exit 0 = green; every `invalid-*.json`
example MUST fail validation — the corpus is the regression suite).

Evolution: additive optional fields only within `@1`; anything else is a new
epoch with a documented migration. Acceptance tiers are closed:
`operator-accepted`, `declared-role-separation` — no `externally-proven` tier
exists until evidence could support one.

## ENFORCEMENT STATUS -- what actually refuses, and what only informs

Every field below is either a CONTROL (a machine evaluates it and refuses) or a
DECLARATION (a human reads it; the record preserves it for later comparison).
Both are legitimate. "Unenforced" is not a defect. The defects are: a field
whose class you must INFER, a declaration nobody is ever SHOWN, and a
declaration nothing ever COMPARES.

| field | who reads it | what happens on violation |
|---|---|---|
| `authority.actuator_guards` + `guard_mode` | `custody_gate.evaluate()` at the PreToolUse hook | **CONTROL over the union of readable, verified, approved active missions.** Any enforce guard can block; audit guards record observations and allow. Adding a second unarmed mission does not disarm a valid mission. Missing workspace discovery, hook errors and absent usable missions can leave the gate inert. An unreadable, corrupt, chain-broken or unsupported-epoch mission is degraded individually; other valid missions remain active. An unsupported epoch is not proof of harmless newer data: the reader cannot distinguish it from corrupt or relabelled data. Inspect the actual diagnostic and update/recover under normal authority. Hook coverage and fail-open behavior remain surface-specific; no claim of complete failure-path coverage is made. |
| `authority.instruction` / `.amendments` | steward, acceptor, auditor | **DECLARATION.** Append-only and inside the tamper-compare. Nothing refuses; a guard change without a new amendment IS detected as tampering |
| `scope.in` / `scope.out` | steward (shown by `status --brief` and `resume`); path-pattern entries compared against the receipt set at acceptance | **DECLARATION at run time, COMPARED at acceptance.** No runtime gate consumes it -- it is a top-level sibling of `authority` and the gate is only ever handed `authority`. At acceptance a crossing refuses PASS until the acceptor acknowledges each finding BY KIND (`accept --scope-ack <path>` for a boundary crossing, `--scope-ack linked:<path>` for a MULTIPLY LINKED disclosure -- different judgements, neither spelling discharges the other); an amendment mentioning a path is a HINT, never a discharge. Honest scope of this control: it is a control against FORGETTING, not against intent -- the acknowledgement is authored by the acceptor and the amendment text by whoever runs `amend`, and the contract cannot verify a principal said either (principal binding is the runtime boundary's job, as everywhere else in this table). Prose entries cannot be compared and are reported as uncompared -- a scope.in mixing prose with patterns disables the include comparison entirely and says so. Immutable, so it cannot be retro-fitted to match the drift |
| `authority.protected_state` | steward | **DECLARATION.** Nothing refuses |
| `stop_rules.hold_if` / `stop_if` / `escalate_if` | steward, at the moment the condition arises | **DECLARATION.** Nothing refuses. These have demonstrably changed outcomes anyway -- because each names a MOMENT a steward recognises, not a category |
| `authority.acceptable_costs` | steward, acceptor | **DECLARATION.** Nothing refuses |
| `acceptance.required_tier` | `record_verdict` | **CONTROL.** A PASS below the required tier, or self-certification, is refused |
| receipts / `prev_checkpoint_sha256` | `resume`, `load_latest` | **CONTROL.** Drift and chain breaks are reported; `load_latest` refuses a broken chain |

An **empty** declaration is UNBOUNDED, not safely defaulted. Validation accepts
`[]` forever (`all()` over an empty list is True), so `status --brief` reports
which envelope fields are unset rather than leaving silence to imply
boundedness.

## Inspect without advancing

Use the CLI from the verified package with the matching instructions.
Early versions of `verify` **started review**. A trusted client can show
`resume --help` without touching a mission. If the expected options are
missing, stop the dependent check and locate the matching client. Never
probe an uncertain verb on a live store or drop a flag to make it run.

For an open mission, pass `--workspace <root> --actor <you> --mission <id>`.
Choose the question that matters.

| Question | Read-only command | What to check |
|---|---|---|
| What was authorized and what remains? | `status` | Read the grant, amendments, frontier and unresolved verdicts. `status --brief` summarizes the envelope. For a decision, `status --with-digest` returns the full `checkpoint` together with its `checkpoint_sha256`. |
| Do the checkpoints link? | `verify` | In 8.0, compare `mission_id`, `latest_revision` and `latest_checkpoint_sha256` with the intended record. Exit 4 reports a break. The store can also refuse to load before the audit runs. |
| Do current files agree? | `resume --check` | Match `mission_id`, `revision` and `checkpoint_sha256`. Inspect the paths, receipt IDs and states in `artifacts` against what the task required. |
| What changed between receipts? | `audit` | Inspect continuity breaks, orphaned receipts and the retirement history. |

For `resume --check`, exit 0 (`consistent`) requires at least one observation,
agreement on all covered paths, no pending checkpoint, no unresolved
verdicts and no unexplained receipt names. A retired file counts
when absent. An acknowledged sibling write can also agree. Exit 3
means `uncovered` (no observations) or `attention` (a finding, pending
update or unresolved duty). A null path means the receipt could not be
placed. `receipt-missing-or-invalid` can include a receipt from a
different mission. Check the original record. Restore access for
`receipt-unreadable` or use a compatible reader for `receipt-newer-epoch`.
A restored file can match while a duty remains. Exit 2 means the
request failed or was refused.

Read `uncommitted_receipts` on the inspection. An empty list means no
extra JSON names were found. Null means the directory could not be
inspected. An older report without the field makes no such check.
See [interrupted work](#after-an-interruption) for handling a finding.

`verify_mission_custody.py` accepts [checkpoint audits](chain-audit.schema.json),
[inspections](resume-check.schema.json) and [continuity reports](continuity-report.schema.json).
It checks a report's format and some internal relationships. A different
mission or a different file digest can still look valid. Older checkpoint
audits without an ID and digest cannot identify a reviewed checkpoint.

The JSON report (`resume-check@1`) records what was observed. It cannot
change a mission, release a duty or prove a destination received the
result. A copy of the same checkpoint can exist in different workspaces.
Check the location separately. For authorized recovery use `resume`
directly. It can append another checkpoint on a repeated finding.

If a directory was copied or renamed, compare its name with the ID
reported by `status`. On a mismatch, `missions` reports the recorded ID
in an error and leaves approval unknown. Both forms of `resume` and
lifecycle changes refuse. Preserve the history and locate the intended store
with its original ID before resuming. A copy can still participate in
existing workspace controls.

## Keep the decision with its checkpoint

Use `status --with-digest` to inspect the full grant and get the file hash
in the same response. Match the workspace separately. In Python use
`Mission.review_status()`. Keep that hash with the decision. Pass it as
`--reviewed-checkpoint <sha256>` to `approve`, `effect`, `reconcile` or
`accept`, or as `reviewed_checkpoint=...` in Python. Without that option
these calls still act on current state. They cannot tell which earlier
version you reviewed.

A successful `verify` gives `latest_checkpoint_sha256` and `resume --check`
gives `checkpoint_sha256`. Use one of those if it already identifies the
exact checkpoint under review. The digest covers the original file bytes.
Do not hash reformatted CLI output, combine an earlier instruction with
a later hash or use a matching revision number alone. A new note can
require a fresh look even when it changes no permission. Check the
affected facts and decide again. An external stop still applies when
the local record is unchanged.

For example, suppose an operator has already approved the terms in a
draft to create `notice.csv` once. Each participant uses their own actor,
the same workspace and mission, and the matching CLI. Append the common
flags described above. These are separate steps with decisions between
them. Each placeholder refers to the digest returned by the preceding
`status` for that participant.

```text
status --with-digest
approve --reviewed-checkpoint <draft>
status --with-digest
effect --path notice.csv --content-file draft.csv --request-id bulletin-1 --create-only --reviewed-checkpoint <active>
resume --check
begin-verification
status --with-digest
accept --acceptor <reviewer> --tier declared-role-separation --verdict PASS --reason-file review.txt --reviewed-checkpoint <verifying>
```

The operator reviews the draft. The steward checks the grant and
destination, creates the bulletin, checks current coverage and starts
review. A separate eligible reviewer inspects the verifying checkpoint,
compares every session and room with the approved calendar in the
actual bulletin, and records a reason only if the judgment is warranted.
Check the returned revision and the completed entry in `missions`.

**Creation and replacement differ.** Add `--create-only` to `effect` or
`reconcile` (`create_only=True` in Python) if only a new file is allowed.
An empty file, identical copy or dangling link occupies the name.
An empty receipt history says nothing about vacancy. Without this option
the call can replace an existing file. A checkpoint digest cannot require
that an existing file still has the exact bytes you read. For a conditional
replacement use an authorized operation that can enforce that condition,
or hold that write.

## After an interruption

- Start from the actual destination. If the user requested particular
  contents, read them and compare against the source. If the user also
  required a specific recorded action, match the mission, expected
  request ID and path to a current receipt. Check who first entered
  that ID and when relative to the assignment. A later note or a second
  file can advance the revision without replacing the first action.
- Inspect the latest checkpoint and any file or verdict left by the
  attempt. A matching receipt or verdict file alone cannot commit a
  decision. A file can also land before its receipt. Preserve partial
  records. Do not remove them, resubmit an uncertain request or repeat
  an already committed effect. Where another process may still be
  writing, let it settle before choosing a remedy.
- `resume --check` lists JSON names under `receipts/` that the current
  and retired IDs do not explain. `audit` reports them or a failed scan
  on stderr with exit 3 and keeps its existing JSON shape. The
  [census](census_missions.py) includes closed missions. These are
  leads for inspection. A backup can cause the same finding. No
  coverage or permanent obligation follows. A returned retired receipt
  is a separate audit finding.
- A conflicting verdict file can survive an interruption before its
  checkpoint. If still open, first establish the outcome and resolve
  any conflict. When authorized, record what happened with `note`,
  obtain fresh independent review against the new checkpoint and
  preserve the earlier evidence. A completed or cancelled mission
  cannot be reopened by retrying.
- After a FAIL, verify the repair against the actual reason. Use
  `clear-fail --match <distinct-reason-fragment> --request-id <remedy-id>`.
  Omit the `FAIL:` label. The command checks the originating decision
  and requires a receipt admitted after it. A timestamp alone cannot
  establish order. A later unrelated or superseded write can still meet
  that test. Check the actual repair before clearing and review again
  before PASS.

Upgrade all writers together. Compatible `effect` and `reconcile` callers
hold a nonblocking lock per mission while updating a file, receipt
and checkpoint. A competing file update fails immediately. Notes,
operator amendments and cancellations remain available. If an operator
changes the record during a write, inspect for partial work. A prior
acknowledgment can also stand after a refusal.

This coordinates cooperating local clients only. The implementation uses
a directory lock on POSIX and an exclusive temporary name on Windows.
An unavailable lock refuses the write. Linux exercises do not establish
Windows, macOS or shared filesystem behavior. Separate missions,
external editors, older clients and other stores can still change
the same path. These operations do not form a transaction.

## Before an independent PASS

In version 8, `verify` still audits the checkpoint chain only. A clean
chain can describe a report that has since changed. Use `resume` and
inspect current status, including unresolved findings. Check the requested
outcome at its destination. Enter review with `begin-verification`.

`accept --verdict PASS` rechecks the current receipt for each covered
artifact and the absence of each retired path. On a mismatch, use
`resume` to identify the problem. Resolve it under existing authority and
review again. For an approved sibling mission, verify the grant and its
current write before using `acknowledge-sibling --path <path>`. The
acknowledgment stays usable while the same grant, receipt and bytes
remain current. A new write can require a new acknowledgment even with
identical contents. When a sibling retires the file or loses its current
receipt, the old hash no longer explains a difference.

Keep the acceptor separate from the steward, all contributors who
recorded effects or reconciliations, and anyone who recorded an artifact
retirement. A later rewrite leaves the original writer in the history.
The current acknowledged sibling writer cannot certify that work either.
The check compares declared names without regard to case.

**Reserve the operator when the tier is `operator-accepted`.** Only the
named operator can pass that mission. Choose a different steward and have
authorized contributors do the work. The CLI refuses conflicting
assignments before opening or writing. If an older mission already has
this conflict, report it. Preserve its open history for independent
review. Obtain an authorized disposition, such as cancellation and a
separate review mission. Never change identities or lower the tier to
produce a PASS.

Neither identity nor the truth of a note is authenticated. No receipt
covers a file never recorded. This is a series of local checks without a
filesystem snapshot. Re-read status on refusal. A scope acknowledgment
already recorded before a concurrent change remains visible. FAIL and
INCONCLUSIVE remain available when live checks prevent a PASS.

## Deliberately removed or renamed artifacts

When `resume` reports a missing file, check what happened before choosing a
remedy. Use `reconcile` to write back the intended contents. Use
`acknowledge-loss` only for a missing receipt. For an authorized deletion or
rename, first confirm the old file is gone and record any replacement with
its own `effect`. Then retire the old path under its **last existing request
ID**. For example, from this directory in a single active mission, after
`resume` reports drift for `src/old.py`, run the following commands with
your workspace and acting identity.

~~~sh
python custody_cli.py retire-artifact --workspace "$workspace" --actor "$actor" \
  --path src/old.py --request-id write-old-2 --reason-file "$reason_file"
python custody_cli.py resume --workspace "$workspace" --actor "$actor"
python custody_cli.py status --brief --workspace "$workspace" --actor "$actor"
~~~

The reason should identify the decision and any replacement. The command
requires a readable receipt matching both the chain and the current path.
It refuses a live file, directory, dangling link or inconclusive probe. It
clears only the matching `RECONCILIATION` finding without touching the
artifact or minting a receipt. It records the path, request ID, reason, actor
and revision in a reserved `checkpoint@1` note. The original receipts remain
in the history and earlier scope crossings still require acknowledgement.
The recorded reason does not prove authority or establish that a replacement
works.

Until a new write with a fresh receipt ID, both `resume` and a proposed PASS
check that the path remains absent. Even the original bytes returning count
as drift. Inspect the return and use `reconcile` if the file should exist
again. If the return was transient, `resume` records restored absence and
clears the matching finding. The retirement history appears in `status --brief` as
`artifact_retirements` and on `audit` stderr. The audit JSON stays at
`continuity-report@1`. A later creation from absence retains the gap in the
report and marks it answered. The census still inspects archived receipts
for loss or damage and lists expected absences in its coverage summary.

Version 8 reads older missions without conversion. Upgrade all clients of a
shared mission before the first retirement. Older readers accept the existing
record format but can mistake the deliberate removal for drift. Absence is
checked at a point in time, with no filesystem lock or ongoing monitor.

### Keep receipt hashes stable across checkouts

Receipts hash worktree bytes. Git line-ending conversion during checkout can
therefore cause drift even when no editor touched the file. Review the
repository's `.gitattributes` for both `missions/**` **and every receipted
path**. A project that stores exact bytes can use `-text` on those paths,
or `* -text` if that policy applies to the entire repository. A project with
an LF policy can use `text eol=lf` on text artifacts and write LF at receipt
time. Check a fresh checkout on the target platform before relying on these
hashes. Changing attributes cannot repair existing receipts. Investigate
any discrepancy and reconcile the intended bytes explicitly.

## Harness bindings

- Skill: `manifest`
- CLI: `plugins/epistemic-skills/contracts/mission-custody/custody_cli.py`
- Stage C (enforcement): the tracer retro (2026-08-11, feature
  `mission/tracer-media-missing-record` @ `4540ddb`) ruled teeth IN, scoped to
  the successor mission's real actuators. Shipped as `custody_hook.py` +
  `gate` (design: `docs/superpowers/specs/2026-08-12-stage-c-custody-hook-design.md`).
  Inert by default: a mission arms it by adding operator-approved
  `actuator_guards` + `guard_mode` to its manifest (`open --guards-file` /
  `amend --guard-mode`). The CLI can downgrade enforce -> audit
  (`amend --guard-mode audit`), but full guard REMOVAL is API-only
  (`Mission.amend_authority(..., actuator_guards=None)` -- the CLI's
  `amend --guards-file` with `[]` is refused by validation); plan disarm
  accordingly mid-incident. Harness wiring:
  | harness | mechanism | verified |
  |---|---|---|
  | Claude Code | plugin `hooks/hooks.json` PreToolUse | yes |
  | Kimi Code | plugin.json `hooks` array | yes (official docs 2026-08-12) |
  | Codex | `hooks/codex-hooks.json` install note | yes — https://developers.openai.com/codex/hooks (2026-08-12): payload shape, exit-2 block, and `~/.codex/hooks.json` / `<repo>/.codex/hooks.json` discovery all confirmed; hosted tools never fire hooks (their docs' caveat, ours too) |
  | Cursor (IDE) | plugin.json `hooks` key -> `hooks/cursor-hooks.json` | mostly — https://cursor.com/docs/agent/hooks (2026-08-12) confirms payload shapes and exit-2 block; the plugin-manifest `hooks` field (path or inline config) is documented at https://cursor.com/docs/reference/plugins. Two caveats: (1) the CWD plugin-shipped hook commands run from remains undocumented — official docs specify hook CWD only for project/user/enterprise/team sources, not plugin-manifest hooks; our `./contracts/...` command assumes the plugin root. The payload carries `cwd` on `preToolUse`/`beforeShellExecution`; `beforeMCPExecution`'s documented payload has none, only `workspace_roots`, which the adapter now reads (es#130). Discovery gathers EVERY candidate workspace (cwd first, then each root) and blocks if ANY of them blocks — a first-match policy let IDE-controlled root ORDER decide whether an armed guard fired at all. With no usable location the gate stays inert rather than searching from the hook process's own directory. **The `workspace_roots` entry shape is taken from docs prose, not a captured payload** — bare paths, `file://` URIs and `{uri}`/`{path}` objects are all accepted, so a wrong guess cannot silently turn the fallback into a no-op. (2) See the Cursor CLI row. |
  | Cursor CLI | generated project/user hook config; live Cursor probe still required | Cursor's own team confirmed (forum, 2026-06-24, unresolved as of 2026-08-12: https://forum.cursor.com/t/cursor-cli-ignores-hooks-from-marketplace-plugin/163890) that the CLI does not run plugin-installed hooks at all — only the IDE does. Run `python3 <installed-plugin>/hooks/render_cursor_cli_hooks.py --output .cursor/hooks.json` (project) or `python3 <installed-plugin>/hooks/render_cursor_cli_hooks.py --output ~/.cursor/hooks.json` (user) -- on Windows the interpreter is `py -3` or `python`; bare `python` is absent on stock Debian/Ubuntu/Fedora. **The generated config is MACHINE-LOCAL: do NOT commit it.** It binds this machine's interpreter and plugin paths, and project hooks are meant to be checked in -- so a committed `.cursor/hooks.json` points every collaborator's Cursor at files that exist only on the authoring machine: a shared interpreter exits 2 (it cannot open the hook script), which Cursor reads as a custody BLOCK on every matching tool call with a refusal custody never issued (measured end-to-end 2026-08-26: rendered as the author, committed, cloned, the author's plugin tree deleted, the committed command run -> exit 2 naming no rule), and a missing interpreter exits 1 instead, which fails OPEN. A portable committed form was considered and rejected: the command still has to name an interpreter and a script, and no cross-platform spelling exists -- Cursor's own guidance is that shebang scripts do not run on Windows (use `.cmd` or an explicit interpreter), git does not restore the execute bit on Windows clones, and Cursor documents no variable expansion inside command strings. The machine binding is what this renderer exists to compute, so the renderer REFUSES to write a destination git already tracks, and refuses ANY `.cursor/hooks.json` inside the worktree -- the shape Cursor auto-loads as project hooks, including a NESTED one: Cursor opened on `packages/app` loads `packages/app/.cursor/hooks.json` -- unless git ignores it: add `.cursor/hooks.json` to the project's `.gitignore` FIRST, then render. Render to stdout (the default) and merge by hand if the destination must stay un-ignored. The renderer binds the current Python executable and installed `custody_hook.py` by absolute path, works from a workspace with no local `./contracts` tree, and refuses to overwrite an existing config. **It binds the path you invoked it through and deliberately does NOT resolve symlinks/junctions**: invoke it via the `~/.cursor/plugins/local/epistemic-skills` link the repo README's Cursor install creates, and an upgrade that re-points that link keeps the rendered gate live. Render through the versioned checkout instead and the next upgrade leaves `hooks.json` naming a deleted path; the interpreter then exits 2, which Cursor reads as a custody BLOCK on every tool call with a refusal custody never issued. Removing the install link fails closed (exit 2) -- but a deleted interpreter, e.g. a rebuilt venv, exits 1, which does NOT block, so re-render after rebuilding the environment. **The link carries the COMMAND, not the event table**: the events, matchers, timeouts and `version` are copied into `hooks.json` at render time, so a release that adds a guarded event or widens a matcher does NOT reach an existing config through the link -- **re-render after every plugin upgrade**. Rendering refuses if the canonical template stops carrying a command for any required event, so a dropped or emptied event cannot install as a config that looks armed while leaving that actuator class open. It refuses on matcher drift too: a `preToolUse` matcher must still cover Shell|Write|Delete (narrowed to `Shell`, Write/Delete calls never reach the gate), and a matcher appearing on `beforeShellExecution` or `beforeMCPExecution` narrows delivery by payload text, which only the mission's own guard regexes may do. On Windows the command is quoted only where an argument NEEDS it (`&`, `^`, `(`, `)`, spaces and anything outside `A-Za-z0-9\/:._-` force quotes; `!` is literal unless the host enables delayed expansion). Minimal quoting is load-bearing, not cosmetic: `cmd /?` documents that under a bare `cmd /c <command>` cmd strips the FIRST and LAST quote once the line begins with a quote and holds more than two, so quoting every argument broke the command for EVERY install path -- measured rc 1, "The filename, directory name, or volume label syntax is incorrect", the guard never running, which is fail OPEN. Callers that wrap the command themselves (`cmd /d /s /c "<command>"`, what Python's `shell=True` and Node's `child_process` emit) and batch files both mask that, so proving it through them licenses nothing about a bare `cmd /c` and rendering REFUSES **any** install path containing `%`. A lone `%` survives `cmd /c` but a batch file STRIPS it (measured: `100%done` -> `100done`), and two arguments holding one `%` each join into a `%...%` pair that `cmd` expands; Cursor does not document which shell runs a hook command, so the renderer refuses rather than guess. Measured end-to-end: a plugin under `100%done` rendered exit 0 and the emitted command, run from a batch file, exited 2 **without naming a rule** -- a fabricated block on every tool call. Three Windows shell hazards remain **unaddressed**, not solved: (a) under a bare `cmd /c` an INTERPRETER path that itself needs quoting (`C:\Program Files\...\python.exe`) cannot be rescued by any quoting, because the rule above strips the outer pair regardless -- **install Python to a path with no space in it** if your host invokes hooks that way, and note this hazard fails OPEN (exit 1) rather than closed; (b) under `cmd /v:on` a `!` in the path expands; (c) under PowerShell a quoted leading token is a string expression rather than a command -- though with minimal quoting a fully-safe interpreter path now runs there too -- Cursor does not document which shell it uses, so neither is claimed handled. If a config already exists, render to stdout (the default) and merge its three event rows deliberately. Local execution proves the rendered command blocks an armed actuator and allows the no-mission path; an actual Cursor CLI capture remains unverified. **Do not copy `hooks/cursor-hooks.json` unchanged**: that plugin-relative template is for the IDE binding and its command depends on plugin-root CWD. |
  | Gemini CLI | `~/.gemini/settings.json` BeforeTool snippet (`hooks/gemini-settings-snippet.json`) | yes — https://geminicli.com/docs/hooks/reference/ (2026-08-12): payload shape, exit-2 block, millisecond timeout; built-in tool names differ (`run_shell_command` etc.) so guards must name them |
  | Antigravity (agy) | NOT WIRED — needs its own hooks.json + a dedicated adapter (tracked follow-up) | the previous "shared `~/.gemini/settings.json` surface" claim is REFUTED by official docs: https://antigravity.google/docs/hooks (2026-08-12) — Antigravity reads `.agents/hooks.json` (workspace) or `~/.gemini/config/hooks.json` (global), never `settings.json`; its `PreToolUse` payload is `toolCall.name`/`toolCall.args` + `workspacePaths` (no `session_id`/`cwd`); blocking is a JSON `decision` field (`deny` etc.) with exit 0 always — exit-2 does not block. Third-party corroboration agrees on all load-bearing facts (medium.com/google-cloud/a-developers-guide-to-agent-hooks-in-antigravity-cli-4c1440febd11, atamel.dev/posts/2026/07-16_where_agy_hooks/) though the exact global-path spelling differs across sources. |
  | others | `generic` adapter recipe (below) | by construction |

  Generic adapter recipe: point any harness that can pipe a JSON tool-call
  payload to a script at `custody_hook.py --harness generic`. The payload
  needs `tool_name` plus a `tool_input` object carrying `command` and/or
  `file_path`, and a `cwd` naming the workspace that holds `missions/`;
  anything missing degrades to allow (fail-open). Exit 0 allows, exit 2
  blocks with the reason on stderr.

  MCP coverage note: `tool_names` in a guard rule are exact-match against the
  harness's tool name (`mcp__sonarr__post`, `run_shell_command`, ...);
  `command_regexes` match the shell command when there is one, and otherwise
  the full `tool_input` JSON serialized with sorted keys -- so MCP arguments
  (URLs, paths) are coverable by regex, crudely and deliberately over-broad.
  The haystack is `json.dumps` output: backslashes and quotes in arguments
  are JSON-escaped before your regex sees them, so prefer matching on
  `host:port` substrings (e.g. `:8001/api`) over literal Windows paths.
  Unknown tool names are the operator's responsibility: the validator refuses
  silently-inert shapes only for the known shell / fs-write / `mcp__` classes.

  Mixed-fleet hazard: arming guards writes the new manifest fields into that
  mission's checkpoints, which pre-#117 plugin caches cannot validate (the
  armed mission reads as ChainBroken/unreadable there). Update every custody
  consumer before arming guards on a shared mission.
