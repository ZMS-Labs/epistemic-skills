#!/usr/bin/env python3
"""Emit canonical usage instructions through verified SessionStart contracts.

No session ledger: replaying a lifecycle event must remain safe after context
loss. Fingerprints expose duplicate/mixed copies without guessing host memory.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path
import sys

MAX_BODY_BYTES = 65536
SOURCES = {'codex': {'startup', 'resume', 'clear', 'compact'},
           'claude': {'startup', 'resume', 'clear', 'compact', 'fork'}}
FALLBACK = ('Epistemic usage delivery unavailable or unverified. Explicitly load the current '
            'skills/epistemic/SKILL.md from the selected installation before '
            'claiming its use. using-epistemic-skills maps to epistemic in '
            'documentation only. Continue unrelated authorized work.')


def load_usage_context(plugin_root: Path) -> str:
    path = plugin_root / 'skills' / 'epistemic' / 'SKILL.md'
    with path.open('rb') as stream:
        body = stream.read(MAX_BODY_BYTES + 1)
    if len(body) > MAX_BODY_BYTES:
        raise ValueError('canonical usage body exceeds delivery bound')
    text = body.decode('utf-8')
    # Check the package's simple frontmatter and document shape only. Preserve
    # every original byte for delivery and the optional caller-supplied pin.
    lines = text.splitlines()
    if not lines or lines[0] != '---' or '---' not in lines[1:] or '\0' in text:
        raise ValueError('missing or malformed usage frontmatter')
    end = lines.index('---', 1)
    fields = {}
    for line in lines[1:end]:
        if not line.strip() or line.startswith('  '):
            continue  # Nested metadata cannot supply the canonical identity.
        key, sep, value = line.partition(':')
        if (not sep or (value and not value.startswith(' ')) or key in fields
                or not re.fullmatch(r'[a-z][a-z0-9_-]*', key)):
            raise ValueError('malformed or duplicate usage field')
        fields[key] = value.strip()
    description = fields.get('description', '')
    if description[:1] in {'"', "'"}:
        if len(description) < 2 or description[-1] != description[0]:
            raise ValueError('unclosed usage description')
        description = description[1:-1]
    if (fields.get('name') != 'epistemic' or description.startswith('#')
            or not any(c.isalnum() for c in description)):
        raise ValueError('missing usage description or wrong skill identity')
    body = [line.strip() for line in lines[end + 1:] if line.strip()]
    if (not body or body[0] != '# Using Epistemic Skills'
            or not any(not line.startswith(('#', '<!--')) and any(c.isalpha() for c in line)
                       for line in body[1:])):
        raise ValueError('missing usage heading or instructions')
    return text


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON field')
        result[key] = value
    return result


def _invalid_number(token):
    raise ValueError('invalid JSON number')


def _read_object(stream):
    try:
        data = json.load(stream, object_pairs_hook=_unique_fields, parse_constant=_invalid_number)
    except RecursionError as exc:
        raise ValueError('excessive JSON nesting') from exc
    if not isinstance(data, dict):
        raise ValueError('expected a JSON object')
    return data


def _check_manifests(plugin_root, harness, require_manifest):
    directories = {host: plugin_root / f'.{host}-plugin' for host in SOURCES}
    if not require_manifest and not any(d.exists() for d in directories.values()):
        return
    versions = set()
    for host, directory in directories.items():
        if host != harness and not directory.exists():
            continue
        with (directory / 'plugin.json').open(encoding='utf-8') as stream:
            data = _read_object(stream)
        version = data.get('version')
        if (data.get('name') != 'epistemic-skills' or not isinstance(version, str)
                or not re.fullmatch(r'[0-9]+(?:\.[0-9]+){2}(?:[-+][0-9A-Za-z.+-]+)?', version)):
            raise ValueError('invalid installed host manifest name or version')
        versions.add(version)
    if len(versions) > 1:
        raise ValueError('installed host manifest versions disagree')


def render(plugin_root: Path, harness: str, payload: dict,
           expected_sha256: str | None = None, *, require_manifest: bool = False) -> dict:
    # Standalone test fixtures may have no plugin manifests. Installed hooks
    # always require the selected harness manifest.
    if (not isinstance(payload, dict) or payload.get('hook_event_name') != 'SessionStart'
            or not isinstance(payload.get('source'), str) or payload['source'] not in SOURCES[harness]):
        raise ValueError('unsupported lifecycle event/source')
    _check_manifests(plugin_root, harness, require_manifest)
    body = load_usage_context(plugin_root)
    digest = hashlib.sha256(body.encode('utf-8')).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256:
        raise ValueError('canonical usage fingerprint differs from selected source')
    provenance = 'Source unpinned. Fingerprint identifies bytes only. ' if expected_sha256 is None else ''
    context = (f'[epistemic-usage sha256={digest}]\n{provenance}'
               'Reuse identical usage guidance already in context; do not repeat its '
               'acknowledgment. If fingerprints disagree, explicitly select the current '
               'installation before relying on either copy.\n' + body)
    return {'hookSpecificOutput': {'hookEventName': 'SessionStart',
                                  'additionalContext': context}}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--harness', choices=sorted(SOURCES), required=True)
    parser.add_argument('--expected-sha256')
    args = parser.parse_args(argv)
    try:
        payload = _read_object(sys.stdin)
        result = render(Path(__file__).resolve().parent.parent, args.harness,
                        payload, args.expected_sha256, require_manifest=True)
    except (OSError, ValueError) as exc:
        # Context delivery must never impersonate a mission-custody refusal.
        # A visible warning + explicit fallback preserves ordinary authorized work.
        reason = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        result = {'systemMessage': f'Epistemic usage hook: {reason}. {FALLBACK}',
                  'hookSpecificOutput': {'hookEventName': 'SessionStart',
                                         'additionalContext': FALLBACK}}
    print(json.dumps(result, ensure_ascii=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
