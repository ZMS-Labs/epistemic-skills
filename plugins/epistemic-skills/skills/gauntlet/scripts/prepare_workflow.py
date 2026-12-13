#!/usr/bin/env python3
"""Prepare a private Gauntlet Workflow from a saved selector result. No dispatch."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy

# Resolve the three packaged helpers even under isolated Python (-I).
SCRIPTS = Path(__file__).resolve().parent
selector = runpy.run_path(str(SCRIPTS / "select_lenses.py"))
current_card = runpy.run_path(str(SCRIPTS / "render_roster.py"))["current_card"]
strict_json = runpy.run_path(str(SCRIPTS / "validate_ruling_set.py"))["strict_json"]
TEMPLATE = SCRIPTS.parent / "assets/gauntlet-workflow.template.js"
SLOT = "null /* SELECTED_ROLES */"
EVALUATORS = {"adversarial": "adversary", "constructive": "constructive", "metatextual": "metatextual"}


def canonical(data):
    # In particular, do not accept true as a substitute for 1.
    return json.dumps(data, sort_keys=True, allow_nan=False)


def selected_roles(path):
    raw = path.read_bytes()
    record = strict_json(raw.decode("utf-8"))
    try:
        subject = record["replay"]["subject_vector"]
        if record["constraint_violations"]:
            raise ValueError("PANEL-CONSTRAINTS: resolve the recorded violations first")
        if subject["axis"] not in ("open", "fixed"):
            raise ValueError("specify an open or fixed review")
        replay = selector["run"](subject)
        if canonical(record) != canonical(replay):
            raise ValueError("SELECTOR-MISMATCH: saved selection differs from replay")
        registry, digest = selector["load_registry"]()
        if digest != replay["replay"]["registry_sha256"]:
            raise ValueError("REGISTRY-DRIFT: restore the selected registry")
        entries = registry["entries"]
        chosen = replay["selection"]
        by_id = {entry["id"]: entry for entry in entries}

        def seat(name, task, role):
            entry = by_id[name]
            if entry["workflow_role"] != task or (task == "adjudicate" and entry.get("final_judge") is not True):
                raise ValueError(f"wrong assignment for {name}")
            return {"persona": name, "role": role, "cardText": current_card(entries, name)}

        return {
            "selectionSha256": sha256(raw).hexdigest(),
            "axis": subject["axis"],
            "panel": [seat(e["id"], "evaluate", EVALUATORS[e["stance"]]) for e in chosen["evaluators"]],
            "generators": [seat(name, "generate_options", "generator") for name in chosen["generators"]],
            "gates": [seat(name, "gate", "arbitrator") for name in chosen["gates"]],
            "judge": seat(chosen["judge"], "adjudicate", "arbitrator"),
        }
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        raise ValueError(f"invalid selection or registry: {exc}") from exc


def selected_seat(roles, role, lens):
    if lens is None:
        seat = roles["judge"]
    else:
        candidates = roles["panel"] + roles["generators"] + roles["gates"] + [roles["judge"]]
        matches = [seat for seat in candidates if seat["persona"] == lens]
        if len(matches) != 1:
            raise ValueError(f"expected one selected seat for {lens}")
        seat = matches[0]
    if role != "gauntlet-" + seat["role"]:
        raise ValueError(f"role does not match {seat['persona']}")
    return seat


def workflow(roles):
    template = TEMPLATE.read_text(encoding="utf-8")
    if template.count(SLOT) != 1:
        raise ValueError("expected one role slot in the Workflow template")
    # Insert JSON data, never a JS template literal. Keep the dossier and subject outside the script.
    return template.replace(SLOT, json.dumps(roles, separators=(",", ":"), allow_nan=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", required=True, type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--out", type=Path, help="create a new private Workflow file")
    action.add_argument("--check", type=Path, help="compare an existing Workflow with this selection")
    args = parser.parse_args()
    try:
        roles = selected_roles(args.selection)
        source = workflow(roles)
        if args.check:
            if args.check.read_bytes() != source.encode("utf-8"):
                raise ValueError("WORKFLOW-MISMATCH: check the selection and the Workflow revision")
        else:
            with args.out.open("x", encoding="utf-8", newline="\n") as output:
                output.write(source)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps({"selectionPath": str(args.selection), "selectionSha256": roles["selectionSha256"]}))


if __name__ == "__main__":
    main()
