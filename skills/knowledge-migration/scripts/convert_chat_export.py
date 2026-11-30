#!/usr/bin/env python3
"""Convert a ChatGPT or Claude.ai data export into one condensed markdown file per conversation.

Input: the export's `conversations.json`, or the export `.zip` that contains it (read in memory,
never extracted). Output: `<out>/<date>-<id>.md` files with every user turn in full, assistant turns
trimmed to a character budget, and `[M<n> <utc>]` locators, plus `<out>/index.tsv` (no titles).
ChatGPT conversations follow the active branch from `current_node`. Run with `python3 -I`; keep the
output in a gitignored folder because it carries raw conversation text.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROLE_LABEL = {'user': 'USER', 'human': 'USER', 'assistant': 'ASSISTANT'}


def load_export(path: Path) -> list:
    if path.suffix.lower() == '.zip':
        with zipfile.ZipFile(path) as zf:
            members = [n for n in zf.namelist() if n.rsplit('/', 1)[-1] == 'conversations.json']
            if not members:
                raise ValueError(f'{path} holds no conversations.json')
            data = json.loads(zf.read(sorted(members, key=len)[0]).decode('utf-8'))
    else:
        data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, list):
        raise ValueError('expected conversations.json to hold a list of conversations')
    return data


def detect_format(conversations: list) -> str:
    for conv in conversations:
        if isinstance(conv, dict):
            if 'mapping' in conv:
                return 'chatgpt'
            if 'chat_messages' in conv:
                return 'claude'
    raise ValueError('unrecognized export: expected ChatGPT `mapping` or Claude.ai `chat_messages` conversations')


def to_utc(value) -> str:
    if value in (None, ''):
        return ''
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(float(value), tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    text = str(value).strip()
    try:
        dt = datetime.fromisoformat(text.replace('Z', '+00:00'))
    except ValueError:
        return text
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def chatgpt_messages(conv: dict) -> list[tuple[str, str, str]]:
    mapping = conv.get('mapping') or {}
    node_id = conv.get('current_node')
    chain: list[dict] = []
    seen: set[str] = set()
    if node_id in mapping:
        while node_id and node_id in mapping and node_id not in seen:
            seen.add(node_id)
            chain.append(mapping[node_id])
            node_id = mapping[node_id].get('parent')
        chain.reverse()
    else:
        # No active-branch pointer: fall back to every message in time order.
        chain = sorted(mapping.values(), key=lambda n: ((n.get('message') or {}).get('create_time') or 0))
    out: list[tuple[str, str, str]] = []
    for node in chain:
        msg = node.get('message') or {}
        role = ((msg.get('author') or {}).get('role') or '').lower()
        if role not in ('user', 'assistant'):
            continue
        if (msg.get('metadata') or {}).get('is_visually_hidden_from_conversation'):
            continue
        content = msg.get('content') or {}
        parts = content.get('parts')
        texts: list[str] = []
        if isinstance(parts, list):
            for part in parts:
                if isinstance(part, str):
                    if part.strip():
                        texts.append(part.strip())
                elif isinstance(part, dict) and isinstance(part.get('text'), str) and part['text'].strip():
                    texts.append(part['text'].strip())
                elif part:
                    texts.append('[non-text part]')
        elif isinstance(content.get('text'), str) and content['text'].strip():
            texts.append(content['text'].strip())
        if texts:
            out.append((role, to_utc(msg.get('create_time')), '\n\n'.join(texts)))
    return out


def claude_messages(conv: dict) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    for msg in conv.get('chat_messages') or []:
        role = (msg.get('sender') or '').lower()
        if role not in ('human', 'assistant'):
            continue
        text = msg.get('text') if isinstance(msg.get('text'), str) else ''
        if not text.strip():
            pieces = [c.get('text', '') for c in msg.get('content') or [] if isinstance(c, dict) and c.get('type') == 'text']
            text = '\n\n'.join(p for p in pieces if isinstance(p, str) and p.strip())
        if text.strip():
            out.append(('user' if role == 'human' else 'assistant', to_utc(msg.get('created_at')), text.strip()))
    return out


def conversation_meta(conv: dict, fmt: str) -> tuple[str, str, str, str]:
    if fmt == 'chatgpt':
        cid = str(conv.get('conversation_id') or conv.get('id') or '')
        return cid, str(conv.get('title') or ''), to_utc(conv.get('create_time')), to_utc(conv.get('update_time'))
    return str(conv.get('uuid') or ''), str(conv.get('name') or ''), to_utc(conv.get('created_at')), to_utc(conv.get('updated_at'))


def trim(text: str, limit: int) -> str:
    if limit <= 0 or len(text) <= limit:
        return text
    return text[:limit].rstrip() + f'\n\n[… {len(text) - limit} more characters trimmed]'


def convert(export: Path, out: Path, since: str | None = None, assistant_chars: int = 4000) -> list[dict]:
    conversations = load_export(export)
    fmt = detect_format(conversations)
    out.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    for index, conv in enumerate(conversations, start=1):
        if not isinstance(conv, dict):
            continue
        cid, title, created, updated = conversation_meta(conv, fmt)
        if since and (created or updated)[:10] < since:
            continue
        messages = chatgpt_messages(conv) if fmt == 'chatgpt' else claude_messages(conv)
        if not messages:
            continue
        short = re.sub(r'[^A-Za-z0-9]', '', cid)[:12] or f'conv{index:05d}'
        date = (created or updated or '0000-00-00')[:10]
        name = f'{date}-{fmt}-{short}.md'
        lines = [
            '---',
            f'source: {export.name}',
            f'format: {fmt}',
            f'conversation_id: {cid}',
            f'title: {json.dumps(title, ensure_ascii=False)}',
            f'created: {created}',
            f'updated: {updated}',
            f'messages: {len(messages)}',
            '---',
            '',
        ]
        user_turns = 0
        for n, (role, when, text) in enumerate(messages, start=1):
            label = ROLE_LABEL.get(role, role.upper())
            if label == 'USER':
                user_turns += 1
            body = text if label == 'USER' else trim(text, assistant_chars)
            lines += [f'## {label} [M{n} {when}]'.rstrip(), '', body, '']
        (out / name).write_text('\n'.join(lines), encoding='utf-8')
        rows.append({
            'key': f'{fmt}-{short}',
            'format': fmt,
            'created': created,
            'updated': updated,
            'messages': len(messages),
            'user_turns': user_turns,
            'file': name,
        })
    header = ['key', 'format', 'created', 'updated', 'messages', 'user_turns', 'file']
    with (out / 'index.tsv').open('w', encoding='utf-8') as fh:
        fh.write('\t'.join(header) + '\n')
        for row in rows:
            fh.write('\t'.join(str(row[h]) for h in header) + '\n')
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', type=Path, help='conversations.json or the export zip')
    parser.add_argument('out', type=Path, help='Output folder (keep it gitignored, e.g. tmp/migration/chats)')
    parser.add_argument('--since', help='Only conversations created on or after YYYY-MM-DD')
    parser.add_argument('--assistant-chars', type=int, default=4000, help='Trim assistant turns to this many characters (0 keeps all)')
    args = parser.parse_args(argv)
    try:
        rows = convert(args.export, args.out, args.since, args.assistant_chars)
    except (OSError, ValueError, json.JSONDecodeError, zipfile.BadZipFile) as exc:
        print(f'convert failed: {exc}', file=sys.stderr)
        return 1
    turns = sum(r['user_turns'] for r in rows)
    print(f'wrote {len(rows)} conversations ({turns} user turns) to {args.out}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
