#!/usr/bin/env python3
"""Black-box tests for custody_cli.py: drive it via subprocess, exactly as an
operator or another process would. No import of custody_cli internals except
for the AST structural check on --mission-path/--mission-id placement."""
from __future__ import annotations

import ast
import hashlib
import json
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CLI = ROOT / "custody_cli.py"

FAILURES: list[str] = []


def check(name: str, cond: bool) -> None:
    if not cond:
        FAILURES.append(name)
        print(f"FAIL {name}")
    else:
        print(f"ok   {name}")


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args], capture_output=True, text=True)


def open_cli(ws: Path, mission_id: str, instruction: str, actor: str = "agent:worker",
             steward: str = "agent:worker") -> subprocess.CompletedProcess:
    return run("open", "--workspace", str(ws), "--actor", actor,
               "--mission-id", mission_id, "--instruction", instruction,
               "--operator", "operator:example", "--steward", steward)


def test_open_approve_effect_status_roundtrip() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        r = open_cli(ws, "m-cli-open", "Ship the CLI.")
        check("open-exit-0", r.returncode == 0)

        r = run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        check("approve-exit-0", r.returncode == 0)

        r = run("effect", "--workspace", str(ws), "--actor", "agent:worker",
                 "--path", "notes/a.md", "--content", "hello",
                 "--request-id", "req-1")
        check("effect-exit-0", r.returncode == 0)
        check("effect-artifact-written",
              (ws / "notes" / "a.md").read_text(encoding="utf-8") == "hello")

        r = run("status", "--workspace", str(ws), "--actor", "agent:worker")
        check("status-exit-0", r.returncode == 0)
        st = json.loads(r.stdout)
        check("status-record-checkpoint", st["record"] == "checkpoint@1")
        check("status-revision-3", st["revision"] == 3)
        check("status-status-active", st["status"] == "active")


def test_resume_detects_drift_exit_3() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-drift", "Track drift.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "notes/a.md", "--content", "hello", "--request-id", "req-1")
        (ws / "notes" / "a.md").write_text("tampered", encoding="utf-8")

        r = run("resume", "--workspace", str(ws), "--actor", "agent:second")
        check("resume-exit-3", r.returncode == 3)
        check("resume-names-path", "notes/a.md" in r.stdout)

        r = run("status", "--workspace", str(ws), "--actor", "agent:worker")
        st = json.loads(r.stdout)
        check("resume-status-reopened", st["status"] == "reopened")
        check("resume-marker-present",
              "RECONCILIATION:notes/a.md" in st["state"]["unresolved_verdicts"])

        # reconcile the drift, then resume again: no drift, exit 0, empty stdout
        run("reconcile", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "notes/a.md", "--content", "hello", "--request-id", "req-2")
        r = run("resume", "--workspace", str(ws), "--actor", "agent:third")
        check("resume-clean-exit-0", r.returncode == 0)
        check("resume-clean-empty-stdout", r.stdout.strip() == "")


def test_retire_absent_artifact_via_cli() -> None:
    """A rename needs neither a placeholder file nor a lost-receipt claim."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", str(ws), "--actor", "agent:worker")
        open_cli(ws, "m-rename", "Move an obsolete module.")
        run("approve", *flags)
        run("effect", *flags, "--path", "src/old.py", "--content", "old",
            "--request-id", "req-old")
        (ws / "src/old.py").unlink()
        run("effect", *flags, "--path", "src/new.py", "--content", "new",
            "--request-id", "req-new")
        check("rename-resume-drift", run("resume", *flags).returncode == 3)
        retire = ("retire-artifact", *flags, "--path", "src/old.py")
        r = run(*retire, "--request-id", "req-new", "--reason", "moved")
        check("rename-mismatched-id-refused",
              r.returncode == 2 and "CustodyError" in r.stderr)
        reason = "Moved to src/new.py.\nSee the migration plan."
        (ws / "why.txt").write_text(reason, encoding="utf-8", newline="")
        r = run(*retire, "--request-id", "req-old", "--reason-file",
                str(ws / "why.txt"))
        check("rename-retirement-revision", r.returncode == 0 and r.stdout.strip() == "6")
        if r.returncode:
            print(r.stderr)
            return
        check("rename-no-file-restored", not (ws / "src/old.py").exists())
        r = run("resume", *flags)
        check("rename-resume-absent-clean",
              r.returncode == 0 and not r.stdout and "src/old.py" in r.stderr)
        r = run("status", *flags, "--brief")
        rows = json.loads(r.stdout)["artifact_retirements"]
        check("rename-reason-and-provenance", rows == [{
            "request_id": "req-old", "artifact_path": "src/old.py",
            "reason": reason, "actor": "agent:worker", "revision": 6}])
        r = run("audit", *flags)
        check("rename-audit-visible-and-stable",
              r.returncode == 0 and "req-old" in r.stderr
              and json.loads(r.stdout)["record"] == "continuity-report@1")
        old = ws / "src/old.py"
        old.write_bytes(b"old")
        check("rename-return-is-drift", run("resume", *flags).returncode == 3)
        old.unlink()
        r = run("resume", *flags)
        st = json.loads(run("status", *flags).stdout)
        check("rename-absence-restored",
              r.returncode == 0 and st["status"] == "active"
              and st["state"]["unresolved_verdicts"] == []
              and "retired path absent again" in st["state"]["notes"][-1])
        run("begin-verification", *flags)
        r = run("accept", "--workspace", str(ws), "--actor", "agent:reviewer",
                "--verdict", "PASS", "--acceptor", "agent:reviewer",
                "--tier", "declared-role-separation", "--reason", "Move checked.")
        check("rename-acceptance", r.returncode == 0)


def test_filename_resembling_sibling_discharge_is_drift() -> None:
    if sys.platform == "win32":
        return  # ':' is not portable in filenames
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", str(ws), "--actor", "agent:worker")
        rel = "SIBLING-DISCHARGED:x"
        open_cli(ws, "m-names", "Retire a legal POSIX filename.")
        run("approve", *flags)
        run("effect", *flags, "--path", rel, "--content", "old", "--request-id", "req")
        (ws / rel).unlink()
        check("filename-drift-exit-3", run("resume", *flags).returncode == 3)
        run("retire-artifact", *flags, "--path", rel, "--request-id", "req",
            "--reason", "Obsolete")
        (ws / rel).write_bytes(b"old")
        r = run("resume", *flags)
        check("filename-reappearance-exit-3", r.returncode == 3 and rel in r.stdout)


def test_accept_self_cert_refused_exit_2() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-selfcert", "Finish task.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("begin-verification", "--workspace", str(ws), "--actor", "agent:worker")

        r = run("accept", "--workspace", str(ws), "--actor", "agent:worker",
                 "--verdict", "PASS", "--acceptor", "agent:worker",
                 "--tier", "declared-role-separation", "--reason", "self says done")
        check("accept-self-cert-exit-2", r.returncode == 2)
        check("accept-self-cert-stderr-names-exception",
              "AcceptanceRefused" in r.stderr)

        # confirm the mission is still 'verifying', not silently completed
        r = run("status", "--workspace", str(ws), "--actor", "agent:worker")
        st = json.loads(r.stdout)
        check("accept-self-cert-no-completion", st["status"] == "verifying")


def test_effect_distinguishes_refusal_from_interruption() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", td, "--mission", "news")
        worker = (*flags, "--actor", "agent:worker")
        open_cli(ws, "news", "Prepare a bulletin.")
        run("approve", *worker)
        path = ws / "notice"
        path.write_text("original", encoding="utf-8")
        args = ("effect", *flags, "--path", "notice", "--content", "changed")
        for label, actor, key in (("key", "agent:worker", ""), ("actor", "", "one")):
            path.write_text("original", encoding="utf-8")
            r = run(*args, "--actor", actor, "--request-id", key)
            check("invalid-" + label + "-before-write",
                  r.returncode == 2 and not r.stdout and path.read_bytes() == b"original")
        # The store is readable but cannot create the receipts directory.
        receipt_dir = ws / "missions" / "news" / "receipts"
        receipt_dir.write_text("preserve", encoding="utf-8")
        r = run(*args, "--actor", "agent:worker", "--request-id", "two")
        check("unusable-receipt-directory-prevents-write",
              r.returncode == 2 and not r.stdout and "Traceback" not in r.stderr
              and "receipt" in r.stderr
              and path.read_bytes() == b"original" and receipt_dir.read_bytes() == b"preserve"
              and json.loads(run("status", *worker).stdout)["revision"] == 2)


def test_reviewed_io_failure_calls_for_inspection() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", td, "--mission", "news", "--actor", "reader")
        open_cli(ws, "news", "Write a bulletin.")
        run("approve", *flags)
        (ws / "edition").write_bytes(b"an existing file")
        failed = run("effect", *flags, "--path", "edition/notice", "--request-id", "morning",
                     "--content", "10am")
        check("effect-io-problem", failed.returncode == 2 and not failed.stdout
              and "Traceback" not in failed.stderr and "inspect" in failed.stderr
              and "edition/notice" in failed.stderr and "morning" in failed.stderr
              and (ws / "edition").read_bytes() == b"an existing file")
        run("begin-verification", *flags)
        (ws / "missions" / "news" / "verdicts").write_bytes(b"occupied")
        failed = run("accept", *flags, "--verdict", "INCONCLUSIVE", "--acceptor", "reader",
                     "--tier", "declared-role-separation", "--reason", "No bulletin.")
        check("decision-io-problem", failed.returncode == 2 and not failed.stdout
              and "Traceback" not in failed.stderr and "inspect" in failed.stderr
              and "checkpoint" in failed.stderr
              and json.loads(run("status", *flags).stdout)["revision"] == 3)


def test_reconcile_can_restore_only_an_absent_artifact() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", td, "--mission", "news", "--actor", "agent:worker")
        open_cli(ws, "news", "Restore the bulletin only while missing.")
        run("approve", *flags)
        run("effect", *flags, "--path", "notice", "--content", "news", "--request-id", "one")
        path = ws / "notice"
        path.unlink()
        run("resume", *flags)
        old = json.loads(run("verify", *flags).stdout)["latest_checkpoint_sha256"]
        run("note", *flags, "--text", "The story still belongs here.")
        pin = json.loads(run("verify", *flags).stdout)["latest_checkpoint_sha256"]
        act = ("reconcile", *flags, "--path", "notice", "--content", "news",
               "--request-id", "two", "--create-only", "--reviewed-checkpoint")
        stale = run(*act, old)
        check("reconcile-wrong-revision", stale.returncode == 2
              and "usage:" not in stale.stderr and not path.exists())
        path.write_text("reappeared", encoding="utf-8")
        occupied = run(*act, pin)
        check("reconcile-protect-returned-file",
              occupied.returncode == 2 and "exist" in occupied.stderr
              and path.read_bytes() == b"reappeared")
        path.unlink()
        fixed = run(*act, pin)
        check("reconcile-restoration", fixed.returncode == 0 and path.read_bytes() == b"news"
              and json.loads(run("status", *flags).stdout)["status"] == "active")


def test_create_only_on_a_reviewed_mission() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        args = ("--workspace", td, "--mission", "news", "--actor", "agent:worker")
        open_cli(ws, "news", "Create a local draft only in a new file.")
        run("approve", *args)
        old = json.loads(run("verify", *args).stdout)["latest_checkpoint_sha256"]
        run("note", *args, "--text", "Confirm which sessions to include.")
        new = json.loads(run("verify", *args).stdout)["latest_checkpoint_sha256"]
        action = ("effect", *args, "--path", "edition/first", "--content", "only",
                  "--create-only", "--reviewed-checkpoint")
        stale = run(*action, old, "--request-id", "old")
        check("stale-creation-held", stale.returncode == 2 and "checkpoint" in stale.stderr
              and "usage:" not in stale.stderr and not (ws / "edition").exists())
        made = run(*action, new, "--request-id", "first")
        path = ws / "edition" / "first"
        check("new-creation", made.returncode == 0 and path.read_bytes() == b"only"
              and json.loads(made.stdout)["before_sha256"] is None)
        now = json.loads(run("resume", *args, "--check").stdout)["checkpoint_sha256"]
        before = {p: p.read_bytes() for p in ws.rglob("*") if p.is_file()}
        other = run(*action, now, "--request-id", "retry")
        check("no-repeat-creation", other.returncode == 2 and "exist" in other.stderr
              and "usage:" not in other.stderr
              and before == {p: p.read_bytes() for p in ws.rglob("*") if p.is_file()})


def test_review_sees_the_grant_and_its_digest_together() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", td, "--mission", "book", "--actor", "operator:example")
        open_cli(ws, "book", "Check the book.")
        path = ws / "missions/book/checkpoints/r00000001.json"
        raw = path.read_bytes()
        plain = run("status", *flags)
        view = run("status", "--with-digest", *flags)
        check("plain-status-compatible", json.loads(plain.stdout) == json.loads(raw))
        check("review-in-one-read", view.returncode == 0
              and json.loads(view.stdout) == {"checkpoint": json.loads(raw),
                                              "checkpoint_sha256": hashlib.sha256(raw).hexdigest()}
              and path.read_bytes() == raw)
        check("no-partial-review", run("status", "--brief", "--with-digest",
                                       *flags).returncode == 2)
        if view.returncode:
            return
        first = json.loads(view.stdout)
        run("amend", *flags, "--text", "Only inspect the index.")
        stale = run("approve", *flags, "--reviewed-checkpoint", first["checkpoint_sha256"])
        again = json.loads(run("status", "--with-digest", *flags).stdout)
        check("inspect-new-terms-with-new-hash", stale.returncode == 2
              and again["checkpoint"]["status"] == "draft"
              and again["checkpoint"]["revision"] == 2
              and again["checkpoint_sha256"] != first["checkpoint_sha256"]
              and again["checkpoint"]["manifest"]["authority"]["amendments"][-1]["text"]
              == "Only inspect the index.")
        accepted = run("approve", *flags, "--reviewed-checkpoint", again["checkpoint_sha256"])
        check("approve-current-inspected-grant", accepted.returncode == 0
              and json.loads(run("status", *flags).stdout)["prev_checkpoint_sha256"]
              == again["checkpoint_sha256"])


def test_approve_the_reviewed_draft() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", td, "--mission", "book", "--actor", "operator:example")
        open_cli(ws, "book", "Check the book.")
        original = json.loads(run("verify", *flags).stdout)["latest_checkpoint_sha256"]
        run("amend", *flags, "--text", "Only inspect the first chapter.")
        draft = json.loads(run("status", *flags).stdout)
        inspect = run("resume", *flags, "--check")
        current = json.loads(inspect.stdout)["checkpoint_sha256"]
        check("draft-no-work-yet", inspect.returncode == 3 and current != original)
        action = ("approve", *flags, "--reviewed-checkpoint")
        for label, refs in [("old", [original]), ("missing", [""]),
                            ("repeat", [original, "--reviewed-checkpoint", current])]:
            attempt = run(*action, *refs)
            check("refused-draft-" + label, attempt.returncode == 2
                  and "checkpoint" in attempt.stderr and "usage:" not in attempt.stderr
                  and json.loads(run("status", *flags).stdout) == draft)
        approved = run(*action, current)
        active = json.loads(run("status", *flags).stdout)
        check("approval-follows-review", approved.returncode == 0 and active["status"] == "active"
              and active["prev_checkpoint_sha256"] == current and active["revision"] == 3)


def test_reviewed_checkpoint_survives_a_restart() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--workspace", td, "--mission", "book")
        worker = (*flags, "--actor", "agent:worker")
        reader = (*flags, "--actor", "reader")
        open_cli(ws, "book", "Check the book.")
        run("approve", *worker)
        run("effect", *worker, "--path", "outline", "--content", "Part I",
            "--request-id", "first")
        run("begin-verification", *worker)
        old = json.loads(run("resume", *reader, "--check").stdout)["checkpoint_sha256"]
        run("amend", *worker, "--text", "Check Part II as well.")
        new = json.loads(run("verify", *reader).stdout)["latest_checkpoint_sha256"]
        check("cli-different-reviews", old != new)
        accept = ("accept", *reader, "--acceptor", "reader", "--tier",
                  "declared-role-separation", "--verdict", "INCONCLUSIVE",
                  "--reason", "Need to locate Part II.", "--reviewed-checkpoint")
        before = {p: p.read_bytes() for p in ws.rglob("*") if p.is_file()}
        for label, refs in (("stale", (old,)), ("empty", ("",)),
                            ("duplicate", (old, "--reviewed-checkpoint", new))):
            attempt = run(*accept, *refs)
            check("cli-review-reject-" + label, attempt.returncode == 2
                  and "checkpoint" in attempt.stderr and "usage:" not in attempt.stderr
                  and not attempt.stdout
                  and {p: p.read_bytes() for p in ws.rglob("*") if p.is_file()} == before)
        fresh = run(*accept, new)
        tip = json.loads(run("status", *reader).stdout)
        check("cli-review-reconsidered", fresh.returncode == 0 and fresh.stdout.strip() == "6"
              and tip["prev_checkpoint_sha256"] == new and tip["status"] == "verifying"
              and tip["state"]["notes"][-1] == "INCONCLUSIVE: Need to locate Part II.")


def test_full_lifecycle_via_cli() -> None:
    """note/frontier/clear-fail/cancel wiring, exercised once each."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-full", "Exercise every subcommand.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("note", "--workspace", str(ws), "--actor", "agent:worker",
            "--text", "checking in")
        run("frontier", "--workspace", str(ws), "--actor", "agent:worker",
            "--text", "next: write the fix")

        r = run("status", "--workspace", str(ws), "--actor", "agent:worker")
        st = json.loads(r.stdout)
        check("full-notes-recorded", "checking in" in st["state"]["notes"])
        check("full-frontier-set", st["state"]["frontier"] == "next: write the fix")

        run("begin-verification", "--workspace", str(ws), "--actor", "agent:worker")

        # a verdict is recorded by its acceptor: the worker session naming a
        # different acceptor is refused
        r = run("accept", "--workspace", str(ws), "--actor", "agent:worker",
                 "--verdict", "FAIL", "--acceptor", "agent:acceptor",
                 "--tier", "declared-role-separation", "--reason", "missing case")
        check("full-fabricated-acceptor-exit-2", r.returncode == 2)
        check("full-fabricated-acceptor-refused", "AcceptanceRefused" in r.stderr)

        r = run("accept", "--workspace", str(ws), "--actor", "agent:acceptor",
                 "--verdict", "FAIL", "--acceptor", "agent:acceptor",
                 "--tier", "declared-role-separation", "--reason", "missing case")
        check("full-fail-exit-0", r.returncode == 0)

        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "notes/fix.md", "--content", "patched",
            "--request-id", "req-fix-1")
        r = run("clear-fail", "--workspace", str(ws), "--actor", "agent:worker",
                 "--match", "missing case", "--request-id", "req-fix-1")
        check("full-clear-fail-exit-0", r.returncode == 0)

        run("begin-verification", "--workspace", str(ws), "--actor", "agent:worker")
        r = run("accept", "--workspace", str(ws), "--actor", "agent:acceptor",
                 "--verdict", "PASS", "--acceptor", "agent:acceptor",
                 "--tier", "declared-role-separation", "--reason", "fix verified")
        check("full-accept-pass-exit-0", r.returncode == 0)

        # pathless discovery correctly excludes a completed mission: no
        # --mission-id escape hatch exists to reach it, by contract.
        r = run("status", "--workspace", str(ws), "--actor", "agent:worker")
        check("full-completed-mission-unreachable-status", r.returncode == 2)
        check("full-completed-mission-no-active-mission",
              "NoActiveMission" in r.stderr)

        r = run("cancel", "--workspace", str(ws), "--actor", "agent:worker",
                 "--reason", "already completed, should refuse")
        check("full-cancel-refused-exit-2", r.returncode == 2)


