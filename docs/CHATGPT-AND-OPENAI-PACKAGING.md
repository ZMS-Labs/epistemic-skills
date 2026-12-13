# ChatGPT and OpenAI packaging

This repository has one canonical runtime package:
`plugins/epistemic-skills/`. OpenAI-facing artifacts are generated from that
package; no second skill inventory is maintained.

## What is generated

Run:

```bash
python .github/scripts/build_openai_bundles.py \
  --out-dir dist/openai \
  --source-revision "$(git rev-parse HEAD)"
```

The builder emits:

- `epistemic-skills-chatgpt-skill.zip` — a single Personal Skill upload bridge.
  Its top-level `SKILL.md` reads a generated index and then loads the applicable
  canonical skill files included under `package/`.
- `epistemic-skills-openai-plugin.zip` — a self-contained marketplace/plugin
  package preserving `.agents/plugins/marketplace.json` and
  `plugins/epistemic-skills/` at their repository-relative paths.
- `SHA256SUMS` — hashes for both revision-bound archives.

The archives are deterministic for identical source bytes and the same supplied
source revision. Use the commit command above on a clean checkout. For a local
preview, omit `--source-revision` and keep the default `working-tree` label
outside GitHub Actions. Supplying a revision labels the files on disk. It
does not check them out or verify that they match that revision.

Both indexes carry the same `source.package_tree_sha256`. Compare it
when a handoff depends on a shared helper or role. Those files can
change while every skill hash stays the same. The digest covers the
packaged files under `package/` or `plugins/epistemic-skills/`. In sorted
relative POSIX path order, hash each UTF-8 path, a zero byte, the 32 raw
SHA-256 bytes of its contents and a line feed into one SHA-256 digest.
Use the ZIP checksum to cover the wrapper and index as well.

For a full installation, [compare the installed package](INSTALLATION.md#compare-an-installed-package)
against either verified ZIP. The command checks the package digest when
present and compares the actual package files even with an older index.
It reports the ZIP digest for identification. It cannot authenticate the
ZIP, verify a personal upload or establish which copy the host selected.
Keep the package's `LICENSE` identical to the root copy. A native plugin
cache can contain only the package directory.

## Why additions and removals flow automatically

The builder discovers direct
`plugins/epistemic-skills/skills/<name>/SKILL.md` children at build time. It
extracts each skill's current frontmatter, verifies that `name` matches its
directory, hashes the packaged skill subtree, and generates the index. There is
no Python constant, manifest array, README table, or wrapper list to update when
a skill is added, renamed, or removed.

The plugin marketplace already points to `./plugins/epistemic-skills`, and the
package manifest points to `./skills/`. The builder fails closed if either path
is changed to a copied snapshot.

Reserve `SKILL.md` for direct entries in visible directories under that
root. In a local check Codex skipped dot directories and discovered
`SKILL.md` files several directories below an existing entry. Moving
two skills under a new one left 16 direct entries and exposed 18.
Use a descriptive filename such as `reference/mode-review.md`
for internal instructions. Recheck links in both directions after moving
a file. The builder rejects unexpected entry paths in the packaged files.

For a local marketplace install, check the actual source folder with
`python .github/scripts/check_skill_inventory.py` before installing.
Codex can discover a skill under `outputs/` or `runs/` even though the
ZIP builder excludes it. Keep extra skill copies outside the discovery
root. Compare the installed paths and names with the intended set again
after installation.

Keep the top-level name and description on single lines. Quote descriptions
that contain a colon followed by whitespace or a YAML comment marker. The
builder rejects duplicate identity fields and these plain-text ambiguities.
With PyYAML available, run `python .github/scripts/test_skill_frontmatter.py`
to compare the parsed source with the builder, capture reader and byte
counter. This also checks the bridge against the builder. CI runs this
test with the workflow audit. A valid source cannot establish a host load.

## Which files travel

Both archives and their skill hashes use one snapshot of the package.
The builder filters paths directly, including when Git metadata is absent.

- Only `README.md` and `ledger.example.jsonl` directly under an indexed
  skill's `runs/` directory ship. Other filenames ending in
  `.example.jsonl` stay out. Keep the builder and its
  [example checker](../.github/scripts/check_skill_run_ledger.py) together.
  The builder checks the captured ledger lines before writing either ZIP.
  If it reports `INVALID_RUN_EXAMPLE`, inspect the file privately and
  restore the reviewed synthetic example. Never relabel live rows.
  Live runs, mission records, event output, local
  ledgers, screenshots, staging directories and common caches stay local.
  Synthetic decision ledgers under `fixtures/` stay with their test cases.
- Site overlays named `LOCAL.md` stay local. The one exception is the
  [reviewed public decision-ledger overlay](../plugins/epistemic-skills/skills/decision-ledger/LOCAL.md).
  The builder refuses changed bytes there with `UNREVIEWED_OVERLAY`.
  For an intentional public update, review the contents and update
  `PUBLIC_OVERLAY_SHA256` in the builder in the same change.

An unrelated draft in a source folder or private
data copied into an example can still travel. Build public artifacts from a
clean checkout and inspect the archive before distribution.

## Continuous regeneration

`.github/workflows/openai-bundles.yml` runs on relevant pull requests, pushes to
`main`, published releases, and manual dispatch. Every successful run tests the
builder, validates the live package, and uploads freshly generated bundles for
a durable source revision. Pull-request runs bind to the PR head SHA rather than
GitHub's temporary merge-ref SHA; other events use their event SHA. The same
revision is used for checkout, generated provenance, and artifact naming.

This makes repository-to-bundle synchronization automatic. It does **not** make
an already uploaded Personal Skill self-updating: that installation is a
snapshot and must be replaced with a newer generated archive. An OpenAI plugin
imported from a marketplace is the durable source-linked route; OpenAI's current
workspace guidance provides a **Refresh** action to pull updates from the
original marketplace source.

## Installing the immediate ChatGPT bridge

OpenAI currently documents Personal Skill upload through:
**Plugins → Skills → Create → Upload from your computer**. Upload
`epistemic-skills-chatgpt-skill.zip`, review the scan result, and install it.
Then use it explicitly with an `@Epistemic Skills` mention when desired; ChatGPT
may also select an installed Skill automatically when its description applies.

For a specific task, open the indexed method and check the capability it
needs. A reader may return the instructions but fail to return a script.
The failure alone cannot tell you why. For example, use Manifest's
[read-only inspection](../plugins/epistemic-skills/contracts/mission-custody/README.md#inspect-without-advancing)
only with the verified client and access to the intended store. Without
them, keep notes session-bounded and leave the mission unverified.
See [other partial installations](INSTALLATION.md#generic-harness)
for examples of work that can still proceed.

Official references, checked 2026-08-06:

- <https://help.openai.com/en/articles/20001066-skills-in-chatgpt>
- <https://help.openai.com/en/articles/20001256-plugins-in-chatgpt-and-codex>

## Plugin-directory boundary

The repository and generated plugin archive are structurally ready for a
skill-only OpenAI plugin import or directory submission. Publication itself is
an OpenAI control-plane action, not a Git commit. The public documentation does
not expose a universal repository-to-public-directory submission API, so this
project does not claim that a workflow run publishes the plugin automatically.
Once the plugin is imported or accepted, its source remains the canonical
package rather than a manually synchronized copy.

## Maintainer checks

```bash
python .github/scripts/test_build_openai_bundles.py
python .github/scripts/test_openai_bundle_workflow.py
python .github/scripts/build_openai_bundles.py --check
```

A change is not package-ready if any command fails.
