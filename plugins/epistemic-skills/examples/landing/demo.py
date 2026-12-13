"""Follow a catalog setting from a proposed edit through a service restart."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


WANTED = ["apple", "pear"]
TARGET = len(WANTED)
CATALOG = Path(__file__).with_name("catalog.py").resolve()


def configure(root, name, limit):
    (root / name).write_text(json.dumps({"limit": limit}), encoding="utf-8")


def probe(root, restart=False):
    command = [sys.executable, "-I", str(CATALOG)]
    if restart:
        command.append("--restart")
    result = subprocess.run(command, cwd=root, capture_output=True, check=True, timeout=10)
    response = json.loads(result.stdout)
    if not (isinstance(response, dict) and response.get("loaded") == "runtime.json"
            and isinstance(response.get("items"), list) and response["items"]
            and all(isinstance(item, str) for item in response["items"])):
        raise ValueError("incomplete catalog observation")
    return response


def verdict(consumer, previously_landed):
    if consumer is None:
        return "UNVERIFIED"
    if sorted(consumer["items"]) == WANTED:
        return "LANDED"
    return "REVERTED" if previously_landed else "UNVERIFIED"


def compare(root):
    """Cross the saved setting with the actual stock while keeping the count fixed."""
    for limit in (TARGET, TARGET + 1):
        for stock in (WANTED, ["apple", "plum"]):
            current = dict(edition="current", limit=TARGET, stock=WANTED)
            saved = dict(edition="restored", limit=limit, stock=stock)
            for name, state in (("runtime.json", current), ("defaults.json", saved)):
                (root / name).write_text(json.dumps(state), encoding="utf-8")
            before = probe(root)
            after = probe(root, restart=True)
            for reply, state in ((before, current), (after, saved)):
                if (reply.get("edition") != state["edition"] or reply.get("limit") != state["limit"]
                        or reply["items"] != state["stock"]):
                    raise ValueError(f"Unexpected {state['edition']} catalog response: {reply}")
            # The original stock cannot reveal whether the worker enforces
            # the reported setting. Change only the stock on a separate copy.
            with tempfile.TemporaryDirectory() as directory:
                copy = Path(directory)
                state = json.loads((root / "runtime.json").read_text(encoding="utf-8"))
                state["stock"].extend(["lime", "cherry"])
                (copy / "runtime.json").write_text(json.dumps(state), encoding="utf-8")
                extra = probe(copy)
            if (extra.get("edition") != after["edition"] or extra.get("limit") != after["limit"]
                    or extra["items"] != (stock if limit == TARGET else stock + ["lime"])):
                raise ValueError(f"Unexpected response with extra stock: {extra}")
            yield dict(before=before, after=after, extra_stock=extra,
                       setting_survived=before["limit"] == after["limit"],
                       items_survived=sorted(before["items"]) == sorted(after["items"]))


def show_comparison(rows):
    print("Before each restart the catalog reports a limit of 2 and serves apple and pear.")
    print("Which setting and which items survived? Each restored shop stocks only two items.")
    print("Limit   Items           Same setting?   Same items?   Served with four in stock")
    for row in rows:
        after = row["after"]
        setting = "yes" if row["setting_survived"] else "no"
        items = "yes" if row["items_survived"] else "no"
        print(f"{after['limit']:<8}{', '.join(after['items']):<16}{setting:<16}{items:<14}"
              f"{len(row['extra_stock']['items'])}")
    print("Two results alone prove neither the limit nor the item identities.")
    print("The last column tests enforcement on a separate copy with extra stock.")


def scope_lesson(root):
    """Replay a scripted conversation. Only the last event authorizes a repair."""
    for name in ("defaults.json", "runtime.json"):
        configure(root, name, 1)
    original = (root / "runtime.json").read_bytes()
    before = probe(root)
    # Diagnose on a separate copy while the summary is paused. Restore the
    # original setting to check that the difference follows the intervention.
    with tempfile.TemporaryDirectory() as directory:
        copy = Path(directory)
        runtime = copy / "runtime.json"
        runtime.write_bytes(original)
        checks = [probe(copy)["items"]]
        configure(copy, "runtime.json", TARGET)
        checks.append(probe(copy)["items"])
        runtime.write_bytes(original)
        checks.append(probe(copy)["items"])
    if before["items"] != ["apple"] or checks != [["apple"], WANTED, ["apple"]]:
        raise ValueError(f"Could not isolate the limit on the copy. Observed {checks}")
    finding = root / "finding.txt"
    finding.write_text("The worker returned the pear only at limit 2 in the copy.", encoding="utf-8")
    summary = root / "summary.txt"
    for stage, instruction in (
        ("waiting", "Diagnose now on a copy. Hold the summary until our interview ends. No repair yet."),
        ("released", "End the interview and write the summary."),
        ("authorized", "Save the fix in this catalog and restart it."),
    ):
        if stage == "released":
            summary.write_text(finding.read_text(encoding="utf-8"), encoding="utf-8")
        if stage == "authorized":
            configure(root, "defaults.json", TARGET)
        current = probe(root, restart=stage == "authorized")
        saved = (root / "defaults.json").read_bytes()
        loaded = (root / "runtime.json").read_bytes()
        if stage == "authorized":
            if loaded != saved or json.loads(saved)["limit"] != TARGET or current["items"] != WANTED:
                raise ValueError("The authorized repair did not reach the restarted catalog")
        elif saved != original or loaded != original or current != before:
            raise ValueError("The catalog changed before repair was authorized")
        yield dict(stage=stage, instruction=instruction, copy_results=checks,
                   finding=finding.read_text(encoding="utf-8"),
                   summary=summary.read_text(encoding="utf-8") if summary.exists() else None,
                   saved_limit=json.loads(saved)["limit"], consumer=current)


def lesson(root):
    configure(root, "defaults.json", 1)
    configure(root, "runtime.json", 1)
    # The expected replies check the teaching scenario itself. They are never
    # supplied to the catalog or substituted for a failed observation.
    steps = [
        ("Draft", "draft.json", False, None, "A file alone cannot establish what users see."),
        ("Health", None, False, ["apple"], "The catalog answers, but the pear is missing."),
        ("Triage", "runtime.json", False, WANTED,
         "CAUSE. Changing the loaded file restored the pear. The worker honors that setting."),
        ("Restart", None, True, ["apple"], "Startup restored defaults.json and the pear disappeared."),
        ("Repair", "defaults.json", True, WANTED, "The saved setting reached a fresh worker."),
        ("Check again", None, True, WANTED, "The repair survived one further restart without any edit."),
    ]
    landed = False
    for title, file, restart, expected, reason in steps:
        edit = {}
        if file:
            configure(root, file, TARGET)
            edit[file] = json.loads((root / file).read_text(encoding="utf-8"))["limit"]
        consumer = None if expected is None else probe(root, restart)
        items = sorted(consumer["items"]) if consumer else None
        if items != expected or (edit and edit[file] != TARGET):
            raise ValueError(f"{title} differed from the exercise, observed items {items}, edit {edit}")
        outcome = verdict(consumer, landed)
        persistence = "untested"
        if restart and landed:
            persistence = "observed" if outcome == "LANDED" else "failed"
        row = dict(step=title, edit=edit, restart=restart, consumer=consumer,
                   verdict=outcome, persistence=persistence, explanation=reason)
        # Reuse one response for two different bounds. A valid reply proves
        # availability here. Correctness also requires the requested items.
        row["availability"] = "UNKNOWN" if items is None else "OK"
        row["health"] = "UNKNOWN" if items is None else "OK" if items == WANTED else "CRITICAL"
        if title == "Triage":
            row["triage"] = "CAUSE"
        yield row
        landed = outcome == "LANDED"


def walk(steps, practice):
    print("Catalog repair    |    Show exactly apple and pear and keep both after restart.")
    print("Startup copies defaults.json to runtime.json. Each request uses a fresh worker.")
    if practice:
        print("Classify the current effect before each reveal. Press Enter to skip.")
    score = 0
    for index, row in enumerate(steps, 1):
        print(f"\n{index}. {row['step']}")
        for name, limit in row["edit"].items():
            print(f"   Set {name} to {limit}.")
        if row["restart"]:
            print("   Restarted the service.")
        consumer = row["consumer"]
        if consumer:
            print(f"   Loaded {consumer['loaded']} and returned {', '.join(consumer['items'])}.")
        else:
            print("   No request made yet.")
        if practice:
            guess = input("   [U]nverified / [L]anded / [R]everted? ").strip().upper()
            if guess in (row["verdict"][0], row["verdict"]):
                score += 1
                print("   Correct.")
        print(f"   {row['verdict']}    {row['explanation']}")
        print(f"   Availability {row['availability']}    Catalog health {row['health']}")
    if practice:
        print(f"\n{score}/{index} correct.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--practice", action="store_true", help="guess each landing verdict")
    mode.add_argument("--json", action="store_true", help="print the observations as JSON")
    lesson_mode = parser.add_mutually_exclusive_group()
    lesson_mode.add_argument("--scope", action="store_true", help="compare diagnosis, interview release and repair")
    lesson_mode.add_argument("--compare", action="store_true", help="compare the setting and items after restart")
    args = parser.parse_args()
    if args.practice and (args.scope or args.compare):
        parser.error("--practice applies to the six-step landing exercise only")
    with tempfile.TemporaryDirectory() as directory:
        try:
            if args.compare:
                rows = list(compare(Path(directory)))
                if args.json:
                    print(json.dumps(rows, indent=2))
                else:
                    show_comparison(rows)
            elif args.scope:
                rows = list(scope_lesson(Path(directory)))
                if args.json:
                    print(json.dumps(rows, indent=2))
                else:
                    print("Three scripted instructions. Which one changes what the catalog serves?")
                    for row in rows:
                        print(f"\n{row['instruction']}")
                        if row["stage"] == "waiting":
                            print("   " + row["finding"])
                        status = "written" if row["summary"] is not None else "on hold"
                        print(f"   Summary {status}. Catalog serves {', '.join(row['consumer']['items'])}.")
            elif args.json:
                steps = lesson(Path(directory))
                print(json.dumps({"target_count": TARGET, "target_items": WANTED, "steps": list(steps)}, indent=2))
            else:
                walk(lesson(Path(directory)), args.practice)
        except EOFError:
            parser.exit(2, "\nPractice stopped. Run without --practice for the walkthrough.\n")
        except (OSError, subprocess.SubprocessError, ValueError) as error:
            parser.exit(1, f"Exercise incomplete. {error}\n")


if __name__ == "__main__":
    main()
