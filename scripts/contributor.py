#!/usr/bin/env python3
"""Resolve the active contributor, register contributors, set Git authorship, and audit changes before they land on main."""

from __future__ import annotations

import argparse
import json
import os
import pwd
import re
import shlex
import stat
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = Path(__file__).resolve().with_name('contributors.json')
CONFIG_DIRNAME = 'minetique'
ENV_CONTRIBUTOR = 'MINETIQUE_CONTRIBUTOR'
ENV_ALLOW_OVERRIDE = 'MINETIQUE_ALLOW_AUTHOR_OVERRIDE'

DOCTRINE_FILES = {'AGENTS.md', 'ARCHITECTURE.md', 'SOUL.md', 'workflows.md', 'index.md'}
TOOLING_PREFIXES = ('scripts/', '.github/', '.githooks/', '.agents/', '.claude/')
TOOLING_FILES = {'pyproject.toml', 'uv.lock', '.gitignore', '.python-version'}

ID_RE = re.compile(r'^[a-z0-9-]+$')
AUTHOR_RE = re.compile(r'^(.+?)\s*<([^<>@\s]+@[^<>@\s]+)>$')
NOREPLY_GH_RE = re.compile(r'^(?:\d+\+)?([a-z0-9-]+)@users\.noreply\.github\.com$', re.I)
TRAILER_RE = re.compile(r'^(?:Minetique-)?Contributor:\s*([a-z0-9-]+)\s*$', re.I | re.M)
FENCE_RE = re.compile(r'```.*?```', re.DOTALL)
ENTITY_ROUTE_RE = re.compile(r'^- \[\[([^\]|]+)', re.M)

ATTRIBUTION_VERBS = 'decided|approved|confirmed|directed|ruled|set|chose|requested|rejected|retired|prefers|requires'
ATTRIBUTION_NOUNS = 'decision|direction|rule|word|words|preference|correction|approval|choice'
MIN_NAME_LENGTH = 3

EMPTY_REGISTRY_ADJUSTMENT = (
    'No contributors are registered yet: offer $vault-setup, or run '
    '`python3 scripts/contributor.py register --self --owner --id <id> --name "<Full Name>" --email <email>`.'
)
UNVERIFIED_ADJUSTMENT = 'Unverified operator: ask who is speaking before attributing a claim, commit, or decision.'


@dataclass
class ResolvedContributor:
    contributor: dict | None
    source: str
    local_adjustments: list[str]

    @property
    def id(self) -> str:
        return self.contributor['id'] if self.contributor else 'unknown'

    @property
    def is_owner(self) -> bool:
        return bool(self.contributor and self.contributor.get('owner'))

    @property
    def adjustments(self) -> list[str]:
        if self.contributor:
            base = list(self.contributor.get('adjustments', []))
        elif self.source == 'empty_registry':
            base = [EMPTY_REGISTRY_ADJUSTMENT]
        else:
            base = [UNVERIFIED_ADJUSTMENT]
        for item in self.local_adjustments:
            if item not in base:
                base.append(item)
        return base


def attribution_names(contributor: dict) -> list[str]:
    """Names that identify a contributor in prose: full name, first name, and declared aliases."""
    names: set[str] = set()
    full = str(contributor.get('name', '')).strip()
    if full:
        names.add(full)
        first = full.split()[0]
        if len(first) >= MIN_NAME_LENGTH:
            names.add(first)
    for alias in contributor.get('aliases', []):
        if isinstance(alias, str) and len(alias.strip()) >= MIN_NAME_LENGTH:
            names.add(alias.strip())
    return sorted(names, key=len, reverse=True)


def build_attribution_re(names: list[str]) -> re.Pattern | None:
    """Match claims that attribute a decision, approval, or correction to one of `names`.

    Gates ("needs X's approval"), conditionals ("if X wants"), and paths are excluded.
    """
    if not names:
        return None
    n = '(?:' + '|'.join(re.escape(name) for name in names) + ')'
    return re.compile(
        rf'\(\s*{n}\s*(?:,|\b[^)\n]{{0,60}}\b20\d\d\b)'
        rf'|(?<!\bif\s)(?<!\bwhether\s)\b{n}\s+(?:{ATTRIBUTION_VERBS})\b'
        rf'|\b(?:approved|decided|confirmed|directed)\s+by\s+{n}\b'
        rf"|(?<!\bneeds\s)(?<!\bneed\s)(?<!\bawaiting\s)(?<!\bwithout\s)\b{n}'s\s+(?:{ATTRIBUTION_NOUNS})\b"
    )


class Registry:
    def __init__(self, data: dict):
        self.contributors: list[dict] = data.get('contributors', []) or []
        self.by_id: dict[str, dict] = {}
        self.by_os_user: dict[str, dict] = {}
        self.by_email: dict[str, dict] = {}
        self.by_github: dict[str, dict] = {}
        self.personal_areas: dict[str, str] = {}
        self.attribution_patterns: list[tuple[str, re.Pattern]] = []
        for c in self.contributors:
            cid = c['id']
            self.by_id[cid] = c
            self.personal_areas[cid] = cid
            ctx = str(c.get('context_path') or '')
            parts = Path(ctx).parts
            if len(parts) >= 2 and parts[0] == 'wiki':
                area = parts[1][:-3] if len(parts) == 2 and parts[1].endswith('.md') else parts[1]
                self.personal_areas[area] = cid
            for u in c.get('os_users', []):
                self.by_os_user[u] = c
            for e in c.get('emails', []):
                self.by_email[e.lower()] = c
            for g in c.get('github', []):
                self.by_github[g.lower()] = c
            pattern = build_attribution_re(attribution_names(c))
            if pattern is not None:
                self.attribution_patterns.append((cid, pattern))

    @classmethod
    def load(cls, path: Path = REGISTRY_PATH) -> 'Registry':
        if not path.is_file():
            return cls({'contributors': []})
        return cls(json.loads(path.read_text(encoding='utf-8')))

    @property
    def owners(self) -> list[str]:
        return [c['id'] for c in self.contributors if c.get('owner')]

    def is_owner(self, cid: str) -> bool:
        c = self.by_id.get(cid)
        return bool(c and c.get('owner'))

    def match_email(self, email: str | None) -> dict | None:
        if not email:
            return None
        norm = email.strip().lower()
        if norm in self.by_email:
            return self.by_email[norm]
        m = NOREPLY_GH_RE.match(norm)
        if m:
            return self.by_github.get(m.group(1).lower())
        return None


