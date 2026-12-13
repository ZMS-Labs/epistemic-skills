#!/usr/bin/env python3
"""Run local battery checks and replay frozen answers. No model or network required."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
LIMIT = ("Offline instrument checks only. Historical responses are not new trials. "
         "Historical file comparisons use the recording commit. Actual trial inputs remain unverified. "
         "Metacognate and Perspective measure battery-defined contract conformance only. "
         "An answer to a different task can pass. Compare each decision with its evidence.")

# Current instructions selected for review alongside each core. Empty tuples
# mean core alone. None marks a different kind of exercise (see evals/REPLAY.md).
GUIDES = {
    "context-audit/evals/trigger-and-scope": (),
    "decision-ledger/evals/proportionality": None,
    "decision-ledger/evals/resume-fixtures": None,
    "decision-ledger/evals/trigger-and-scope": (
        "skills/decision-ledger/LOCAL.md", "skills/decision-ledger/reference/mode-resume.md"),
    "did-it-land/evals/trigger-and-scope": (),
    "epistemic/evals/trigger-and-scope": (),
    "evidence-locked-uat/evals/triage": (),
    "evidence-locked-uat/evals/trigger-and-scope": (),
    "gauntlet/evals/arbitrator-certification": None,
    "gauntlet/evals/trigger-and-scope": (),
    "health/evals/trigger-and-scope": (),
    "manifest/evals/trigger-and-scope": (),
    "metacognate/evals/trigger-and-scope": ("skills/metacognate/reference/routine-fast-path.md",),
    "open-questions/evals/trigger-and-scope": (),
    "outsource/evals/trigger-and-scope": (
        "skills/outsource/reference/HANDOFF_TEMPLATE.md", "skills/outsource/reference/TRANSFER_TEMPLATE.md"),
    "perspective/evals/trigger-and-scope": ("reference/lenses.md", "reference/lens-methods.md"),
    "recon/evals/brief-trigger-and-scope": ("skills/recon/reference/mode-brief.md",),
    "recon/evals/candidate-trigger-and-scope": (
        "skills/recon/reference/mode-candidate.md", "skills/recon/reference/capability-partition.md"),
    "recon/evals/initiative-trigger-and-scope": ("skills/recon/reference/mode-initiative.md",),
    "resolve/derivation/evals/formal-rigor-v2-fixtures": None,
    "resolve/derivation/evals/trigger-and-scope": ("skills/resolve/derivation/METHOD.md",),
    "resolve/literature/evals/trigger-and-scope": (
        "skills/resolve/literature/METHOD.md", "skills/resolve/literature/reference/consensus-threads.md",
        "skills/resolve/literature/reference/scite-profile.md",
        "skills/resolve/literature/reference/zotero-first-contact.md"),
    "resolve/probe/evals/trigger-and-scope": ("skills/resolve/probe/METHOD.md",),
    "triage/evals/behaviour-oracle": ("skills/triage/reference/standalone-debugging.md",),
    "triage/evals/trigger-and-scope": ("skills/triage/reference/standalone-debugging.md",),
    "watch/evals/trigger-and-scope": (),
    "write-goal/evals/trigger-and-scope": ("skills/write-goal/reference/harness-contract.md",),
}

# Additional reviewer inputs in the battery directory. Keep these separate
# from the instructions selected for a subject and the frozen trial index.
SUPPLEMENTS = {
    "context-audit/evals/trigger-and-scope": ("v7-cases.json", "v8-cases.json"),
    "decision-ledger/evals/proportionality": ("continuity-fixtures.json", "tests/continuity_checks.py"),
    "gauntlet/evals/arbitrator-certification": (
        "battery.json", "inputs.json", "control-trials-2026-10-24.json"),
    "metacognate/evals/trigger-and-scope": ("v8-cases.json",),
    "open-questions/evals/trigger-and-scope": ("v7-cases.json", "v8-cases.json"),
    "outsource/evals/trigger-and-scope": ("completion-fixtures.json", "tests/completion_checks.py"),
    "perspective/evals/trigger-and-scope": ("v8-cases.json",),
    "resolve/derivation/evals/formal-rigor-v2-fixtures": ("formal-rigor-record.schema.json",),
    "resolve/literature/evals/trigger-and-scope": ("v7-cases.json", "v7.3-thread-cases.json"),
    "resolve/probe/evals/trigger-and-scope": ("v7-cases.json",),
    "write-goal/evals/trigger-and-scope": ("adapter-fixtures.json", "tests/adapter_checks.py"),
}
SELECTION = {
    "decision-ledger/evals/trigger-and-scope",
    "evidence-locked-uat/evals/trigger-and-scope",
    "gauntlet/evals/trigger-and-scope",
    "resolve/derivation/evals/trigger-and-scope",
}


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON field")
    return obj


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_fields)


def canonical(obj):
    # Dict equality would silently equate boolean true with a count of one.
    return json.dumps(obj, sort_keys=True, allow_nan=False)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def group_digest(directory, paths):
    """Bind relative names and bytes in a stable order."""
    total = hashlib.sha256()
    for path in sorted(paths, key=lambda item: item.relative_to(directory).parts):
        if path.is_file():
            total.update(path.relative_to(directory).as_posix().encode() + b"\0")
            total.update(hashlib.sha256(path.read_bytes()).digest())
    return total.hexdigest()


def record_digest(directory):
    """Include subordinate corrections and dispatch maps."""
    return group_digest(directory, directory.rglob("*"))


def inventory(root):
    index = read(root / "evals/replay-index.json")
    if index["schema"] != "epoch-index@1" or not isinstance(index["batteries"], dict):
        raise ValueError("invalid replay index")
    batteries = index["batteries"]
    skills = root / "skills"
    names = {p.parent.name for p in skills.glob("*/SKILL.md")}
    for name in names:
        if not (skills / name / "SKILL.md").read_bytes().strip():
            raise ValueError(f"{name}: empty skill source")
    records = read(root / "contracts/epistemic-events/skill-event-map.json")["skills"]
    mapped = {row["skill"] for row in records}
    if not names or names != mapped or len(mapped) != len(records):
        raise ValueError(f"skill source and event map disagree: {sorted(names ^ mapped)}")
    scorers = {p.parent.relative_to(skills).as_posix() for p in skills.rglob("score.py")
               if "evals" in p.relative_to(skills).parts}
    if scorers != batteries.keys():
        raise ValueError(f"scorer and replay index disagree: {sorted(scorers ^ batteries.keys())}")
    covered = {key.split("/")[0] for key in scorers}
    if covered != names:
        raise ValueError(f"incomplete battery coverage: {sorted(covered ^ names)}")
    for key, entry in batteries.items():
        if key not in GUIDES:
            raise ValueError(f"{key}: review instruction paths for this battery")
        if entry is not None:
            if not isinstance(entry, dict) or not re.fullmatch(r"[0-9a-f]{40}", entry["revision"]):
                raise ValueError(f"{key}: invalid reference revision")
            if "legacy_no_fire" in entry and (entry["legacy_no_fire"] is not True
                                               or entry["epoch"] != "2026-08-04-v4-tier1"):
                raise ValueError(f"{key}: unsupported historical no-fire contract")
            for field in ("record", "core", "scorer", "fixtures"):
                if not re.fullmatch(r"[0-9a-f]{64}", entry[field + "_sha256"]):
                    raise ValueError(f"{key}: invalid {field} hash")
            pins = entry.get("guide_sha256")
            if (not isinstance(pins, dict) or pins.keys() != set(GUIDES[key] or ())
                    or any(pin is not None and (not isinstance(pin, str) or not re.fullmatch(r"[0-9a-f]{64}", pin))
                           for pin in pins.values())):
                raise ValueError(f"{key}: missing or invalid guide hashes")
        results = skills / key / "results"
        epochs = sorted(p.parent.name for p in results.glob("*/responses.json")
                        if not p.parent.name.endswith("-invalid-dispatch"))
        if epochs and (entry is None or epochs[-1] != entry["epoch"]):
            raise ValueError(f"{key}: latest responses missing from index or out of date")
    return batteries


def run(command):
    # A child interpreter does not inherit the parent's isolated mode.
    return subprocess.run([sys.executable, "-IB", "-X", "utf8", *map(str, command)],
                          capture_output=True, encoding="utf-8", timeout=60,
                          env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1",
                               "PYTHONOPTIMIZE": "0"})


def validate_report(report, code):
    if (not isinstance(report, dict) or type(report.get("pass")) is not bool
            or not isinstance(report.get("failures"), list)
            or not all(isinstance(error, str) for error in report["failures"])
            or report["pass"] != (not report["failures"])
            or type(code) is not int or code != int(not report["pass"])):
        raise ValueError("malformed report or verdict disagrees with exit status")
    return report


def load_report(path):
    wrapper = read(path)
    report = wrapper["report"]
    if isinstance(report, list):  # The August harness stored stdout as lines.
        report = json.loads("\n".join(report))
    if isinstance(report, dict) and report.get("stderr") and wrapper["exit_code"] == 1:
        return None  # E11's recorded crash has no verdicts.
    return validate_report(report, wrapper["exit_code"])


def summarize(report, ids):
    if report is None:
        return {"verdict": "ERROR", "passed": None, "total": len(ids), "failed_ids": None}
    failed = {message.partition(":")[0] for message in report["failures"]}
    if not failed <= ids:
        raise ValueError(f"failure not attributed to a fixture: {sorted(failed - ids)}")
    return {"verdict": "PASS" if report["pass"] else "FAIL", "passed": len(ids) - len(failed),
            "total": len(ids), "failed_ids": sorted(failed)}


def replay(root, key, entry):
    battery = root / "skills" / key
    epoch = entry["epoch"]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:-v\d+-tier\d+)?", epoch):
        raise ValueError("invalid or quarantined epoch name")
    directory = battery / "results" / epoch
    if record_digest(directory) != entry["record_sha256"]:
        raise ValueError(f"frozen evidence changed or missing for {epoch}")
    responses = directory / "responses.json"
    fixtures = battery / "fixtures.json"
    cases, rows = read(fixtures), read(responses)
    ids = {case["id"] for case in cases}
    if not ids or len(ids) != len(cases) or len(rows) != len(ids) or {r["id"] for r in rows} != ids:
        raise ValueError("fixture and response IDs must be unique and match exactly")
    original = load_report(directory / "scorer-report.json")
    correction = directory / "rescore/scorer-report.json"
    expected = load_report(correction) if correction.exists() else original
    if "expected_replay" in entry:
        if not entry.get("reason"):
            raise ValueError("unexplained replay override")
        expected = entry["expected_replay"]
    command = [battery / "score.py"]
    if key == "evidence-locked-uat/evals/triage":
        command.append("--responses")
    if entry.get("legacy_no_fire") is True:
        command.append("--historical-no-fire")
    result = run([*command, responses])
    if result.returncode not in (0, 1) or not result.stdout.strip() or result.stderr.strip():
        raise ValueError(f"scorer failed ({result.returncode}): {result.stderr.strip()[-400:]}")
    current = validate_report(json.loads(result.stdout, object_pairs_hook=unique_fields), result.returncode)
    paths = {"core": root / "skills" / key.split("/")[0] / "SKILL.md",
             "fixtures": fixtures, "scorer": battery / "score.py"}
    hashes = {name: digest(path) for name, path in paths.items()}
    return {
        "epoch": epoch, "record": directory.relative_to(root).as_posix(),
        "legacy_no_fire": entry.get("legacy_no_fire", False),
        "reference_revision": entry["revision"], "sha256": hashes,
        "responses": "redacted public copy" if entry.get("public_copy") else "recorded",
        "changed_since_record": [name for name in paths if hashes[name] != entry[name + "_sha256"]],
        "original": summarize(original, ids), "replay": summarize(current, ids),
        "matches_expected_report": canonical(current) == canonical(expected),
        "comparison": entry.get("reason", "recorded correction" if correction.exists() else "original report"),
        "failures": current["failures"],
    }


def materials(root, key, entry):
    """Report selected current inputs without attributing them to a past subject."""
    guides = GUIDES[key]
    if guides is None:
        return None
    hashes = {}
    for name in (f"skills/{key.split('/')[0]}/SKILL.md", *guides):
        data = (root / name).read_bytes()
        if not data.strip():
            raise ValueError(f"empty instructions in {name}")
        hashes[name] = hashlib.sha256(data).hexdigest()
    readme = (root / "skills" / key / "README.md").read_bytes()
    heading = b"## Live-epoch response contract"
    prefix, marker, tail = readme.partition(heading + b"\n\n")
    section, end, _ = tail.partition(b"\n## ")
    if (sum(line.strip() == heading for line in readme.splitlines()) != 1 or not marker
            or (prefix and not prefix.endswith(b"\n")) or not end or section.startswith(b"## ")
            or not section.endswith(b"\n") or not section.strip()):
        raise ValueError("missing, ambiguous or unbounded response section in README.md")
    result = {"instructions_sha256": hashes, "response_section_sha256": hashlib.sha256(section).hexdigest()}
    if entry is not None:
        pins = entry["guide_sha256"]
        result["guides_changed"] = [p for p in guides if pins[p] is not None and pins[p] != hashes[p]]
        result["guides_absent_at_record"] = [p for p in guides if pins[p] is None]
    return result


def shared_rules(root, key, entry):
    """Current shared validation inputs, separate from the historical comparison."""
    if entry is not None or key == "decision-ledger/evals/proportionality" or key in SELECTION:
        yield "evals/review_rows.py"
    if key in SELECTION:
        yield "evals/selection.py"
    if key == "decision-ledger/evals/proportionality":
        yield "skills/decision-ledger/reference/validate_examples.py"
    if key.startswith("triage/evals/"):
        yield "skills/triage/evals/triage_verdict.py"
    if key == "resolve/derivation/evals/formal-rigor-v2-fixtures":
        yield "skills/resolve/derivation/validate_record.py"
        modules = root / "skills/resolve/derivation/reference/modules"
        for path in sorted(modules.glob("*.md")):
            yield path.relative_to(root).as_posix()


def controls(root, key):
    """Identify the current offline checks, even for batteries with no trial."""
    base = f"skills/{key}/"
    files = [base + name for name in ("score.py", "tests/run_tests.py", *SUPPLEMENTS.get(key, ()))]
    groups = {}
    if key in SELECTION:
        files.append("evals/test_selection.py")
    if key.startswith("triage/evals/"):
        files.append("skills/triage/evals/test_verdict_contract.py")
    if key == "resolve/derivation/evals/formal-rigor-v2-fixtures":
        files.append("skills/metacognate/SKILL.md")
        files.extend("skills/resolve/derivation/" + name for name in (
            "METHOD.md", "theory-battery.md", "reference/formal-rigor-record.schema.json",
            "examples/valid-formal-rigor-record.json"))
        groups["fixtures/"] = ("**/*.json", "**/*.md")
    elif key == "decision-ledger/evals/resume-fixtures":
        groups["fixtures/"] = ("**/ground-truth.json", "**/scenario.md", "**/artifacts/**/*")
        groups["results/"] = ("*/run-*/*.digest.json", "*/run-*/score-output.txt")
    elif key != "gauntlet/evals/arbitrator-certification":
        files.append(base + "fixtures.json")
        groups["examples/"] = ("*.json",)
    hashes = {name: digest(root / name) for name in files}
    for name, patterns in groups.items():
        directory = root / base / name
        paths = {p for pattern in patterns for p in directory.glob(pattern)
                 if p.is_file() and "__pycache__" not in p.relative_to(directory).parts
                 and p.suffix != ".pyc" and p.name != ".DS_Store"}
        if not paths:
            raise ValueError(f"missing controls in {base}{name}")
        hashes[base + name] = group_digest(directory, paths)
    return hashes


def check(root, skill=None):
    batteries = inventory(root)
    rows = []
    for key, entry in sorted(batteries.items()):
        if skill is not None and key.split("/")[0] != skill:
            continue
        row = {"battery": key, "checks": "ERROR", "trial": None}
        rows.append(row)
        battery = root / "skills" / key
        try:
            row["materials"] = materials(root, key, entry)
            helpers = {path: digest(root / path) for path in shared_rules(root, key, entry)}
            if helpers:
                row["shared_rule_sha256"] = helpers
            runner = battery / "tests/run_tests.py"
            if not runner.is_file():
                raise ValueError("self-test failed: missing tests/run_tests.py")
            row["control_sha256"] = controls(root, key)
            test = run([runner])
            if test.returncode or test.stderr.strip() or not test.stdout.rstrip().endswith(": PASS"):
                detail = (test.stderr or test.stdout).strip()[-700:] or "no completion marker"
                raise ValueError(f"self-test failed: {detail}")
            if entry is not None:
                row["trial"] = replay(root, key, entry)
                if not row["trial"]["matches_expected_report"]:
                    raise ValueError("unexpected replay difference, inspect failures and comparison")
            row["checks"] = "OK"
        except (OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as error:
            row["error"] = str(error)
    if not rows:
        raise ValueError(f"no such skill: {skill}")
    return {"schema": "evidence-replay@1", "scope": LIMIT,
            "index_sha256": digest(root / "evals/replay-index.json"),
            "checks_passed": all(row["checks"] == "OK" for row in rows),
            "skills": len({row["battery"].split("/")[0] for row in rows}), "batteries": rows}


def score_line(reading):
    return ("no verdict" if reading["passed"] is None
            else f"{reading['passed']}/{reading['total']} {reading['verdict']}")


def input_hashes(row):
    key = row["battery"]
    if not row.get("control_sha256"):
        raise ValueError(f"{key}: report predates control fingerprints or is incomplete")
    hashes = {**row["control_sha256"], **row.get("shared_rule_sha256", {})}
    materials = row["materials"]
    if materials is not None:
        hashes.update(materials["instructions_sha256"])
        hashes[f"skills/{key}/README.md (response section)"] = materials["response_section_sha256"]
    if not hashes or not all(re.fullmatch(r"[0-9a-f]{64}", h) for h in hashes.values()):
        raise ValueError(f"{key}: invalid input fingerprints")
    return hashes


def compare_inputs(result, path, skill):
    """Compare a trusted, successful report with this run. Leave trial verdicts alone."""
    raw = path.read_bytes()
    prior = json.loads(raw, object_pairs_hook=unique_fields)
    if (prior["schema"] != result["schema"] or prior["checks_passed"] is not True
            or not isinstance(prior["batteries"], list)):
        raise ValueError("expected a successful evidence report for comparison")
    baseline = {}
    for row in prior["batteries"]:
        key = row["battery"]
        if not isinstance(key, str) or row["checks"] != "OK" or key in baseline:
            raise ValueError("invalid or repeated comparison battery")
        if skill is None or key.split("/")[0] == skill:
            baseline[key] = input_hashes(row)
    if baseline.keys() != {r["battery"] for r in result["batteries"]}:
        raise ValueError("comparison report covers different batteries, check --skill")
    result["comparison_sha256"] = hashlib.sha256(raw).hexdigest()
    changes = {}
    unavailable = []
    for row in result["batteries"]:
        key = row["battery"]
        if "control_sha256" not in row:
            unavailable.append(key)
            continue
        before, after = baseline[key], input_hashes(row)
        paths = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
        if paths:
            changes[key] = paths
    result["input_changes"] = changes
    if unavailable:
        result["inputs_unavailable"] = unavailable
    result["checks_passed"] = result["checks_passed"] and not changes and not unavailable


def render(result):
    print("Checks  Battery                                           Original -> replay   | changes since recording commit")
    for row in result["batteries"]:
        trial = row["trial"]
        detail = "controls only" if row["checks"] == "OK" else ""
        if trial:
            changed = ", ".join(trial["changed_since_record"]) or "none of the three"
            detail = f"{score_line(trial['original'])} -> {score_line(trial['replay'])}  | {changed}"
            if trial["legacy_no_fire"]:
                detail += " (historical no-fire rules)"
            if trial["responses"] == "redacted public copy":
                detail += " (redacted public copy)"
        print(f"{row['checks']:7} {row['battery']:49} {detail}")
        if trial and row["materials"]:
            for field, label in (("guides_changed", "Changed guide"), ("guides_absent_at_record", "Path absent then")):
                for path in row["materials"][field]:
                    print(f"        {label}  {path}")
        if "error" in row:
            print(f"        {row['error']}")
    rows = result["batteries"]
    print(f"Skills checked {result['skills']} | Batteries {len(rows)} | "
          f"Replays {sum(bool(r['trial']) for r in rows)}. "
          f"Instrument checks {'passed' if all(r['checks'] == 'OK' for r in rows) else 'failed'}.")
    if "input_changes" in result:
        changes = result["input_changes"]
        if changes:
            print("Selected inputs changed. Review the questions, rules and expected decisions.")
            for key, paths in changes.items():
                print(f"  {key}")
                for path in paths:
                    print(f"    {path}")
        if "inputs_unavailable" in result:
            print("Could not compare inputs for " + ", ".join(result["inputs_unavailable"]))
        elif not changes:
            print("Selected input fingerprints match the supplied report.")
    print(result["scope"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill", help="only check this canonical skill")
    parser.add_argument("--json", action="store_true", help="include failed IDs, hash comparisons and paths")
    parser.add_argument("--compare-inputs", type=Path, metavar="REPORT",
                        help="also require selected current inputs to match a prior JSON report")
    args = parser.parse_args()
    try:
        result = check(ROOT, args.skill)
        if args.compare_inputs:
            compare_inputs(result, args.compare_inputs, args.skill)
    except (OSError, ValueError, KeyError, TypeError) as error:
        if args.json:
            print(json.dumps({"schema": "evidence-replay@1", "checks_passed": False, "error": str(error)}))
        else:
            print(error, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        render(result)
    return 0 if result["checks_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
