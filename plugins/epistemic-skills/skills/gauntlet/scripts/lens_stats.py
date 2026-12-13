#!/usr/bin/env python3
"""Aggregate runs/ledger.jsonl into non-governing per-lens observability.

These measurements can inform a human review, but never activate, withhold, retire,
weight, or select a lens. stdlib only; --json for machine output.
"""
import argparse
import json
import re
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
LEDGER = SKILL / "runs" / "ledger.jsonl"

finalizer = runpy.run_path(str(SKILL / "scripts" / "finalize_run.py"))
strict_json = finalizer["rules"]["strict_json"]
COUNTS = ("upheld_unique", "upheld_dup", "overruled", "unsupported", "false_high")


def label(value):
    return isinstance(value, str) and value.isprintable() and value.strip() == value and bool(value)


def validate(record):
    """Check only the claims needed to attribute and count an entire line."""
    if not isinstance(record, dict) or type(record.get("example", False)) is not bool:
        raise ValueError
    current = "schema" in record
    if current:
        digest = record.get("dossier_sha256")
        if (record["schema"] != finalizer["LEDGER_SCHEMA"] or not label(record.get("run_dir"))
                or not isinstance(digest, str) or not re.fullmatch("[a-f0-9]{64}", digest)):
            raise ValueError
    elif "run_dir" in record or "dossier_sha256" in record:
        raise ValueError  # A damaged v2 pointer is not an independent v1 run.
    if (type(record.get("eligible")) is not bool
            or record.get("depth") not in ("quick", "standard", "deep", "max")
            or (record["depth"] == "quick" and record["eligible"])):
        raise ValueError
    if not isinstance(record.get("lenses"), list) or (not record["lenses"] and record["eligible"]):
        raise ValueError
    seen = set()
    for lens in record["lenses"]:
        if not isinstance(lens, dict) or not label(lens.get("id")) or lens["id"] in seen:
            raise ValueError
        seen.add(lens["id"])
        if lens.get("lifecycle") is not None and not label(lens["lifecycle"]):
            raise ValueError
        for field in (*COUNTS, "findings_p1p2"):
            if not current and field not in lens:
                continue
            value = lens.get(field)
            if type(value) is not int or not 0 <= value <= sys.float_info.max:
                raise ValueError
        # A split finding contributes to the total alone.
        if current and sum(lens[k] for k in COUNTS) > lens["findings_p1p2"]:
            raise ValueError


def load_ledger(path, excluded=None):
    """Retain every legacy row. A v2 pointer can have only one agreed projection."""
    if excluded is None:
        excluded = Counter()
    runs = {}
    pointers = defaultdict(list)
    with path.open("rb") as raw:
        for number, line in enumerate(raw, 1):
            if not line.strip():
                continue
            try:
                record = strict_json(line.decode("utf-8"))
                validate(record)
            except (ValueError, RecursionError):
                excluded["invalid"] += 1
                print(f"WARN: invalid ledger line {number}, skipped", file=sys.stderr)
                continue
            runs[number] = record
            if "schema" in record:
                pointers[record["run_dir"], record["dossier_sha256"]].append(number)

    for group in pointers.values():
        if len(group) == 1 or all(is_example(runs[n]) for n in group):
            # The same fictional dossier may have been emitted without a flag.
            continue
        first = json.dumps(runs[group[0]], sort_keys=True)
        if all(first == json.dumps(runs[n], sort_keys=True) for n in group[1:]):
            excluded["duplicates"] += len(group) - 1
            drop = group[1:]
        else:
            print("WARN: conflicting ledger lines " + ", ".join(map(str, group)), file=sys.stderr)
            excluded["conflicts"] += len(group)
            drop = group
        for number in drop:
            del runs[number]
    live = [row for row in runs.values() if not is_example(row)]
    if len(live) < len(runs):
        excluded["examples"] += len(runs) - len(live)
    return live


def is_example(record):
    return record.get("example") or record.get("dossier_sha256") == finalizer["EXAMPLE_DOSSIER"]


def aggregate(runs):
    stats = defaultdict(lambda: {
        "runs_seated": 0, "eligible_runs": 0, "upheld_unique": 0, "upheld_dup": 0,
        "overruled": 0, "unsupported": 0, "false_high": 0, "lifecycle": None,
    })
    for rec in runs:
        eligible = rec["eligible"]
        for lens in rec["lenses"]:
            lid = lens["id"]
            s = stats[lid]
            s["runs_seated"] += 1
            s["eligible_runs"] += 1 if eligible else 0
            for k in COUNTS:
                s[k] += lens.get(k, 0)
            s["lifecycle"] = lens.get("lifecycle") or s["lifecycle"]
    out = {}
    for lid, s in stats.items():
        upheld_total = s["upheld_unique"] + s["upheld_dup"]
        s["dup_rate"] = round(s["upheld_dup"] / upheld_total, 3) if upheld_total else 0.0
        s["unique_yield_per_run"] = (
            round(s["upheld_unique"] / s["runs_seated"], 3) if s["runs_seated"] else 0.0
        )
        out[lid] = s
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=str(LEDGER))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    excluded = Counter()
    try:
        runs = load_ledger(Path(args.ledger), excluded)
    except OSError:
        print("ERROR: ledger unavailable. No aggregate was computed.", file=sys.stderr)
        return 1
    status = int(bool(excluded["invalid"] or excluded["conflicts"]))
    stats = aggregate(runs)
    if args.json:
        print(json.dumps({"runs": len(runs), "lenses": stats, "excluded": excluded}, indent=1, sort_keys=True))
        return status

    print(f"ledger: {args.ledger}\nruns recorded: {len(runs)}")
    if excluded:
        print("Excluded lines: " + ", ".join(f"{k}={v}" for k, v in sorted(excluded.items())))
    if not stats:
        print("No lens observations to summarize.")
        return status
    hdr = f"{'lens':38} {'life':10} {'seat':5} {'elig':5} {'uniq':5} {'dup':5} {'yield':6} {'dupR':6}"
    print(hdr + "\n" + "-" * len(hdr))
    for lid in sorted(stats, key=lambda k: (-stats[k]["runs_seated"], k)):
        s = stats[lid]
        print(f"{lid:38} {s['lifecycle'] or '?':10} {s['runs_seated']:5} {s['eligible_runs']:5} "
              f"{s['upheld_unique']:5} {s['upheld_dup']:5} {s['unique_yield_per_run']:6} "
              f"{s['dup_rate']:6}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
