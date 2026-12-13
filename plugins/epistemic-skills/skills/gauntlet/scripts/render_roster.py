#!/usr/bin/env python3
"""render_roster.py — generate the human-readable roster views from roster/registry.json.

The registry is CANONICAL; the markdown files are projections. Never hand-edit the
generated files — edit registry.json and re-render. validate_roster.py fails on staleness.

Generates:
  roster/adversaries.md, visionaries.md, metatextual.md,
  roster/arbitrators-and-specialists.md, generative-counterfactual.md   (persona-card views,
      same ## <id> card format the Workflow injects as {{PERSONA_SPEC}})
  roster/INDEX.md   (role/lifecycle-separated counts + capability map — the only place counts live)
  reference/lens-methods.md at package level (current procedures for focused review)

Usage: python render_roster.py [--check | --lens ID]
  Without arguments, update generated views. --check exits 1 on stale views
  and 2 when the inputs or destinations need attention.
  --lens prints a single available card from the registry without writing views.
Stdlib only.
"""
from __future__ import annotations
import argparse, json, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "roster"
HEADER = "<!-- GENERATED from registry.json by scripts/render_roster.py — DO NOT EDIT BY HAND -->\n"

GROUP_FILES = {
    "adversaries": ("adversaries.md", "Roster Group A — Adversaries (Hostile Scrutiny)",
                    "Use with `bases/base-adversarial.md`. Each card below is a `{{PERSONA_SPEC}}` body."),
    "visionaries": ("visionaries.md", "Roster Group B — Visionaries (Constructive Ally)",
                    "Use with `bases/base-constructive.md`. Each card below is a `{{PERSONA_SPEC}}` body."),
    "metatextual": ("metatextual.md", "Roster Group C — Metatextual Critics (Foundational)",
                    "Use with `bases/base-metatextual.md`. Each card below is a `{{PERSONA_SPEC}}` body."),
    "arbitrators-and-specialists": ("arbitrators-and-specialists.md", "Roster Group D — Arbitrators, Gates & Specialists",
                    "Judges and gates use `bases/base-arbitrator.md`; specialists use the base named on their card."),
    "generative-counterfactual": ("generative-counterfactual.md", "Roster Group E — Generative & Counterfactual (pre-panel option generators + alternative-surfacing evaluators)",
                    "Generative methods propose alternatives or syntheses for scrutiny. In an open-question Gauntlet the initial phase uses `option-set@1`, including a fair status-quo option; focused use may return a bounded candidate. Generation never supplies evaluator diversity."),
    "candidates": ("candidates.md", "Expansion frontier — available evaluators",
                    "Complete fingerprints whose provenance records the former admission lifecycle. They are available to the ordinary subject-seeded selector; provenance never changes claim weight."),
}


def load():
    reg = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
    return reg, reg["entries"]


def current_card(entries, lens_id):
    """Look up an exact ID without ranking candidates or following retired aliases."""
    matches = [e for e in entries if e["id"] == lens_id]
    if not matches:
        raise ValueError(f"unknown lens ID {lens_id!r}")
    if len(matches) != 1:
        raise ValueError(f"ambiguous lens ID {lens_id!r}")
    entry = matches[0]
    if entry["status"] != "available":
        raise ValueError(f"lens {lens_id!r} is {entry['status']}, unavailable for current use")
    if entry.get("schema_version") != 2:
        raise ValueError(f"lens {lens_id!r} lacks a current method card")
    return render_card(entry)


def method_fields(e):
    """The same operational fields serve panel, single-card and shared readers."""
    method = e["method"]
    exclusions = e["contraindications"]
    if not isinstance(exclusions, list) or any(not isinstance(x, str) or not x.strip() for x in exclusions):
        raise ValueError(f"invalid exclusions for {e['id']}")
    yield f"**Method:** {e['display_name']} (family `{e['method_family']}`, mode `{e['mode']}`)"
    yield f"**Role:** `{e['workflow_role']}`"
    yield f"**Question:** {e['object_of_scrutiny']}"
    if exclusions:
        yield "**Exclusions:**\n" + "\n".join(f"- {item}" for item in exclusions) + "\n"
    yield f"**Mechanism:** {e['causal_mechanism']}"
    yield f"**Evidence needed:** {e['required_evidence']}"
    yield "**Procedure:** " + " ".join(method["procedure"])
    yield "**Possible results:** " + ", ".join(method["results"])
    yield f"**Revise when:** {method['revision_conditions']}"
    yield f"**Limits:** {method['limits']}"
    yield f"**Stop and return:** {method['stop']}"


