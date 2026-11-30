#!/usr/bin/env python3
"""Validate a Minetique vault's structural invariants and report optional hygiene signals."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
AUTHOR_RE = re.compile(r'^.+?\s*<[^<>@\s]+@[^<>@\s]+>$')
FENCE_RE = re.compile(r'```.*?```', re.DOTALL)
INLINE_CODE_RE = re.compile(r'`[^`\n]*`')
MD_LINK_RE = re.compile(r'(?<!!)\[[^\]]+\]\(([^)#\s]+)(?:#[^)]*)?\)')
SKILL_INDEX_RE = re.compile(r'`skills/([^/`]+)/`')
SKILL_REF_RE = re.compile(r'`\$([a-z][a-z0-9]*(?:-[a-z0-9]+)+)`')
FRONTMATTER_RE = re.compile(r'\A---\s*\n(.*?)\n---\s*(?:\n|\Z)', re.DOTALL)
FRONTMATTER_NAME_RE = re.compile(r'^name:\s*(.+?)\s*$', re.MULTILINE)
ENTITY_ROUTE_RE = re.compile(r'^- \[\[([^\]|]+)', re.MULTILINE)
MIGRATION_RESIDUE_RE = re.compile(r'^##\s+Preserved\s+(?:migration predecessor|source detail)\b', re.MULTILINE)
EXCLUDED_ACTIVE_PARTS = {'sources', 'outputs', '__legacy'}
BLOAT_THRESHOLD_BYTES = 25_000
SKILL_BLOAT_BYTES = 15_000
SKILL_DESC_MAX_CHARS = 650
ACTIVE_BLOB_THRESHOLD_BYTES = 1_000_000


def strip_code(text: str) -> str:
    """Drop fenced blocks and replace inline code with a token, so `[`$skill`](path)` links survive but examples do not."""
    return INLINE_CODE_RE.sub('code', FENCE_RE.sub('', text))


def validate_contributors(root: Path, errors: list[str]) -> None:
    cfg_path = root / 'scripts' / 'contributors.json'
    if not cfg_path.is_file():
        return
    try:
        data = json.loads(cfg_path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc:
        errors.append(f'invalid JSON in scripts/contributors.json: {exc}')
        return
    entries = data.get('contributors')
    if not isinstance(entries, list):
        errors.append('scripts/contributors.json must contain a contributors list')
        return
    if not entries:
        # A fresh vault has no contributors until $vault-setup registers the owner.
        return

    ids, os_users, emails, githubs = set(), set(), set(), set()
    owner_count = 0
    for item in entries:
        cid = item.get('id', '')
        if not re.fullmatch(r'[a-z0-9-]+', str(cid)):
            errors.append(f'invalid contributor id in scripts/contributors.json: {cid!r}')
            continue
        if cid in ids:
            errors.append(f'duplicate contributor id: {cid}')
        ids.add(cid)
        owner = item.get('owner', False)
        if not isinstance(owner, bool):
            errors.append(f'contributor {cid} owner must be true or false')
        elif owner:
            owner_count += 1
        if not item.get('name') or not isinstance(item.get('name'), str):
            errors.append(f'contributor {cid} missing name')
        git_author = item.get('git_author', '')
        if not isinstance(git_author, str) or not AUTHOR_RE.match(git_author.strip()):
            errors.append(f'contributor {cid} has invalid git_author: {git_author!r}')
        for u in item.get('os_users', []):
            if u in os_users:
                errors.append(f'duplicate contributor os_user: {u}')
            os_users.add(u)
        for e in item.get('emails', []):
            low = str(e).lower()
            if low in emails:
                errors.append(f'duplicate contributor email: {e}')
            emails.add(low)
        for g in item.get('github', []):
            low = str(g).lower()
            if low in githubs:
                errors.append(f'duplicate contributor github handle: {g}')
            githubs.add(low)
        for key in ('adjustments', 'aliases'):
            values = item.get(key, [])
            if not isinstance(values, list) or not all(isinstance(s, str) and s.strip() for s in values):
                errors.append(f'contributor {cid} {key} must be a list of non-empty strings')
        ctx = item.get('context_path')
        if ctx and not (root / ctx).is_file():
            errors.append(f'contributor {cid} missing context_path: {ctx}')

    if owner_count < 1:
        errors.append('scripts/contributors.json must mark at least one contributor with "owner": true')


def validate_relative_links(root: Path, errors: list[str]) -> None:
    targets: list[Path] = []
    for name in ['AGENTS.md', 'ARCHITECTURE.md', 'workflows.md', 'index.md', 'README.md', 'CONTRIBUTING.md']:
        p = root / name
        if p.is_file():
            targets.append(p)
    indexes_dir = root / 'indexes'
    if indexes_dir.is_dir():
        targets.extend(sorted(indexes_dir.glob('*.md')))
    skills_dir = root / 'skills'
    if skills_dir.is_dir():
        for fp in sorted(skills_dir.rglob('*.md')):
            rel = fp.relative_to(root)
            if 'templates' in rel.parts:
                continue
            targets.append(fp)
    wiki_dir = root / 'wiki'
    if wiki_dir.is_dir():
        for fp in sorted(wiki_dir.rglob('*.md')):
            rel = fp.relative_to(root)
            if any(part in EXCLUDED_ACTIVE_PARTS for part in rel.parts):
                continue
            targets.append(fp)

    for fp in targets:
        text = strip_code(fp.read_text(encoding='utf-8', errors='ignore'))
        for match in MD_LINK_RE.finditer(text):
            href = match.group(1).strip()
            if not href or href.startswith(('http://', 'https://', 'mailto:', 'file://', '/')):
                continue
            resolved = (fp.parent / unquote(href)).resolve()
            if not resolved.exists():
                rel_fp = fp.relative_to(root)
                errors.append(f'broken relative link in {rel_fp}: {href}')


def validate_skill_references(root: Path, canonical_skills: set[str], errors: list[str]) -> None:
    targets: list[Path] = []
    skills_dir = root / 'skills'
    if skills_dir.is_dir():
        targets.extend(sorted(skills_dir.rglob('*.md')))
    for name in ['AGENTS.md', 'workflows.md', 'ARCHITECTURE.md', 'README.md']:
        p = root / name
        if p.is_file():
            targets.append(p)
    for fp in targets:
        text = FENCE_RE.sub('', fp.read_text(encoding='utf-8', errors='ignore'))
        rel_fp = fp.relative_to(root)
        for match in SKILL_REF_RE.finditer(text):
            ref = match.group(1)
            if ref not in canonical_skills:
                errors.append(f'unknown skill reference in {rel_fp}: ${ref}')


def validate_structure(root: Path) -> tuple[list[str], int, int]:
    errors: list[str] = []
    required = [
        'AGENTS.md',
        'SOUL.md',
        'workflows.md',
        'index.md',
        'wiki',
        'skills',
        'indexes/entities.md',
        'scripts/contributor.py',
        'scripts/contributors.json',
    ]
    for name in required:
        if not (root / name).exists():
            errors.append(f'missing required path: {name}')

    validate_contributors(root, errors)

    # Canonical skills must be complete packages whose frontmatter name matches the directory.
    skills_dir = root / 'skills'
    canonical_skills: set[str] = set()
    if skills_dir.is_dir():
        for child in sorted(skills_dir.iterdir()):
            if child.name == '.DS_Store':
                continue
            if not child.is_dir():
                errors.append(f'unexpected non-directory in skills/: {child.name}')
                continue
            canonical_skills.add(child.name)
            skill_md = child / 'SKILL.md'
            if not skill_md.is_file():
                errors.append(f'skill missing SKILL.md: skills/{child.name}')
            else:
                front = FRONTMATTER_RE.match(skill_md.read_text(encoding='utf-8', errors='ignore'))
                m = FRONTMATTER_NAME_RE.search(front.group(1)) if front else None
                declared = m.group(1).strip().strip('"\'') if m else None
                if declared != child.name:
                    errors.append(f'skill frontmatter name must be {child.name!r}: skills/{child.name}/SKILL.md declares {declared!r}')
            if not (child / 'agents' / 'openai.yaml').is_file():
                errors.append(f'skill missing agents/openai.yaml: skills/{child.name}')

    # Keep indexes/skills.md aligned with skills/ when present.
    skills_index = root / 'indexes' / 'skills.md'
    if skills_index.is_file():
        indexed_skills = set(SKILL_INDEX_RE.findall(skills_index.read_text(encoding='utf-8')))
        for missing in sorted(canonical_skills - indexed_skills):
            errors.append(f'skill missing from indexes/skills.md: skills/{missing}/')
        for stale in sorted(indexed_skills - canonical_skills):
            errors.append(f'indexes/skills.md lists nonexistent skill: skills/{stale}/')

    # Runtime adapters are single directory symlinks to the canonical skills tree.
    for adapter in ['.agents/skills', '.claude/skills']:
        path = root / adapter
        if not path.is_symlink():
            errors.append(f'{adapter} must be a symlink to ../skills')
        elif Path(os.readlink(path)) != Path('../skills'):
            errors.append(f'{adapter} points to {os.readlink(path)}; expected ../skills')

    # Entity membership comes from routing, not from assuming every wiki folder is an entity.
    entity_index = root / 'indexes' / 'entities.md'
    entity_profiles: set[str] = set()
    if entity_index.is_file():
        text = FENCE_RE.sub('', entity_index.read_text(encoding='utf-8'))
        for target in ENTITY_ROUTE_RE.findall(text):
            if not re.fullmatch(r'wiki/([a-z0-9-]+)/\1', target):
                errors.append(f'invalid canonical entity route: {target}; expected wiki/<slug>/<slug>')
                continue
            if target in entity_profiles:
                errors.append(f'duplicate entity route: {target}')
            entity_profiles.add(target)
            profile = root / f'{target}.md'
            if not profile.is_file():
                errors.append(f'entity missing canonical profile: {target}.md')

    for retired in ['clients', 'wiki/clients', 'wiki/entities', 'wiki/concepts']:
        if (root / retired).exists():
            errors.append(f'type wrapper must not exist: {retired}/; file directly by subject under wiki/')

    validate_skill_references(root, canonical_skills, errors)
    validate_relative_links(root, errors)

    return errors, len(canonical_skills), len(entity_profiles)


def audit_hygiene(root: Path) -> dict[str, list]:
    report: dict[str, list] = {
        'bloated_wiki': [],
        'in_review': [],
        'migration_residue': [],
        'large_active_blobs': [],
        'oversized_skills': [],
    }
    wiki_dir = root / 'wiki'
    if wiki_dir.is_dir():
        for fp in sorted(wiki_dir.rglob('*')):
            if not fp.is_file() or fp.name == '.DS_Store':
                continue
            rel = fp.relative_to(root)
            if any(part in EXCLUDED_ACTIVE_PARTS for part in rel.parts):
                continue
            size = fp.stat().st_size
            if fp.suffix == '.md':
                if size > BLOAT_THRESHOLD_BYTES:
                    report['bloated_wiki'].append((str(rel), size))
                text = fp.read_text(encoding='utf-8', errors='ignore')
                if re.search(r'^status:\s*in-review\b', text[:400], re.MULTILINE):
                    report['in_review'].append(str(rel))
                if MIGRATION_RESIDUE_RE.search(text):
                    report['migration_residue'].append(str(rel))
            elif size > ACTIVE_BLOB_THRESHOLD_BYTES:
                report['large_active_blobs'].append((str(rel), size))

    skills_dir = root / 'skills'
    if skills_dir.is_dir():
        for fp in sorted(skills_dir.glob('*/SKILL.md')):
            rel = fp.relative_to(root)
            size = fp.stat().st_size
            text = fp.read_text(encoding='utf-8', errors='ignore')
            desc_match = re.search(r'^description:\s*(.+)$', text[:1500], re.MULTILINE)
            desc_len = len(desc_match.group(1).strip()) if desc_match else 0
            if size > SKILL_BLOAT_BYTES or desc_len > SKILL_DESC_MAX_CHARS:
                report['oversized_skills'].append((str(rel), size, desc_len))

    report['bloated_wiki'].sort(key=lambda item: item[1], reverse=True)
    report['large_active_blobs'].sort(key=lambda item: item[1], reverse=True)
    report['oversized_skills'].sort(key=lambda item: item[1], reverse=True)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', action='store_true', help='Report active bloat, migration residue, large non-markdown blobs, oversized skills, and in-review handoffs.')
    args = parser.parse_args(argv)

    errors, skills, entities = validate_structure(ROOT)
    if args.audit:
        audit = audit_hygiene(ROOT)
        print('Hygiene audit (active paths outside sources/outputs/__legacy):')
        print(f'  Active wiki pages over {BLOAT_THRESHOLD_BYTES // 1000} KB: {len(audit["bloated_wiki"])}')
        for rel, size in audit['bloated_wiki']:
            print(f'    - {rel} ({size / 1024:.1f} KB)')
        print(f'  Active wiki pages with migration residue headings: {len(audit["migration_residue"])}')
        for rel in audit['migration_residue']:
            print(f'    - {rel}')
        print(f'  Active non-markdown files over 1 MB: {len(audit["large_active_blobs"])}')
        for rel, size in audit['large_active_blobs']:
            print(f'    - {rel} ({size / (1024 * 1024):.2f} MB)')
        print(f'  SKILL.md over {SKILL_BLOAT_BYTES // 1000} KB or frontmatter description > {SKILL_DESC_MAX_CHARS} chars: {len(audit["oversized_skills"])}')
        for rel, size, desc_len in audit['oversized_skills']:
            print(f'    - {rel} ({size / 1024:.1f} KB, desc {desc_len} chars)')
        print(f'  Pages marked status: in-review: {len(audit["in_review"])}')
        for rel in audit['in_review']:
            print(f'    - {rel}')
        print()

    if errors:
        print('Repository structure validation failed:\n')
        for error in errors:
            print(f'- {error}')
        return 1
    print(f'Repository structure OK: {skills} skills and {entities} entity profiles validated.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
