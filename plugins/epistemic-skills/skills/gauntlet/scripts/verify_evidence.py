#!/usr/bin/env python3
"""
verify_evidence.py — Sovereign-Gauntlet evidence verifier.

Walks a lens report (or directory of lens reports) for [V <path>:<line>] tags,
resolves each <path> against an evidence root, downgrades unverifiable tags
to [H], and emits the per-lens Sovereign Fingerprint (total / verified /
hallucinated / accuracy% and the SHA-256 of the exact report bytes).

The mechanical check establishes file and line existence within the frozen
evidence root. The reviewer must still check support for the claim. Correct
failed citations or explicitly downgrade them before arbitration. --rewrite
offers a .verified.md draft. Review it, replace the corresponding active report,
keep drafts outside reports/, then regenerate the JSON array from active reports.

Usage:
    python verify_evidence.py --report lens-1.md --evidence-root /path/to/repo
    python verify_evidence.py --reports-dir reports/ --evidence-root /path/to/repo --json > reports/fingerprint.json
    python verify_evidence.py --report lens-1.md --evidence-root . --rewrite
    python verify_evidence.py --self-test

Exit codes:
    0  no outstanding failed or malformed V declarations
    1  repair or downgrade remaining V declarations, or self-test failed
    2  invalid invocation or missing inputs
"""
import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

# Capture malformed declarations as well, including a bare [V] before
# punctuation or an unterminated tag. Never span lines or swallow another tag.
V_DECLARATION = re.compile(r"\[V\b(?:[^\[\]\r\n]*\])?")
TAG_RE = re.compile(r"\[V[ \t]+([^\[\]\r\n]+):([0-9]{1,18})\]")
# Tier system (2026-07-10): [V path:line] = directly verified (mechanically checked here);
# [I <- ...] = inference derived from cited verified evidence (counted, anchors spot-checked
# by the arbitrator); [H] = unverified hypothesis (zero weight). A bare [V] with no
# path:line is malformed and counts as hallucinated.
I_TAG_RE = re.compile(r"\[I\b[^\]]*\]")
H_TAG_RE = re.compile(r"\[H\b[^\]]*\]")


@dataclass
class TagResult:
    raw: str
    path: str
    line: int
    status: str  # "V" or "H"
    reason: str  # why an anchor was downgraded, empty for V


@dataclass
class ReportFingerprint:
    report_path: str
    report_sha256: str
    total: int
    verified: int
    hallucinated: int
    accuracy_pct: float
    i_tags: int
    h_tags: int
    malformed_v: int
    tag_results: list[TagResult]


def _file_line_count(path: Path) -> int | None:
    """Return line count, or None if the file can't be read."""
    try:
        with path.open("rb") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return None


def _is_binary(path: Path) -> bool | None:
    """True if the file looks binary, None if it can't be read.

    Same NUL-in-prefix heuristic git uses. Exists because a line-oriented oracle
    cannot observe the contents of a binary blob: counting newlines in a .pyc
    yields a number, so a bare line-bounds check would certify [V some.pyc:5] as
    verified even though "line 5" is meaningless there. See ORACLE ADEQUACY below.
    """
    try:
        with path.open("rb") as fh:
            return b"\x00" in fh.read(8000)
    except OSError:
        return None


def verify_tag(path: str, line: int, evidence_root: Path) -> TagResult:
    raw = f"[V {path}:{line}]"
    try:
        root = evidence_root.resolve(strict=True)
        resolved = (root / path).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        return TagResult(raw=raw, path=path, line=line, status="H", reason="File Not Found")

    if not resolved.is_relative_to(root):
        return TagResult(raw=raw, path=path, line=line, status="H", reason="Outside Evidence Root")
    if not resolved.is_file():
        return TagResult(raw=raw, path=path, line=line, status="H", reason="File Not Found")

    # ORACLE ADEQUACY (F13, gauntlet-plugin-publish-2026-07-17): fail CLOSED when the
    # oracle cannot observe what the tag asserts. A line citation into a binary blob is
    # not verifiable by a line-oriented check, so it must never be certified [V] —
    # downgrade to [H] and say why. The precedent: a text-grep scrub certified that a
    # committed .pyc embedded no local path; it did (marshalled co_filename), and the
    # grep was structurally incapable of seeing it. An oracle that cannot fail is not
    # evidence.
    binary = _is_binary(resolved)
    if binary is None:
        return TagResult(raw=raw, path=path, line=line, status="H", reason="File Not Readable")
    if binary:
        return TagResult(
            raw=raw, path=path, line=line, status="H",
            reason="Binary File - line citation not verifiable by a text oracle",
        )

    if line < 1:
        return TagResult(raw=raw, path=path, line=line, status="H", reason="Line Out of Bounds")

    eof = _file_line_count(resolved)
    if eof is None:
        return TagResult(raw=raw, path=path, line=line, status="H", reason="File Not Found")
    if line > eof:
        return TagResult(raw=raw, path=path, line=line, status="H", reason="Line Out of Bounds")

    return TagResult(raw=raw, path=path, line=line, status="V", reason="")


