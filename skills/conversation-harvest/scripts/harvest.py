"""Inventory and condense Claude Code and Codex transcripts for batch learning.

Usage:
  python3 -I harvest.py <archive_root> <out_dir> [--cutoff 2026-01-31T00:00:00Z] [--previous <manifest.tsv>]

<archive_root> holds one folder per execution host and OS user (e.g. laptop-ada/, server-ada/). Under each, every
`rollout-*.jsonl[.zst]` is read as a Codex thread and every `projects/<project>/<session>.jsonl`
(except agent-*.jsonl subagent files) as a Claude Code session. Titles come from any
`session_index.jsonl` (Codex desktop) or `threads.json` (exported Codex state rows) found there.

Writes <out_dir>/manifest.tsv and <out_dir>/condensed/<host>-<tool>-<id>.md. A condensed file
keeps every human turn, including answers to the agent's questions and reasons given when rejecting
a tool use, which Claude Code stores as tool results, and the last visible assistant message of each turn in full,
earlier assistant messages and routine tool calls as one-liners, edited paths, errors, pull-request
links, and markers for interruptions and compactions. History that a fork or continuation
replays from an earlier session is collapsed. Locators are [L<line> <utc>] into the source file.

--cutoff drops events at or after the timestamp (exclude the harvest's own sessions and any
concurrent agent's). --previous takes the manifest of an earlier run: unchanged sessions are
skipped only when source/parser hashes and cutoff match. Changed sessions are reopened in
full so new outcomes retain their original request and context. A --previous path that does
not exist yet (the first harvest) is treated as an empty manifest.
"""
import glob, hashlib, io, json, os, re, subprocess, sys
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone

try:
    from compression import zstd
except ImportError:  # Python < 3.14 reads .zst through the zstd CLI
    zstd = None

MID_CAP, CALL_CAP = 160, 200
INJECTED = ("<environment_context", "# AGENTS.md instructions", "<recommended_plugins", "<user_instructions",
            "<permissions", "<app-context", "<in-app-browser-context", "<codex_apps_client_time", "<external_",
            "<INSTRUCTIONS>", "<system-reminder", "<local-command", "Caveat: The messages below were generated", "<task-notification", "<artifact-view-context",
            "<command-message", "<skill_instructions", "<personality", "<collaboration_mode")
READ_CMD = re.compile(r"^\s*(cd [^;&]+(&&|;)\s*)?(cat|sed -n|rg|grep|ls|find|head|tail|wc|pwd|nl|jq|stat|du|file|tree|echo|"
                      r"git (status|log|diff|show|branch|remote|rev-parse|ls-files)|python3? -c|zstd -dc)\b")
SIGNIFICANT = re.compile(r"git (commit|push|merge|rebase|reset|revert|tag)|gh (pr|issue|release|api)|\b(deploy|publish|release|merge|"
                         r"delete|remove|create|update|patch|insert|upsert|send|post|put|archive|rollback|restart|systemctl|chmod|"
                         r"chown|wp |rsync|scp|crontab)\b|(^|\s)(rm|mv|cp) -|curl -X|>\s*[\w/~.]", re.I)
PR_URL = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/pull/\d+")
FIELDS = ["key", "tool", "host", "storage", "archived", "cwd", "title", "source", "created", "last_event", "bytes", "forked_from",
          "parse_errors", "user_turns", "inherited_events", "events_after_cutoff", "condensed_chars", "status",
          "source_sha256", "cutoff", "parser_sha256"]


