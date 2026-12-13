> **Applies to:** epistemic-skills v8.0.0.

# Follow the identity from source to publication

This handbook targets the [8.0.0 release notes](../../release/RELEASE-8.0.0.md). Before relying on a release, verify its annotated tag, the source revision it points to, the reviewer’s decision on that revision and the attached checksums. The [release list](https://github.com/ZMS-Labs/epistemic-skills/releases) shows what has actually been published. A version printed in a manifest cannot establish publication.

```mermaid
flowchart LR
    S["Reviewed source revision"] --> C["Required checks on that revision"]
    C --> T["Annotated immutable tag"]
    T --> R["Release + verified bundles"]
    R --> W["Published handbook verification"]
```

### Check v8.0.0

1. Compare the [annotated tag](https://github.com/ZMS-Labs/epistemic-skills/tree/v8.0.0) with the commit in the [publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/publication-receipt.json).
2. Read the [checks](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/exact-gates.json) and [review](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/designated-review.json) for that commit. The implementing agent also reviewed this release. No fresh behavior comparison was run.
3. Verify the [checksums](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v8.0.0/SHA256SUMS) for the [downloads](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v8.0.0) and check which files the host actually loads.

### Worked example from the published v7.3.0 release

These records belong to 7.3.0. Each future release requires its own authorization, decision and evidence.

| Record | Purpose |
|---|---|
| [v7.3.0 release](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v7.3.0) | Published notes and downloadable artifacts |
| [Publication receipt](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.3.0/publication-receipt.json) | Exact commit, tag identity, checks, asset hashes, and publication observations |
| [Designated review](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.3.0/designated-review.json) | Judgment, actual reviewer/context relationship, and scope |
| [Exact gate results](https://github.com/ZMS-Labs/epistemic-skills/releases/download/v7.3.0/exact-gates.json) | Required jobs and explicitly disclosed diagnostics |
| [v7.3.0 release policy](https://github.com/ZMS-Labs/epistemic-skills/blob/v7.3.0/RELEASING.md) | Rules governing this publication |
| [Pre-publication authorization](https://github.com/ZMS-Labs/epistemic-skills/blob/v7.3.0/docs/release/evidence/7.3-preauthorization.md) | Owner authorization, firing condition, and reviewer designation recorded before the candidate existed |
| [v7.2.0 release](https://github.com/ZMS-Labs/epistemic-skills/releases/tag/v7.2.0) | The previous support point; its records remain unchanged |

Released notes match their committed sources. Annotated tags remain fixed. Later documentation improvements belong to the current handbook and wiki history; they do not change the released code or rewrite old evidence.

### Documentation can improve between releases

The checkout links to the canonical method files beside it. The wiki publisher pins the same files to the verified release tag. Links to other repository documents, such as the maintainer guide and the release policy, point to those documents as they stood at the source commit named in the footer; newer versions may exist on the main branch. The wiki is a separate Git repository, so publication and live verification are distinct from a source commit.

An updated handbook does not prove a user's installation upgraded. Installation, loaded context, and exercised behavior require their own observations. See [Installation and Harness Compatibility](Installation-and-Harness-Compatibility.md) and [Testing and Evaluations](Testing-and-Evaluations.md).

Future releases follow the [release policy](https://github.com/ZMS-Labs/epistemic-skills/blob/main/RELEASING.md), with their own source identity and evidence.