def test_content_file_read_failures_are_refusals() -> None:
    """`--content-file` naming a missing or non-UTF-8 file must be the
    documented exit-2 refusal, not a traceback and exit 1.

    `_read_text` (instruction/text/reason) was hardened for exactly this and
    `_read_content` (effect/reconcile bodies) was not, so an ordinary input
    error on the ONE flag an operator uses most was indistinguishable from an
    internal crash. Measured before the fix:
    `effect --content-file <missing>` -> FileNotFoundError traceback, rc 1."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-cfile", "Exercise content-file refusals.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")

        missing = ws / "nope.txt"
        r = run("effect", "--workspace", str(ws), "--actor", "agent:worker",
                "--path", "a.md", "--content-file", str(missing),
                "--request-id", "req-missing")
        check("content-file-missing-exit-2", r.returncode == 2)
        check("content-file-missing-no-traceback",
              "Traceback" not in r.stderr)
        check("content-file-missing-names-the-flag",
              "content" in r.stderr.casefold())

        # PowerShell's bare `Out-File` writes UTF-16LE; the same class the
        # instruction/text readers already refuse.
        utf16 = ws / "utf16.txt"
        # WITH the BOM: bare UTF-16LE ASCII is NUL-padded and decodes as valid
        # (garbage) UTF-8, so it would not exercise the decode refusal at all.
        # The BOM's leading 0xFF is invalid UTF-8 in any position -- the shape
        # PowerShell's `Out-File` actually writes.
        utf16.write_bytes("hello".encode("utf-16"))
        r = run("effect", "--workspace", str(ws), "--actor", "agent:worker",
                "--path", "b.md", "--content-file", str(utf16),
                "--request-id", "req-utf16")
        check("content-file-utf16-exit-2", r.returncode == 2)
        check("content-file-utf16-no-traceback", "Traceback" not in r.stderr)

        # ... and reconcile reads the same helper.
        r = run("reconcile", "--workspace", str(ws), "--actor", "agent:worker",
                "--path", "a.md", "--content-file", str(missing),
                "--request-id", "req-missing-2")
        check("reconcile-content-file-missing-exit-2", r.returncode == 2)
        check("reconcile-content-file-missing-no-traceback",
              "Traceback" not in r.stderr)


def test_continuity_warning_is_ascii_safe() -> None:
    """The unreconciled-continuity warning interpolates an artifact path
    straight into stderr, bypassing `_ascii_safe`.

    Every other path-bearing output in this CLI is escaped; this one was
    added later and was not. Measured before the fix: a break on
    `notes/r\u00e9sum\u00e9.md` put a raw non-ASCII byte on stderr, which is
    what the ASCII-only output contract exists to prevent (a console codepage
    that cannot encode it turns a warning into a UnicodeEncodeError)."""
    e_acute = "\u00e9"
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        rel = f"notes/r{e_acute}sum{e_acute}.md"
        open_cli(ws, "m-cli-cont", "Exercise continuity warning output.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", rel, "--content", "x", "--request-id", "cont-1")
        # An unreceipted write BETWEEN two receipted events is the break.
        (ws / "notes" / f"r{e_acute}sum{e_acute}.md").write_text(
            "y", encoding="utf-8")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", rel, "--content", "z", "--request-id", "cont-2")

        r = run("resume", "--workspace", str(ws), "--actor", "agent:worker")
        check("continuity-warning-present",
              "unreconciled continuity break" in r.stderr)
        check("continuity-warning-stderr-is-ascii", r.stderr.isascii())
        check("continuity-warning-escapes-non-ascii",
              "\\u00e9" in r.stderr)


def test_audit_report_kind_is_validatable() -> None:
    """`audit` labels its JSON `record: continuity-report@1`. A record label
    is a promise that the repository's own validator can read it -- and
    `validate_record` answered `unknown kind 'continuity-report@1'`, so the
    command's output was incompatible with the contract it claims membership
    in."""
    sys.path.insert(0, str(ROOT))
    from verify_mission_custody import validate_record  # noqa: E402

    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-audit", "Exercise audit record validity.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "a.md", "--content", "x", "--request-id", "aud-1")
        r = run("audit", "--workspace", str(ws), "--actor", "agent:worker")
        check("audit-exit-0-clean", r.returncode == 0)
        report = json.loads(r.stdout)
        check("audit-record-kind", report["record"] == "continuity-report@1")
        check("audit-report-validates", validate_record(report) == [])

        # A malformed report must still be REFUSED -- a validator that accepts
        # everything is not a validator (planted negative control).
        bad = dict(report)
        bad["continuity_breaks"] = "not-a-list"
        check("audit-report-negative-control", validate_record(bad) != [])


def test_audit_report_with_orphaned_receipt_validates() -> None:
    """`orphaned_retired_receipts()` supplies OBJECTS (request_id,
    receipt_path, note), but continuity-report@1's validator required a list
    of STRINGS -- so the report validated only while the orphan list was
    empty and was rejected precisely when an orphan was reported: the
    command's real output refused by the contract it claims membership in."""
    sys.path.insert(0, str(ROOT))
    from verify_mission_custody import validate_record  # noqa: E402

    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-orphan", "Exercise orphan report validity.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "a.md", "--content", "x", "--request-id", "orph-1")

        # An orphan is a receipt PRESENT for an id the chain RETIRED: lose
        # the file, acknowledge the loss (retires the id), restore the file.
        receipts = ws / "missions" / "m-cli-orphan" / "receipts"
        held = None
        for c in receipts.glob("*.json"):
            held = c.read_bytes()
            c.unlink()
        check("orphan-fixture-receipt-removed", held is not None)
        # acknowledge_receipt_loss is legal only from 'reopened': a
        # drift-detecting resume moves the mission there first.
        r = run("resume", "--workspace", str(ws), "--actor", "agent:second")
        check("orphan-fixture-resume-sees-the-loss", r.returncode == 3)
        r = run("acknowledge-loss", "--workspace", str(ws),
                "--actor", "agent:worker", "--request-id", "orph-1")
        check("orphan-fixture-loss-acknowledged", r.returncode == 0)
        import hashlib
        (receipts / (hashlib.sha256(b"orph-1").hexdigest() + ".json")
         ).write_bytes(held)

        # audit exits 3 when it has something to report -- the finding is
        # the fixture, not a failure of the command.
        r = run("audit", "--workspace", str(ws), "--actor", "agent:worker")
        check("orphan-audit-exit-3-reports-the-orphan", r.returncode == 3)
        report = json.loads(r.stdout)
        check("orphan-audit-lists-the-orphan",
              len(report["orphaned_retired_receipts"]) == 1)
        check("orphan-report-validates", validate_record(report) == [])

        # Negative control: the STRING shape the first validator demanded is
        # now the malformed input -- the check enforces the object shape,
        # it does not wave everything through.
        bad = dict(report)
        bad["orphaned_retired_receipts"] = ["orph-1"]
        check("orphan-report-negative-control", validate_record(bad) != [])