@contextmanager
def opn(path):
    if not path.endswith(".zst"):
        with open(path, encoding="utf-8") as f:
            yield f
    elif zstd is not None:
        with io.TextIOWrapper(zstd.open(path, "rb"), encoding="utf-8") as f:
            yield f
    else:
        proc = subprocess.Popen(["zstd", "-dc", "--", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stream = io.TextIOWrapper(proc.stdout, encoding="utf-8")
        try:
            yield stream
            # Drain on an early locator read too, so a damaged trailing frame is detected.
            for _ in stream:
                pass
            if proc.wait() != 0:
                raise ValueError(f"zstd decompression failed: {path}")
        finally:
            stream.close()
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
            proc.stderr.close()


def norm(t):
    return " ".join((t or "").split())


def digest(t):
    return hashlib.sha256(t.encode()).hexdigest()


def utc(ts):
    value = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return value.replace(tzinfo=value.tzinfo or timezone.utc).astimezone(timezone.utc)


def visible_text(content):
    if isinstance(content, str):
        return content
    return "\n".join(c.get("text", "") for c in content or [] if isinstance(c, dict)
                     and c.get("type") in ("text", "input_text", "output_text"))


def clip(t, n):
    t = (t or "").strip()
    return t if len(t) <= n else t[:n] + f" [...+{len(t) - n} chars]"


def one(t, n=CALL_CAP):
    return clip(norm(t), n)


def read_kind(cmd):
    return "READ" if READ_CMD.match(cmd) and not re.search(r"git (commit|push)|gh pr|>\s*\S", cmd) else "CALL"


def summarize_codex_call(p):
    name = p.get("name") or p.get("type")
    raw = p.get("arguments") if p.get("arguments") is not None else p.get("input")
    raw = json.dumps(raw) if isinstance(raw, (dict, list)) else (raw or "")
    if name == "apply_patch" or "*** Begin Patch" in raw:
        files = re.findall(r"\*\*\* (Add|Update|Delete) File: (\S+)", raw)
        return "EDIT", "patch " + ", ".join(f"{a[0][0]}:{a[1]}" for a in files[:12])
    try:
        args = json.loads(raw) if raw.strip().startswith("{") else {}
    except Exception:
        args = {}
    cmd = args.get("cmd") or args.get("command")
    cmd = " ".join(cmd) if isinstance(cmd, list) else cmd
    if cmd:
        return read_kind(cmd), "$ " + one(cmd)
    if name == "exec" or raw.lstrip().startswith(("const ", "await ", "let ")):
        tools = sorted(set(re.findall(r"(mcp__[\w-]+|exec_command|apply_patch)", raw)))
        titles = re.findall(r'title\s*:\s*"([^"]{3,80})"', raw)
        cmds = re.findall(r'cmd\s*:\s*"([^"]{3,160})"', raw)
        kind = "READ" if cmds and all(READ_CMD.match(c) for c in cmds) and not titles else "CALL"
        return kind, f"js[{','.join(tools)[:120]}] {one('; '.join(titles[:2] or cmds[:1]), 160)}"
    ns = p.get("namespace")
    return "CALL", f"{ns + '.' if ns else ''}{name}({one(raw, 150)})"


def summarize_claude_call(b):
    name, inp = b.get("name", ""), b.get("input") or {}
    if name == "Bash":
        return read_kind(inp.get("command", "")), "$ " + one(inp.get("command", ""))
    if name in ("Read", "Grep", "Glob", "LS", "NotebookRead", "WebFetch", "WebSearch"):
        return "READ", f"{name} {one(inp.get('file_path') or inp.get('pattern') or inp.get('path') or inp.get('url') or inp.get('query') or '', 140)}"
    if name in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        return "EDIT", f"{name} {inp.get('file_path') or inp.get('notebook_path')}"
    if name in ("Agent", "Task"):
        return "CALL", f"agent: {one(inp.get('description') or inp.get('prompt') or '', 160)}"
    if name == "Skill":
        return "CALL", f"skill: {inp.get('skill')} {one(inp.get('args') or '', 80)}"
    return "CALL", f"{name}({one(json.dumps(inp), 150)})"


TAGGED = re.compile(r"\s*<([A-Za-z_][\w-]*)\b[^>]*>.*?</\1>", re.S)


def strip_injected(t):
    """Remove leading injected context. Tagged blocks (<environment_context>, <in-app-browser-context ...>,
    <system-reminder>) can precede the person's own words in the same text item; keep what follows them.
    Preserve text after a closed AGENTS block too; known unbounded runtime notices
    are omitted. A person's ordinary "Caveat:" opening is retained."""
    while t.lstrip().startswith(INJECTED):
        if t.lstrip().startswith("# AGENTS.md instructions") and "</INSTRUCTIONS>" in t:
            t = t.split("</INSTRUCTIONS>", 1)[1]
            continue
        m = TAGGED.match(t)
        if not m:
            return ""
        t = t[m.end():]
    return t


def codex_user_text(p):
    keep, marks = [], []
    for c in p.get("content") or []:
        if not isinstance(c, dict):
            continue
        if c.get("type") in ("input_image", "image"):
            keep.append("[image]")
            continue
        t = c.get("text") or ""
        s = t.lstrip()
        if s.startswith("<turn_aborted"):
            marks.append("turn aborted by user")
        elif s.startswith("<skill"):
            m = re.search(r"<name>([^<]+)</name>", s)
            marks.append(f"skill injected: {m.group(1) if m else '?'}")
        elif strip_injected(t).strip():
            t = strip_injected(t)
            keep.append(t)
    return "\n".join(keep), marks


def claude_user_text(o):
    if o.get("isMeta") or o.get("isSidechain"):
        return None, []
    c = (o.get("message") or {}).get("content")
    if isinstance(c, list):
        # Claude Desktop prepends injected context (worktree notices, reminders) as separate text blocks.
        blocks = [x.get("text", "") if x.get("type") == "text" else "[image]" for x in c if isinstance(x, dict) and x.get("type") in ("text", "image")]
        kept = [strip_injected(b) for b in blocks if strip_injected(b).strip()]
        c = "\n".join(kept) if kept else "\n".join(blocks)
    if not isinstance(c, str) or not c.strip():
        return None, []
    c = re.sub(r"^\s*(<(ide_[a-z_]+)>.*?</\2>\s*)+", "", c, flags=re.S)
    c = strip_injected(c) or c
    s = c.lstrip()
    if s.startswith("[Request interrupted"):
        return None, ["interrupted by user"]
    if s.startswith("<command-name>"):
        m = re.search(r"<command-name>([^<]+)</command-name>.*?(<command-args>(.*?)</command-args>)?", s, re.S)
        return None, [f"command {m.group(1) if m else ''} {one(m.group(3) or '', 120) if m else ''}"]
    if o.get("isCompactSummary") or s.startswith("This session is being continued"):
        return None, ["continuation summary: " + one(s, 1500)]
    if s.startswith(INJECTED):
        return None, []
    return c, []


def human_result(body):
    """A person's words carried in a Claude tool result: answers to the agent's questions, or a rejection reason."""
    text = body if isinstance(body, str) else "\n".join(b.get("text", "") for b in body if isinstance(b, dict)) if isinstance(body, list) else ""
    m = re.match(r"\s*(?:Your questions have been answered|User has answered your questions?):\s*(.*?)(?:\s*You can now continue.*)?$", text, re.S)
    if m:
        return "[answered] " + m.group(1).strip()
    if "the user said:" in text:
        return "[rejected tool use] " + text.split("the user said:", 1)[1].strip()
    return None


def tool_output_events(i, ts, body):
    ev = [(i, ts, "PR", u) for u in sorted(set(PR_URL.findall(body or "")))]
    m = re.search(r"(?:Process exited with code\s*|exit_code\"?:\s*)(\d+)", body or "")
    if m and m.group(1) != "0":
        ev.append((i, ts, "ERROR", one(body, 240)))
    return ev


def parse(path, tool):
    """Return (meta, events, parse_errors); events are (line, utc, kind, text) with kind in
    USER, ASSIST, READ, CALL, EDIT, ERROR, PR, MARK."""
    meta, errors, events, legacy = {}, 0, [], []
    with opn(path) as f:
        for i, line in enumerate(f, 1):
            try:
                o = json.loads(line)
            except Exception:
                errors += 1
                continue
            ts, t = o.get("timestamp") or "", o.get("type")
            if tool == "codex":
                p = o.get("payload") or {}
                if t == "session_meta":
                    meta = {k: p.get(k) for k in ("id", "timestamp", "cwd", "forked_from_id", "source", "thread_source")}
                elif t == "compacted":
                    events.append((i, ts, "MARK", "context compacted"))
                elif t == "response_item" and p.get("type") == "message" and p.get("role") == "user":
                    text, marks = codex_user_text(p)
                    events += [(i, ts, "MARK", m) for m in marks] + ([(i, ts, "USER", text)] if text else [])
                elif t == "response_item" and p.get("type") == "message" and p.get("role") == "assistant":
                    if p.get("channel") in ("analysis", "summary"):
                        continue
                    text = visible_text(p.get("content"))
                    if text.strip():
                        events.append((i, ts, "ASSIST", text))
                elif t == "response_item" and p.get("type") in ("function_call", "custom_tool_call", "local_shell_call"):
                    events.append((i, ts) + summarize_codex_call(p))
                elif t == "response_item" and p.get("type") in ("function_call_output", "custom_tool_call_output"):
                    out = p.get("output")
                    events += tool_output_events(i, ts, out if isinstance(out, str) else json.dumps(out))
                elif t == "event_msg" and p.get("type") == "turn_aborted":
                    events.append((i, ts, "MARK", "turn aborted"))
                elif t == "event_msg" and p.get("type") in ("user_message", "agent_message", "item_completed"):
                    item = p.get("item") or {}
                    kind = p.get("type")
                    role = {"user_message": "user", "agent_message": "assistant"}.get(kind)
                    if kind == "item_completed":
                        role = {"UserMessage": "user", "AgentMessage": "assistant"}.get(item.get("type"))
                        text = visible_text(item.get("content", item.get("text")))
                    else:
                        text = p.get("message") or ""
                    if role == "user":
                        text, marks = codex_user_text({"content": [{"type": "input_text", "text": text}]})
                        legacy.extend((i, ts, "MARK", m) for m in marks)
                    if role and text:
                        legacy.append((i, ts, "USER" if role == "user" else "ASSIST", text))
            else:
                if not meta and o.get("cwd"):
                    meta = {"id": o.get("sessionId"), "timestamp": ts, "cwd": o.get("cwd"), "branch": o.get("gitBranch"),
                            "source": o.get("entrypoint")}
                if t == "summary" and o.get("summary"):
                    meta.setdefault("title", o.get("summary"))
                elif t == "user":
                    text, marks = claude_user_text(o)
                    events += [(i, ts, "MARK", m) for m in marks] + ([(i, ts, "USER", text)] if text else [])
                    c = (o.get("message") or {}).get("content")
                    for x in c if isinstance(c, list) else []:
                        if isinstance(x, dict) and x.get("type") == "tool_result":
                            body = x.get("content")
                            human = human_result(body)
                            if human:
                                events.append((i, ts, "USER", human))
                            body = body if isinstance(body, str) else json.dumps(body)
                            events += [e for e in tool_output_events(i, ts, body) if e[2] == "PR"]
                            if x.get("is_error"):
                                events.append((i, ts, "ERROR", one(body, 240)))
                elif t == "assistant" and not o.get("isSidechain"):
                    for b in (o.get("message") or {}).get("content") or []:
                        if isinstance(b, dict) and b.get("type") == "text" and b.get("text", "").strip():
                            events.append((i, ts, "ASSIST", b["text"]))
                        elif isinstance(b, dict) and b.get("type") == "tool_use":
                            events.append((i, ts) + summarize_claude_call(b))
    # Collapse a legacy/response representation only with the same exact event time
    # and full text in this source. Ambiguous repeats remain available for review.
    represented = {(e[1], e[2], e[3]) for e in events if e[2] in ("USER", "ASSIST")}
    events.extend(e for e in legacy if (e[1], e[2], e[3]) not in represented)
    events.sort(key=lambda e: e[0])
    return meta, events, errors


def render(key, path, meta, title, events, skip_flags, note=""):
    out = [f"# {key}", f"source: {path}",
           f"cwd: {meta.get('cwd')} | title: {title} | forked_from: {meta.get('forked_from_id') or '-'} | branch: {meta.get('branch') or '-'}", ""]
    if note:
        out.append(note)
    turn = []

    def flush():
        if not turn:
            return
        assists = [k for k, e in enumerate(turn) if e[2] == "ASSIST"]
        last = assists[-1] if assists else -1
        quiet, edits = [], []

        def drain():
            if quiet:
                kinds = defaultdict(int)
                for q in quiet:
                    kinds[re.split(r"[\s(\[]", q.lstrip("$ "), maxsplit=1)[0][:40]] += 1
                out.append(f"  [{len(quiet)} calls: " + ", ".join(f"{k} x{v}" for k, v in sorted(kinds.items(), key=lambda x: -x[1])[:8]) + "]")
                quiet.clear()
            if edits:
                out.append("  EDITS: " + one(", ".join(dict.fromkeys(edits)), 500))
                edits.clear()

        for k, (ln, ts, kind, text) in enumerate(turn):
            if kind == "READ" or (kind == "CALL" and not SIGNIFICANT.search(text)):
                quiet.append(text)
            elif kind == "EDIT":
                edits.extend(p for p in re.split(r",\s*|\s+", text.split(" ", 1)[-1]) if "/" in p or "." in p)
            else:
                drain()
                loc = f"[L{ln} {ts}]"
                if kind == "USER":
                    out.append(f"\n## USER {loc}\n{text}")
                elif kind == "ASSIST":
                    out.append(f"ASSISTANT {loc}: " + (text if k == last else one(text, MID_CAP)))
                else:
                    out.append(f"  {kind} {loc} {one(text, 220)}")
        drain()
        turn.clear()

    skipped = 0
    for e, skip in zip(events, skip_flags):
        if skip:
            skipped += 1
            continue
        if skipped:
            flush()
            out.append(f"\n[{skipped} messages inherited from an earlier session omitted]")
            skipped = 0
        if e[2] == "USER":
            flush()
        turn.append(e)
    flush()
    if skipped:
        out.append(f"\n[{skipped} messages inherited from an earlier session omitted]")
    return "\n".join(out) + "\n"


def discover(root):
    files, titles = [], {}
    for host in sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d))):
        base = os.path.join(root, host)
        for p in glob.glob(os.path.join(base, "**", "rollout-*.jsonl*"), recursive=True, include_hidden=True):
            files.append((host, "codex", p))
        for p in glob.glob(os.path.join(base, "**", "projects", "*", "*.jsonl"), recursive=True, include_hidden=True):
            if not os.path.basename(p).startswith("agent-"):
                files.append((host, "claude", p))
        for idx in glob.glob(os.path.join(base, "**", "session_index.jsonl"), recursive=True, include_hidden=True):
            for line in open(idx, errors="replace"):
                try:
                    o = json.loads(line)
                    titles[o["id"]] = o.get("thread_name", "")
                except Exception:
                    pass
        for tj in glob.glob(os.path.join(base, "**", "threads.json"), recursive=True, include_hidden=True):
            for t in json.load(open(tj)):
                titles[t["id"]] = t.get("title", "")
    return files, titles