def verify_report(report_path: Path, evidence_root: Path) -> ReportFingerprint:
    contents = report_path.read_bytes()
    text = contents.decode("utf-8")
    results: list[TagResult] = []
    malformed = 0
    for declaration in V_DECLARATION.finditer(text):
        m = TAG_RE.fullmatch(declaration.group())
        if not m:
            malformed += 1
            continue
        path = m.group(1).strip()
        line = int(m.group(2))
        results.append(verify_tag(path, line, evidence_root))

    total = len(results) + malformed
    verified = sum(1 for r in results if r.status == "V")
    hallucinated = total - verified
    accuracy = (verified / total * 100.0) if total else 0.0

    return ReportFingerprint(
        report_path=str(report_path),
        report_sha256=hashlib.sha256(contents).hexdigest(),
        total=total,
        verified=verified,
        hallucinated=hallucinated,
        accuracy_pct=round(accuracy, 2),
        i_tags=len(I_TAG_RE.findall(text)),
        h_tags=len(H_TAG_RE.findall(text)),
        malformed_v=malformed,
        tag_results=results,
    )


def _fingerprint_object(pairs: list[tuple]) -> dict:
    # The schema contains no booleans. Python otherwise equates True and 1.
    obj = {}
    for key, value in pairs:
        if key in obj or isinstance(value, bool):
            raise ValueError(f"duplicate or boolean field {key!r}")
        obj[key] = value
    return obj


def _failed_tags(fp: ReportFingerprint) -> str:
    return (f"UNVERIFIED-V: {fp.report_path} has {fp.hallucinated} failed or malformed V "
            "declaration(s). Correct or explicitly downgrade to [H], then regenerate fingerprint.json.")


def verify_fingerprint(reports_dir: Path, evidence_root: Path, *, archived: bool = False) -> list[str]:
    """Recheck the complete --json array against the active Markdown reports.

    Rows may be reordered. Paths may be run-relative, filenames from within
    reports/, or paths to the actual directory supplied to the CLI. Never open a
    path from the saved array. Compare tag details in occurrence order.
    """
    saved = reports_dir / "fingerprint.json"
    try:
        if not evidence_root.is_dir():
            return [f"EVIDENCE-ROOT-MISSING: {evidence_root}"]
        if reports_dir.is_symlink() or saved.is_symlink():
            return ["FINGERPRINT-INVALID: use local reports and fingerprint files"]
        reports = sorted(reports_dir.glob("*.md"))
        if not reports:
            return ["FINGERPRINT-EMPTY: expected at least one report, even for no findings"]
        if not saved.is_file():
            return [f"FINGERPRINT-MISSING: {saved}"]
        rows = json.loads(saved.read_text(encoding="utf-8"), object_pairs_hook=_fingerprint_object)
        if not isinstance(rows, list):
            raise ValueError("expected the --json array")
        indexed = {}
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("report_path"), str):
                raise ValueError("expected a report object with report_path")
            path = Path(row.pop("report_path").replace("\\", "/"))
            if (path.parent not in (Path("."), Path(reports_dir.name))
                    and path.parent.absolute() != reports_dir.absolute()):
                raise ValueError(f"unrelated report path {path}")
            if path.name in indexed:
                raise ValueError(f"duplicate report {path.name}")
            indexed[path.name] = row
        if set(indexed) != {p.name for p in reports}:
            return ["FINGERPRINT-COVERAGE: expected one row per active *.md report"]
        failures = []
        for report in reports:
            if report.is_symlink() or not report.is_file():
                return [f"FINGERPRINT-INVALID: expected a local report file {report}"]
            fresh = verify_report(report, evidence_root)
            if fresh.hallucinated:
                failures.append(_failed_tags(fresh))
            expected = asdict(fresh)
            del expected["report_path"]
            if archived:  # The caller separately pins the complete shipped report directory.
                del expected["report_sha256"]
            if indexed[report.name] != expected:
                failures.append(f"FINGERPRINT-MISMATCH: regenerate fingerprint.json for {report.name}")
        return failures
    except (OSError, ValueError, RecursionError) as exc:
        return [f"FINGERPRINT-INVALID: {exc}"]