def test_cancel_requires_nonempty_reason() -> None:
    """A terminal cancellation must retain why the mission was abandoned.

    Empty argv text and whitespace-only reason files both refuse without
    appending a checkpoint, so the still-active mission remains recoverable.
    """
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        reason_file = Path(tmp) / "blank-reason.txt"
        reason_file.write_text(" \t\n", encoding="utf-8", newline="")
        open_cli(ws, "cancel-reason", "instruction")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        checkpoints = ws / "missions" / "cancel-reason" / "checkpoints"
        before = sorted(checkpoints.glob("*.json"))

        cases = (
            ("empty-argv", ("--reason", "")),
            ("whitespace-argv", ("--reason", " \t")),
            ("whitespace-file", ("--reason-file", str(reason_file))),
        )
        for name, reason_args in cases:
            r = run(
                "cancel",
                "--workspace",
                str(ws),
                "--actor",
                "agent:worker",
                *reason_args,
            )
            check(f"cancel-{name}-exit-2", r.returncode == 2)
            check(
                f"cancel-{name}-names-required-reason",
                "cancel reason required" in r.stderr,
            )
            check(f"cancel-{name}-no-traceback", "Traceback" not in r.stderr)
            check(
                f"cancel-{name}-no-checkpoint-write",
                sorted(checkpoints.glob("*.json")) == before,
            )
            status = json.loads(
                run(
                    "status",
                    "--workspace",
                    str(ws),
                    "--actor",
                    "agent:worker",
                ).stdout
            )
            check(
                f"cancel-{name}-mission-still-active",
                status["status"] == "active",
            )


# ---------------------------------------------------------------------------
# Blank-shaped cancel reasons (es#213)
#
# A cancelled mission is TERMINAL, and its reason is the only record of why it
# was abandoned. The first fix wrote `not reason.strip()`. `str.strip()` is
# Unicode-aware over `str.isspace()`, so it already refuses every Zs/Zl/Zp
# separator -- U+00A0 included. What it does NOT refuse is the classes that
# render blank but are not "space": zero-width and bidi format controls (Cf),
# C0/C1 controls (Cc), and blank-RENDERING letters and symbols (Lo/Mn/So).
# Measured against the pre-fix build, these rows failed as a set: 26 distinct
# code points over 35 cases (cancel via argv, cancel via --reason-file, and
# amend) exited 0 and sealed `cancelled: <invisible>` into the terminal
# checkpoint. Zero rows on the two whitespace axes failed -- `strip()` already
# covered those, which is why they stay here as regression pins rather than
# bug reproductions.
#
# The axis is the Unicode general category, not a hand-picked character list:
# the guard refuses a code point because of its CATEGORY, so one row proves the
# axis and the remaining rows are regression pins for code points a real shell,
# editor, or copy-paste actually emits.
#
# The `zero-advance-mark` block at the bottom is the SECOND pass. The first one
# closed Cc/Cf/Cn/Co/Cs/Zl/Zp/Zs with `isspace() or not isprintable()` and left
# the printable half to an 8-entry allow-list -- which is the shape whose blind
# spot is whatever its author did not enumerate. Measured on that build, 1961
# Mn/Me code points (Unicode 14.0.0) were still accepted, and 9 of them are
# pinned below as having actually sealed a terminal cancellation. Enumeration
# closed by category, not by adding 1961 more entries.
_BLANK_REASON_CASES = (
    # (axis, codepoint, label)
    ("ascii-whitespace", 0x0020, "SPACE"),
    ("ascii-whitespace", 0x0009, "TAB"),
    ("ascii-whitespace", 0x000A, "LINE FEED"),
    ("ascii-whitespace", 0x000D, "CARRIAGE RETURN"),
    ("ascii-whitespace", 0x000B, "VERTICAL TAB"),
    ("unicode-whitespace", 0x00A0, "NO-BREAK SPACE"),
    ("unicode-whitespace", 0x1680, "OGHAM SPACE MARK"),
    ("unicode-whitespace", 0x2007, "FIGURE SPACE"),
    ("unicode-whitespace", 0x202F, "NARROW NO-BREAK SPACE"),
    ("unicode-whitespace", 0x205F, "MEDIUM MATHEMATICAL SPACE"),
    ("unicode-whitespace", 0x3000, "IDEOGRAPHIC SPACE"),
    ("unicode-whitespace", 0x2028, "LINE SEPARATOR"),
    ("unicode-whitespace", 0x2029, "PARAGRAPH SEPARATOR"),
    ("unicode-whitespace", 0x0085, "NEXT LINE"),
    ("zero-width", 0x200B, "ZERO WIDTH SPACE"),
    ("zero-width", 0x200C, "ZERO WIDTH NON-JOINER"),
    ("zero-width", 0x200D, "ZERO WIDTH JOINER"),
    ("zero-width", 0x2060, "WORD JOINER"),
    ("zero-width", 0xFEFF, "ZERO WIDTH NO-BREAK SPACE (BOM)"),
    ("zero-width", 0x00AD, "SOFT HYPHEN"),
    ("zero-width", 0x180E, "MONGOLIAN VOWEL SEPARATOR"),
    ("zero-width", 0xE0020, "TAG SPACE"),
    ("rtl-and-bidi", 0x200E, "LEFT-TO-RIGHT MARK"),
    ("rtl-and-bidi", 0x200F, "RIGHT-TO-LEFT MARK"),
    ("rtl-and-bidi", 0x202A, "LEFT-TO-RIGHT EMBEDDING"),
    ("rtl-and-bidi", 0x202E, "RIGHT-TO-LEFT OVERRIDE"),
    ("rtl-and-bidi", 0x2066, "LEFT-TO-RIGHT ISOLATE"),
    ("rtl-and-bidi", 0x2069, "POP DIRECTIONAL ISOLATE"),
    ("control", 0x0001, "START OF HEADING"),
    ("control", 0x0007, "BELL"),
    ("control", 0x001B, "ESCAPE"),
    ("control", 0x007F, "DELETE"),
    ("blank-glyph", 0x3164, "HANGUL FILLER"),
    ("blank-glyph", 0x115F, "HANGUL CHOSEONG FILLER"),
    ("blank-glyph", 0x1160, "HANGUL JUNGSEONG FILLER"),
    ("blank-glyph", 0xFFA0, "HALFWIDTH HANGUL FILLER"),
    ("blank-glyph", 0x2800, "BRAILLE PATTERN BLANK"),
    ("blank-glyph", 0x1D159, "MUSICAL SYMBOL NULL NOTEHEAD"),
    # Zero-advance marks (Mn/Me) -- the axis the first pass at this class left
    # open. An Mn/Me code point is PRINTABLE and is not `isspace()`, so neither
    # half of `isspace() or not isprintable()` reaches it, and the 8-entry
    # blank-glyph allow-list reached 2 of the 1961 Mn/Me code points assigned
    # in Unicode 14.0.0. A mark is nonspacing BY DEFINITION -- zero advance
    # width, composed onto a preceding base -- so a string that is nothing but
    # marks has no base to compose onto and renders as nothing (or a
    # dotted-circle artifact). Measured against the build that shipped the
    # category predicate alone, every row below exited 0 and sealed
    # `cancelled: <invisible>` into the terminal checkpoint.
    ("zero-advance-mark", 0x034F, "COMBINING GRAPHEME JOINER"),
    ("zero-advance-mark", 0xFE0F, "VARIATION SELECTOR-16"),
    ("zero-advance-mark", 0xFE00, "VARIATION SELECTOR-1"),
    ("zero-advance-mark", 0xE0100, "VARIATION SELECTOR-17"),
    ("zero-advance-mark", 0x180B, "MONGOLIAN FREE VARIATION SELECTOR ONE"),
    ("zero-advance-mark", 0x16FE4, "KHITAN SMALL SCRIPT FILLER"),
    ("zero-advance-mark", 0x0301, "COMBINING ACUTE ACCENT"),
    ("zero-advance-mark", 0x05B0, "HEBREW POINT SHEVA"),
    ("zero-advance-mark", 0x20DD, "COMBINING ENCLOSING CIRCLE"),
    # Moved down from `blank-glyph`: these two are Mn, so the Mn/Me clause is
    # what refuses them now. Leaving them labelled as allow-list entries would
    # misreport which half of the guard is load-bearing for them -- and they
    # were removed from the allow-list for exactly that reason.
    ("zero-advance-mark", 0x17B4, "KHMER VOWEL INHERENT AQ"),
    ("zero-advance-mark", 0x17B5, "KHMER VOWEL INHERENT AA"),
)

# The guard tests the WHOLE string, so a RUN of blank-shaped characters drawn
# from DIFFERENT axes has to refuse as well. A per-character predicate that had
# only ever been shown single-character rows could pass every row above and
# still admit a mixed run -- which is what a real paste produces, since an
# operator's "invisible" text is rarely one code point repeated.
# Written as \u escapes on purpose: a source file that carries the invisible
# characters literally cannot be reviewed, which is the same unreadability the
# guard exists to refuse.
_BLANK_REASON_RUNS = (
    ("all-marks", "\u0301\u0302\u0303"),
    ("mixed-axes", "\u200b\u0301\u00a0"),
    ("mark-after-space", " \u034f"),
    ("variation-selector-run", "\ufe0f\ufe0f\ufe0f"),
    ("mark-then-format-control", "\u05b0\u200e"),
)

# The fix's OWN failure mode is over-rejection. Refusing a reason the operator
# is entitled to give wedges a mission that can then never be cancelled -- a
# worse outcome than the blank reason it was meant to stop. Every row here MUST
# be accepted. The load-bearing ones are the tail: a reason that CONTAINS a
# zero-width, bidi, or combining code point alongside real text is substantive,
# and a guard written as "refuse if ANY character is Cf/Mn" would ship exactly
# the defect this one fixes, pointed the other way. The variation-selector and
# niqqud rows are the pins for the Mn/Me clause specifically -- ordinary
# well-formed text in several living scripts carries a nonspacing mark, and
# emoji presentation is a base symbol plus U+FE0F.
_SUBSTANTIVE_REASON_CASES = (
    ("ascii", "superseded by es#214"),
    ("single-punctuation", "."),
    ("single-digit", "0"),
    ("cjk", "\u4efb\u52a1\u5df2\u53d6\u6d88"),
    ("arabic-rtl", "\u062a\u0645 \u0627\u0644\u0625\u0644\u063a\u0627\u0621"),
    ("hebrew-rtl", "\u05d1\u05d5\u05d8\u05dc"),
    ("cyrillic", "\u043e\u0442\u043c\u0435\u043d\u0435\u043d\u043e"),
    ("devanagari", "\u0930\u0926\u094d\u0926"),
    ("emoji", "\U0001f525"),
    ("emoji-zwj-sequence", "\U0001f468\u200d\U0001f469\u200d\U0001f467"),
    ("combining-mark", "annul\u0065\u0301"),
    ("real-text-padded-with-nbsp", "\u00a0superseded by es#214\u00a0"),
    ("real-text-containing-zwsp", "superseded\u200bby es#214"),
    ("real-text-containing-rlm", "closed\u200f by operator"),
    ("real-text-containing-cgj", "supersed\u034fed by es#214"),
    ("emoji-with-variation-selector", "\u2764\ufe0f"),
    ("cjk-with-variation-selector", "\u845b\ufe00"),
    ("hebrew-with-niqqud", "\u05d1\u05b0\u05d5\u05d8\u05dc"),
    ("thai-with-vowel-mark", "\u0e22\u0e01\u0e40\u0e25\u0e34\u0e01"),
)


def _cancel_with(ws_root: Path, mission_id: str, reason_args: tuple) -> tuple:
    """open -> cancel a fresh mission, returning (result, checkpoint dir)."""
    ws = ws_root / mission_id
    ws.mkdir(parents=True)
    open_cli(ws, mission_id, "instruction")
    r = run("cancel", "--workspace", str(ws), "--actor", "agent:worker",
            *reason_args)
    return r, ws / "missions" / mission_id / "checkpoints"