def run(root, outdir, cutoff="9999", previous=None, extra_titles=None):
    os.makedirs(os.path.join(outdir, "condensed"), exist_ok=True)
    files, titles = discover(root)
    titles.update(extra_titles or {})
    prev = {}
    if previous and os.path.isfile(previous):
        import csv
        with open(previous) as f:
            prev = {r["key"]: r for r in csv.DictReader(f, delimiter="\t")}
    elif previous:
        print(f"No previous manifest at {previous}; treating every session as new.", file=sys.stderr)
    parsed = []
    for host, tool, p in files:
        meta, events, errors = parse(p, tool)
        if errors:
            raise ValueError(f"{p}: {errors} malformed JSON lines; source requires repair before harvesting")
        stem = re.sub(r"\.jsonl.*$", "", os.path.basename(p))[-36:]
        sid = stem if tool == "claude" else (meta.get("id") or stem)
        if tool == "claude" and meta.get("id") and meta["id"] != stem:
            meta["forked_from_id"] = meta["id"]  # resumed session: records carry the parent's sessionId
        parsed.append(((meta.get("timestamp") or (events[0][1] if events else "")), host, tool, p, sid, meta, events, errors))
    parsed.sort(key=lambda x: utc(x[0]) if x[0] else datetime.min.replace(tzinfo=timezone.utc))
    parents = {(tool, sid): meta.get("forked_from_id") for _, _, tool, _, sid, meta, _, _ in parsed}
    seen, rows = defaultdict(dict), []
    cutoff_time = None if cutoff == "9999" else utc(cutoff)
    with open(__file__, "rb") as source:
        parser_hash = hashlib.sha256(source.read()).hexdigest()
    for start, host, tool, p, sid, meta, events, errors in parsed:
        key = f"{host}-{tool}-{sid}"
        before = [e for e in events if not e[1] or cutoff_time is None or utc(e[1]) < cutoff_time]
        lineage, cursor = set(), sid
        while cursor and (tool, cursor) not in lineage:
            lineage.add((tool, cursor))
            cursor = parents.get((tool, cursor))
        flags = []
        for e in before:
            fingerprint = (e[1], e[2], digest(e[3]))
            inherited = bool(e[1]) and any(
                fingerprint in seen[ancestor] and seen[ancestor][fingerprint] != key
                for ancestor in lineage
            )
            flags.append(inherited)
            seen[(tool, sid)].setdefault(fingerprint, key)
        last = max((e[1] for e in before if e[1]), key=utc, default="")
        size = str(os.path.getsize(p))
        sha = hashlib.sha256()
        with open(p, "rb") as source:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                sha.update(block)
        source_hash = sha.hexdigest()
        status, note = "new", ""
        old = prev.get(key)
        if (old and old.get("source_sha256") == source_hash and old.get("cutoff") == cutoff
                and old.get("parser_sha256") == parser_hash):
            status = "unchanged"
        elif old:
            status = "grown" if int(size) > int(old.get("bytes") or 0) else "changed"
            note = "[Source or cutoff changed, or the previous manifest lacks a hash; review with original context.]"
        title = titles.get(sid) or meta.get("title") or meta.get("branch") or ""
        users = [e for e, f in zip(before, flags) if e[2] == "USER" and not f]
        own_messages = any(e[2] in ("USER", "ASSIST") and not f for e, f in zip(before, flags))
        render_flags = flags
        if own_messages and not users:
            render_flags = [False] * len(before)
            note += "\n[No new user turn: inherited context is shown to interpret the later outcome, not as a new occasion.]"
        text = render(key, os.path.relpath(p, root), meta, title, before, render_flags, note) if own_messages and status != "unchanged" else ""
        output_path = os.path.join(outdir, "condensed", key + ".md")
        if text:
            with open(output_path, "w") as w:
                w.write(text)
        elif os.path.isfile(output_path):
            os.remove(output_path)  # Only this run's derived file, never an archived source.
        rows.append({"key": key, "tool": tool, "host": host, "storage": os.path.relpath(p, root),
                     "archived": "1" if "archived_sessions" in p else "0", "cwd": meta.get("cwd") or "",
                     "title": (title or "").replace("\t", " ").replace("\n", " ")[:100], "source": str(meta.get("source") or "")[:40],
                     "created": start, "last_event": last, "bytes": size, "forked_from": meta.get("forked_from_id") or "",
                     "parse_errors": str(errors), "user_turns": str(len(users)), "inherited_events": str(sum(1 for f in flags if f)),
                     "events_after_cutoff": str(len(events) - len(before)), "condensed_chars": str(len(text)), "status": status,
                     "source_sha256": source_hash, "cutoff": cutoff, "parser_sha256": parser_hash})
    with open(os.path.join(outdir, "manifest.tsv"), "w") as w:
        w.write("\t".join(FIELDS) + "\n")
        for r in rows:
            w.write("\t".join(r[f] for f in FIELDS) + "\n")
    return rows


def main():
    args = sys.argv[1:]
    opts = {k: args[args.index(k) + 1] for k in ("--cutoff", "--previous") if k in args}
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
    rows = run(pos[0], pos[1], opts.get("--cutoff", "9999"), opts.get("--previous"))
    print(f"{len(rows)} sessions; {sum(1 for r in rows if r['user_turns'] != '0')} with own user turns; "
          f"{sum(int(r['user_turns']) for r in rows)} user turns; {sum(int(r['condensed_chars']) for r in rows)} condensed chars")


if __name__ == "__main__":
    main()
