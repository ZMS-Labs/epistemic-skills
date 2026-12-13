> **Applies to:** epistemic-skills v8.0.0.

# Install once, verify what your host actually loads

The [installation guide](../../INSTALLATION.md) separates trying the 8.0 source locally from installing a published package. Until you can verify a published 8.0 tag, release and matching assets, use the [v7.3.0 release](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v7.3.0) and its [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.3.0/publication-receipt.json) for a stable installation.

### When moving from 7.3 to 8.0

- Keep a copy of your settings, custom roles and any open mission records. Upgrade every reader and writer before using [Manifest's retirement command](Skill-Manifest.md). Earlier clients can mistake an intentional removal for a missing file.
- Update any Triage evaluation adapters to supply the fields their verdict permits. An unknown cause can still have an observed symptom. See [Triage](Skill-Triage.md) for examples.
- A personal ChatGPT upload is a snapshot. Replace it with the package built from the version you intend to use.

### What to verify

1. Choose one installation mechanism for the host. Preserve customized existing instructions or handlers.
2. Record the selected release and installed location. Use the host's documented trust and reload process. For a complete package, [compare the files against a verified ZIP](../../INSTALLATION.md#compare-an-installed-package).
3. Observe discovery or loading where the host exposes it. A correct manifest is insufficient to establish either.
4. Load `epistemic`, the usage guide, explicitly if its automatic delivery is unavailable or unverified.
5. Open the files needed for your task. A [skills-only copy](../../INSTALLATION.md#generic-harness) can include Triage's debugging procedure and omit Manifest's custody tools even when both names appear.
6. Try a bounded real task and inspect the method's actual contribution. Installing does not by itself establish successful application.

For a local [Claude Code marketplace](../../INSTALLATION.md#claude-code),
verify the enabled state and the source folder as well as the cache.
For a [Gemini extension](../../INSTALLATION.md#gemini-cli), check workspace
scope and each skill's location. An unchanged description can belong to a
different copy. In Codex, a full inventory can become a shortened
description in a crowded prompt. [Check the rendered catalog](../../INSTALLATION.md#check-the-rendered-codex-catalog)
if discovery is in doubt. Open a requested method from the verified
installation directly.

For [Kimi Code](../../INSTALLATION.md#kimi-code), install the package
directory from a verified checkout. Check the managed path and reload
after enabling or disabling the plugin. A repository install can leave
shortcuts pointing to the old checkout. Use the installed package for
both reviewer roles and their helper scripts. When checking a 7.3
installation, look for Manifest explicitly.

### Historical v7 observations

| Surface | What the v7 evidence establishes | What remains separate |
|---|---|---|
| Codex CLI | Live discovery of all 17 canonical entries in an isolated workspace; source and serialization checks for usage delivery | Native marketplace installation, model consumption, and task benefit |
| Claude Code | Hook adapter source and synthetic routing checks | Authenticated model application and live startup delivery |
| Gemini CLI | Version and source context configuration | Model delivery and native alias/goal behavior |
| Cursor, Kimi, Antigravity | Observed versions and relevant package or existing adapter checks | New automatic usage delivery and native goal support |
| ZCode and generic Agent Skills hosts | Documented discovery or explicit-load path | Unexercised runtime support |
| ChatGPT / OpenAI bundles | Built artifacts, indices, checksums, and published source identity | Upload, installation, loading, and application in a particular host |

The [dated v7 host record](https://github.com/ZMS-Labs/epistemic-skills/blob/v7.0.0/docs/release/v7-host-coverage.md) supplies the detailed versions and test scope. Its pre-publication status is historical; final publication is recorded separately. Host versions and interfaces may change after that observation.

Native goals and loops are inspected at use time. An upgrade does not silently activate or replace a goal. See [Write Goal](Skill-Write-Goal.md) and [FAQ and Troubleshooting](FAQ-and-Troubleshooting.md).