def test_cancel_refuses_every_blank_shaped_reason() -> None:
    """A reason made only of non-rendering code points is not a reason.

    Refusal must be total across the category axes, not a strip() of the
    subset Python happens to call whitespace. Each case proves exit 2, an
    ASCII-only diagnosis naming the code point, no traceback, no checkpoint
    appended, and a mission left cancellable.
    """
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for i, (axis, cp, label) in enumerate(_BLANK_REASON_CASES):
            mid = "blank-%02d" % i
            r, checkpoints = _cancel_with(root, mid, ("--reason", chr(cp)))
            tag = "%s-U+%04X" % (axis, cp)
            check("cancel-blank-%s-exit-2" % tag, r.returncode == 2)
            check("cancel-blank-%s-names-required-reason" % tag,
                  "cancel reason required" in r.stderr)
            check("cancel-blank-%s-no-traceback" % tag,
                  "Traceback" not in r.stderr)
            # The diagnosis must be actionable AND ascii-safe: name the
            # offending code point as U+XXXX, never echo the invisible glyph.
            check("cancel-blank-%s-names-codepoint" % tag,
                  ("U+%04X" % cp) in r.stderr)
            check("cancel-blank-%s-stderr-is-ascii" % tag,
                  all(ord(c) < 128 for c in r.stderr))
            check("cancel-blank-%s-no-checkpoint-write" % tag,
                  len(sorted(checkpoints.glob("*.json"))) == 1)
            # Read the durable record, not `status`: `status` REFUSES on a
            # cancelled mission ("no active mission"), so asking it would turn
            # a successful bypass into a crash instead of a clean assertion.
            latest = sorted(checkpoints.glob("*.json"))[-1]
            record = json.loads(latest.read_text(encoding="utf-8"))
            check("cancel-blank-%s-mission-not-cancelled" % tag,
                  record["status"] != "cancelled")


def test_cancel_refuses_blank_shaped_runs() -> None:
    """The predicate is per-character but the verdict is on the WHOLE string.

    Every row above is one code point repeated, which a guard could pass by
    special-casing single characters. These rows mix axes -- mark plus space,
    mark plus zero-width, mark plus bidi -- because that is what a real paste
    of "invisible" text actually contains.
    """
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for i, (label, reason) in enumerate(_BLANK_REASON_RUNS):
            mid = "blankrun-%02d" % i
            r, checkpoints = _cancel_with(root, mid, ("--reason", reason))
            check("cancel-blankrun-%s-exit-2" % label, r.returncode == 2)
            check("cancel-blankrun-%s-names-required-reason" % label,
                  "cancel reason required" in r.stderr)
            check("cancel-blankrun-%s-no-traceback" % label,
                  "Traceback" not in r.stderr)
            check("cancel-blankrun-%s-stderr-is-ascii" % label,
                  all(ord(c) < 128 for c in r.stderr))
            check("cancel-blankrun-%s-no-checkpoint-write" % label,
                  len(sorted(checkpoints.glob("*.json"))) == 1)
            latest = sorted(checkpoints.glob("*.json"))[-1]
            record = json.loads(latest.read_text(encoding="utf-8"))
            check("cancel-blankrun-%s-mission-not-cancelled" % label,
                  record["status"] != "cancelled")


def test_cancel_refuses_blank_shaped_reason_files() -> None:
    """The --reason-file vector reaches code points argv cannot carry.

    Windows CreateProcess rejects an embedded NUL outright, so U+0000 is only
    reachable through a file. Each payload is DOUBLED because `_read_text`
    decodes utf-8-sig and strips ONE leading BOM -- a lone U+FEFF file would
    decode to "" and be caught by the empty check, proving the stripper rather
    than the survivor.
    """
    file_cases = (
        ("control", 0x0000, "NUL"),
        ("control", 0x007F, "DELETE"),
        ("zero-width", 0xFEFF, "ZERO WIDTH NO-BREAK SPACE (BOM)"),
        ("zero-width", 0x200B, "ZERO WIDTH SPACE"),
        ("rtl-and-bidi", 0x202E, "RIGHT-TO-LEFT OVERRIDE"),
        ("blank-glyph", 0x3164, "HANGUL FILLER"),
        ("unicode-whitespace", 0x00A0, "NO-BREAK SPACE"),
        ("zero-advance-mark", 0xFE0F, "VARIATION SELECTOR-16"),
        ("zero-advance-mark", 0x034F, "COMBINING GRAPHEME JOINER"),
    )
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for i, (axis, cp, label) in enumerate(file_cases):
            rf = root / ("reason-%02d.txt" % i)
            with open(rf, "w", encoding="utf-8", newline="") as handle:
                handle.write(chr(cp) * 2)
            mid = "blankfile-%02d" % i
            r, checkpoints = _cancel_with(root, mid, ("--reason-file", str(rf)))
            tag = "%s-U+%04X" % (axis, cp)
            check("cancel-blankfile-%s-exit-2" % tag, r.returncode == 2)
            check("cancel-blankfile-%s-names-required-reason" % tag,
                  "cancel reason required" in r.stderr)
            check("cancel-blankfile-%s-no-traceback" % tag,
                  "Traceback" not in r.stderr)
            check("cancel-blankfile-%s-no-checkpoint-write" % tag,
                  len(sorted(checkpoints.glob("*.json"))) == 1)


def test_cancel_accepts_substantive_reasons() -> None:
    """Over-rejection is this guard's own failure mode -- pin it.

    A refused-but-legitimate reason leaves a mission no one can cancel. Every
    row must reach the terminal state AND land its reason verbatim in the
    checkpoint note, including the rows whose text merely CONTAINS an
    invisible code point.
    """
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for i, (label, reason) in enumerate(_SUBSTANTIVE_REASON_CASES):
            mid = "subst-%02d" % i
            r, checkpoints = _cancel_with(root, mid, ("--reason", reason))
            check("cancel-substantive-%s-exit-0" % label, r.returncode == 0)
            latest = sorted(checkpoints.glob("*.json"))[-1]
            record = json.loads(latest.read_text(encoding="utf-8"))
            check("cancel-substantive-%s-status-cancelled" % label,
                  record["status"] == "cancelled")
            check("cancel-substantive-%s-reason-recorded-verbatim" % label,
                  ("cancelled: " + reason) in record["state"]["notes"])


# es#228: the four required-text fields the blank-text class was NEVER closed
# on. es#213/es#241 guarded `cancel --reason`, `amend --text` and
# `authorize-sibling --text`; these four kept `accept --reason` able to seal a
# mission COMPLETED with an acceptance reason no reader can recover, and
# `open --instruction` able to anchor a whole mission to nothing.
#
# One row per category axis, the same axes the cancel table proves in full --
# the per-code-point table lives there, which is where the class was found.
_REQUIRED_TEXT_AXES = (
    ("ascii-whitespace", 0x0020),
    ("unicode-whitespace", 0x00A0),
    ("zero-width", 0x200B),
    ("rtl-and-bidi", 0x202E),
    ("control", 0x0007),
    ("blank-glyph", 0x3164),
    ("zero-advance-mark", 0xFE0F),
)


def _blank_field_probe(ws: Path, field: str, text: str) -> tuple:
    """Drive ONE required-text field with `text`, from a fresh workspace.

    Returns (result, checkpoints dir). Every field is reached through the
    transition that actually needs it, so a refusal is measured where an
    operator would meet it.
    """
    mission_id = "req-" + field
    checkpoints = ws / "missions" / mission_id / "checkpoints"
    if field == "instruction":
        return run("open", "--workspace", str(ws), "--actor", "agent:worker",
                   "--mission-id", mission_id, "--instruction", text,
                   "--operator", "operator:example",
                   "--steward", "agent:worker"), checkpoints
    open_cli(ws, mission_id, "anchor the mission")
    run("approve", "--workspace", str(ws), "--actor", "agent:worker")
    if field == "note":
        return run("note", "--workspace", str(ws), "--actor", "agent:worker",
                   "--text", text), checkpoints
    if field == "frontier":
        return run("frontier", "--workspace", str(ws),
                   "--actor", "agent:worker", "--text", text), checkpoints
    run("begin-verification", "--workspace", str(ws), "--actor", "agent:worker")
    return run("accept", "--workspace", str(ws), "--actor", "agent:acceptor",
               "--verdict", "PASS", "--acceptor", "agent:acceptor",
               "--tier", "declared-role-separation",
               "--reason", text), checkpoints


# field -> (label the refusal must name, checkpoints present before the call)
_REQUIRED_TEXT_FIELDS = (
    ("instruction", "instruction required", 0),
    ("note", "note text required", 2),
    ("frontier", "frontier text required", 2),
    ("accept", "verdict reason required", 3),
)


def test_every_required_text_field_refuses_a_blank_shaped_value() -> None:
    """es#228: the blank-text class was closed on three call sites, not seven.

    Measured before this fix, one U+200B per field: `open --instruction`,
    `note --text`, `frontier --text` and `accept --reason` all exited 0.
    `accept` is the sharp one -- it sealed the mission COMPLETED with
    `PASS: <ZWSP>`, an acceptance reason no reader could ever recover, which
    is the defect es#213 fixed on the cancel path landing on the transition
    that matters more. `open --instruction` is next: the instruction is what
    the whole mission is anchored to.

    Each row proves exit 2, a diagnosis naming the field, no traceback, and
    no checkpoint appended -- a refused transition writes nothing.
    """
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for field, names, before in _REQUIRED_TEXT_FIELDS:
            for i, (axis, cp) in enumerate(_REQUIRED_TEXT_AXES):
                ws = root / ("%s-%02d" % (field, i))
                ws.mkdir(parents=True)
                r, checkpoints = _blank_field_probe(ws, field, chr(cp))
                tag = "%s-%s-U+%04X" % (field, axis, cp)
                check("required-text-blank-%s-exit-2" % tag,
                      r.returncode == 2)
                check("required-text-blank-%s-names-the-field" % tag,
                      names in r.stderr)
                check("required-text-blank-%s-names-codepoint" % tag,
                      ("U+%04X" % cp) in r.stderr)
                check("required-text-blank-%s-no-traceback" % tag,
                      "Traceback" not in r.stderr)
                check("required-text-blank-%s-stderr-is-ascii" % tag,
                      r.stderr.isascii())
                check("required-text-blank-%s-no-checkpoint-write" % tag,
                      len(sorted(checkpoints.glob("*.json"))
                          if checkpoints.is_dir() else []) == before)


def _latest_checkpoint(ws: Path, mission_id: str) -> dict:
    """The tail checkpoint, read off disk.

    Deliberately not `status`: a COMPLETED mission is no longer active, so
    the unbound `status` verb refuses it -- and the post-state this pin has
    to read is exactly the completed one.
    """
    paths = sorted((ws / "missions" / mission_id / "checkpoints").glob("*.json"))
    return json.loads(paths[-1].read_text(encoding="utf-8"))


def test_blank_accept_reason_cannot_seal_a_mission_completed() -> None:
    """The post-state es#228 named, pinned on its own.

    Exit 2 is not the whole claim: the sharp case is that the mission stays
    OPEN and can still be accepted with a reason a reader can recover. A
    refusal that nonetheless completed the mission would satisfy every check
    above and leave the defect intact.
    """
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir(parents=True)
        open_cli(ws, "seal", "anchor the mission")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("begin-verification", "--workspace", str(ws),
            "--actor", "agent:worker")
        blank = run("accept", "--workspace", str(ws),
                    "--actor", "agent:acceptor", "--verdict", "PASS",
                    "--acceptor", "agent:acceptor",
                    "--tier", "declared-role-separation", "--reason", "\u200b")
        check("blank-accept-refused", blank.returncode == 2)
        check("blank-accept-left-the-mission-verifying",
              _latest_checkpoint(ws, "seal")["status"] == "verifying")
        verdicts = ws / "missions" / "seal" / "verdicts"
        check("blank-accept-minted-no-verdict-record",
              not verdicts.is_dir() or not list(verdicts.glob("*.json")))

        # The transition is refused, not WEDGED: the acceptor can still close
        # the mission with a reason a reader can recover.
        good = run("accept", "--workspace", str(ws),
                   "--actor", "agent:acceptor", "--verdict", "PASS",
                   "--acceptor", "agent:acceptor",
                   "--tier", "declared-role-separation",
                   "--reason", "reviewed end-to-end; receipts match")
        check("substantive-accept-still-completes", good.returncode == 0)
        check("substantive-accept-seals-completed",
              _latest_checkpoint(ws, "seal")["status"] == "completed")


def test_required_text_fields_accept_substantive_values() -> None:
    """Over-rejection is this guard's OWN failure mode -- pin it per field.

    A refused-but-legitimate value does not merely annoy: a mission whose
    instruction is refused never opens, and one whose acceptance reason is
    refused can never be closed. The load-bearing rows are the tail, where
    real text merely CONTAINS a zero-width, bidi or combining code point --
    a guard written as "refuse if ANY character is Cf/Mn" would ship this
    very defect pointed the other way.
    """
    accepted = (
        ("ascii", "ship the CLI"),
        ("single-punctuation", "."),
        ("cjk", "\u4efb\u52a1\u5df2\u5b8c\u6210"),
        ("hebrew-with-niqqud", "\u05d1\u05b0\u05d5\u05d8\u05dc"),
        ("emoji-with-variation-selector", "done \u2764\ufe0f"),
        ("contains-zwsp", "done\u200bend-to-end"),
        ("contains-rlm", "closed\u200f by operator"),
        ("padded-with-nbsp", "\u00a0done end-to-end\u00a0"),
    )
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for field, _names, _before in _REQUIRED_TEXT_FIELDS:
            for i, (label, text) in enumerate(accepted):
                ws = root / ("ok-%s-%02d" % (field, i))
                ws.mkdir(parents=True)
                r, _ = _blank_field_probe(ws, field, text)
                check("required-text-substantive-%s-%s-exit-0"
                      % (field, label), r.returncode == 0)