def render_card(e):
    lines = [f"## {e['id']}"]
    tags = []
    if e["status"] != "available":
        tags.append(e["status"].upper())
    if e.get("workflow_role") and e["workflow_role"] != "evaluate":
        tags.append(e["workflow_role"])
    if e.get("final_judge"):
        tags.append("final-judge")
    if e.get("mutex_group"):
        tags.append(f"mutex:{e['mutex_group']}")
    base = e.get("base")
    if tags or base:
        lines[0] += f"  *({', '.join(([base] if base else []) + tags)})*"
    if e["status"] == "retired":
        lines.append(f"**RETIRED** → superseded by `{e['superseded_by']}`. {e.get('notes','')}")
        c = e.get("card")
        if c:
            lines.append(f"**Core heuristic (preserved for replay):** {c['heuristic']}")
        return "\n".join(lines)
    if e.get("schema_version") == 2:
        lines.extend(method_fields(e))
    else:
        c = e["card"]
        lines.append(f"**Core heuristic:** {c['heuristic']}")
        lines.append(f"**{c['vector_label']}:** {c['vector']}")
        lines.append(f"**Bias to declare:** {c['bias']}")
        lines.append(f"**Object of scrutiny:** {e['object_of_scrutiny']}")
        lines.append(f"**Falsifier shape:** {e['falsifier_template']}")
    if e["neighbors"]:
        nb = "; ".join(f"`{n['id']}` — {n['boundary']}" for n in e["neighbors"])
        lines.append(f"**Not to be confused with:** {nb}")
    if e.get("notes"):
        lines.append(f"**Note:** {e['notes']}")
    return "\n".join(lines)


def render_group(entries, group, title, blurb):
    cards = [e for e in entries if e["group"] == group]
    out = [HEADER, f"# {title}", "", blurb, ""]
    for e in cards:
        out.append("---\n")
        out.append(render_card(e))
        out.append("")
    return "\n".join(out)


def render_shared(entries):
    """A searchable reference independent of the panel workflow and replay records."""
    by_role = {"evaluate": "Examine a claim", "generate_options": "Generate alternatives",
               "gate": "Check an applicable requirement", "adjudicate": "Weigh a record"}
    current = sorted((e for e in entries if e["status"] == "available"), key=lambda e: e["id"])
    if len({e["id"] for e in entries}) != len(entries):
        raise ValueError("ambiguous lens ID in registry")
    groups = {role: defaultdict(list) for role in by_role}
    for e in current:
        if e["schema_version"] != 2 or e["workflow_role"] not in by_role:
            raise ValueError(f"unsupported current method {e['id']}")
        groups[e["workflow_role"]][e["primary_capability"]].append(
            f"[{e['display_name']}](#{e['id']})")
    out = [HEADER, "# Lens methods", "",
           "Find the relevant question and read its card. Check exclusions before starting.",
           "A role describes a procedure. It grants no authority to decide or act.", ""]
    for role, title in by_role.items():
        out.extend([f"**{title}**", ""])
        for capability, links in sorted(groups[role].items()):
            out.append(f"- **{capability}** · " + " · ".join(links))
        out.append("")
    for e in current:
        out.extend([f"## {e['id']}", "", "\n\n".join(method_fields(e)), ""])
    return "\n".join(out)


def render_index(reg, entries):
    by_status = Counter(e["status"] for e in entries)
    available = [e for e in entries if e["status"] == "available"]
    by_role = Counter(e["workflow_role"] for e in available)
    caps = defaultdict(list)
    for e in available:
        if e["workflow_role"] == "evaluate":
            caps[e["primary_capability"]].append(e["id"])
    out = [HEADER, "# Gauntlet lens registry — INDEX (all counts computed from registry.json)", ""]
    out.append(f"Registry version: **{reg['registry_version']}** · total entries: **{len(entries)}**")
    out.append("")
    out.append("## Counts by lifecycle status")
    out.append("")
    out.append("| status | count |")
    out.append("|---|---:|")
    for s in ("available", "retired"):
        if by_status.get(s):
            out.append(f"| {s} | {by_status[s]} |")
    out.append("")
    out.append("## Counts by workflow role (available)")
    out.append("")
    out.append("| role | count | meaning |")
    out.append("|---|---:|---|")
    meanings = {"evaluate": "panel evaluators (the only seats that count toward panel diversity)",
                "generate_options": "candidate generation or synthesis; initial open-question Gauntlet phase uses option-set@1",
                "gate": "categorical / process-conformance gates (can block regardless of weighing)",
                "adjudicate": "evidence or value adjudication (consume the record; never count as evaluators)"}
    for r in ("evaluate", "generate_options", "gate", "adjudicate"):
        out.append(f"| {r} | {by_role.get(r, 0)} | {meanings[r]} |")
    out.append("")
    n_caps = len([c for c in caps if c])
    out.append(f"## Active evaluator capability families ({n_caps} unique diagnostic capability atoms)")
    out.append("")
    names = {e["id"]: e.get("display_name", e["id"]) for e in entries}
    for cap in sorted(caps):
        labels = "; ".join(f"{names[i]} (`{i}`)" for i in sorted(caps[cap]))
        out.append(f"- **{cap}** ({len(caps[cap])}): {labels}")
    out.append("")
    mutex = defaultdict(list)
    for e in available:
        if e.get("mutex_group"):
            mutex[e["mutex_group"]].append(e["id"])
    if mutex:
        out.append("## Mutual-exclusion / counter-mode groups (each counts as ONE diversity unit)")
        out.append("")
        for g, ids in sorted(mutex.items()):
            out.append(f"- `{g}`: {', '.join('`%s`' % i for i in ids)}")
        out.append("")
    retired = [e for e in entries if e["status"] == "retired"]
    if retired:
        out.append("## Retired aliases (IDs preserved for replay; never re-add without behavioral evidence)")
        out.append("")
        for e in retired:
            out.append(f"- `{e['id']}` → `{e['superseded_by']}`")
        out.append("")
    return "\n".join(out)


