#!/usr/bin/env python3
"""Group pending Git changes into working sets and flag files that need inspection.

Flags are leads, not verdicts: a flagged file may be fine and an unflagged file may
still hold sensitive data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

SECRET_PATTERNS = {
    'stripe-key': re.compile(r'\b[sr]k_(?:live|test)_[A-Za-z0-9]{16,}'),
    'stripe-webhook-secret': re.compile(r'\bwhsec_[A-Za-z0-9]{16,}'),
    'github-token': re.compile(r'\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}'),
    'slack-token': re.compile(r'\bxox[abprs]-[A-Za-z0-9-]{10,}'),
    'aws-key': re.compile(r'\bAKIA[0-9A-Z]{16}\b'),
    'private-key': re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    'bearer-literal': re.compile(r'Bearer [A-Za-z0-9._~+/-]{24,}'),
    'zapier-catch-hook': re.compile(r'hooks\.zapier\.com/hooks/catch/\d+/[A-Za-z0-9]+'),
    'assigned-secret': re.compile(
        r'''(?i)["']?(?:api[_-]?key|secret|token|password|passwd)["']?\s*[:=]\s*["'][A-Za-z0-9._~+/=-]{16,}["']'''
    ),
}
EMAIL = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
PLACEHOLDER_EMAIL = re.compile(r'@(?:example\.(?:com|org|net|invalid)|[a-z0-9.-]+\.invalid|test\.com|domain\.com|email\.com)$', re.I)
# Fixture and placeholder values deliberately shaped like credentials.
PLACEHOLDER_SECRET = re.compile(r'fixture|placeholder|example|redacted|dummy|<[^>]*>', re.I)
SCAN_LIMIT = 5 * 1024 * 1024


def git(root: Path, *args: str) -> bytes:
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True).stdout


def pending_paths(root: Path) -> list[tuple[str, str]]:
    """Return (status, path) for every staged, unstaged, or untracked change."""
    fields = git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all').decode().split('\0')
    entries, i = [], 0
    while i < len(fields):
        item = fields[i]
        i += 1
        if not item:
            continue
        status, path = item[:2], item[3:]
        if 'R' in status or 'C' in status:
            i += 1  # skip the rename/copy source path
        entries.append((status, path))
    return entries


def tracked_blobs(root: Path) -> dict[str, str]:
    blobs = {}
    for line in git(root, 'ls-files', '-s', '-z').decode().split('\0'):
        if line:
            meta, path = line.split('\t', 1)
            blobs.setdefault(meta.split()[1], path)
    return blobs


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def working_set(root: Path, path: str) -> tuple[str, bool]:
    """Nearest ancestor directory with a README.md, or the file's own directory."""
    parent = Path(path).parent
    for candidate in [parent, *parent.parents]:
        if candidate == Path('.'):
            break
        if (root / candidate / 'README.md').is_file():
            return candidate.as_posix(), True
    return parent.as_posix(), False


def scan(data: bytes) -> tuple[list[str], int]:
    if len(data) > SCAN_LIMIT or b'\0' in data[:8192]:
        return [], 0
    text = data.decode('utf-8', errors='ignore')
    secrets = [name for name, pattern in SECRET_PATTERNS.items()
               if any(not PLACEHOLDER_SECRET.search(m.group(0)) for m in pattern.finditer(text))]
    emails = {e for e in EMAIL.findall(text) if not PLACEHOLDER_EMAIL.search(e)}
    return secrets, len(emails)


def inventory(root: Path, large_kb: int) -> dict:
    tracked = tracked_blobs(root)
    sets: dict[str, dict] = {}
    files, by_blob = [], defaultdict(list)
    for status, path in pending_paths(root):
        file = root / path
        record = {'path': path, 'status': status.strip() or status, 'bytes': 0, 'flags': []}
        name, has_readme = working_set(root, path)
        if file.is_file():
            data = file.read_bytes()
            record['bytes'] = len(data)
            secrets, emails = scan(data)
            record['flags'] += [f'secret:{s}' for s in secrets]
            if emails:
                record['flags'].append(f'emails:{emails}')
            if len(data) >= large_kb * 1024:
                record['flags'].append('large')
            blob = blob_id(data)
            by_blob[blob].append(path)
            if blob in tracked and tracked[blob] != path:
                record['flags'].append(f'duplicate-of-tracked:{tracked[blob]}')
        group = sets.setdefault(name, {'set': name, 'has_readme': has_readme, 'files': 0, 'bytes': 0,
                                       'status': defaultdict(int), 'ext': defaultdict(int), 'flagged': 0})
        group['files'] += 1
        group['bytes'] += record['bytes']
        group['status'][record['status']] += 1
        group['ext'][Path(path).suffix.lstrip('.') or '(none)'] += 1
        group['flagged'] += bool(record['flags'])
        files.append(record)
    duplicates = [paths for paths in by_blob.values() if len(paths) > 1]
    return {
        'totals': {'files': len(files), 'bytes': sum(f['bytes'] for f in files), 'sets': len(sets)},
        'sets': sorted(sets.values(), key=lambda s: s['set']),
        'flagged': [f for f in files if f['flags']],
        'duplicate_groups': sorted(duplicates),
    }


def kb(n: int) -> str:
    return f'{n / 1024:,.0f}K'


def render(report: dict) -> str:
    t = report['totals']
    out = [f"Pending: {t['files']} files, {kb(t['bytes'])}, {t['sets']} working sets\n",
           'Working sets (README = nearest README.md groups the set):']
    for s in report['sets']:
        status = ' '.join(f'{k}:{v}' for k, v in sorted(s['status'].items()))
        ext = ' '.join(f'{k}:{v}' for k, v in sorted(s['ext'].items(), key=lambda kv: -kv[1]))
        readme = 'README' if s['has_readme'] else 'no-README'
        flagged = f" flagged:{s['flagged']}" if s['flagged'] else ''
        out.append(f"  {s['set']}  [{s['files']} files, {kb(s['bytes'])}, {readme}, {status}{flagged}]  {ext}")
    if report['flagged']:
        out.append('\nFlagged files (inspect; flags are leads):')
        out += [f"  {f['path']}  {', '.join(f['flags'])}" for f in report['flagged']]
    if report['duplicate_groups']:
        out.append('\nByte-identical pending files:')
        for group in report['duplicate_groups']:
            out.append('  ' + group[0])
            out += [f'    = {p}' for p in group[1:]]
    return '\n'.join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', nargs='?', default='.', help='repository path (default: current directory)')
    parser.add_argument('--large-kb', type=int, default=1024, help='flag files at least this size (default 1024)')
    parser.add_argument('--json', action='store_true', help='emit JSON')
    args = parser.parse_args()
    root = Path(git(Path(args.root), 'rev-parse', '--show-toplevel').decode().strip())
    report = inventory(root, args.large_kb)
    print(json.dumps(report, indent=2) if args.json else render(report))
    return 0


if __name__ == '__main__':
    sys.exit(main())