def test_amend_refuses_blank_shaped_text() -> None:
    """`amend --text` carries the same guard idiom, so it carries the same hole.

    The amendment text is the operator's VERBATIM grant -- the one string in
    the contract whose exactness is the point. One row per axis; the full
    per-code-point table lives on cancel, which is where the class was found.
    """
    axis_probe = (
        ("ascii-whitespace", 0x0020),
        ("unicode-whitespace", 0x00A0),
        ("zero-width", 0x200B),
        ("rtl-and-bidi", 0x202E),
        ("control", 0x0007),
        ("blank-glyph", 0x3164),
        ("zero-advance-mark", 0xFE0F),
    )
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for i, (axis, cp) in enumerate(axis_probe):
            ws = root / ("amend-%02d" % i)
            ws.mkdir(parents=True)
            open_cli(ws, "amend-%02d" % i, "instruction")
            r = run("amend", "--workspace", str(ws), "--actor", "agent:worker",
                    "--text", chr(cp))
            tag = "%s-U+%04X" % (axis, cp)
            check("amend-blank-%s-exit-2" % tag, r.returncode == 2)
            check("amend-blank-%s-names-required-text" % tag,
                  "amendment text required" in r.stderr)
            check("amend-blank-%s-no-traceback" % tag,
                  "Traceback" not in r.stderr)
        # positive control: a real grant, one that merely contains a ZWSP, and
        # one that merely contains a nonspacing mark -- the over-rejection
        # direction has to be pinned on this call path too, not only on cancel.
        for label, text in (("plain", "operator grants scope: docs/"),
                            ("contains-mark", "grant scope: docs/ \u2764\ufe0f"),
                            ("contains-zwsp", "grant\u200bscope: docs/")):
            ws = root / ("amend-ok-" + label)
            ws.mkdir(parents=True)
            open_cli(ws, "amend-ok-" + label, "instruction")
            r = run("amend", "--workspace", str(ws), "--actor", "agent:worker",
                    "--text", text)
            check("amend-substantive-%s-exit-0" % label, r.returncode == 0)


def test_display_safe_drift_and_error_output() -> None:
    """Non-ASCII content in a drifted relpath or a CustodyError message must
    render with JSON-style ASCII escapes on stdout/stderr -- never a raw
    non-ASCII byte, and never a crash regardless of the console codepage.
    Covers both raw-str print sites: the `resume` drift list and the top-level
    CustodyError handler."""
    # Built via a \uXXXX escape (not a literal character) so this source
    # file itself stays pure ASCII (isascii() true).
    e_acute = "\u00e9"  # 'e' with acute accent, U+00E9
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-ascii", "Exercise ASCII-safe output.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")

        non_ascii_path = f"notes/r{e_acute}sum{e_acute}.md"
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", non_ascii_path, "--content", "hello",
            "--request-id", "req-ascii-1")
        (ws / "notes" / f"r{e_acute}sum{e_acute}.md").write_text(
            "tampered", encoding="utf-8")

        r = run("resume", "--workspace", str(ws), "--actor", "agent:second")
        check("resume-ascii-exit-3", r.returncode == 3)
        check("resume-ascii-stdout-is-ascii", r.stdout.isascii())
        check("resume-ascii-stdout-escapes-non-ascii", "\\u00e9" in r.stdout)

        # Drive the mission to 'reopened' via a legitimate (non-self-cert)
        # FAIL verdict, then trigger a CustodyError whose message embeds a
        # non-ASCII value supplied verbatim by the operator: clear-fail's
        # "no FAIL marker matching {fragment!r}" with a non-matching,
        # non-ASCII --match fragment.
        run("reconcile", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", non_ascii_path, "--content", "hello",
            "--request-id", "req-ascii-2")
        run("begin-verification", "--workspace", str(ws), "--actor", "agent:worker")
        run("accept", "--workspace", str(ws), "--actor", "agent:acceptor",
            "--verdict", "FAIL", "--acceptor", "agent:acceptor",
            "--tier", "declared-role-separation", "--reason", "needs review")

        r = run("clear-fail", "--workspace", str(ws), "--actor", "agent:worker",
                 "--match", f"caf{e_acute}-does-not-match",
                 "--request-id", "req-ascii-2")
        check("clear-fail-ascii-exit-2", r.returncode == 2)
        check("clear-fail-ascii-stderr-is-ascii", r.stderr.isascii())
        check("clear-fail-ascii-stderr-names-exception", "CustodyError" in r.stderr)
        check("clear-fail-ascii-stderr-escapes-non-ascii", "\\u00e9" in r.stderr)


def test_control_characters_are_escaped_on_every_display_surface() -> None:
    """A declaration may contain ASCII controls, but no trusted display may
    execute them or let them forge a second envelope row (es#158).  Exercise
    the resume envelope, the brief JSON status, and a top-level refusal."""
    hostile = "line one\n  stop_if: FORGED\r\t\x1b[2J"
    escaped = "line one\\n  stop_if: FORGED\\r\\t\\u001b[2J"

    with tempfile.TemporaryDirectory() as td:
        ws = Path(td) / "mission"
        r = run(
            "open", "--workspace", str(ws), "--actor", "agent:worker",
            "--mission-id", "m-control-display", "--instruction", "show it",
            "--operator", "operator:example", "--steward", "agent:worker",
            "--scope-in", hostile, "--stop-if", "real stop rule")
        check("control-display-open-exit-0", r.returncode == 0)
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")

        brief = run("status", "--workspace", str(ws),
                    "--actor", "agent:worker", "--brief")
        check("control-display-brief-exit-0", brief.returncode == 0)
        check("control-display-brief-escapes-value", escaped in brief.stdout)
        check("control-display-brief-no-raw-esc", "\x1b" not in brief.stdout)
        check("control-display-brief-no-raw-cr", "\r" not in brief.stdout)
        check("control-display-brief-no-raw-tab", "\t" not in brief.stdout)
        brief_json = json.loads(brief.stdout)
        check("control-display-brief-preserves-value",
              brief_json["envelope_advisory"]["scope_in"] == [hostile])

        resumed = run("resume", "--workspace", str(ws),
                      "--actor", "agent:second")
        check("control-display-resume-exit-0", resumed.returncode == 0)
        check("control-display-resume-escapes-value", escaped in resumed.stderr)
        check("control-display-resume-no-forged-row",
              "\n  stop_if: FORGED" not in resumed.stderr)
        check("control-display-resume-no-raw-esc", "\x1b" not in resumed.stderr)
        check("control-display-resume-no-raw-cr", "\r" not in resumed.stderr)
        check("control-display-resume-no-raw-tab", "\t" not in resumed.stderr)

        missing = Path(td) / "missing\nFORGED\r\t\x1b[2J"
        refused = run("status", "--workspace", str(missing),
                      "--actor", "agent:reader")
        check("control-display-refusal-exit-2", refused.returncode == 2)
        check("control-display-refusal-escapes-value",
              "missing\\nFORGED\\r\\t\\u001b[2J" in refused.stderr)
        check("control-display-refusal-no-raw-esc", "\x1b" not in refused.stderr)
        check("control-display-refusal-no-raw-cr", "\r" not in refused.stderr)
        check("control-display-refusal-no-raw-tab", "\t" not in refused.stderr)


def test_legacy_continuity_paths_are_escaped_on_resume() -> None:
    """Historical receipts can predate the artifact-path ingestion guard.

    Recast a valid two-effect mission into that legacy on-disk shape, preserving
    its checkpoint hash chain, and prove the continuity summary cannot execute
    controls or forge a second stderr row.  This exercises the supported
    historical-reader path rather than weakening today's writer guard.
    """
    hostile = "legacy\nFORGED\r\t\x1b[2J.txt"
    escaped = "legacy\\nFORGED\\r\\t\\u001b[2J.txt"
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-legacy-continuity", "Read legacy custody.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "safe.txt", "--content", "v1", "--request-id", "r1")
        (ws / "safe.txt").write_text("tampered", encoding="utf-8")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "safe.txt", "--content", "tampered",
            "--request-id", "r2")

        mission_dir = ws / "missions" / "m-legacy-continuity"
        for receipt_path in sorted((mission_dir / "receipts").glob("*.json")):
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            receipt["artifact_path"] = hostile
            receipt_path.write_text(
                json.dumps(receipt, indent=1, sort_keys=True) + "\n",
                encoding="utf-8")

        previous_sha = None
        for checkpoint_path in sorted(
                (mission_dir / "checkpoints").glob("r????????.json")):
            checkpoint = json.loads(
                checkpoint_path.read_text(encoding="utf-8"))
            checkpoint["prev_checkpoint_sha256"] = previous_sha
            checkpoint["state"]["notes"] = [
                f"effect: {hostile}" if note == "effect: safe.txt" else note
                for note in checkpoint["state"]["notes"]
            ]
            data = (json.dumps(checkpoint, indent=1, sort_keys=True) + "\n")
            # newline="" or Windows translates the LF this string carries into
            # CRLF ON DISK, while the chain below hashes the untranslated bytes.
            # sha256_file() reads what is on disk, so every rebuilt link would be
            # wrong and the mission unreadable -- green on Linux CI, red here.
            checkpoint_path.write_text(data, encoding="utf-8", newline="")
            previous_sha = hashlib.sha256(data.encode("utf-8")).hexdigest()

        resumed = run("resume", "--workspace", str(ws),
                      "--actor", "agent:second")
        check("legacy-continuity-resume-exit-3", resumed.returncode == 3)
        check("legacy-continuity-summary-escapes-path",
              escaped in resumed.stderr)
        check("legacy-continuity-summary-no-raw-esc",
              "\x1b" not in resumed.stderr)
        check("legacy-continuity-summary-no-raw-cr",
              "\r" not in resumed.stderr)
        check("legacy-continuity-summary-no-raw-tab",
              "\t" not in resumed.stderr)
        check("legacy-continuity-summary-no-forged-row",
              "\nFORGED" not in resumed.stderr)


def test_refusal_preserves_scope_ack_recipe() -> None:
    """The control-character fix must not re-escape the trusted JSON token
    that record_verdict deliberately prints for byte-exact acknowledgement.
    The displayed token remains both visible and accepted verbatim."""
    path = "secrets/name with space.txt"
    token = json.dumps(path)
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        run("open", "--mission-id", "m-recipe", "--instruction", "w",
            "--operator", "op", "--steward", "agent:worker",
            "--actor", "agent:worker", "--scope-out", "secrets/**",
            "--workspace", str(ws))
        run("approve", "--actor", "agent:worker", "--workspace", str(ws))
        run("effect", "--path", path, "--content", "x",
            "--request-id", "r1", "--actor", "agent:worker",
            "--workspace", str(ws))
        run("begin-verification", "--actor", "agent:worker",
            "--workspace", str(ws))
        accept = ["accept", "--verdict", "PASS", "--actor", "agent:acceptor",
                  "--acceptor", "agent:acceptor",
                  "--tier", "declared-role-separation", "--reason", "done",
                  "--workspace", str(ws)]
        refused = run(*accept)
        recipe = f"--scope-ack {token}"
        check("scope-ack-recipe-refusal-exit-2", refused.returncode == 2)
        check("scope-ack-recipe-preserved", recipe in refused.stderr)
        check("scope-ack-recipe-shell-token-roundtrip",
              shlex.split(recipe) == ["--scope-ack", path])

        accepted = run(*accept, "--scope-ack", token)
        check("scope-ack-recipe-verbatim-token-accepted",
              accepted.returncode == 0)


def test_open_stop_rules_and_acceptable_costs() -> None:
    """open's --hold-if/--stop-if/--escalate-if/--cost flags land verbatim,
    in order, in the manifest's stop_rules and acceptable_costs."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        r = run("open", "--workspace", str(ws), "--actor", "agent:worker",
                 "--mission-id", "m-cli-stoprules", "--instruction", "Guard the stop rules.",
                 "--operator", "operator:example", "--steward", "agent:worker",
                 "--hold-if", "clientA re-grabs", "--hold-if", "second hold",
                 "--stop-if", "operator revokes",
                 "--escalate-if", "protected state touched",
                 "--cost", "one session per stage")
        check("open-stop-rules-exit-0", r.returncode == 0)

        r = run("status", "--workspace", str(ws), "--actor", "agent:worker")
        check("open-stop-rules-status-exit-0", r.returncode == 0)
        st = json.loads(r.stdout)
        manifest = st["manifest"]
        check("open-stop-rules-hold-if",
              manifest["stop_rules"]["hold_if"] == ["clientA re-grabs", "second hold"])
        check("open-stop-rules-stop-if",
              manifest["stop_rules"]["stop_if"] == ["operator revokes"])
        check("open-stop-rules-escalate-if",
              manifest["stop_rules"]["escalate_if"] == ["protected state touched"])
        check("open-stop-rules-acceptable-costs",
              manifest["authority"]["acceptable_costs"] == ["one session per stage"])


def test_open_without_stop_rules_yields_empty_lists() -> None:
    """Existing behavior unchanged: omitting the new flags still yields
    empty stop_rules/acceptable_costs lists."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-nostoprules", "No stop rules given.")

        r = run("status", "--workspace", str(ws), "--actor", "agent:worker")
        st = json.loads(r.stdout)
        manifest = st["manifest"]
        check("open-no-stop-rules-hold-if-empty", manifest["stop_rules"]["hold_if"] == [])
        check("open-no-stop-rules-stop-if-empty", manifest["stop_rules"]["stop_if"] == [])
        check("open-no-stop-rules-escalate-if-empty",
              manifest["stop_rules"]["escalate_if"] == [])
        check("open-no-stop-rules-costs-empty",
              manifest["authority"]["acceptable_costs"] == [])