def parse_git_author(spec: str) -> tuple[str, str]:
    m = AUTHOR_RE.match(spec.strip())
    if not m:
        raise ValueError(f'invalid git_author format: {spec!r}')
    return m.group(1).strip(), m.group(2).strip()


def git_out(root: Path, *args: str, check: bool = True) -> str:
    proc = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f'git {" ".join(args)} failed')
    return proc.stdout


def global_git_email(home_dir: Path | None = None) -> str | None:
    env = dict(os.environ)
    if home_dir is not None:
        env['HOME'] = str(home_dir)
    proc = subprocess.run(['git', 'config', '--global', '--get', 'user.email'], capture_output=True, text=True, env=env)
    return proc.stdout.strip() if proc.returncode == 0 and proc.stdout.strip() else None


def local_config_path(home_dir: Path) -> Path:
    return home_dir / '.config' / CONFIG_DIRNAME / 'contributor.json'


def read_local_config(home_dir: Path, euid: int) -> tuple[str | None, list[str]]:
    cfg = local_config_path(home_dir)
    try:
        st = cfg.lstat()
    except OSError:
        return None, []
    if stat.S_ISLNK(st.st_mode) or st.st_uid != euid or (st.st_mode & 0o002):
        return None, []
    try:
        data = json.loads(cfg.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return None, []
    cid = data.get('id')
    adj = [s for s in data.get('adjustments', []) if isinstance(s, str) and s.strip()]
    return (cid.strip() if isinstance(cid, str) and cid.strip() else None), adj


def write_local_config(home_dir: Path, euid: int, cid: str) -> Path:
    cfg_path = local_config_path(home_dir)
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    existing_adj: list[str] = []
    if cfg_path.is_file():
        _, existing_adj = read_local_config(home_dir, euid)
    payload: dict = {'id': cid}
    if existing_adj:
        payload['adjustments'] = existing_adj
    cfg_path.write_text(json.dumps(payload, indent=2) + '\n', encoding='utf-8')
    os.chmod(cfg_path, 0o600)
    return cfg_path


def resolve_active(
    registry: Registry,
    *,
    explicit_id: str | None = None,
    euid: int | None = None,
    os_user: str | None = None,
    home_dir: Path | None = None,
    git_global_email: str | None = None,
) -> ResolvedContributor:
    if explicit_id:
        c = registry.by_id.get(explicit_id)
        if not c:
            raise ValueError(f'unknown contributor id: {explicit_id}')
        return ResolvedContributor(c, f'arg={explicit_id}', [])

    if not registry.contributors:
        return ResolvedContributor(None, 'empty_registry', [])

    if euid is None:
        euid = os.geteuid()
    if euid == 0:
        return ResolvedContributor(None, 'shared_root', [])

    if os_user is None:
        os_user = pwd.getpwuid(euid).pw_name
    if home_dir is None:
        home_dir = Path(pwd.getpwuid(euid).pw_dir)

    local_id, local_adj = read_local_config(home_dir, euid)
    if local_id:
        c = registry.by_id.get(local_id)
        if c:
            return ResolvedContributor(c, f'local_config={local_id}', local_adj)
        return ResolvedContributor(None, f'unknown_local_id={local_id}', local_adj)

    env_id = os.environ.get(ENV_CONTRIBUTOR, '').strip()
    if env_id:
        c = registry.by_id.get(env_id)
        if c:
            return ResolvedContributor(c, f'env={env_id}', local_adj)
        return ResolvedContributor(None, f'unknown_env={env_id}', local_adj)

    if git_global_email is None:
        git_global_email = global_git_email(home_dir)

    os_match = registry.by_os_user.get(os_user)
    email_match = registry.match_email(git_global_email)

    if os_match and email_match and os_match['id'] != email_match['id']:
        return ResolvedContributor(
            None,
            f"conflict:os_user={os_user}({os_match['id']})!=global_email={git_global_email}({email_match['id']})",
            local_adj,
        )
    if os_match:
        return ResolvedContributor(os_match, f'os_user={os_user}', local_adj)
    if email_match:
        return ResolvedContributor(email_match, f'global_email={git_global_email}', local_adj)
    return ResolvedContributor(None, f'unmapped:os_user={os_user}', local_adj)


def load_entity_slugs(root: Path) -> set[str]:
    entity_index = root / 'indexes' / 'entities.md'
    if not entity_index.is_file():
        return set()
    text = FENCE_RE.sub('', entity_index.read_text(encoding='utf-8'))
    slugs = set()
    for target in ENTITY_ROUTE_RE.findall(text):
        m = re.fullmatch(r'wiki/([a-z0-9-]+)/\1', target)
        if m:
            slugs.add(m.group(1))
    return slugs


def classify_area(path: str, registry: Registry, entity_slugs: set[str]) -> str:
    if path in DOCTRINE_FILES:
        return 'doctrine'
    if path in TOOLING_FILES or path.startswith(TOOLING_PREFIXES):
        return 'tooling'
    if path.startswith('indexes/'):
        return 'index'
    parts = Path(path).parts
    if len(parts) >= 2 and parts[0] == 'skills':
        return f'skill:{parts[1]}'
    if parts and parts[0] == 'wiki':
        if len(parts) == 1:
            return 'shared:wiki'
        subject = parts[1][:-3] if len(parts) == 2 and parts[1].endswith('.md') else parts[1]
        if subject in registry.personal_areas:
            return f'personal:{registry.personal_areas[subject]}'
        if subject in entity_slugs:
            return f'entity:{subject}'
        return f'shared:{subject}'
    return 'other'


def prior_file_owners(root: Path, paths: list[str], at_ref: str, registry: Registry) -> dict[str, Counter]:
    owners: dict[str, Counter] = defaultdict(Counter)
    if not paths:
        return owners
    # Empty repositories have no HEAD yet.
    chk = subprocess.run(['git', '-C', str(root), 'rev-parse', '--verify', '--quiet', at_ref], capture_output=True)
    if chk.returncode != 0:
        return owners
    out = git_out(root, 'log', at_ref, '--no-merges', '--format=@@COMMIT@@\t%ae\t%an', '--name-only', '--', *paths, check=False)
    current = 'unknown'
    for raw in out.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith('@@COMMIT@@\t'):
            _, email, name = line.split('\t', 2)
            c = registry.match_email(email)
            current = c['id'] if c else (name.strip() or email.strip() or 'unknown')
        else:
            owners[line][current] += 1
    return owners


def format_owner_counts(counts: Counter) -> str:
    if not counts:
        return 'new'
    return ', '.join(f'{k}:{v}' for k, v in counts.most_common(3))


def snippet_around(text: str, pattern: re.Pattern, width: int = 110) -> str:
    clean = ' '.join(text.strip().split())
    if len(clean) <= width:
        return clean
    m = pattern.search(clean)
    s, e = (m.start(), m.end()) if m else (0, 0)
    half = max(10, (width - (e - s)) // 2)
    lo = max(0, s - half)
    hi = min(len(clean), lo + width)
    lo = max(0, hi - width)
    prefix = '…' if lo > 0 else ''
    suffix = '…' if hi < len(clean) else ''
    return f'{prefix}{clean[lo:hi]}{suffix}'


def added_lines_by_file(diff_text: str) -> dict[str, set[str]]:
    by_file: dict[str, set[str]] = defaultdict(set)
    current_file = ''
    for line in diff_text.splitlines():
        if line.startswith('+++ b/'):
            current_file = line[6:]
            continue
        if line.startswith('+++ ') or line.startswith('--- ') or not line.startswith('+'):
            continue
        norm = ' '.join(line[1:].strip().split())
        if norm:
            by_file[current_file].add(norm)
    return by_file


def find_attribution_claims(
    diff_text: str,
    registry: Registry,
    surviving: dict[str, set[str]] | None = None,
) -> list[tuple[str, str, str]]:
    """Return (file, attributed contributor id, snippet) for added lines that attribute a claim to a contributor."""
    hits: list[tuple[str, str, str]] = []
    current_file = ''
    for line in diff_text.splitlines():
        if line.startswith('+++ b/'):
            current_file = line[6:]
            continue
        if line.startswith('+++ ') or line.startswith('--- ') or not line.startswith('+'):
            continue
        added = line[1:]
        norm = ' '.join(added.strip().split())
        if surviving is not None and norm not in surviving.get(current_file, set()):
            continue
        for cid, pattern in registry.attribution_patterns:
            if pattern.search(added):
                hits.append((current_file, cid, snippet_around(added, pattern)))
    return hits


def attribution_signal(registry: Registry, attributed: str, detail: str) -> dict:
    owner = registry.is_owner(attributed)
    return {
        'severity': 'HIGH' if owner else 'REVIEW',
        'kind': 'owner-attribution-by-other' if owner else 'attribution-by-other',
        'detail': detail,
    }


def resolve_commit_author(registry: Registry, email: str, name: str, body: str = '') -> str:
    for tid in TRAILER_RE.findall(body):
        if tid.lower() in registry.by_id:
            return tid.lower()
    c = registry.match_email(email)
    return c['id'] if c else f'unknown ({name} <{email}>)'


def pending_entries(root: Path) -> list[tuple[str, str]]:
    raw = subprocess.run(
        ['git', '-C', str(root), 'status', '--porcelain=v1', '-z', '--untracked-files=all'],
        check=True,
        capture_output=True,
    ).stdout.decode('utf-8', errors='replace')
    fields = raw.split('\0')
    entries: list[tuple[str, str]] = []
    i = 0
    while i < len(fields):
        item = fields[i]
        i += 1
        if not item:
            continue
        status, path = item[:2], item[3:]
        if 'R' in status or 'C' in status:
            i += 1
        entries.append((status.strip() or status, path))
    return entries


def uid_to_contributor(uid: int, registry: Registry) -> str:
    if uid == 0:
        return 'root'
    try:
        uname = pwd.getpwuid(uid).pw_name
    except KeyError:
        return f'uid:{uid}'
    c = registry.by_os_user.get(uname)
    return c['id'] if c else f'os:{uname}'


def is_guidance_area(area: str) -> bool:
    return area.startswith('skill:') or area.startswith('shared:') or area == 'index'


def audit_working_tree(root: Path, registry: Registry, active: ResolvedContributor) -> dict:
    entries = pending_entries(root)
    entity_slugs = load_entity_slugs(root)
    tracked_paths = [p for st, p in entries if st != '??']
    prior = prior_file_owners(root, tracked_paths, 'HEAD', registry)

    cfg_proc = subprocess.run(['git', '-C', str(root), 'config', '--get', 'user.email'], capture_output=True, text=True)
    cfg_email = cfg_proc.stdout.strip() if cfg_proc.returncode == 0 else ''
    cfg_contrib = registry.match_email(cfg_email)
    cfg_id = cfg_contrib['id'] if cfg_contrib else (f'unmapped ({cfg_email})' if cfg_email else 'unset')

    areas: dict[str, dict] = defaultdict(lambda: {'files': [], 'disk_owners': Counter(), 'prior': Counter()})
    signals: list[dict] = []

    if entries and active.id != cfg_id:
        signals.append({
            'severity': 'HIGH',
            'kind': 'author-mismatch',
            'detail': f'active contributor is {active.id}, repo git user.email resolves to {cfg_id}; commit with contributor.py author-args',
        })

    disk_owners_all: Counter = Counter()
    doctrine_by_owner: dict[str, list[str]] = defaultdict(list)
    for status, path in entries:
        full = root / path
        disk_owner = active.id
        if full.exists() or full.is_symlink():
            disk_owner = uid_to_contributor(full.lstat().st_uid, registry)
        disk_owners_all[disk_owner] += 1
        area = classify_area(path, registry, entity_slugs)
        bucket = areas[area]
        bucket['files'].append(path)
        bucket['disk_owners'][disk_owner] += 1
        bucket['prior'].update(prior.get(path, Counter()))

        effective_owner = disk_owner if disk_owner in registry.by_id else active.id
        if area in ('doctrine', 'tooling'):
            doctrine_by_owner[effective_owner].append(path)
        elif area.startswith('personal:'):
            target_person = area.split(':', 1)[1]
            if effective_owner != target_person:
                signals.append({
                    'severity': 'HIGH',
                    'kind': 'cross-personal-context',
                    'detail': f'{path} edited by {effective_owner} (owner: {target_person})',
                })
        elif not registry.is_owner(effective_owner) and is_guidance_area(area):
            signals.append({
                'severity': 'REVIEW',
                'kind': 'shared-guidance',
                'detail': f'{path} [{area}] by {effective_owner} (prior: {format_owner_counts(prior.get(path, Counter()))})',
            })

    for owner, dpaths in sorted(doctrine_by_owner.items()):
        signals.insert(0, {
            'severity': 'HIGH',
            'kind': 'doctrine-or-tooling',
            'detail': f'by {owner} ({len(dpaths)} files): {", ".join(sorted(dpaths))}',
        })

    if len(disk_owners_all) > 1:
        owners_str = ', '.join(f'{k}:{v}' for k, v in disk_owners_all.most_common())
        signals.append({'severity': 'HIGH', 'kind': 'mixed-disk-owners', 'detail': f'working tree has files owned by multiple users ({owners_str})'})

    # Claims attributed to a contributor must come from that contributor's own session.
    if registry.attribution_patterns and entries:
        diff_chunks = [
            git_out(root, 'diff', '--unified=0', check=False),
            git_out(root, 'diff', '--cached', '--unified=0', check=False),
        ]
        for st, path in entries:
            if st == '??' and (root / path).is_file() and (root / path).stat().st_size < 512 * 1024:
                raw = (root / path).read_bytes()
                if b'\0' not in raw[:4096]:
                    added = '\n'.join('+' + ln for ln in raw.decode('utf-8', errors='ignore').splitlines())
                    diff_chunks.append(f'+++ b/{path}\n{added}')
        for path, attributed, snippet in find_attribution_claims('\n'.join(diff_chunks), registry):
            full = root / path
            file_owner = uid_to_contributor(full.lstat().st_uid, registry) if full.exists() else active.id
            if file_owner != attributed or active.id != attributed:
                signals.append(attribution_signal(
                    registry,
                    attributed,
                    f'{path} attributes to {attributed} (operator={active.id}, file_owner={file_owner}): {snippet}',
                ))

    area_rows = [
        {
            'area': area,
            'files': len(info['files']),
            'contributors': format_owner_counts(info['disk_owners']),
            'prior_owners': format_owner_counts(info['prior']),
            'sample_paths': info['files'][:4],
        }
        for area, info in sorted(areas.items())
    ]
    return {
        'mode': 'working-tree',
        'active_contributor': active.id,
        'git_config_contributor': cfg_id,
        'total_files': len(entries),
        'contributors': dict(disk_owners_all),
        'areas': area_rows,
        'signals': signals,
    }


def parse_range_endpoints(root: Path, rev_range: str) -> tuple[str, str]:
    if '...' in rev_range:
        left, right = rev_range.split('...', 1)
    elif '..' in rev_range:
        left, right = rev_range.split('..', 1)
    else:
        left, right = f'{rev_range}~1', rev_range
    left = left or 'HEAD'
    right = right or 'HEAD'
    mb = git_out(root, 'merge-base', left, right).strip()
    tip = git_out(root, 'rev-parse', right).strip()
    return mb, tip


def audit_ranges(root: Path, registry: Registry, ranges: list[str]) -> dict:
    entity_slugs = load_entity_slugs(root)
    contributor_commits: Counter = Counter()
    contributor_added: Counter = Counter()
    contributor_deleted: Counter = Counter()
    file_contributors: dict[str, Counter] = defaultdict(Counter)
    file_lines: dict[str, list[int]] = defaultdict(lambda: [0, 0])
    prior_all: dict[str, Counter] = defaultdict(Counter)
    signals: list[dict] = []

    for rev_range in ranges:
        mb, tip = parse_range_endpoints(root, rev_range)
        net_diff_text = git_out(root, 'diff', '--unified=0', f'{mb}..{tip}', check=False)
        surviving_added = added_lines_by_file(net_diff_text)
        # \x1e starts each commit record so numstat output stays inside its record.
        log_raw = git_out(
            root,
            'log',
            '--no-merges',
            f'{mb}..{tip}',
            '--format=%x1e%H%x1f%ae%x1f%an%x1f%B%x1f',
            '--numstat',
        )
        for block in log_raw.split('\x1e'):
            if not block.strip():
                continue
            parts = block.split('\x1f', 4)
            if len(parts) != 5:
                continue
            sha, email, name, body, numstat_section = parts
            numstat_lines = [
                ln.strip() for ln in numstat_section.splitlines() if re.match(r'^(\d+|-)\t(\d+|-)\t', ln.strip())
            ]
            cid = resolve_commit_author(registry, email, name, body)
            contributor_commits[cid] += 1
            if cid.startswith('unknown'):
                signals.append({'severity': 'HIGH', 'kind': 'unknown-git-author', 'detail': f'{sha[:7]} authored by {cid}'})

            commit_files: list[str] = []
            for ns in reversed(numstat_lines):
                add_s, del_s, raw_path = ns.split('\t', 2)
                path = re.sub(r'\{[^}]* => ([^}]*)\}', r'\1', raw_path)
                if ' => ' in path:
                    path = path.split(' => ', 1)[1]
                added = int(add_s) if add_s.isdigit() else 0
                deleted = int(del_s) if del_s.isdigit() else 0
                contributor_added[cid] += added
                contributor_deleted[cid] += deleted
                file_contributors[path][cid] += 1
                commit_files.append(path)

            if registry.attribution_patterns and commit_files:
                c_diff = git_out(root, 'show', '--format=', '--unified=0', sha, '--', *commit_files, check=False)
                for path, attributed, snippet in find_attribution_claims(c_diff, registry, surviving=surviving_added):
                    if attributed != cid:
                        signals.append(attribution_signal(
                            registry,
                            attributed,
                            f'{sha[:7]} ({cid}) in {path} attributes to {attributed}: {snippet}',
                        ))

        # Net surviving diff between merge-base and tip.
        net_numstat = git_out(root, 'diff', '--numstat', f'{mb}..{tip}')
        net_paths: list[str] = []
        for line in net_numstat.splitlines():
            if not line.strip():
                continue
            add_s, del_s, raw_path = line.split('\t', 2)
            path = re.sub(r'\{[^}]* => ([^}]*)\}', r'\1', raw_path)
            if ' => ' in path:
                path = path.split(' => ', 1)[1]
            net_paths.append(path)
            file_lines[path][0] += int(add_s) if add_s.isdigit() else 0
            file_lines[path][1] += int(del_s) if del_s.isdigit() else 0

        for p, cnt in prior_file_owners(root, net_paths, mb, registry).items():
            prior_all[p].update(cnt)

    areas: dict[str, dict] = defaultdict(lambda: {'files': [], 'added': 0, 'deleted': 0, 'contributors': Counter(), 'prior': Counter()})
    doctrine_by_owner: dict[str, list[str]] = defaultdict(list)
    for path in sorted(file_lines):
        added, deleted = file_lines[path]
        area = classify_area(path, registry, entity_slugs)
        contribs = file_contributors.get(path, Counter())
        prior = prior_all.get(path, Counter())
        bucket = areas[area]
        bucket['files'].append(path)
        bucket['added'] += added
        bucket['deleted'] += deleted
        bucket['contributors'].update(contribs)
        bucket['prior'].update(prior)

        non_owners = [c for c in contribs if not registry.is_owner(c)]
        all_contribs = ', '.join(contribs.keys()) or 'unknown'
        if area in ('doctrine', 'tooling'):
            doctrine_by_owner[all_contribs].append(path)
        elif area.startswith('personal:'):
            target_person = area.split(':', 1)[1]
            others = [c for c in contribs if c != target_person]
            if others:
                signals.append({
                    'severity': 'HIGH',
                    'kind': 'cross-personal-context',
                    'detail': f'{path} edited by {", ".join(others)} (owner: {target_person})',
                })
        elif non_owners and is_guidance_area(area):
            signals.append({
                'severity': 'REVIEW',
                'kind': 'shared-guidance',
                'detail': f'{path} [{area}] by {", ".join(non_owners)} (prior: {format_owner_counts(prior)})',
            })

    for owner, dpaths in sorted(doctrine_by_owner.items()):
        signals.insert(0, {
            'severity': 'HIGH',
            'kind': 'doctrine-or-tooling',
            'detail': f'by {owner} ({len(dpaths)} files): {", ".join(sorted(dpaths))}',
        })

    deduped_signals: list[dict] = []
    seen = set()
    for s in signals:
        key = (s['severity'], s['kind'], s['detail'])
        if key not in seen:
            seen.add(key)
            deduped_signals.append(s)

    return {
        'mode': 'range',
        'ranges': ranges,
        'total_files': len(file_lines),
        'contributors': [
            {
                'contributor': cid,
                'commits': commits,
                'added': contributor_added[cid],
                'deleted': contributor_deleted[cid],
            }
            for cid, commits in contributor_commits.most_common()
        ],
        'areas': [
            {
                'area': area,
                'files': len(info['files']),
                'added': info['added'],
                'deleted': info['deleted'],
                'contributors': format_owner_counts(info['contributors']),
                'prior_owners': format_owner_counts(info['prior']),
                'sample_paths': info['files'][:4],
            }
            for area, info in sorted(areas.items())
        ],
        'signals': deduped_signals,
    }


def render_audit_text(report: dict) -> str:
    lines: list[str] = []
    if report['mode'] == 'working-tree':
        lines.append(
            f"Audit (working-tree): {report['total_files']} pending files | "
            f"active={report['active_contributor']} | git_config={report['git_config_contributor']}"
        )
    else:
        lines.append(f"Audit ({', '.join(report['ranges'])}): {report['total_files']} net files changed")
        if report['contributors']:
            c_str = ', '.join(
                f"{c['contributor']} ({c['commits']}c +{c['added']}/-{c['deleted']})" for c in report['contributors']
            )
            lines.append(f'Contributors: {c_str}')

    if report['areas']:
        lines.append('\nAreas touched:')
        for a in report['areas']:
            delta = f" (+{a['added']}/-{a['deleted']})" if 'added' in a else ''
            lines.append(
                f"  {a['area']}  [{a['files']} files{delta}]  by={a['contributors']}  prior={a['prior_owners']}"
            )

    lines.append('\nCredibility & ownership signals:')
    if not report['signals']:
        lines.append('  none')
    else:
        for s in report['signals']:
            lines.append(f"  [{s['severity']}] {s['kind']}: {s['detail']}")
    return '\n'.join(lines)


def render_audit_markdown(report: dict) -> str:
    lines = ['### Contributor & Credibility Summary', '']
    if report['mode'] == 'working-tree':
        lines.append(
            f"- **Pending files:** {report['total_files']} | **Active contributor:** `{report['active_contributor']}` | "
            f"**Git config:** `{report['git_config_contributor']}`"
        )
    else:
        lines.append(f"- **Range:** `{', '.join(report['ranges'])}` ({report['total_files']} net files)")
        if report['contributors']:
            c_str = ', '.join(
                f"`{c['contributor']}` ({c['commits']} commits, +{c['added']}/-{c['deleted']})"
                for c in report['contributors']
            )
            lines.append(f'- **Contributors:** {c_str}')

    if report['areas']:
        lines += ['', '| Area | Files | Contributors | Prior file owners |', '| :--- | ---: | :--- | :--- |']
        for a in report['areas']:
            f_col = f"{a['files']} (+{a['added']}/-{a['deleted']})" if 'added' in a else str(a['files'])
            lines.append(f"| `{a['area']}` | {f_col} | `{a['contributors']}` | `{a['prior_owners']}` |")

    lines += ['', '#### Review Signals']
    if not report['signals']:
        lines.append('- None')
    else:
        for s in report['signals']:
            lines.append(f"- **[{s['severity']}] `{s['kind']}`** — {s['detail']}")
    return '\n'.join(lines)


def cmd_whoami(args: argparse.Namespace, registry: Registry) -> int:
    resolved = resolve_active(registry, explicit_id=args.contributor)
    if getattr(args, 'json', False):
        payload = {
            'id': resolved.id,
            'name': resolved.contributor['name'] if resolved.contributor else None,
            'git_author': resolved.contributor['git_author'] if resolved.contributor else None,
            'owner': resolved.is_owner,
            'source': resolved.source,
            'context_path': resolved.contributor.get('context_path') if resolved.contributor else None,
            'adjustments': resolved.adjustments,
        }
        print(json.dumps(payload, indent=2))
        return 0

    if resolved.contributor:
        c = resolved.contributor
        print(f"contributor: {c['id']} ({c['name']}) [{resolved.source}]")
    else:
        print(f'contributor: unknown [{resolved.source}]')
    print(f"owner: {'yes' if resolved.is_owner else 'no'}")
    if resolved.adjustments:
        print('adjustments:')
        for item in resolved.adjustments:
            print(f'  - {item}')
    return 0


def cmd_author_args(args: argparse.Namespace, registry: Registry) -> int:
    resolved = resolve_active(registry, explicit_id=args.contributor)
    if not resolved.contributor:
        print(
            f'contributor is unknown ({resolved.source}); pass --contributor <id> after confirming who is committing.',
            file=sys.stderr,
        )
        return 1
    name, email = parse_git_author(resolved.contributor['git_author'])
    if args.format == 'author':
        print(f'{name} <{email}>')
    elif args.format == 'env':
        pairs = [
            f'GIT_AUTHOR_NAME={shlex.quote(name)}',
            f'GIT_AUTHOR_EMAIL={shlex.quote(email)}',
            f'GIT_COMMITTER_NAME={shlex.quote(name)}',
            f'GIT_COMMITTER_EMAIL={shlex.quote(email)}',
        ]
        print(' '.join(pairs))
    else:
        print(shlex.join(['-c', f'user.name={name}', '-c', f'user.email={email}']))
    return 0


def check_commit_author(
    registry: Registry,
    active: ResolvedContributor,
    author_email: str | None,
    allow_override: bool = False,
) -> tuple[bool, str]:
    if allow_override:
        return True, 'override allowed'
    commit_contrib = registry.match_email(author_email)
    commit_id = commit_contrib['id'] if commit_contrib else None
    if not active.contributor:
        return (
            False,
            f'active OS contributor is unknown ({active.source}); commit explicitly with '
            f'{ENV_ALLOW_OVERRIDE}=1 git -c user.name=... -c user.email=... commit',
        )
    if commit_id == active.id:
        return True, f'matched {active.id}'
    if active.is_owner and commit_id is not None:
        return True, f'owner preserving contributor author {commit_id}'
    fix = shlex.join(['python3', 'scripts/contributor.py', 'author-args'])
    return (
        False,
        f'commit author ({author_email or "unset"}) does not match active contributor {active.id}; '
        f'use git $({fix}) commit ...',
    )


def cmd_check_commit_author(args: argparse.Namespace, registry: Registry, root: Path) -> int:
    active = resolve_active(registry, explicit_id=args.contributor)
    author_email = os.environ.get('GIT_AUTHOR_EMAIL', '').strip()
    if not author_email:
        proc = subprocess.run(['git', '-C', str(root), 'config', '--get', 'user.email'], capture_output=True, text=True)
        author_email = proc.stdout.strip() if proc.returncode == 0 else ''
    allow = os.environ.get(ENV_ALLOW_OVERRIDE, '').strip() == '1'
    ok, msg = check_commit_author(registry, active, author_email, allow_override=allow)
    if not ok:
        print(f'commit-author check failed: {msg}', file=sys.stderr)
        return 1
    return 0


def register_contributor(
    data: dict,
    *,
    cid: str,
    name: str,
    emails: list[str],
    git_author: str | None = None,
    os_users: list[str] | None = None,
    github: list[str] | None = None,
    owner: bool = False,
    context_path: str | None = None,
    aliases: list[str] | None = None,
    adjustments: list[str] | None = None,
) -> dict:
    """Return a new registry dict with one contributor added; raise ValueError on invalid or duplicate input."""
    if not ID_RE.match(cid):
        raise ValueError(f'invalid contributor id {cid!r}: use lowercase letters, digits, and hyphens')
    name = name.strip()
    if not name:
        raise ValueError('contributor name is required')
    emails = [e.strip() for e in emails if e and e.strip()]
    if git_author:
        _, author_email = parse_git_author(git_author)
        if author_email.lower() not in {e.lower() for e in emails}:
            emails.insert(0, author_email)
    elif emails:
        git_author = f'{name} <{emails[0]}>'
    else:
        raise ValueError('pass --email or --git-author so commits can be attributed')
    parse_git_author(git_author)

    contributors = list(data.get('contributors', []) or [])
    taken_ids = {c['id'] for c in contributors}
    taken_os = {u for c in contributors for u in c.get('os_users', [])}
    taken_emails = {e.lower() for c in contributors for e in c.get('emails', [])}
    taken_gh = {g.lower() for c in contributors for g in c.get('github', [])}
    if cid in taken_ids:
        raise ValueError(f'contributor id already registered: {cid}')
    for u in os_users or []:
        if u in taken_os:
            raise ValueError(f'os user already registered: {u}')
    for e in emails:
        if e.lower() in taken_emails:
            raise ValueError(f'email already registered: {e}')
    for g in github or []:
        if g.lower() in taken_gh:
            raise ValueError(f'github handle already registered: {g}')

    entry: dict = {'id': cid, 'name': name}
    if owner:
        entry['owner'] = True
    entry['git_author'] = git_author
    entry['os_users'] = list(os_users or [])
    entry['github'] = list(github or [])
    entry['emails'] = emails
    if aliases:
        entry['aliases'] = [a.strip() for a in aliases if a.strip()]
    if context_path:
        entry['context_path'] = context_path
    entry['adjustments'] = [a.strip() for a in (adjustments or []) if a.strip()]
    return {**data, 'contributors': [*contributors, entry]}


def cmd_register(args: argparse.Namespace, root: Path) -> int:
    reg_path = root / 'scripts' / 'contributors.json'
    data = json.loads(reg_path.read_text(encoding='utf-8')) if reg_path.is_file() else {'contributors': []}
    euid = os.geteuid()
    os_users = list(args.os_user or [])
    if args.self and euid != 0:
        current = pwd.getpwuid(euid).pw_name
        if current not in os_users:
            os_users.append(current)
    try:
        updated = register_contributor(
            data,
            cid=args.id,
            name=args.name,
            emails=list(args.email or []),
            git_author=args.git_author,
            os_users=os_users,
            github=list(args.github or []),
            owner=args.owner,
            context_path=args.context_path,
            aliases=list(args.alias or []),
            adjustments=list(args.adjustment or []),
        )
    except ValueError as exc:
        print(f'register failed: {exc}', file=sys.stderr)
        return 1
    reg_path.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    notes = [f'registered {args.id}' + (' as owner' if args.owner else '')]
    if not data.get('contributors') and not args.owner:
        notes.append('warning: the first contributor is usually the owner; rerun with --owner if that is you')
    if args.context_path and not (root / args.context_path).is_file():
        notes.append(f'warning: context_path {args.context_path} does not exist yet; create it before validating')
    if args.self and euid != 0:
        home_dir = Path(pwd.getpwuid(euid).pw_dir)
        cfg = write_local_config(home_dir, euid, args.id)
        notes.append(f'wrote {cfg}')
    print('; '.join(notes))
    return 0


def cmd_setup(args: argparse.Namespace, registry: Registry, root: Path) -> int:
    euid = os.geteuid()
    if args.contributor and euid != 0:
        if args.contributor not in registry.by_id:
            print(f'unknown contributor id: {args.contributor}', file=sys.stderr)
            return 1
        write_local_config(Path(pwd.getpwuid(euid).pw_dir), euid, args.contributor)

    resolved = resolve_active(registry, explicit_id=args.contributor)
    if not resolved.contributor:
        print(f'cannot setup unknown contributor ({resolved.source}); pass --contributor <id>.', file=sys.stderr)
        return 1

    git_entry = root / '.git'
    git_dir = Path(git_out(root, 'rev-parse', '--git-common-dir').strip())
    if not git_dir.is_absolute():
        git_dir = (root / git_dir).resolve()

    notes: list[str] = [f"resolved contributor: {resolved.id} ({resolved.contributor['git_author']})"]
    if git_entry.exists() and git_dir.stat().st_uid == euid and euid != 0:
        name, email = parse_git_author(resolved.contributor['git_author'])
        git_out(root, 'config', 'user.name', name)
        git_out(root, 'config', 'user.email', email)
        notes.append('set repo git user.name and user.email')
    else:
        notes.append('skipped repo git user.name/email (shared or foreign-owned .git); use contributor.py author-args per commit')

    hook_proc = subprocess.run(['git', '-C', str(root), 'config', 'core.hooksPath', '.githooks'], capture_output=True, text=True)
    if hook_proc.returncode == 0:
        notes.append('enabled .githooks/pre-commit author guard')
    print('; '.join(notes))
    return 0


def cmd_audit(args: argparse.Namespace, registry: Registry, root: Path) -> int:
    if args.range:
        report = audit_ranges(root, registry, args.range)
    else:
        active = resolve_active(registry, explicit_id=args.contributor)
        report = audit_working_tree(root, registry, active)

    if args.json:
        print(json.dumps(report, indent=2))
    elif args.markdown:
        print(render_audit_markdown(report))
    else:
        print(render_audit_text(report))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contributor', help='Explicit contributor id override')
    parser.add_argument('--root', type=Path, default=ROOT, help='Repository root path')
    sub = parser.add_subparsers(dest='cmd')

    p_who = sub.add_parser('whoami', help='Print the active contributor, owner status, and session adjustments')
    p_who.add_argument('--contributor', help='Explicit contributor id override')
    p_who.add_argument('--json', action='store_true')

    p_reg = sub.add_parser('register', help='Add a contributor to scripts/contributors.json')
    p_reg.add_argument('--id', required=True, help='Short lowercase id, e.g. ada')
    p_reg.add_argument('--name', required=True, help='Full name as it appears in prose and commits')
    p_reg.add_argument('--email', action='append', help='Email used in commits (repeatable)')
    p_reg.add_argument('--git-author', help='Commit identity "Name <email>" (defaults to name and first email)')
    p_reg.add_argument('--os-user', action='append', help='OS account name that identifies this contributor (repeatable)')
    p_reg.add_argument('--github', action='append', help='GitHub handle (repeatable)')
    p_reg.add_argument('--alias', action='append', help='Other name used for this person in prose (repeatable)')
    p_reg.add_argument('--context-path', help='Personal page, e.g. wiki/ada/ada.md')
    p_reg.add_argument('--adjustment', action='append', help='Session adjustment agents apply for this person (repeatable)')
    p_reg.add_argument('--owner', action='store_true', help='Mark as a vault owner (holds approval gates)')
    p_reg.add_argument('--self', action='store_true', help='Also map the current OS user and write the local config')

    p_auth = sub.add_parser('author-args', help='Print Git authorship flags for the active contributor')
    p_auth.add_argument('--contributor', help='Explicit contributor id override')
    p_auth.add_argument('--format', choices=['git-c', 'author', 'env'], default='git-c')

    p_chk = sub.add_parser('check-commit-author', help='Verify the commit author matches the active contributor')
    p_chk.add_argument('--contributor', help='Explicit contributor id override')

    p_set = sub.add_parser('setup', help='Configure local contributor identity and the Git author guard')
    p_set.add_argument('--contributor', help=f'Save contributor id in ~/.config/{CONFIG_DIRNAME}/contributor.json')

    p_aud = sub.add_parser('audit', help='Summarize contributor ownership and credibility signals before main')
    p_aud.add_argument('--contributor', help='Explicit contributor id override for working-tree audit')
    p_aud.add_argument('--range', nargs='+', help='One or more Git revision ranges (e.g. origin/main..HEAD)')
    p_aud.add_argument('--markdown', action='store_true', help='Render GitHub-flavored Markdown summary')
    p_aud.add_argument('--json', action='store_true', help='Render JSON output')
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = args.root.resolve()
    cmd = args.cmd or 'whoami'
    if cmd == 'register':
        return cmd_register(args, root)
    reg_path = (root / 'scripts' / 'contributors.json') if (root / 'scripts' / 'contributors.json').is_file() else REGISTRY_PATH
    registry = Registry.load(reg_path)
    if cmd == 'whoami':
        return cmd_whoami(args, registry)
    if cmd == 'author-args':
        return cmd_author_args(args, registry)
    if cmd == 'check-commit-author':
        return cmd_check_commit_author(args, registry, root)
    if cmd == 'setup':
        return cmd_setup(args, registry, root)
    if cmd == 'audit':
        return cmd_audit(args, registry, root)
    parser.error(f'unknown command: {cmd}')
    return 2


if __name__ == '__main__':
    sys.exit(main())
