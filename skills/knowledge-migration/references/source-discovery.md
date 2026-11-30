# Source discovery

The checklist behind step 2 of [knowledge migration](../SKILL.md). Discovery is maximal: list every plausible source, including ones the person never mentioned, then let the person decide what gets read. Each listing records the source's location, kind, size, recency, owner or entity, and any privacy flag, never its contents.

## Agent runtimes

These are the densest sources of a person's rules and corrections.

- **Instruction files**, global and per repository: `~/.claude/CLAUDE.md`, `CLAUDE.md` / `CLAUDE.local.md`, `AGENTS.md` (Codex, OpenCode, others), `~/.codex/AGENTS.md`, `GEMINI.md`, `.cursorrules` and `.cursor/rules/`, `.github/copilot-instructions.md` and `.github/instructions/`, `.windsurfrules`, `.clinerules`, `.continue/rules/`, `.roo/rules/`, `.kiro/steering/`, and aider's `CONVENTIONS.md`. Global files apply to every session, the vault's included, so their conflicts matter at runtime.
- **Memories:** Claude Code auto-memory (`~/.claude/projects/<project>/memory/`), Codex memories, and memory features of chat apps (export or copy them from the app's settings). Memories are leads from the same lineage as transcripts, never independent corroboration.
- **Skills, commands, and prompts:** `~/.claude/skills/`, `~/.claude/commands/`, `~/.claude/agents/`, the same folders inside repositories, `~/.codex/prompts/`, prompt libraries, and custom GPT or project instructions in chat apps (copy them from the app).
- **Transcripts:** Claude Code and Codex stores (see `$conversation-harvest`), plus chat-app exports: ChatGPT (Settings → Data controls → Export data) and Claude.ai (Settings → Privacy → Export data). Both arrive as a zip containing `conversations.json`; convert it with `scripts/convert_chat_export.py`. Gemini history comes through Google Takeout. Ask for exports early, because they take time to arrive.

## Notes and knowledge apps

- **Markdown vaults:** Obsidian (a folder with `.obsidian/`), Logseq (`logseq/config.edn`), Foam, Dendron, and plain markdown folders. Read `README`s, indexes, templates, and the most-linked pages first.
- **App stores, exported through the app:** Notion (Markdown & CSV export), Evernote (ENEX), Apple Notes (export through the app or a script the person approves), Bear, OneNote, Google Keep (Takeout), Roam (JSON or Markdown), Craft, Reflect, Tana, and Readwise or Kindle highlights.
- **Documents:** handoff notes, onboarding guides, runbooks, SOPs, decision logs and ADRs, retrospectives and postmortems, and "how I work" or user-manual pages, wherever they sit (local folders, synced drives, repositories).

## Connected work systems

Read-only. Each needs the inventory gate, and employer or client systems also need the entity's rules.

- **Drives and docs** (Google Drive, OneDrive or SharePoint, Dropbox, iCloud Drive): search titles for handoff, onboarding, runbook, playbook, SOP, decisions, retro, strategy, and plan. Prefer documents the person owns or edited recently.
- **Chat** (Slack, Teams, Discord): the person's own messages that state decisions or rules, pinned and saved items, and channel topics. Carry decisions and facts, never message dumps.
- **Email:** sent mail shows the person's voice and commitments; threads show decisions with clients and stakeholders.
- **Calendar:** recurring meetings reveal responsibilities, stakeholders, and cadences.
- **Meeting recorders** (Fathom, Fireflies, Otter, Zoom or Meet summaries): decisions and action items, attributed to their speakers.
- **Trackers** (Linear, Jira, ClickUp, Asana, Trello): recurring work, owned areas, and decision comments.
- **Code hosts** (GitHub, GitLab): READMEs, ADRs, PR descriptions, and issues the person wrote. Repository-specific contracts stay in their repositories; the vault keeps the portable rules and a pointer.
- **Shared knowledge bases** (Confluence, Notion workspaces, Guru, internal wikis): pages the person owns or maintains, plus the pages their work depends on.

## Beyond this machine

- Other laptops, servers, and remote development hosts: list them with the person, then snapshot each one's agent stores and instruction files over `rsync`. Record which host holds what.
- **Public footprint**, with consent: a personal site, professional profiles, published writing, talks. These show positioning, voice, and claimed expertise.
- Paper, whiteboard photos, and voice memos: ask, and transcribe only what the person selects.
- **Former employers' or clients' material:** include only what the person may keep under those agreements, and record that permission in the source inventory.

## Prompts that surface unnamed sources

Ask the person:

- Where did you write things down at each past job or project?
- What did you send to someone who took over your work?
- Which agent or chat tool did you use most, and on which machines?
- What do you search when you've forgotten how you did something?
- Which document would you save first if your laptop died?

## Privacy flags in the inventory

Mark these before the gate:

- **Employer or client:** confidential to that entity; follow its rules, and create its entity profile first.
- **Third-party private:** other people's messages or data; carry decisions only.
- **Sensitive:** financial, medical, or legal records and identity documents; excluded unless the owner asks.
- **Secrets:** credential stores, `.env` files, key files; never imported; record the location only.