def test_success_output_confirms_the_write() -> None:
    """Every mutating command prints its landed revision (or receipt): a mute
    success path is what got resume misread as broken (efficacy evaluation
    2026-08-12). Also covers --brief and --content-file."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        r = open_cli(ws, "m-cli-output", "Confirm every write.")
        check("open-prints-r1", r.stdout.strip() == "1")

        r = run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        check("approve-prints-r2", r.stdout.strip() == "2")

        r = run("note", "--workspace", str(ws), "--actor", "agent:worker",
                 "--text", "landed?")
        check("note-prints-r3", r.stdout.strip() == "3")

        r = run("frontier", "--workspace", str(ws), "--actor", "agent:worker",
                 "--text", "next step")
        check("frontier-prints-r4", r.stdout.strip() == "4")

        # --content-file carries bodies argv cannot: quoting-hostile text
        body = 'a "quoted" $body with `backticks` and\nnewlines\n'
        src = ws / "body-src.md"
        src.write_text(body, encoding="utf-8")
        r = run("effect", "--workspace", str(ws), "--actor", "agent:worker",
                 "--path", "notes/from-file.md", "--content-file", str(src),
                 "--request-id", "req-file-1")
        check("effect-content-file-exit-0", r.returncode == 0)
        check("effect-content-file-written",
              (ws / "notes" / "from-file.md").read_text(encoding="utf-8") == body)
        receipt = json.loads(r.stdout)
        check("effect-prints-receipt",
              receipt["record"] == "receipt@1"
              and receipt["request_id"] == "req-file-1")

        r = run("effect", "--workspace", str(ws), "--actor", "agent:worker",
                 "--path", "notes/x.md", "--content", "inline",
                 "--content-file", str(src), "--request-id", "req-both")
        check("effect-content-flags-exclusive", r.returncode == 2)

        r = run("status", "--workspace", str(ws), "--actor", "agent:worker",
                 "--brief")
        st = json.loads(r.stdout)
        # Shape deliberately widened: the envelope previously had NO read
        # surface anywhere -- _brief omitted it and resume printed no manifest
        # content -- so every "the steward should read scope/stop_rules"
        # argument was about text nothing ever displayed. Updated as an
        # intended change, not patched to chase a red.
        check("status-brief-shape",
              set(st) == {"mission_id", "status", "revision", "amendments_count",
                          "frontier", "unresolved_verdicts", "notes_count",
                          "receipt_ids_count", "written_utc", "written_by",
                          "checkpoints_since_last_amendment",
                          "envelope_advisory", "envelope_unset"})
        # acceptable_costs belongs here too: the ENFORCEMENT STATUS table names
        # it a declaration read by the steward AND the acceptor, so omitting it
        # let a resumed steward see the advisory header and every other field
        # while still missing the mission's cost boundary.
        # permissions belongs here for the same reason acceptable_costs does:
        # the manifest skill treats it as part of the envelope the operator
        # confirms, so a steward reading the newly-advertised envelope would
        # otherwise still miss the mission's allowed-action boundary.
        check("status-brief-envelope-keys",
              set(st["envelope_advisory"]) == {
                  "scope_in", "scope_out", "permissions", "protected_state",
                  "hold_if", "stop_if", "escalate_if", "acceptable_costs"})
        # this fixture opens with no envelope flags at all, so every field is
        # unset -- silence must not be allowed to imply boundedness
        check("status-brief-names-unset-envelope-fields",
              set(st["envelope_unset"]) == set(st["envelope_advisory"]))
        check("status-brief-amendment-latency-none-when-never-amended",
              st["checkpoints_since_last_amendment"] is None)
        check("status-brief-revision", st["revision"] == 5)

        # clean resume: stdout stays empty by contract; the summary (with the
        # vacuous-clean distinction) goes to stderr
        r = run("resume", "--workspace", str(ws), "--actor", "agent:second")
        check("resume-clean-summary-on-stderr", "resume: clean" in r.stderr)
        check("resume-clean-not-vacuous", "vacuously" not in r.stderr)
        check("resume-clean-stdout-still-empty", r.stdout.strip() == "")


def test_resume_vacuous_clean_is_labelled() -> None:
    """Zero receipts means the drift check verified nothing -- the prior
    session read exactly this silence as tool breakage, three times."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-vacuous", "No effects yet.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        r = run("resume", "--workspace", str(ws), "--actor", "agent:second")
        check("resume-vacuous-exit-0", r.returncode == 0)
        check("resume-vacuous-stdout-empty", r.stdout.strip() == "")
        check("resume-vacuous-labelled", "vacuously" in r.stderr)


def test_resume_missing_receipt_via_cli() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-cli-lostrec", "Guard receipts.")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "notes/a.md", "--content", "hello", "--request-id", "req-1")
        mission_dir = ws / "missions" / "m-cli-lostrec"
        for p in (mission_dir / "receipts").glob("*.json"):
            p.unlink()

        r = run("resume", "--workspace", str(ws), "--actor", "agent:second")
        check("lostrec-exit-3", r.returncode == 3)
        check("lostrec-names-request-id", "RECEIPT-MISSING:req-1" in r.stdout)

        # the forgery channel is closed at the CLI: a decoy path cannot claim
        # the lost id (round-2 finding A ran this exact sequence and won)
        r = run("reconcile", "--workspace", str(ws), "--actor", "agent:worker",
                 "--path", "notes/decoy.md", "--content", "harmless decoy",
                 "--request-id", "req-1")
        check("lostrec-forgery-exit-2", r.returncode == 2)
        check("lostrec-decoy-not-written", not (ws / "notes" / "decoy.md").exists())

        r = run("acknowledge-loss", "--workspace", str(ws),
                 "--actor", "agent:worker", "--request-id", "req-1")
        check("lostrec-ack-exit-0", r.returncode == 0)
        check("lostrec-ack-prints-revision", r.stdout.strip().isdigit())
        r = run("resume", "--workspace", str(ws), "--actor", "agent:third")
        check("lostrec-clean-after-ack", r.returncode == 0)
        check("lostrec-clean-is-vacuous-again", "vacuously" in r.stderr)


def test_no_mission_flags_outside_open() -> None:
    tree = ast.parse(CLI.read_text(encoding="utf-8"))

    def _str_const(node: ast.AST) -> str | None:
        return node.value if isinstance(node, ast.Constant) and isinstance(
            node.value, str) else None

    open_vars: set[str] = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Assign) and isinstance(node.value, ast.Call)
                and isinstance(node.value.func, ast.Attribute)
                and node.value.func.attr == "add_parser"
                and node.value.args and _str_const(node.value.args[0]) == "open"
                and len(node.targets) == 1
                and isinstance(node.targets[0], ast.Name)):
            open_vars.add(node.targets[0].id)
    check("ast-found-open-subparser-var", bool(open_vars))

    violations: list[str] = []
    saw_mission_id_in_open = False
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "add_argument" and node.args):
            continue
        flag = _str_const(node.args[0])
        if flag not in ("--mission-path", "--mission-id"):
            continue
        recv = node.func.value
        recv_name = recv.id if isinstance(recv, ast.Name) else None
        if recv_name in open_vars:
            if flag == "--mission-id":
                saw_mission_id_in_open = True
        else:
            violations.append(f"{flag} on {recv_name!r}")
    check("no-mission-flags-outside-open", not violations)
    check("open-declares-mission-id", saw_mission_id_in_open)


def test_gate_verb() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        # open an enforced mission guarding 'rm -rf'
        guards = [{"name": "no-rm", "tool_names": ["Bash"],
                   "command_regexes": ["rm -rf"], "path_globs": []}]
        gfile = tmp / "guards.json"
        gfile.write_text(json.dumps(guards), encoding="utf-8")
        run("open", "--workspace", str(tmp), "--actor", "agent:t",
            "--mission-id", "gate-cli", "--instruction", "i",
            "--operator", "operator:t", "--steward", "agent:t",
            "--guards-file", str(gfile), "--guard-mode", "enforce")
        run("approve", "--workspace", str(tmp), "--actor", "agent:t")
        blocked = subprocess.run(
            [sys.executable, str(CLI), "gate", "--workspace", str(tmp),
             "--actor", "hook:custody-gate"],
            input=json.dumps({"tool_name": "Bash", "command": "rm -rf x",
                              "file_path": None}),
            capture_output=True, text=True)
        check("gate-blocks-enforced", blocked.returncode == 2)
        verdict = json.loads(blocked.stdout)
        check("gate-verdict-fields",
              verdict["decision"] == "block" and verdict["rule"] == "no-rm")
        allowed = subprocess.run(
            [sys.executable, str(CLI), "gate", "--workspace", str(tmp),
             "--actor", "hook:custody-gate"],
            input=json.dumps({"tool_name": "Bash", "command": "ls",
                              "file_path": None}),
            capture_output=True, text=True)
        check("gate-allows-unmatched", allowed.returncode == 0)


def test_gate_no_mission_allows() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        res = subprocess.run(
            [sys.executable, str(CLI), "gate", "--workspace", str(tmp),
             "--actor", "hook:custody-gate"],
            input=json.dumps({"tool_name": "Bash", "command": "rm -rf /"}),
            capture_output=True, text=True)
        check("gate-no-mission-exit-0", res.returncode == 0)


def test_open_guard_mode_without_guards_refused() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        res = run("open", "--workspace", str(tmp), "--actor", "agent:t",
                  "--mission-id", "bad-open", "--instruction", "i",
                  "--operator", "operator:t", "--steward", "agent:t",
                  "--guard-mode", "audit")
        check("open-mode-without-guards-refused", res.returncode == 2)


def test_malformed_guards_json_returns_exit_2_without_traceback() -> None:
    """es#137 P2: malformed --guards-file JSON is a custody refusal (exit 2),
    not a traceback / exit 1. Named to match the issue acceptance test; covers
    both `open` and `amend`."""
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        bad = tmp / "guards.json"
        bad.write_text("{not-json", encoding="utf-8")
        opened = run("open", "--workspace", str(tmp), "--actor", "agent:t",
                     "--mission-id", "bad-json-open", "--instruction", "i",
                     "--operator", "operator:t", "--steward", "agent:t",
                     "--guards-file", str(bad), "--guard-mode", "enforce")
        check("open-malformed-guards-exit-2", opened.returncode == 2)
        check("open-malformed-guards-no-traceback",
              "Traceback" not in opened.stderr)
        check("open-malformed-guards-names-refusal",
              "CustodyError" in opened.stderr)

        ok_open = open_cli(tmp, "bad-json-amend", "i")
        check("amend-malformed-setup-open", ok_open.returncode == 0)
        run("approve", "--workspace", str(tmp), "--actor", "agent:worker")
        amended = run("amend", "--workspace", str(tmp),
                      "--actor", "agent:worker",
                      "--text", "operator: arm with bad json",
                      "--guards-file", str(bad), "--guard-mode", "enforce")
        check("amend-malformed-guards-exit-2", amended.returncode == 2)
        check("amend-malformed-guards-no-traceback",
              "Traceback" not in amended.stderr)
        check("amend-malformed-guards-names-refusal",
              "CustodyError" in amended.stderr)


def test_amend_guard_mode_flag() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        run("open", "--workspace", str(tmp), "--actor", "agent:t",
            "--mission-id", "amend-cli", "--instruction", "i",
            "--operator", "operator:t", "--steward", "agent:t")
        run("approve", "--workspace", str(tmp), "--actor", "agent:t")
        guards = [{"name": "g", "tool_names": ["Bash"],
                   "command_regexes": ["x"], "path_globs": []}]
        gfile = tmp / "g.json"
        gfile.write_text(json.dumps(guards), encoding="utf-8")
        res = run("amend", "--workspace", str(tmp), "--actor", "agent:t",
                  "--text", "operator: arm audit mode",
                  "--guards-file", str(gfile), "--guard-mode", "audit")
        check("amend-guards-accepted", res.returncode == 0)


