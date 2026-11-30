#!/usr/bin/env python3
"""Inventory candidate knowledge sources on this machine without reading their contents.

Finds agent instruction files, agent memories, transcripts and skills, note vaults, chat and app
exports, handoff-style documents, and markdown-heavy folders under a root (default: the home
directory). Reports metadata only (kind, path, file count, bytes, last modified) so the person can
approve what gets read. Run with `python3 -I`.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

SKIP_DIRS = {
    'node_modules', '.git', '.hg', '.svn', '__pycache__', '.venv', 'venv', 'env', 'site-packages',
    'dist', 'build', '.next', '.nuxt', 'target', 'Pods', 'DerivedData', '.gradle', '.m2', '.cargo',
    '.rustup', '.npm', '.pnpm-store', '.yarn', '.cache', 'Caches', 'Library', 'Applications',
    'Movies', 'Music', 'Pictures', 'Photos Library.photoslibrary', '.Trash', '.local', '.docker',
    'vendor', 'bower_components', '.terraform', '.tox', '.mypy_cache', '.pytest_cache', 'go',
}
# Hidden directories worth entering: agent configs and repository instruction folders.
HIDDEN_ALLOWED = {
    '.claude', '.codex', '.gemini', '.cursor', '.github', '.continue', '.roo', '.kiro', '.windsurf',
    '.junie', '.config', '.opencode', '.aider',
}
INSTRUCTION_FILES = {
    'AGENTS.md', 'AGENT.md', 'CLAUDE.md', 'CLAUDE.local.md', 'GEMINI.md', '.cursorrules',
    '.windsurfrules', '.clinerules', 'CONVENTIONS.md', 'copilot-instructions.md', '.goosehints',
}
INSTRUCTION_DIRS = {
    ('.cursor', 'rules'), ('.github', 'instructions'), ('.continue', 'rules'), ('.roo', 'rules'),
    ('.kiro', 'steering'), ('.windsurf', 'rules'), ('.claude', 'commands'), ('.claude', 'skills'),
    ('.claude', 'agents'), ('.codex', 'prompts'),
}
# Matched against whole words of the file name, so 'sop' never matches 'philosophy'.
HANDOFF_TOKENS = {
    'handoff', 'handover', 'onboarding', 'runbook', 'runbooks', 'playbook', 'playbooks', 'sop', 'sops',
    'adr', 'adrs', 'decisions', 'retrospective', 'postmortem', 'braindump', 'knowledgebase', 'cheatsheet',
}
HANDOFF_PHRASES = (
    'hand off', 'hand over', 'decision log', 'post mortem', 'lessons learned', 'brain dump', 'knowledge base',
    'how we work', 'working with me', 'user manual', 'readme for me',
)
DOC_SUFFIXES = {'.md', '.markdown', '.txt', '.docx', '.doc', '.pdf', '.rtf', '.org', '.odt', '.pages'}
# Archives (.zip, .enex, .opml) match on any of these words; loose data files (.json, .html, .csv)
# also need 'export' or 'takeout' and must sit in a download folder or a folder handed over with --given.
EXPORT_TOKENS = {
    'chatgpt', 'openai', 'claude', 'anthropic', 'gemini', 'takeout', 'notion', 'evernote', 'roam',
    'logseq', 'obsidian', 'readwise', 'kindle', 'keep', 'bear', 'onenote', 'craft', 'slack', 'export',
}
ARCHIVE_SUFFIXES = {'.zip', '.enex', '.opml'}
DATA_SUFFIXES = {'.json', '.html', '.csv'}
SENSITIVE_TOKENS = {
    'bank', 'statement', 'statements', 'invoice', 'invoices', 'payroll', 'salary', 'tax', 'taxes', 'iban',
    'medical', 'health', 'diagnosis', 'passport', 'password', 'passwords', 'credentials', 'secrets', 'contract',
}
IBAN_RE = re.compile(r'(?<![A-Za-z0-9])[A-Z]{2}\d{2}[A-Z]{4}\d{6,}')
DROP_FOLDERS = ('Downloads', 'Desktop', 'Documents')
MARKDOWN_FOLDER_MIN = 25

# Fixed locations relative to the home directory: (relative path, kind, note).
KNOWN_HOME_PATHS = [
    ('.claude/CLAUDE.md', 'agent-instructions', 'Claude Code global instructions'),
    ('.claude/commands', 'agent-skills', 'Claude Code personal slash commands'),
    ('.claude/skills', 'agent-skills', 'Claude Code personal skills'),
    ('.claude/agents', 'agent-skills', 'Claude Code personal subagents'),
    ('.claude/projects', 'agent-transcripts', 'Claude Code session transcripts (see $conversation-harvest)'),
    ('.codex/AGENTS.md', 'agent-instructions', 'Codex global instructions'),
    ('.codex/instructions.md', 'agent-instructions', 'Codex legacy global instructions'),
    ('.codex/prompts', 'agent-skills', 'Codex saved prompts'),
    ('.codex/memories', 'agent-memory', 'Codex memories'),
    ('.codex/sessions', 'agent-transcripts', 'Codex session rollouts (see $conversation-harvest)'),
    ('.codex/archived_sessions', 'agent-transcripts', 'Codex archived rollouts'),
    ('.gemini/GEMINI.md', 'agent-instructions', 'Gemini CLI global instructions'),
    ('.config/opencode/AGENTS.md', 'agent-instructions', 'OpenCode global instructions'),
    ('Library/Group Containers/group.com.apple.notes', 'app-database', 'Apple Notes store; export through the app'),
    ('Library/Group Containers/9K33E3U3T4.net.shinyfrog.bear', 'app-database', 'Bear notes store; export through the app'),
    ('Library/Containers/com.evernote.Evernote', 'app-database', 'Evernote data; export ENEX through the app'),
    ('Library/Application Support/Notion', 'app-database', 'Notion desktop cache; export from Notion itself'),
    ('Library/Mobile Documents/iCloud~md~obsidian/Documents', 'note-vault', 'Obsidian vaults synced through iCloud'),
]


def name_words(name: str) -> tuple[set[str], str]:
    stem = re.sub(r'[^a-z0-9]+', ' ', Path(name).stem.lower()).strip()
    return set(stem.split()), f' {stem} '


def looks_like_handoff(name: str) -> bool:
    tokens, spaced = name_words(name)
    return bool(tokens & HANDOFF_TOKENS) or any(f' {phrase} ' in spaced for phrase in HANDOFF_PHRASES)


def looks_like_export(name: str, suffix: str) -> bool:
    tokens, _ = name_words(name)
    if suffix in ARCHIVE_SUFFIXES:
        return bool(tokens & EXPORT_TOKENS)
    return suffix in DATA_SUFFIXES and bool(tokens & {'export', 'takeout'})


def sensitivity_note(name: str) -> str:
    tokens, _ = name_words(name)
    if tokens & SENSITIVE_TOKENS or IBAN_RE.search(name):
        return '; name suggests financial, medical, legal, or credential data: exclude unless the owner asks'
    return ''


@dataclass
class Candidate:
    kind: str
    path: str
    files: int
    bytes: int
    modified: str
    note: str


def iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime('%Y-%m-%d')


def tree_stats(path: Path, suffixes: set[str] | None = None, limit: int = 200_000) -> tuple[int, int, float]:
    """Count files and bytes under `path` (optionally only some suffixes) without following symlinks."""
    if path.is_file():
        st = path.stat()
        return 1, st.st_size, st.st_mtime
    files = size = 0
    newest = 0.0
    seen = 0
    for dirpath, dirnames, filenames in os.walk(path, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS or d == 'Library']
        for name in filenames:
            seen += 1
            if seen > limit:
                return files, size, newest
            if suffixes and Path(name).suffix.lower() not in suffixes:
                continue
            fp = Path(dirpath) / name
            try:
                st = fp.lstat()
            except OSError:
                continue
            files += 1
            size += st.st_size
            newest = max(newest, st.st_mtime)
    return files, size, newest


def candidate(kind: str, path: Path, note: str, suffixes: set[str] | None = None, allow_empty: bool = False) -> Candidate | None:
    try:
        files, size, newest = tree_stats(path, suffixes)
    except OSError:
        files, size, newest = 0, 0, 0.0
        if not allow_empty:
            return None
    if files == 0 and path.is_dir() and not allow_empty:
        return None
    return Candidate(kind, str(path), files, size, iso(newest) if newest else '', note)


def is_within(path: Path, parents: list[Path]) -> bool:
    for parent in parents:
        try:
            path.relative_to(parent)
            return True
        except ValueError:
            continue
    return False


def discover(root: Path, home: Path, exclude: list[Path], max_depth: int = 6, budget_s: float = 120.0, given: bool = False) -> dict:
    started = time.monotonic()
    found: list[Candidate] = []
    seen_paths: set[str] = set()
    truncated = False

    def add(c: Candidate | None) -> None:
        if c and c.path not in seen_paths and not is_within(Path(c.path), exclude):
            seen_paths.add(c.path)
            found.append(c)

    for rel, kind, note in KNOWN_HOME_PATHS:
        p = home / rel
        if p.exists() and not p.is_symlink():
            if rel == '.claude/projects':
                add(candidate(kind, p, note, {'.jsonl'}))
                for mem in sorted(p.glob('*/memory')):
                    add(candidate('agent-memory', mem, 'Claude Code auto-memory for one project'))
            elif kind == 'agent-transcripts':
                add(candidate(kind, p, note, {'.jsonl', '.zst'}))
            elif kind == 'app-database':
                # macOS privacy controls can block counting; existence alone is worth listing.
                add(candidate(kind, p, note, allow_empty=True))
            else:
                add(candidate(kind, p, note))

    md_counts: dict[Path, int] = {}
    vault_roots: list[Path] = []
    agent_dirs = [home / d for d in ('.claude', '.codex', '.gemini', '.config')]
    drop_folders = [home / d for d in DROP_FOLDERS]
    root_depth = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        if time.monotonic() - started > budget_s:
            truncated = True
            break
        current = Path(dirpath)
        if is_within(current, exclude):
            dirnames[:] = []
            continue
        depth = len(current.parts) - root_depth
        names = set(dirnames) | set(filenames)

        if '.obsidian' in dirnames:
            add(candidate('note-vault', current, 'Obsidian vault', {'.md'}))
            vault_roots.append(current)
        if 'logseq' in dirnames and (current / 'logseq' / 'config.edn').exists():
            add(candidate('note-vault', current, 'Logseq graph', {'.md', '.org'}))
            vault_roots.append(current)

        for name in filenames:
            fp = current / name
            low = name.lower()
            suffix = fp.suffix.lower()
            if name in INSTRUCTION_FILES:
                add(candidate('agent-instructions', fp, f'{name} in {current.name or current}'))
            elif low == 'conversations.json':
                add(candidate('chat-export', fp, 'ChatGPT or Claude.ai conversations export (see convert_chat_export.py)'))
            elif suffix == '.enex':
                add(candidate('app-export', fp, 'Evernote export'))
            elif suffix in DOC_SUFFIXES and looks_like_handoff(name):
                add(candidate('handoff-document', fp, 'name suggests a handoff, runbook, decision log, or onboarding note' + sensitivity_note(name)))
            elif looks_like_export(name, suffix):
                if suffix in ARCHIVE_SUFFIXES or given or is_within(current, drop_folders):
                    add(candidate('app-export', fp, 'export from an app or chat service' + sensitivity_note(name)))
            if suffix in {'.md', '.markdown'} and not is_within(current, agent_dirs):
                md_counts[current] = md_counts.get(current, 0) + 1

        for parent, child in INSTRUCTION_DIRS:
            if current.name == parent and child in names and (current / child).is_dir():
                add(candidate('agent-skills' if parent in {'.claude', '.codex'} else 'agent-instructions',
                              current / child, f'{parent}/{child} in {current.parent.name}'))

        keep = []
        for d in dirnames:
            if d in SKIP_DIRS or d == '.obsidian' or (d.startswith('.') and d not in HIDDEN_ALLOWED):
                continue
            if depth + 1 > max_depth:
                continue
            if (current / d).is_symlink():
                continue
            keep.append(d)
        dirnames[:] = keep

    # Markdown-heavy folders: roll counts up to ancestors and keep the outermost qualifying folders.
    totals: dict[Path, int] = {}
    for folder, count in md_counts.items():
        p = folder
        while True:
            totals[p] = totals.get(p, 0) + count
            if p == root or p.parent == p:
                break
            p = p.parent
    qualifying = sorted(
        (p for p, n in totals.items() if n >= MARKDOWN_FOLDER_MIN and p != root and p != home),
        key=lambda p: len(p.parts),
    )
    chosen: list[Path] = []
    for p in qualifying:
        if is_within(p, chosen) or is_within(p, vault_roots) or is_within(p, exclude):
            continue
        if any(Path(c.path) == p for c in found):
            continue
        chosen.append(p)
        add(candidate('markdown-folder', p, 'folder holding many markdown files', {'.md', '.markdown'}))

    # Fold handoff-style documents into the knowledge folder that holds them.
    folders = [Path(c.path) for c in found if c.kind in ('markdown-folder', 'note-vault')]
    folded: dict[str, int] = {}
    kept: list[Candidate] = []
    for c in found:
        if c.kind == 'handoff-document':
            holder = next((f for f in folders if is_within(Path(c.path), [f])), None)
            if holder is not None:
                folded[str(holder)] = folded.get(str(holder), 0) + 1
                continue
        kept.append(c)
    for c in kept:
        if c.path in folded:
            c.note += f'; includes {folded[c.path]} handoff-style documents'
    # Collapse identical copies (same kind, file name, and size), such as one file in several worktrees.
    groups: dict[tuple, Candidate] = {}
    found = []
    for c in kept:
        if Path(c.path).is_file():
            key = (c.kind, Path(c.path).name, c.bytes)
            if key in groups:
                first = groups[key]
                first.copies = getattr(first, 'copies', 1) + 1
                continue
            groups[key] = c
        found.append(c)
    for c in found:
        copies = getattr(c, 'copies', 1)
        if copies > 1:
            c.note += f'; {copies - 1} identical copies elsewhere'

    order = ['agent-instructions', 'agent-memory', 'agent-skills', 'agent-transcripts', 'chat-export',
             'note-vault', 'markdown-folder', 'handoff-document', 'app-export', 'app-database']
    found.sort(key=lambda c: (order.index(c.kind) if c.kind in order else len(order), c.path))
    return {
        'root': str(root),
        'generated': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'truncated': truncated,
        'candidates': [asdict(c) for c in found],
    }


def display(path: str, home: Path) -> str:
    h = str(home)
    return '~' + path[len(h):] if path == h or path.startswith(h + os.sep) else path


def render_markdown(report: dict, home: Path) -> str:
    lines = [
        f"# Source inventory candidates ({report['generated']})",
        '',
        'Metadata only: nothing below was opened. Approve, exclude, or ask about each row before any content is read.',
        '',
    ]
    if report['truncated']:
        lines += ['**Walk stopped at the time budget; rerun with a narrower --root or a larger --budget.**', '']
    lines += ['| Kind | Path | Files | Size | Last modified | Note |', '| --- | --- | ---: | ---: | --- | --- |']
    for c in report['candidates']:
        size = f"{c['bytes'] / 1_048_576:.1f} MB" if c['bytes'] >= 1_048_576 else f"{c['bytes'] / 1024:.0f} KB"
        lines.append(f"| {c['kind']} | `{display(c['path'], home)}` | {c['files']} | {size} | {c['modified']} | {c['note']} |")
    if not report['candidates']:
        lines.append('| — | none found | | | | |')
    return '\n'.join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.home(), help='Directory to walk (default: home)')
    parser.add_argument('--home', type=Path, default=Path.home(), help='Home directory for fixed agent and app locations')
    parser.add_argument('--exclude', type=Path, action='append', default=[], help='Path to leave out, such as this vault (repeatable)')
    parser.add_argument('--max-depth', type=int, default=6)
    parser.add_argument('--budget', type=float, default=120.0, help='Seconds before the walk stops and reports partial results')
    parser.add_argument('--given', action='store_true', help='The root was handed over: list loose exports anywhere in it')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)

    vault_root = Path(__file__).resolve().parents[3]
    exclude = [p.resolve() for p in [*args.exclude, vault_root]]
    report = discover(args.root.resolve(), args.home.resolve(), exclude, args.max_depth, args.budget, args.given)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(render_markdown(report, args.home.resolve()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