def first_line_is(path, title):
    """Unrelated files with familiar names need not be UTF-8 documents."""
    if not path.is_file():
        return False
    with path.open("rb") as source:
        expected = title.encode("utf-8")
        return source.readline(len(expected) + 2).rstrip(b"\r\n") == expected


def shared_target():
    """A standalone skill owns its roster. A package also supplies a shared guide."""
    skills = ROOT.parent.parent
    if skills.name != "skills":
        return None
    package = skills.parent
    reference = package / "reference"
    guide = reference / "lenses.md"
    target = reference / "lens-methods.md"
    # The event map ships with the suite even when both references go missing.
    packaged = (package / "contracts/epistemic-events/skill-event-map.json").is_file()
    if reference.is_symlink() or guide.is_symlink() or target.is_symlink():
        raise ValueError("check linked lens references in the original package")
    if first_line_is(guide, "# Shared lens methods"):
        if "](lens-methods.md)" not in guide.read_text(encoding="utf-8"):
            raise ValueError("restore the link to lens-methods.md in reference/lenses.md")
        return target
    # A generated directory left without its guide must never pass as standalone.
    if packaged or first_line_is(target, HEADER.rstrip()):
        raise ValueError("restore reference/lenses.md and its link to lens-methods.md")
    return None


def view_changes(reg, entries):
    """Inspect one registry snapshot and every destination before any updates."""
    if ROOT.is_symlink():
        raise ValueError("check the roster in the original skill")
    outputs = {ROOT / fname: render_group(entries, group, title, blurb)
               for group, (fname, title, blurb) in GROUP_FILES.items()}
    outputs[ROOT / "INDEX.md"] = render_index(reg, entries)
    shared = shared_target()
    if shared:
        outputs[shared] = render_shared(entries)

    pending = {}
    for path, content in outputs.items():
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"cannot update linked or non-file destination {path.name}")
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        # All views have the generator marker, a blank line and a distinct title.
        if current is not None and (path.stat().st_nlink != 1 or
                                    current.splitlines()[:3] != content.splitlines()[:3]):
            raise ValueError(f"preserve {path.name} and restore the original generated file")
        pending[path] = current, content
    scope = "roster and lens-methods.md" if shared else "roster only, shared references unchecked"
    return scope, pending


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify generated files are fresh; exit 1 if stale")
    mode.add_argument("--lens", action="append", metavar="ID",
                      help="print one available method card by exact ID without updating files")
    args = ap.parse_args()
    try:
        reg, entries = load()
        if args.lens is not None:
            if len(args.lens) != 1:
                ap.error("provide exactly one --lens ID")
            print(current_card(entries, args.lens[0]))
            return 0
        scope, pending = view_changes(reg, entries)
        if args.check:
            if pending:
                stale = [path.name for path in pending]
                print(f"STALE generated views (re-run render_roster.py): {stale}", file=sys.stderr)
                return 1
            print(f"generated views fresh ({scope})")
            return 0
        for path, (previous, content) in pending.items():
            with path.open("x" if previous is None else "r+", encoding="utf-8") as stream:
                if previous is not None:
                    if stream.read() != previous:
                        raise ValueError(f"{path.name} changed during generation")
                    stream.seek(0)
                stream.write(content)
                stream.truncate()
            print(f"rendered {path.name}")
    except (OSError, ValueError, KeyError, TypeError) as error:
        ap.error(str(error))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