def test_text_file_preserves_bytes_exactly() -> None:
    """A verbatim grant must survive the CLI byte-for-byte.

    The inline flags travel argv, where a shell can rewrite the string before
    the contract ever sees it -- and the corruption is then hashed, chained and
    sealed as authoritative, so no downstream guarantee can catch it (es#133).
    The file path is the one that must be exact."""
    hostile = ('operator grants: run `amend` and $HOME cleanup; '
               '"quoted" \'single\' and $(date) stay literal; 100% & <>|;')
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        grant = Path(tmp) / "grant.txt"
        # a trailing newline is what a heredoc or editor leaves behind; it must
        # be stripped, not recorded as part of what the operator said
        grant.write_text(hostile + "\n", encoding="utf-8", newline="")

        r = run("open", "--workspace", str(ws), "--actor", "agent:w",
                "--mission-id", "textfile", "--instruction-file", str(grant),
                "--operator", "operator:example", "--steward", "agent:w")
        check("open-instruction-file-exit-0", r.returncode == 0)
        run("approve", "--workspace", str(ws), "--actor", "agent:w")

        r = run("amend", "--workspace", str(ws), "--actor", "agent:w",
                "--text-file", str(grant))
        check("amend-text-file-exit-0", r.returncode == 0)

        auth = json.loads(run("status", "--workspace", str(ws),
                               "--actor", "agent:w").stdout)["manifest"]["authority"]
        check("instruction-byte-identical", auth["instruction"] == hostile)
        check("amendment-byte-identical", auth["amendments"][0]["text"] == hostile)

        check("note-text-file-exit-0",
              run("note", "--workspace", str(ws), "--actor", "agent:w",
                  "--text-file", str(grant)).returncode == 0)
        check("frontier-text-file-exit-0",
              run("frontier", "--workspace", str(ws), "--actor", "agent:w",
                  "--text-file", str(grant)).returncode == 0)
        st = json.loads(run("status", "--workspace", str(ws),
                             "--actor", "agent:w").stdout)
        check("note-byte-identical", st["state"]["notes"][-1] == hostile)
        check("frontier-byte-identical", st["state"]["frontier"] == hostile)


def test_text_file_artifact_stripping_is_exact() -> None:
    """Exactly two editor artifacts are removed, and nothing else.

    A greedy rstrip("\r\n") ate an operator's deliberate trailing blank line,
    and plain utf-8 decoding let a PowerShell-written BOM become the first
    character of a "verbatim" grant -- both silently, both producing a record
    that is intact and wrong."""
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        multi = Path(tmp) / "multi.txt"
        # deliberate blank line at the end, CRLF throughout: only the LAST
        # terminator is an artifact, the blank line is content
        multi.write_bytes(b"Line one.\r\nLine two.\r\n\r\n")
        r = run("open", "--workspace", str(ws), "--actor", "agent:w",
                "--mission-id", "artifacts", "--instruction-file", str(multi),
                "--operator", "operator:example", "--steward", "agent:w")
        check("multiline-open-exit-0", r.returncode == 0)
        st = json.loads(run("status", "--workspace", str(ws),
                             "--actor", "agent:w").stdout)
        check("multiline-blank-line-preserved",
              st["manifest"]["authority"]["instruction"]
              == "Line one.\r\nLine two.\r\n")

        run("approve", "--workspace", str(ws), "--actor", "agent:w")
        bom = Path(tmp) / "bom.txt"
        bom.write_bytes(b"\xef\xbb\xbf" + b"operator grants: proceed\n")
        r = run("amend", "--workspace", str(ws), "--actor", "agent:w",
                "--text-file", str(bom))
        check("bom-amend-exit-0", r.returncode == 0)
        st = json.loads(run("status", "--workspace", str(ws),
                             "--actor", "agent:w").stdout)
        check("bom-stripped-from-verbatim-grant",
              st["manifest"]["authority"]["amendments"][0]["text"]
              == "operator grants: proceed")


def test_text_file_invalid_utf8_refuses_not_crashes() -> None:
    """PowerShell's bare Out-File writes UTF-16LE. Letting UnicodeDecodeError
    escape exits 1 with a traceback, breaking the documented 0/2/3 contract."""
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        bad = Path(tmp) / "utf16.txt"
        bad.write_bytes(b"\xff\xfeo\x00p\x00")
        r = run("open", "--workspace", str(ws), "--actor", "agent:w",
                "--mission-id", "badenc", "--instruction-file", str(bad),
                "--operator", "operator:example", "--steward", "agent:w")
        check("invalid-utf8-exit-2", r.returncode == 2)
        check("invalid-utf8-names-custody-error", "CustodyError" in r.stderr)
        check("invalid-utf8-no-traceback", "Traceback" not in r.stderr)


def test_reason_file_on_accept_and_cancel() -> None:
    """accept's reason is hash-chained into the acceptance-verdict record --
    the same exactness stakes as an amendment, and previously untested."""
    reason = "accepted: `verified` end-to-end; $SCOPE unchanged; 100% green"
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        rf = Path(tmp) / "reason.txt"
        rf.write_text(reason + "\n", encoding="utf-8", newline="")
        open_cli(ws, "reasonfile", "instruction")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        run("begin-verification", "--workspace", str(ws), "--actor", "agent:worker")
        r = run("accept", "--workspace", str(ws), "--actor", "agent:acceptor",
                "--verdict", "PASS", "--acceptor", "agent:acceptor",
                "--tier", "declared-role-separation", "--reason-file", str(rf))
        check("accept-reason-file-exit-0", r.returncode == 0)
        verdicts = list((ws / "missions" / "reasonfile" / "verdicts").glob("*.json"))
        check("accept-reason-byte-identical",
              bool(verdicts) and json.loads(
                  verdicts[0].read_text(encoding="utf-8"))["reason"] == reason)

    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        rf = Path(tmp) / "reason.txt"
        rf.write_text(reason + "\n", encoding="utf-8", newline="")
        open_cli(ws, "cancelfile", "instruction")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        r = run("cancel", "--workspace", str(ws), "--actor", "agent:worker",
                "--reason-file", str(rf))
        check("cancel-reason-file-exit-0", r.returncode == 0)


def test_text_file_mutual_exclusion_across_subcommands() -> None:
    """Mutual exclusion must hold on every verb that takes text, not only the
    one that happened to get a test."""
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        f = Path(tmp) / "t.txt"
        f.write_text("x", encoding="utf-8")
        r = run("open", "--workspace", str(ws), "--actor", "agent:w",
                "--mission-id", "excl2", "--instruction", "a",
                "--instruction-file", str(f),
                "--operator", "op", "--steward", "agent:w")
        check("open-both-instruction-flags-refused", r.returncode == 2)

        open_cli(ws, "excl2", "instruction")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")
        for verb in ("amend", "frontier"):
            r = run(verb, "--workspace", str(ws), "--actor", "agent:worker",
                    "--text", "a", "--text-file", str(f))
            check(f"{verb}-both-text-flags-refused", r.returncode == 2)


def test_text_and_text_file_are_mutually_exclusive() -> None:
    """Both flags is ambiguous about which is the record of truth; neither
    leaves the verb with nothing to record. Both refuse."""
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        ws.mkdir()
        grant = Path(tmp) / "g.txt"
        grant.write_text("hello", encoding="utf-8")
        open_cli(ws, "excl", "instruction")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker")

        check("note-both-flags-refused",
              run("note", "--workspace", str(ws), "--actor", "agent:worker",
                  "--text", "a", "--text-file", str(grant)).returncode == 2)
        check("note-neither-flag-refused",
              run("note", "--workspace", str(ws),
                  "--actor", "agent:worker").returncode == 2)


def test_scope_ack_has_a_cli_door() -> None:
    """A gate with no door is not a gate, it is a wedge.

    `scope_ack` shipped as a Python parameter only: `accept` had no
    --scope-ack and never passed one, so through the ONLY supported surface a
    legitimate, operator-granted piece of drift was permanently un-PASSable --
    and the refusal message named a remedy that did not exist. Writing a
    control without installing it, in the refusal text of the control itself."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        run("open", "--mission-id", "m-door", "--instruction", "w",
            "--operator", "op", "--steward", "agent:worker",
            "--actor", "agent:worker", "--scope-out", "secrets.env",
            "--workspace", str(ws))
        run("approve", "--actor", "agent:worker", "--workspace", str(ws))
        run("effect", "--path", "secrets.env", "--content", "TOKEN=x",
            "--request-id", "r1", "--actor", "agent:worker",
            "--workspace", str(ws))
        run("begin-verification", "--actor", "agent:worker", "--workspace", str(ws))

        accept = ["accept", "--verdict", "PASS", "--actor", "agent:acceptor",
                  "--acceptor", "agent:acceptor",
                  "--tier", "declared-role-separation", "--reason", "done",
                  "--workspace", str(ws)]
        refused = run(*accept)
        check("cli-accept-refuses-unacknowledged-drift", refused.returncode == 2)
        # the refusal must name the flag an acceptor can actually type
        check("cli-refusal-names-the-real-flag",
              "--scope-ack secrets.env" in (refused.stdout + refused.stderr))

        ok = run(*accept, "--scope-ack", "secrets.env")
        check("cli-scope-ack-discharges", ok.returncode == 0)


def test_verify_is_read_only_and_reports_chain() -> None:
    """es#138 oracle 1: `verify` mutates NOTHING -- no checkpoint appended,
    status unchanged -- and reports chain_ok on a healthy chain."""
    import shutil
    sys.path.insert(0, str(ROOT))
    from verify_mission_custody import validate_record
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-ro", "instruction text", actor="agent:worker")
        run("approve", "--workspace", str(ws), "--actor", "operator:SternOne")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "a.txt", "--content", "x", "--request-id", "r1")
        cps = ws / "missions" / "m-ro" / "checkpoints"
        before = sorted(cps.iterdir())
        st_before = json.loads(run("status", "--workspace", str(ws),
                                   "--actor", "agent:worker").stdout)
        r = run("verify", "--workspace", str(ws), "--actor", "agent:auditor")
        audit = json.loads(r.stdout)
        after = sorted(cps.iterdir())
        st_after = json.loads(run("status", "--workspace", str(ws),
                                  "--actor", "agent:worker").stdout)
        check("verify-exit-0", r.returncode == 0)
        check("verify-read-only-flag", audit["read_only"] is True)
        check("verify-report-validates", validate_record(audit) == [])
        check("verify-chain-ok", audit["chain_ok"] is True)
        check("verify-reports-the-observed-head",
              audit.get("mission_id") == "m-ro"
              and audit.get("latest_checkpoint_sha256")
              == hashlib.sha256(before[-1].read_bytes()).hexdigest())
        check("verify-no-checkpoint-appended", before == after)
        check("verify-status-unchanged",
              st_before["status"] == st_after["status"] == "active")
        shutil.rmtree(ws, ignore_errors=True)


def test_identify_a_chain_before_using_the_result_elsewhere() -> None:
    """Two missions can have the same number of revisions, even with the same id."""
    with tempfile.TemporaryDirectory() as td:
        reports = []
        for name, subject in (("report", "Count rows."), ("other", "Keep the header."),
                              ("report", "Preserve amounts.")):
            ws = Path(td) / str(len(reports))
            open_cli(ws, name, subject)
            p = run_env({"ZMS_MISSION_ID": "stale"}, "verify", "--mission", name,
                        "--workspace", str(ws), "--actor", "agent:reader")
            doc = json.loads(p.stdout)
            head = ws / "missions" / name / "checkpoints" / "r00000001.json"
            check(f"verify-report-{len(reports)}", p.returncode == 0
                  and doc.get("mission_id") == name and doc["latest_revision"] == 1
                  and doc.get("latest_checkpoint_sha256") == hashlib.sha256(head.read_bytes()).hexdigest())
            reports.append(p.stdout)
        check("verify-distinguishes-same-size-histories", len(set(reports)) == 3)


def test_read_only_resume_checks_bytes_without_recording_a_finding() -> None:
    sys.path.insert(0, str(ROOT))
    from verify_mission_custody import validate_record

    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "totals", "Write the totals.")
        flags = ("--mission", "totals", "--workspace", str(ws), "--actor", "agent:worker")
        run("approve", *flags)

        def inspect(label, code, expected):
            def files():
                return {p.relative_to(ws): p.read_bytes() for p in ws.rglob("*") if p.is_file()}
            before = files()
            p = run_env({"ZMS_MISSION_ID": "other"}, "resume", "--check", *flags)
            check(label + "-exit", p.returncode == code and not p.stderr)
            check(label + "-unchanged", files() == before)
            report = json.loads(p.stdout or "{}")
            check(label + "-valid-report", validate_record(report) == [])
            latest = max((ws / "missions/totals/checkpoints").glob("r*.json"))
            check(label + "-report", report.get("record") == "resume-check@1"
                  and report.get("read_only") is True and report.get("result") == expected
                  and report.get("mission_id") == "totals"
                  and report.get("revision") == json.loads(latest.read_bytes())["revision"]
                  and report.get("checkpoint_sha256") == hashlib.sha256(latest.read_bytes()).hexdigest())
            return report

        empty = inspect("check-empty", 3, "uncovered")
        check("check-uncovered-is-explicit", empty.get("artifacts") == [])
        for rid in ("old", "current"):
            run("effect", *flags, "--path", "total.txt", "--content", rid, "--request-id", rid)
        clean = inspect("check-current", 0, "consistent")
        check("check-current-only", clean.get("artifacts") == [
            {"path": "total.txt", "receipt": "current", "state": "matched"}])
        target = ws / "total.txt"
        target.write_bytes(b"old")
        changed = inspect("check-rollback", 3, "attention")
        check("check-names-mismatch", changed.get("artifacts") == [
            {"path": "total.txt", "receipt": "current", "state": "mismatch"}]
            and changed.get("checkpoint_pending") is True)
        check("check-repeat", inspect("check-again", 3, "attention") == changed)
        applied = run("resume", *flags)
        check("normal-resume-still-records", applied.returncode == 3
              and applied.stdout.strip() == "total.txt")
        target.write_bytes(b"current")
        pending = inspect("check-unresolved", 3, "attention")
        check("check-matching-file-preserves-duty",
              pending.get("artifacts") == clean.get("artifacts")
              and pending.get("unresolved_verdicts") == ["RECONCILIATION:total.txt"]
              and pending.get("checkpoint_pending") is False)


def test_report_does_not_trust_extra_receipts() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        flags = ("--mission", "totals", "--workspace", str(ws), "--actor", "agent:worker")
        open_cli(ws, "totals", "Write the totals.")
        run("approve", *flags)
        run("effect", *flags, "--path", "total", "--content", "42", "--request-id", "day")
        folder = ws / "missions" / "totals" / "receipts"
        other = folder / (hashlib.sha256(b"surplus").hexdigest() + ".json")
        other.write_bytes(b"{")
        inspected = run("resume", "--check", *flags)
        report = json.loads(inspected.stdout)
        check("extra-name-without-trusting-content", inspected.returncode == 3
              and report.get("uncommitted_receipts") == [other.name]
              and report["result"] == "attention" and not report["checkpoint_pending"])
        audit = run("audit", *flags)
        check("audit-discloses-without-changing-schema", audit.returncode == 3
              and other.name in audit.stderr and "uncommitted" in audit.stderr.lower()
              and json.loads(audit.stdout) == {"record": "continuity-report@1",
                                               "orphaned_retired_receipts": [],
                                               "continuity_breaks": []}
              and other.read_bytes() == b"{")


def test_verify_detects_tampered_chain() -> None:
    """es#138 oracle 2: a tampered checkpoint is REFUSED loudly at load
    (nonzero exit, stderr names the checkpoint) -- and verify still writes
    nothing. The store's load-time schema/hash validation is the detection;
    the read-only requirement holds even on a broken chain."""
    import shutil
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-tamper", "instruction text", actor="agent:worker")
        run("approve", "--workspace", str(ws), "--actor", "operator:SternOne")
        run("effect", "--workspace", str(ws), "--actor", "agent:worker",
            "--path", "a.txt", "--content", "x", "--request-id", "r1")
        cps = ws / "missions" / "m-tamper" / "checkpoints"
        target = sorted(cps.glob("*.json"))[0]
        rec = json.loads(target.read_text(encoding="utf-8"))
        rec["note"] = "tampered: field altered after the fact"
        target.write_text(json.dumps(rec, indent=2), encoding="utf-8")
        before = sorted(cps.iterdir())
        r = run("verify", "--workspace", str(ws), "--actor", "agent:auditor")
        after = sorted(cps.iterdir())
        check("tamper-nonzero-exit", r.returncode != 0)
        check("tamper-names-checkpoint",
              "r00000001.json" in (r.stdout + r.stderr))
        check("tamper-still-no-writes", before == after)
        shutil.rmtree(ws, ignore_errors=True)


def test_inspect_checks_the_selected_store_before_reporting_or_recording() -> None:
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "original", "Write a report.")
        flags = ("--workspace", td, "--actor", "agent:worker")
        run("approve", *flags)
        run("effect", *flags, "--path", "out", "--content", "draft", "--request-id", "r1")
        (ws / "out").write_bytes(b"changed")
        store = ws / "missions" / "renamed"
        (ws / "missions/original").rename(store)
        flags += ("--mission", "renamed")
        files = {p: p.read_bytes() for p in ws.rglob("*") if p.is_file()}
        listing = json.loads(run("missions", *flags).stdout)
        check("renamed-does-not-show-approval", len(listing) == 1
              and listing[0]["mission"] == "renamed" and listing[0]["approved"] is None
              and "original" in listing[0].get("error", ""))
        audit = run("verify", *flags)
        report = json.loads(audit.stdout or "{}")
        check("chain-refuses-renamed-store", audit.returncode == 4
              and report.get("chain_ok") is False and report["latest_checkpoint_sha256"] is None)
        for label, options in (("inspect", ("--check",)), ("record", ())):
            p = run("resume", *options, *flags)
            check("renamed-" + label, p.returncode == 2 and not p.stdout
                  and "mission" in p.stderr and "Traceback" not in p.stderr)
        check("renamed-no-change", files == {p: p.read_bytes() for p in ws.rglob("*") if p.is_file()})



# --- Codex MODERATE/MINOR triage, 2026-08-25 ------------------------------


def run_env(env_extra: dict, *args: str) -> subprocess.CompletedProcess:
    """`run`, plus environment: the session binding's second channel lives
    there, and its precedence against the flag is the thing under test."""
    import os
    env = {**os.environ, **env_extra}
    return subprocess.run(
        [sys.executable, str(CLI), *args], capture_output=True, text=True,
        env=env)


def test_empty_mission_flag_never_defers_to_the_environment() -> None:
    """`custody effect --mission "$MISSION_ID"` with an unset variable passes
    an EMPTY flag. Treating that as absent handed the session back to a stale
    ZMS_MISSION_ID, so the effect landed under a different mission's
    authority -- against the documented flag-over-environment precedence."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        for name in ("m-stale", "m-real"):
            open_cli(ws, name, "two missions")
            run("approve", "--workspace", str(ws), "--actor", "agent:worker",
                "--mission", name)
        r = run_env({"ZMS_MISSION_ID": "m-stale"},
                    "effect", "--workspace", str(ws), "--actor", "agent:worker",
                    "--mission", "", "--path", "notes/a.md",
                    "--content", "x", "--request-id", "req-1")
        check("empty-mission-flag-refuses", r.returncode == 2)
        check("empty-mission-flag-names-the-binding-rule",
              "BindingInvalid" in r.stderr)
        check("empty-mission-flag-wrote-nothing",
              not (ws / "notes" / "a.md").exists())
        check("empty-mission-flag-did-not-use-the-environment",
              not list((ws / "missions" / "m-stale" / "receipts").glob("*")))


