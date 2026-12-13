# Epistemic Skills

Use these methods to catch consequential mistakes while finishing the
work the user authorized. A routine task can proceed directly. For
example, use [Triage](skills/triage/SKILL.md) to investigate an unexplained
export failure. Use [Did It Land](skills/did-it-land/SKILL.md) when someone
needs to rely on the repaired export. Check what the receiving application
actually read.

## Using this copy

Install one copy through your host. Verify the source and version after
reloading. Open a requested method directly. For guidance on choosing one
or recovering missing context, read [Epistemic](skills/epistemic/SKILL.md).
Keep this directory together. Some methods use the shared references,
role definitions and tools beside the skills.

The local checks use Python 3.12. From this folder, try
`python -IB examples/landing/demo.py --practice` for an offline exercise
or `python -IB evidence.py --skill triage` for recorded results and local
checks. Historical grades apply to the versions tested. Host integration,
permission to act and the outcome of a particular task need their own
evidence.

Claude Code's [hook configuration](hooks/hooks.json) uses `python` on
the host path for usage guidance and [mission custody](contracts/mission-custody/README.md).
Review it before enabling the plugin. Preserve local work and settings
before switching versions.

[Source and installation guide](https://github.com/ZMS-Labs/epistemic-skills)
· [GPL-3.0-or-later](LICENSE)
