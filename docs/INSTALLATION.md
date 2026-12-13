# Installation and compatibility

## Choose a version

**For a published install**, use the [v7.3.0 release](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v7.3.0)
and its [pinned host instructions](https://github.com/ZMS-Labs/epistemic-skills/blob/v7.3.0/docs/INSTALLATION.md).
The [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.3.0/publication-receipt.json)
records that release. Its preparation notes predate publication.

**For the 8.0.0 candidate**, review the checkout locally. The version in the
manifests and Kimi's proposed tag describe the intended package. Only a published
Release with its annotated tag and matching receipts establishes availability.
See the [release notes](release/RELEASE-8.0.0.md) for migration and verification limits.

## Try the 8.0.0 source without installing it

From the repository root, with Python 3.12 and Git available, run the following.

```sh
git rev-parse HEAD
git status --short
python .github/scripts/build_openai_bundles.py --check
python plugins/epistemic-skills/evidence.py --skill triage
```

A dirty checkout includes changes outside the named commit. The last command
checks the Triage evidence locally. See [Testing and Evaluations](handbook/pages/Testing-and-Evaluations.md)
for how to read the result. These checks leave the current host installation alone.

For a local host trial, point an isolated profile at the checkout if the host
supports that. Start a fresh task and inspect the loaded path, the seventeen
skills and the actual instructions in [Triage](../plugins/epistemic-skills/skills/triage/SKILL.md).
Try an illustrative request such as “An export failed. I can see the error but
have no observation that separates the possible causes. What can I conclude?”
Look for an explicit limit on the diagnosis. A plausible theory alone cannot
establish the cause.

Before switching versions, preserve local configuration, custom roles and any
active mission state. Replace or disable the previous copy, reload, then check
the version and source again. ChatGPT personal uploads are snapshots. Replace
the uploaded archive to upgrade. To return to 7.3.0, restore the previous
package and profile, then verify what the host actually loads. Keep records
created by 8.0 with a compatible reader.

## Compare an installed package

Start with a trusted ZIP from the version you want to check. Verify its
digest against the release receipt or your independent build. For a local
comparison you can use either ZIP from the [bundle builder](CHATGPT-AND-OPENAI-PACKAGING.md).
Find the actual package directory in the host's listing. It should contain
`skills/`, `agents/` and `contracts/`. Use the resolved directory, outside
any update in progress. From a verified 8.0 checkout, run this example
with the two paths replaced.

```sh
python -IB .github/scripts/build_openai_bundles.py --compare-installed \
  /path/to/epistemic-skills-openai-plugin.zip /path/to/installed/epistemic-skills
```

Exit 0 means an exact match of regular file names and bytes in the
package. Exit 1 reports differences. Exit 2 means the comparison could
not be made. Check the ZIP digest in the report. Extra files, links
and special entries count as unexpected. An extra directory counts once.
Compare the reported changed and missing public files locally. Preserve
customizations and records. Even a
generated cache can explain a difference. The comparison neither installs
nor runs the target. A matching cache leaves the active path, competing
copies, host settings, hooks and actual use to verify.

## Update or roll back a local Codex build at the same version

On Linux with Codex CLI 0.172.0-alpha.2, three local 8.0.0 builds listed
the same 17 skills. Replacing the marketplace files and forcing a listing
reload left the previous code in the cache, in both directions. This check
covered one disposable profile. Remote updates and desktop clients may differ.

1. Keep the previous archive. In the isolated profile, put the verified
   replacement at the registered local marketplace path. Run
   `codex plugin add epistemic-skills@epistemic-skills --json` again.
2. Check `installedPath` in the result. For a build identity check, compare
   the relative paths and file contents there with `plugins/epistemic-skills/`
   in the unpacked archive. In a fresh process, confirm that the
   [listing](#check-a-codex-plugin-listing)
   points to that cache.
3. Test the behavior you need from that installed path. For example, set
   `cache` to `installedPath` and run
   `python -I -B "$cache/examples/landing/demo.py" --compare --json`.
   The build introducing this option returns four combinations of
   `setting_survived` and `items_survived`. Both earlier builds explicitly
   rejected `--compare`. A different error leaves the result open.

To roll back, restore the previous marketplace source, repeat the add
command and check the cache and behavior against that earlier build.

### Switching between 7.3.0 and 8.0.0 on Codex

The same cache check applies across versions. In a disposable Linux CLI
0.172.0-alpha.2 profile, a forced listing reload still used the previous
version in both directions. Running the add command again changed the
cache. All 17 names remained visible. The example above uses an 8.0
command. Compare a rollback against the retained 7.3.0 files.

If you use native Gauntlet reviewers, check the five user roles separately.
The arbitrator kept its name while its instructions changed. Reinstalling
the plugin left those user files in place. A current description can hide
an older body. Before relying on native roles, use the
[active profile check](../plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md#register-the-native-roles-in-codex)
from the verified 8.0 installation. Keep backups outside discovery.

For rollback, 7.3.0 lacks the check and its writer can overwrite edits.
Run that retained package's renderer with `--out` pointing to a **fresh,
empty directory outside discovery**. Compare all five files with the
active copies. Preserve newer work before restoring the intended earlier
roles and settings. Check for duplicate declarations, start a new task
and verify resolution again. Keep newer mission histories intact.

## Installation commands for v8.0.0 after publication

Use the commands below **only after verifying publication** of `v8.0.0`.
The [v7 host observations](release/v7-host-coverage.md) apply to their recorded
versions. Review the [host checklist](handbook/pages/Installation-and-Harness-Compatibility.md)
when qualifying a new installation.

### One copy, one version, one canonical tree

Choose **one installation mechanism per host**. Use the native plugin where available, or the generic skill installer as a fallback. Duplicate copies can trigger the same method twice and silently mix versions.

| Harness | v8.0.0 surface | Required follow-through | Honest support boundary |
|---|---|---|---|
| Claude Code | Local marketplace from tagged checkout | Check enabled state, source and cache before a fresh task | Inventory can include a disabled plugin |
| Codex | Tagged plugin marketplace | Check optional native roles and start a new task | Manifest does not itself register custom collaboration-agent types |
| Cursor | Tagged local checkout or team marketplace | Reload window; verify the tag's full skill count (seventeen at v8.0.0) | Public listing unavailable; recorded behavioral epoch is `BLOCKED_EXTERNAL` |
| Gemini CLI | Tagged extension | Check workspace scope and skill locations after restart | A user skill can take precedence |
| Antigravity (`agy`) | Tagged native local plugin | Validate with `agy` | Choose native, Gemini link, or import—only one |
| Kimi Code | Install the package directory from a verified checkout | Use `/reload`, then check plugin info and completion | Repository shortcuts can still use files in the original checkout |
| ZCode | Tagged local checkout, junction-projected into `~/.zcode/skills` | Start a fresh session; verify the tag's full skill count (seventeen at v8.0.0) | Session bootstrap junctions `~/.claude/skills` only — skills riding as Claude *plugins* are not auto-imported; limited local discovery evidence; native plugin installation unverified |
| ChatGPT / OpenAI | Generated bundle from the release (`packaging/openai/chatgpt-skill`) | Upload the generated zip per [the packaging guide](CHATGPT-AND-OPENAI-PACKAGING.md) | Generated-artifact bridge: a snapshot of the released tree, not self-updating; the bundle carries no live execution |
| Generic Agent Skills host | Tagged canonical skills URL | Reload host and verify source | Host must supply any runtime primitive the selected skill requires |

Hosts may limit the descriptions they load. Verify
discovery after installation, especially when using several skill collections.
The package's [description-budget check](../.github/scripts/check_description_budget.py)
measures its own metadata; it cannot establish a host's remaining capacity.

If discovery fails, see the [troubleshooting guide](handbook/pages/FAQ-and-Troubleshooting.md).

### Claude Code

```bash
git clone --depth 1 --branch v8.0.0 https://github.com/ZMS-Labs/epistemic-skills.git /path/to/epistemic-skills-v8.0.0
```

```text
/plugin marketplace add /path/to/epistemic-skills-v8.0.0
/plugin install epistemic-skills@epistemic-skills
```

Keep the tagged checkout available. Start a fresh task in a different
directory. Inspect the plugin from the project that will use it.

```sh
claude plugin list --json
claude plugin details epistemic-skills@epistemic-skills
```

Confirm the selected ID, scope, version and `enabled` state in the first
command. [Compare the files](#compare-an-installed-package) at
`readFromFolder` when present and at `installPath`. On Linux, Claude Code
2.1.346 listed 17 skills, five agents and two hooks even after disabling
the plugin. Moving Triage out of the local source in a disposable test
changed the inventory. Moving it out of the cache alone left the count
unchanged. Check the actual skill and any hook you depend on. Inventory
and projected tokens cannot establish delivery or session cost.

### Codex

Install the pinned release and inspect the result in PowerShell.

```powershell
codex plugin marketplace add ZMS-Labs/epistemic-skills --ref v8.0.0
if ($LASTEXITCODE) { throw "Check the marketplace source" }
$id = "epistemic-skills@epistemic-skills"
$plugin = codex plugin add $id --json | ConvertFrom-Json
if ($LASTEXITCODE -or $plugin.pluginId -ne $id -or $plugin.version -ne "8.0.0" -or !$plugin.installedPath) { throw "Check the installed plugin" }
$plugin.installedPath
```

Verify the cache against the release. For optional native Gauntlet roles,
inspect the active profile first.

```powershell
$codexHomePath = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$renderer = Join-Path $plugin.installedPath "skills/gauntlet/scripts/render_codex_agents.py"
python -IB $renderer --check-home $codexHomePath
```

Review the [file and conflict checks](../plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md#register-the-native-roles-in-codex).
Preserve custom work outside discovery. Only when the remaining issue is
missing files, create them and recheck.

```powershell
python -IB $renderer --out (Join-Path $codexHomePath "agents")
if ($LASTEXITCODE) { throw "Review role files" }
python -IB $renderer --check-home $codexHomePath
if ($LASTEXITCODE) { throw "Review role bindings" }
```

Start a new Codex task and check which roles resolve. Use the
[materialized role](../plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md#materialize-a-role)
if the selected instructions or their delivery are uncertain.

### Check a Codex plugin listing

Start outside the source checkout so a workspace copy cannot supply the
missing files. In the profile being tested, inspect `skills/list` for that
working directory, then request `forceReload: true`. Check both for errors.
On CLI 0.172.0-alpha.2 the local marketplace qualifies names such as
`epistemic-skills:triage`. For each row, confirm the path points to
`skills/<name>/SKILL.md` in the selected cache and check the bytes against
the intended source. Inspect other installations for conflicts.

Keep all rows belonging to this plugin, including any disabled rows.
Save only `name`, `description`, `pluginId` and `enabled` in a JSON array
for each observation. Keep the CLI version, source identity and procedure
with the captures. From the corresponding checkout, compare each file.

```sh
python .github/scripts/check_loaded_descriptions.py --codex-plugin --capture listing.json
```

The comparison checks enabled, qualified names and descriptions. The
renderer can still clip text that the inventory supplies in full.

### Check the rendered Codex catalog

On Linux with Codex CLI 0.172.0-alpha.2 you can check the actual catalog
formatted for a new prompt. In the target workspace, set `checkout` to
the trusted source checkout and `installed` to the absolute package
directory from the local installation. Use the same version for both.
Keep the input private. It can include local instructions and paths.
Pipe the renderer directly to the checker. This diagnostic sends no model
request on the tested CLI.

```bash
codex debug prompt-input "Correct a spelling error." | \
  python -IB "$checkout/.github/scripts/check_loaded_descriptions.py" --codex-prompt "$installed"
```

A match means the renderer supplied the complete descriptions and file
cues for that root. The checker reads one developer skill catalog and
ignores user text. It reports discrepancies by packaged name without
echoing the prompt. An unsupported format, wrong root or ambiguous
catalog leaves the check unresolved. A mismatch can reflect clipping,
a stale copy or a changed description. Compare source, cache and listing
first. Test any change to other collections in a disposable profile.
Preserve custom instructions and check what else changed.

If a method is needed now, open its verified file directly. After context
loss, recover missing usage guidance from `epistemic`. A requested method
goes straight to its entry. A fresh rendering cannot establish session
resumption, startup hook delivery, model selection or the result of a task.

### Cursor

Cursor packaging is present, but the plugin is **not publicly listed**. `/add-plugin epistemic-skills` is not a valid public-install claim until Cursor accepts the listing. Use a tagged local checkout or a Cursor Teams/Enterprise team-marketplace import.

Windows local install:

```powershell
git clone --depth 1 --branch v8.0.0 https://github.com/ZMS-Labs/epistemic-skills.git .\epistemic-skills-v8.0.0
if ($LASTEXITCODE -ne 0) { throw 'clone failed' }
Set-Location .\epistemic-skills-v8.0.0 -ErrorAction Stop
if ((git describe --tags --exact-match) -ne 'v8.0.0') { throw 'expected v8.0.0' }
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.cursor\plugins\local" | Out-Null
$src = (Resolve-Path .\plugins\epistemic-skills).Path
$dest = Join-Path $env:USERPROFILE '.cursor\plugins\local\epistemic-skills'
if (Test-Path -LiteralPath $dest) { throw "destination already exists; inspect it before replacement: $dest" }
cmd /c mklink /J "$dest" "$src"
```

macOS/Linux local install:

```bash
(
set -e
git clone --depth 1 --branch v8.0.0 https://github.com/ZMS-Labs/epistemic-skills.git ./epistemic-skills-v8.0.0
cd ./epistemic-skills-v8.0.0
test "$(git describe --tags --exact-match)" = v8.0.0
mkdir -p ~/.cursor/plugins/local
dest="$HOME/.cursor/plugins/local/epistemic-skills"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  echo "Inspect the existing installation at $dest before replacing it." >&2
  exit 1
fi
ln -s "$(pwd)/plugins/epistemic-skills" "$dest"
)
```

Run **Developer: Reload Window**, verify the tag's full skill count (seventeen at v8.0.0) under Customize → Skills, and do not also install them into `~/.cursor/skills/`.

### Gemini CLI

```bash
gemini extensions install https://github.com/ZMS-Labs/epistemic-skills --ref v8.0.0 --consent
```

For development, choose a local installation or
`gemini extensions link /path/to/epistemic-skills`. A link follows later
source edits. Inspect the source before accepting any trust prompt.
Validate a checkout with its path. After restarting, inspect both
listings from the project that will use the extension.

```sh
gemini extensions validate /path/to/epistemic-skills
gemini extensions list
gemini skills list --all
```

Check the extension's source, version and workspace enablement. User
and workspace settings can differ. Check the status and location of each
of the 17 entries, including any conflict warning. In a disposable Linux
profile on Gemini CLI 0.73.0 a user copy of Triage replaced the extension's
entry without changing any listed description. Preserve local work before
resolving a conflict. Reload and check again.

From the extension's listed path, verify `GEMINI.md` and
[compare the package](#compare-an-installed-package) under
`plugins/epistemic-skills`. The root `skills` link points into that directory.
Resolve the actual skill directory before following references with
`..`. Collapsing the relative path first can miss the shared files.
Verify the selected body separately from the listing.

### Antigravity (`agy`)

```bash
git clone --depth 1 --branch v8.0.0 https://github.com/ZMS-Labs/epistemic-skills.git /path/to/epistemic-skills-v8.0.0
agy plugin install /path/to/epistemic-skills-v8.0.0
agy plugin validate /path/to/epistemic-skills-v8.0.0
```

Use one of native `agy plugin install`, Gemini extension link, or `agy plugin import gemini`; do not combine them.

### Kimi Code

Use a verified checkout of the intended release. For a local candidate
check, use an isolated profile and the exact source you are reviewing.
In Kimi Code CLI 2.10.0 on Linux, install the package directory **once**.
Review the manifest, hooks and source before accepting the trust prompt.
The custody hook uses `python` on the host path.

```text
/plugins install /absolute/path/to/epistemic-skills/plugins/epistemic-skills
/plugins list
/reload
/plugins info epistemic-skills
```

1. Check for one enabled plugin with the right version and source. Inspect
   `Root`, `Original source` and the skill directory. For this install,
   [compare the managed root](#compare-an-installed-package) with a verified
   bundle. It contains `skills/`, `agents/` and `contracts/`.
2. Check discovery after reload. On the tested build, type
   `/skill:epistemic-skills:triage` and inspect the suggestion. Clear the
   line without submitting it. Repeat for `manifest`. A narrow menu can cut
   a description. The plugin list still reported 17 skills after disabling
   the plugin. Reload after each change, including disablement.
3. For a task, open the installed method and confirm its required files and
   capabilities. Use [Gauntlet's binding guide](../plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md)
   before relying on any native reviewer role. Local completion leaves
   actual role resolution, startup, hook delivery and model use unverified.

**Upgrading or rolling back.** Save custom files outside the managed root.
On the tested build, changing the local source and running `/reload` left
the installed files unchanged. Repeating `/plugins install` from the
intended package replaced the copy, including local edits. Reload after
installation and check both the files and the active version again.
An open session could still show the previous version until reload.

**If you installed the whole repository**, including through a marketplace,
check the directory under `Root/plugins/epistemic-skills/` instead. Use that
package's scripts and roles. The local repository install copied all the
files but linked the outer `agents/` and `skills/` back to the original
checkout. Editing a role there changed the prompt built via the shortcut.
Moving the checkout broke the shortcut while the installed package kept
working. Keep your original checkout and customizations while checking
an upgrade. Avoid installing both layouts together. The proposed
[marketplace source](../.kimi-plugin/marketplace.json) uses a release tag.
Remote installation remains unverified.

**When checking 7.3.0**, the tested Kimi build offered only 16 entries.
Manifest's unquoted description contained a colon followed by a space.
Quoting the same words in a disposable copy restored the missing suggestion.
If discovery is incomplete, read the verified file directly and check
capabilities separately. Preserve the released source.

### Generic harness

```bash
npx skills add https://github.com/ZMS-Labs/epistemic-skills/tree/v8.0.0/plugins/epistemic-skills/skills
```

Use this fallback if the host lacks a native plugin or extension. Choose
one host and the skills you need. Check the loaded paths after reload.
Even all 17 descriptions can appear while package files are missing.
In an isolated Linux test, `skills@1.10.1` copied the individual skill
folders from local source. Pointing the installer one directory higher
gave the same files. This leaves out `reference/`, `agents/`, `contracts/`
and `evidence.py` at the package root.

Check just the operation you need. For example, Triage includes its
[standalone procedure](../plugins/epistemic-skills/skills/triage/reference/standalone-debugging.md).
Resolve includes its formal record validator. Neither requires installing
another skill for that work.

| Task | What to open or check | If unavailable |
|---|---|---|
| Apply a Perspective lens | The [selection guide](../plugins/epistemic-skills/reference/lenses.md) and [method directory](../plugins/epistemic-skills/reference/lens-methods.md), or a permitted [exact-ID lookup](../plugins/epistemic-skills/skills/gauntlet/reference/lens-registry.md#reading-and-updating-cards) in Gauntlet's roster | Report the missing procedure. Continue the review without claiming that lens. |
| Run independent Gauntlet passes | [Exact role binding](../plugins/epistemic-skills/skills/gauntlet/reference/runtime-role-binding.md) and isolated calls. The role builder needs the five packaged definitions under `agents/`. | Label same-context work. A roster lookup cannot establish independence. |
| Resume a Manifest mission | [Custody tools](../plugins/epistemic-skills/contracts/mission-custody/README.md) and the authorized mission store | Label notes as session-bounded. Leave custody and acceptance unconfirmed. |
| Verify a Watch commission | [Record verifier](../plugins/epistemic-skills/contracts/watch-commission/verify_watch_commission.py) and current evidence of the actual alert route | Keep an unverified draft. Even a valid example cannot establish live coverage. |

For a known rollback question, run this from the **installed skills
directory** if roster access and Python execution are allowed.

```sh
python -B gauntlet/scripts/render_roster.py --lens reversibility-analyst
```

To check a copy after an update, run
`python -B gauntlet/scripts/validate_roster.py` from that same directory.
Look for `lens-methods.md` in the success message before relying on
the shared directory. A roster-only result covers the local group
files and index. If the shared files disagree, use the exact-ID
lookup for a known card while you check the source revision.
Keep the renderer and validator from the same copy.

If a package file is missing, use a trusted checkout of the same revision
outside host discovery. Compare the installed skill with its source under
`plugins/epistemic-skills/skills/`. Read the guide or run the helper from
that checkout with its own dependencies. Leave unrelated work alone.

For hosts that follow directory links and allow reads of the entire
checkout, an alternative is to link the whole skills directory **instead
of** copying it. In a fresh, empty Linux test project with no other
installation, set `pkg` to the absolute path of the trusted checkout's
`plugins/epistemic-skills` directory.

```sh
test -f "$pkg/skills/triage/SKILL.md" &&
  mkdir .agents &&
  ln -s "$pkg/skills" .agents/skills
```

Reload and verify the resolved path of a loaded method and the file it
needs. Keep the checkout available at that revision. In one local Codex
test the linked methods had plugin-style names but project scope. A
prefix alone cannot confirm plugin installation or access on another host.