def test_missions_validates_its_own_session_binding() -> None:
    """Case rows 4/9/15: a present binding is validated on EVERY verb.
    `missions` was the one verb that silently accepted a stale
    ZMS_MISSION_ID. Read-only, so nothing was misrouted -- but "the binding
    you are holding is dead" is what an operator running it wants to know."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-live", "the live one")
        r = run_env({"ZMS_MISSION_ID": "m-gone"},
                    "missions", "--workspace", str(ws), "--actor",
                    "agent:worker")
        check("missions-refuses-a-stale-binding", r.returncode == 2)
        check("missions-names-the-stale-binding", "m-gone" in r.stderr)
        r = run_env({"ZMS_MISSION_ID": "m-live"},
                    "missions", "--workspace", str(ws), "--actor",
                    "agent:worker")
        check("missions-accepts-a-valid-binding", r.returncode == 0)


def test_missions_survives_an_unreadable_mission_dir() -> None:
    """The per-row handler caught only (StoreError, ValueError) while
    `load_latest` can raise OSError, and `main()` catches neither -- so one
    unreadable mission dir killed the listing with a traceback instead of
    emitting an `unreadable` row and continuing."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "m-live", "the live one")
        # A DIRECTORY where the checkpoint file belongs: reading it raises
        # IsADirectoryError (POSIX) / PermissionError (NT) -- both OSError,
        # neither a StoreError.
        cps = ws / "missions" / "m-trap" / "checkpoints"
        (cps / "r00000001.json").mkdir(parents=True)
        r = run("missions", "--workspace", str(ws), "--actor", "agent:worker")
        check("missions-no-traceback-on-oserror", "Traceback" not in r.stderr)
        check("missions-exit-0-with-an-unreadable-row", r.returncode == 0)
        rows = json.loads(r.stdout)
        by_name = {row["mission"]: row for row in rows}
        check("missions-reports-the-unreadable-row",
              by_name.get("m-trap", {}).get("status") == "unreadable")
        check("missions-still-reports-the-healthy-row",
              by_name.get("m-live", {}).get("status") == "draft")
        for verb in (("verify",), ("resume", "--check")):
            for flag in (("--mission", "m-trap"), ()):
                bad = run(*verb, "--workspace", td, "--actor", "agent:reader", *flag)
                check(f"{verb[0]}-unreadable-bound-{bool(flag)}",
                      bad.returncode == 2 and not bad.stdout and "Traceback" not in bad.stderr)


def test_authorize_sibling_verb_records_a_structured_grant() -> None:
    """FATAL-3 leg 3 is a structured record now, not a prose mention: the CLI
    must expose the grant, and the note it writes must carry the reserved
    machine prefix (which caller narrative cannot imitate)."""
    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        open_cli(ws, "a-owner", "own it")
        run("approve", "--workspace", str(ws), "--actor", "agent:worker",
            "--mission", "a-owner")
        r = run("authorize-sibling", "--workspace", str(ws), "--actor",
                "agent:worker", "--mission", "a-owner",
                "--sibling", "b-writer", "--path", "docs/x.txt",
                "--text", "operator: b-writer may write docs/x.txt")
        check("authorize-sibling-exit-0", r.returncode == 0)
        r = run("status", "--workspace", str(ws), "--actor", "agent:worker",
                "--mission", "a-owner")
        st = json.loads(r.stdout)
        check("authorize-sibling-writes-the-reserved-note",
              "sibling-authorized: docs/x.txt by b-writer"
              in st["state"]["notes"])
        check("authorize-sibling-records-the-operator-words",
              any(a["text"] == "operator: b-writer may write docs/x.txt"
                  for a in st["manifest"]["authority"]["amendments"]))
        r = run("note", "--workspace", str(ws), "--actor", "agent:worker",
                "--mission", "a-owner",
                "--text", "sibling-authorized: docs/x.txt by b-writer")
        check("narrative-cannot-forge-the-grant", r.returncode == 2)

TESTS = [
    test_scope_ack_has_a_cli_door,
    test_open_approve_effect_status_roundtrip,
    test_resume_detects_drift_exit_3,
    test_retire_absent_artifact_via_cli,
    test_filename_resembling_sibling_discharge_is_drift,
    test_accept_self_cert_refused_exit_2,
    test_full_lifecycle_via_cli,
    test_reviewed_checkpoint_survives_a_restart,
    test_approve_the_reviewed_draft,
    test_review_sees_the_grant_and_its_digest_together,
    test_create_only_on_a_reviewed_mission,
    test_effect_distinguishes_refusal_from_interruption,
    test_reviewed_io_failure_calls_for_inspection,
    test_reconcile_can_restore_only_an_absent_artifact,
    test_display_safe_drift_and_error_output,
    test_control_characters_are_escaped_on_every_display_surface,
    test_legacy_continuity_paths_are_escaped_on_resume,
    test_refusal_preserves_scope_ack_recipe,
    test_content_file_read_failures_are_refusals,
    test_continuity_warning_is_ascii_safe,
    test_audit_report_kind_is_validatable,
    test_audit_report_with_orphaned_receipt_validates,
    test_cancel_requires_nonempty_reason,
    test_cancel_refuses_every_blank_shaped_reason,
    test_cancel_refuses_blank_shaped_runs,
    test_cancel_refuses_blank_shaped_reason_files,
    test_cancel_accepts_substantive_reasons,
    test_amend_refuses_blank_shaped_text,
    test_every_required_text_field_refuses_a_blank_shaped_value,
    test_blank_accept_reason_cannot_seal_a_mission_completed,
    test_required_text_fields_accept_substantive_values,
    test_open_stop_rules_and_acceptable_costs,
    test_open_without_stop_rules_yields_empty_lists,
    test_success_output_confirms_the_write,
    test_resume_vacuous_clean_is_labelled,
    test_resume_missing_receipt_via_cli,
    test_no_mission_flags_outside_open,
    test_gate_verb,
    test_gate_no_mission_allows,
    test_open_guard_mode_without_guards_refused,
    test_malformed_guards_json_returns_exit_2_without_traceback,
    test_amend_guard_mode_flag,
    test_text_file_preserves_bytes_exactly,
    test_text_and_text_file_are_mutually_exclusive,
    test_text_file_artifact_stripping_is_exact,
    test_text_file_invalid_utf8_refuses_not_crashes,
    test_reason_file_on_accept_and_cancel,
    test_text_file_mutual_exclusion_across_subcommands,
    test_verify_is_read_only_and_reports_chain,
    test_identify_a_chain_before_using_the_result_elsewhere,
    test_read_only_resume_checks_bytes_without_recording_a_finding,
    test_report_does_not_trust_extra_receipts,
    test_inspect_checks_the_selected_store_before_reporting_or_recording,
    test_verify_detects_tampered_chain,
    test_empty_mission_flag_never_defers_to_the_environment,
    test_missions_validates_its_own_session_binding,
    test_missions_survives_an_unreadable_mission_dir,
    test_authorize_sibling_verb_records_a_structured_grant,
]


def main() -> int:
    for fn in TESTS:
        fn()
    print(f"\n{len(FAILURES)} failures")
    return 1 if FAILURES else 0



if __name__ == "__main__":
    raise SystemExit(main())
