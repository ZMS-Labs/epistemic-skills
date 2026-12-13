"""Check the offline index against a full Git checkout, without executing old code."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "plugins/epistemic-skills"
sys.path.insert(0, str(PACKAGE))
import evidence


def git(*args):
    result = subprocess.run(["git", "--no-replace-objects", "--literal-pathspecs", *args],
                            cwd=ROOT, capture_output=True)
    if result.returncode:
        raise ValueError(f"cannot inspect {' '.join(args)} (requires full Git history)")
    return result.stdout


def blob(revision, path):
    return git("cat-file", "blob", f"{revision}:{path.relative_to(ROOT).as_posix()}")


def tree_entry(revision, path):
    return git("ls-tree", "-z", revision, "--", path.relative_to(ROOT).as_posix())


def guide_hash(revision, name):
    """Only a successful lookup of an absent path warrants null."""
    path = PACKAGE / name
    entry = tree_entry(revision, path)
    if not entry:
        return None
    if not entry.startswith((b"100644 blob ", b"100755 blob ")):
        raise ValueError(f"expected a regular file at {revision} for {name}")
    return hashlib.sha256(blob(revision, path)).hexdigest()


def reference(key, epoch, revision):
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("expected a full commit ID")
    battery = PACKAGE / "skills" / key
    record = battery / "results" / epoch
    source = PACKAGE / "skills" / key.split("/")[0] / "SKILL.md"
    result = {"epoch": epoch, "revision": revision}
    responses = record / "responses.json"
    if git("cat-file", "-t", revision).strip() != b"commit":
        raise ValueError(f"{key}: recording revision must be a commit")
    header = git("cat-file", "commit", revision).partition(b"\n\n")[0]
    for line in header.splitlines():
        if line.startswith(b"parent ") and tree_entry(line[7:].decode("ascii"), responses):
            raise ValueError(f"{key}: responses already present in a parent of {revision}")
    original = blob(revision, responses)
    if original != responses.read_bytes():
        # Require the exact before/after pair from the public redaction record.
        pair = {"path": responses.relative_to(ROOT).as_posix(),
                "source_sha256": hashlib.sha256(original).hexdigest(),
                "public_copy_sha256": evidence.digest(responses)}
        if pair not in evidence.read(ROOT / "docs/public-content-redactions.json")["files"]:
            raise ValueError(f"{key}: unaccounted response change from {revision}")
        result["public_copy"] = True
    for name, path in (("core", source), ("fixtures", battery / "fixtures.json"),
                       ("scorer", battery / "score.py")):
        result[name + "_sha256"] = hashlib.sha256(blob(revision, path)).hexdigest()
    result["guide_sha256"] = {name: guide_hash(revision, name) for name in evidence.GUIDES[key] or ()}
    result["record_sha256"] = evidence.record_digest(record)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", nargs=3, metavar=("BATTERY", "EPOCH", "REVISION"),
                        help="print one proposed index entry for review, without updating it")
    args = parser.parse_args()
    if args.show:
        key, epoch, revision = args.show
        if key not in {p.parent.relative_to(PACKAGE / "skills").as_posix()
                       for p in (PACKAGE / "skills").rglob("score.py")}:
            parser.error("unknown battery")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}(?:-v\d+-tier\d+)?", epoch):
            parser.error("invalid or quarantined epoch")
        print(json.dumps({key: reference(key, epoch, revision)}, indent=2))
        return
    verified = guides = absent = 0
    for key, entry in evidence.inventory(PACKAGE).items():
        if entry is None:
            continue
        expected = reference(key, entry["epoch"], entry["revision"])
        if entry.get("public_copy", False) is not expected.get("public_copy", False):
            raise ValueError(f"{key}: public copy label disagrees with response bytes")
        for field, value in expected.items():
            if entry[field] != value:
                raise ValueError(f"{key}: {field} disagrees with Git or packaged record")
        verified += 1
        guides += len(expected["guide_sha256"])
        absent += sum(pin is None for pin in expected["guide_sha256"].values())
    if verified == 0:
        raise ValueError("no replay sources")
    print(f"Checked {verified} records and response sources, {3 * verified} reference hashes, "
          f"{guides} guide paths ({absent} absent at recording).")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError) as error:
        sys.exit(f"replay source check failed: {error}")
