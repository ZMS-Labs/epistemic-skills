# Runtime role binding

Gauntlet role definitions are canonical in the plugin's `agents/` directory.
Every runtime must bind those exact definitions before dispatch; merely giving a
generic worker a similar-sounding task is not equivalent.

## Binding modes

| Mode | Use when | Required record |
|---|---|---|
| `native-agent` | The runtime resolves the intended role and can deliver its assignment in isolation. | Record the resolved name, source and selected card with the dispatch evidence. |
| `materialized-role` | The runtime has isolated sub-agents but cannot register packaged custom roles. | `gauntlet-role-binding@1` JSON from `scripts/materialize_role.py`, including role, persona, dossier, and prompt hashes. |

Binding mode and orchestration mode are separate. A runtime may use
`materialized-role` with a concurrent fan-out and still satisfy the standard
independence barrier. Use `orchestration: manual-degraded` only when the runtime
cannot run isolated calls concurrently.

## Runtime matrix

| Runtime | Native package path | Required behavior |
|---|---|---|
| Claude Code | Plugin-root `agents/*.md` | Resolve the plugin agent by bare or namespaced name; fall back to materialization if runtime discovery fails. |
| Cursor | `.cursor-plugin/plugin.json` declares `"agents": "./agents/"` | Resolve the plugin subagent; fall back to materialization if unavailable. |
| Gemini CLI | Extension-root `agents/*.md` (preview runtime feature) | Resolve the extension sub-agent after restarting the session; fall back to materialization if unavailable. |
| Codex | User-agent TOML files are separate from the plugin cache. | [Check the active profile](#register-the-native-roles-in-codex) and start a fresh task. Use materialization if binding is uncertain. |
| Kimi Code | The plugin manifest points to the package's `agents/` directory. | After `/reload`, check the managed package and the selected role. In a repository install, run helpers from `plugins/epistemic-skills/skills/gauntlet/` under the managed root. The outer shortcuts can refer to an older or newer checkout. Use materialization when native binding is uncertain. |
| Antigravity | Native plugin/import discovery processes the root `agents/*.md` tree | Resolve the imported plugin agent; fall back to materialization if runtime discovery fails. |
| Other harnesses | Harness-specific | Probe native bare/namespaced resolution first; otherwise use materialization. |

## Materialize a role

Use the saved selection for a standard role. From this skill directory,
set `run` to the private run directory. For a selected evaluator,
generator or gate, pass its ID with `--lens` and the matching role.
Use separate calls and packets. For example, if a red-lines gate was
selected, prepare its prompt first.

```sh
python -IB scripts/materialize_role.py --selection "$run/prompts/selection.json" \
  --role gauntlet-arbitrator --lens red-lines-arbitrator \
  --dossier "$run/gate-packet.md" --out "$run/prompts/gate.binding.json"
```

Keep the original dossier intact. For a gate, supply a packet containing
the dossier, the relevant assignment, checked reports and fingerprint.
Keep the other gates' responses separate. Check the returned ID and save
each response in `gates/<id>.json`. For an open choice retain the original
array of generator responses in `option-sets.json` at the run root.

After checking the sources, prepare the selected final judge directly
from those files. This replaces the hand-assembled judge packet.

```sh
python -IB scripts/finalize_run.py --run-dir "$run" --prepare-judge
```

This creates `prompts/judge.binding.json` without calling anyone or
writing a verdict. It includes the final judge's card and the checked
inputs. It excludes the seat log, selection scores, other bindings,
draft arbitration and summary. Inspect the dossier and report contents
for disclosure limits. Confirm that the reviewer can read the evidence.
Dispatch only the `prompt` field. Keep each complete JSON record beside
the evidence for that call. Check `persona_id` and `selection_sha256`
against the intended assignment. The selector replays before binding.
An extra `--persona` file must match the selected card. Using
`--persona` alone retains the manual route for custom work. Disclose
the adaptation. It carries no verified selection identity.

Record the judge's mode as `materialized-role`. Finalization and replay
reconstruct that prompt and check it against the saved binding. Preserve
the host's dispatch record separately where available. Compare the prompt
actually sent with the prepared one. Replacing both the binding and its
inputs before finalization can otherwise look like a consistent review.
For a genuine revision, retain the old run and prepare a new judgment on
the changed evidence. For native roles follow the [Workflow instructions](execution-model.md#reference-workflow).

If neither native binding nor materialization can be completed, disclose the
limit. An explicitly labeled same-context application may still examine distinct
questions, but cannot claim isolated or blinded role execution.

## Register the native roles in Codex

For native roles, check the intended installation first. From this skill's
directory, set `profile` to the active Codex home (usually
`${CODEX_HOME:-$HOME/.codex}`). With Python 3.12, run the read-only check.

```sh
python -IB scripts/render_codex_agents.py --check-home "$profile"
```

Exit 0 means the five files match byte for byte and the check found no
competing names under `agents/` or in the top-level `[agents]` table of
`config.toml`. Exit 1 means missing, different or competing definitions.
Even a local comment can explain a difference. Exit 2 means the check could
not finish. Inspect links, invalid files and permissions separately.
For a comparison restricted to the five paths, use `--out DIR --check`.

Before creating files, review any differences. Preserve custom work and
move superseded definitions **outside** the discovery tree. Even a nested
backup can take precedence. Resolve configuration overrides separately.
When only missing files remain, run the following with no concurrent edits.

```sh
python -IB scripts/render_codex_agents.py --out "$profile/agents"
python -IB scripts/render_codex_agents.py --check-home "$profile"
```

The writer only creates missing files. It checks the destination directory,
leaving profile configuration to the separate home check. After interruption,
check again. Start a fresh task and inspect the resolved role and warnings.
Other settings, workspace roles and earlier tasks are outside this file check.
A listed name and description cannot establish the instructions received.
The renderer keeps the persona placeholder. Verify delivery of the selected
card and evidence or use the [materialized packet](#materialize-a-role).