def rewrite_report(report_path: Path, fingerprint: ReportFingerprint, suffix: str = ".verified.md") -> Path:
    """Rewrite the report with [H] downgrades applied to each tag occurrence.

    Each [V path:line] that failed verification becomes
    [H path:line] (reason). [V] tags stay verbatim.
    """
    text = report_path.read_text(encoding="utf-8")
    failures = {(r.path, r.line): r.reason for r in fingerprint.tag_results if r.status == "H"}

    def _sub(declaration: re.Match[str]) -> str:
        m = TAG_RE.fullmatch(declaration.group())
        if not m:
            raw = declaration.group()
            return ("[H" + raw[2:] if raw.endswith("]") else "[H]") + " (Malformed V citation)"
        path = m.group(1).strip()
        line = int(m.group(2))
        reason = failures.get((path, line))
        if reason:
            return f"[H {path}:{line}] ({reason})"
        return m.group(0)

    new_text = V_DECLARATION.sub(_sub, text)
    out = report_path.with_suffix(suffix)
    with out.open("x", encoding="utf-8") as draft:
        draft.write(new_text)
    return out


def render_fingerprint_table(fingerprints: Iterable[ReportFingerprint]) -> str:
    rows = ["| Report | V-total | Verified | Hallucinated | Accuracy % | [I] | [H] |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    total = verified = hallucinated = i_tags = h_tags = 0
    for fp in fingerprints:
        rows.append(
            f"| {fp.report_path} | {fp.total} | {fp.verified} | {fp.hallucinated} | {fp.accuracy_pct:.2f} | {fp.i_tags} | {fp.h_tags} |"
        )
        total += fp.total
        verified += fp.verified
        hallucinated += fp.hallucinated
        i_tags += fp.i_tags
        h_tags += fp.h_tags
    consolidated_acc = (verified / total * 100.0) if total else 0.0
    rows.append(
        f"| **Consolidated** | {total} | {verified} | {hallucinated} | {consolidated_acc:.2f} | {i_tags} | {h_tags} |"
    )
    return "\n".join(rows)


def self_test() -> int:
    """Exercise the real CLI and saved artifacts using only disposable inputs."""
    import io
    import tempfile
    from contextlib import redirect_stdout, redirect_stderr

    failures = []

    def check(ok, name):
        if not ok:
            failures.append(name)

    with tempfile.TemporaryDirectory() as td:
        base = Path(td)
        root, reports = base / "evidence", base / "reports"
        root.mkdir()
        reports.mkdir()
        source = root / "source.md"
        source.write_text("original evidence\n", encoding="utf-8")
        outside = base / "outside.md"
        outside.write_text("outside the pin\n", encoding="utf-8")
        for path in ("../outside.md", str(outside)):
            check(verify_tag(path, 1, root).status == "H", f"out-of-root citation {path}")
        try:
            (root / "link.md").symlink_to(outside)
        except (OSError, NotImplementedError) as exc:
            print(f"[SKIP] no symlink support: {exc}", file=sys.stderr)
        else:
            check(verify_tag("link.md", 1, root).status == "H", "out-of-root symlink")
        check(verify_tag(str(source), 1, root).status == "V", "in-root absolute citation")
        report = reports / "a.md"
        report.write_text("[V source.md:1] [I <- V1] [H]", encoding="utf-8")
        (reports / "clean.md").write_text("No findings.", encoding="utf-8")
        saved = reports / "fingerprint.json"

        def generate(expected_exit, *options):
            out = io.StringIO()
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = main(["--reports-dir", str(reports), "--evidence-root", str(root),
                             "--json", *options])
            check(code == expected_exit, f"CLI returned {code}, expected {expected_exit}")
            saved.write_text(out.getvalue(), encoding="utf-8")
            return json.loads(out.getvalue())

        def verify():
            return verify_fingerprint(reports, root)

        rows = generate(0)
        check(not verify(), "absolute report paths or empty finding list")
        duplicated = json.dumps(rows).replace('"total": 1', '"total": 0, "total": 1', 1)
        saved.write_text(duplicated, encoding="utf-8")
        check(verify(), "duplicate JSON key")
        rows[0]["report_path"] = "reports\\a.md"
        saved.write_text(json.dumps(rows[::-1]), encoding="utf-8")
        check(not verify(), "portable separators or row order")
        for bad in (rows[:1], rows + rows[:1], [{}], {}, [{**rows[0], "verified": True}, rows[1]],
                    [{**rows[0], "report_path": "unrelated/a.md"}, rows[1]]):
            saved.write_text(json.dumps(bad), encoding="utf-8")
            check(verify(), "missing, malformed, duplicate or unrelated row")
        rows[0]["tag_results"][0]["line"] = 2
        saved.write_text(json.dumps(rows), encoding="utf-8")
        check(verify(), "stale details with unchanged totals")
        generate(0)
        report.write_text("[V source.md:42] [V]. [V broken:line] [V", encoding="utf-8")
        check(verify(), "report edited after fingerprint")
        failed = generate(1, "--rewrite")
        check(failed[0]["hallucinated"] == 4, "malformed, unterminated and out-of-range tags")
        draft = report.with_suffix(".verified.md")
        draft.replace(report)
        check(verify(), "draft requires a fresh fingerprint")
        check(generate(0)[0]["h_tags"] == 4 and not verify(), "explicit downgrade")
        report.write_text("[V source.md:2]", encoding="utf-8")
        generate(1)
        check(any("UNVERIFIED-V" in err for err in verify()), "accurate record of failed citation")
        report.write_text("[V source.md:1]", encoding="utf-8")
        generate(0)
        check(not verify(), "corrected citation")
    if failures:
        print("verify_evidence self-test: FAIL", *failures, sep="\n", file=sys.stderr)
        return 1
    print("verify_evidence self-test: PASS (source scope, fingerprint replay, explicit downgrades)")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Sovereign-Gauntlet evidence verifier")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--report", type=Path, help="Single lens report to verify")
    src.add_argument("--reports-dir", type=Path, help="Directory of lens reports (*.md)")
    src.add_argument("--self-test", action="store_true", help="Run offline controls")
    p.add_argument("--evidence-root", type=Path,
                   help="Root against which relative [V path:line] paths resolve")
    p.add_argument("--rewrite", action="store_true",
                   help="Emit a <report>.verified.md with [H] downgrades applied")
    p.add_argument("--json", action="store_true",
                   help="Emit just the fingerprint array to stdout and the table to stderr")
    args = p.parse_args(argv)

    if args.self_test:
        return self_test()
    if args.evidence_root is None:
        p.error("--evidence-root is required for reports")
    if not args.evidence_root.is_dir():
        print(f"ERROR: --evidence-root not found: {args.evidence_root}", file=sys.stderr)
        return 2

    reports: list[Path] = []
    if args.report:
        if not args.report.is_file():
            print(f"ERROR: report not found: {args.report}", file=sys.stderr)
            return 2
        reports = [args.report]
    else:
        if not args.reports_dir.is_dir():
            print(f"ERROR: reports-dir not found: {args.reports_dir}", file=sys.stderr)
            return 2
        reports = sorted(args.reports_dir.glob("*.md"))
        if not reports:
            print(f"ERROR: no *.md reports in {args.reports_dir}", file=sys.stderr)
            return 2

    if ((args.reports_dir and args.reports_dir.is_symlink())
            or any(r.is_symlink() or not r.is_file() for r in reports)):
        print("ERROR: expected local reports, with no symbolic links", file=sys.stderr)
        return 2

    try:
        fingerprints = [verify_report(r, args.evidence_root) for r in reports]
        for r, fp in zip(reports, fingerprints):
            if fp.hallucinated:
                print(_failed_tags(fp), file=sys.stderr)
                if args.rewrite:
                    out = rewrite_report(r, fp)
                    print(f"Review downgrade draft {out}, replace {r} if appropriate, "
                          "then keep drafts outside reports/.", file=sys.stderr)
    except (OSError, UnicodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    table_out = sys.stderr if args.json else sys.stdout
    print("# Sovereign Fingerprint\n", file=table_out)
    print(render_fingerprint_table(fingerprints), file=table_out)
    if args.json:
        print(json.dumps([asdict(fp) for fp in fingerprints], indent=2))

    return int(any(fp.hallucinated for fp in fingerprints))


if __name__ == "__main__":
    raise SystemExit(main())
