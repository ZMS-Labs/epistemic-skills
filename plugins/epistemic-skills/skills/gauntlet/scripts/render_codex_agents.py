#!/usr/bin/env python3
"""Create missing Codex role files or compare them with this package."""
from __future__ import annotations

import argparse
import json
import sys
import tomllib
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
AGENTS_ROOT = SKILL_ROOT.parent.parent / "agents"
ROLES = {f"gauntlet-{suffix}" for suffix in
         ("adversary", "arbitrator", "constructive", "generator", "metatextual")}


def parse_role(path: Path) -> tuple[str, str, str]:
    source = path.read_text(encoding="utf-8")
    if not source.startswith("---\n") or "\n---\n" not in source[4:]:
        raise ValueError(f"missing YAML frontmatter: {path}")
    frontmatter, body = source[4:].split("\n---\n", 1)
    fields: dict[str, str] = {}
    for line in frontmatter.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            if key.strip() in fields:
                raise ValueError(f"duplicate field in {path.name}")
            fields[key.strip()] = value.strip()
    name = fields.get("name", "")
    description = fields.get("description", "")
    if name != path.stem or not description or body.count("{{PERSONA_SPEC}}") != 1:
        raise ValueError(f"check role name, description and persona slot in {path.name}")
    return name, description, body.strip() + "\n"


def render(name: str, description: str, instructions: str) -> str:
    return (
        "# Generated from the canonical epistemic-skills Markdown role.\n"
        "# Re-run render_codex_agents.py after upgrading the plugin.\n"
        f"name = {json.dumps(name, ensure_ascii=False)}\n"
        f"description = {json.dumps(description, ensure_ascii=False)}\n"
        f"developer_instructions = {json.dumps(instructions, ensure_ascii=False)}\n"
    )


def expected_files() -> dict[str, bytes]:
    paths = sorted(AGENTS_ROOT.glob("gauntlet-*.md"))
    if {p.stem for p in paths} != ROLES:
        raise ValueError("expected the five canonical Gauntlet roles")
    return {p.stem + ".toml": render(*parse_role(p)).encode("utf-8") for p in paths}


def reject_link(path: Path) -> None:
    if path.is_symlink() or (hasattr(path, "is_junction") and path.is_junction()):
        raise ValueError(f"check linked path separately: {path.name}")


def check_path(path: Path, directory: bool = False) -> bool:
    reject_link(path)
    if not path.exists():
        return False
    if directory:
        if path.is_dir():
            return True
    elif path.is_file() and path.stat().st_nlink == 1:
        return True
    raise ValueError(f"unexpected file type or link: {path.name}")


def other_declarations(agents: Path, managed: dict[str, bytes]):
    """Include nested backups, even if their filenames match managed files."""
    pending = [agents] if agents.exists() else []
    while pending:
        directory = pending.pop()
        for path in sorted(directory.iterdir()):
            if directory == agents and path.name in managed:
                continue
            reject_link(path)
            if path.is_dir():
                pending.append(path)
            elif path.suffix.lower() == ".toml":
                yield path


def conflicts(agents: Path, managed: dict[str, bytes], home: Path | None) -> bool:
    """Inspect local declarations only. Never print the contents of user files."""
    config = home / "config.toml" if home else None
    paths = list(other_declarations(agents, managed))
    if config:
        paths.append(config)
    conflict = False
    for path in paths:
        if not check_path(path):
            continue
        try:
            with path.open("rb") as stream:
                data = tomllib.load(stream)
        except ValueError:
            raise ValueError(f"cannot check TOML in {path.name}") from None
        if path == config:
            declared = data.get("agents", {})
            if not isinstance(declared, dict):
                raise ValueError("cannot check agents in config.toml")
            names = ROLES.intersection(declared)
        else:
            name = data.get("name")
            names = {name.strip()} & ROLES if isinstance(name, str) else set()
        for name in sorted(names):
            label = "config.toml" if path == config else path.relative_to(agents)
            print(f"conflict: {name} also declared in {label}", file=sys.stderr)
            conflict = True
    return conflict


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--out", type=Path, help="agents directory, create missing files only")
    target.add_argument("--check-home", type=Path, metavar="DIR",
                        help="read only: check DIR/agents and competing names there and in DIR/config.toml")
    parser.add_argument("--check", action="store_true", help="compare the five --out files without writing")
    args = parser.parse_args()

    try:
        files = expected_files()
        home = args.check_home
        if home:
            check_path(home, directory=True)
        out = home / "agents" if home else args.out
        check_path(out, directory=True)
        missing = []
        different = False
        for filename, expected in files.items():
            path = out / filename
            if not check_path(path):
                missing.append(filename)
                status = "missing"
            elif path.read_bytes() != expected:
                status = "different"
                different = True
            else:
                status = "current"
            print(f"{status}: {filename}")
        if home or (missing and not args.check):
            different = conflicts(out, files, home) or different
        if args.check or home:
            print("Checked local files and declared names only." if home else "Checked five role paths only.")
            return int(different or bool(missing))
        if different:
            print("No files written. Review differences and move old copies outside the agents directory "
                  "before retrying, or use materialized roles.", file=sys.stderr)
            return 1
        if missing:
            out.mkdir(parents=True, exist_ok=True)
            for filename in missing:
                with (out / filename).open("xb") as stream:
                    stream.write(files[filename])
                print(f"render-codex-agents: wrote {out / filename}")
    except (OSError, ValueError) as exc:
        print(f"render-codex-agents: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
