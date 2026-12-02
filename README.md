# Minetique

**Document yourself. Scale yourself.**

Minetique is a living context system that you and your AI agents maintain together. It is a folder of markdown and small tools, kept in git, that turns what you learn while working into owned, provenance-kept knowledge your agents read before they act: who you are and how you decide, the organizations and projects you work in, the mechanisms you have verified, and the procedures you repeat. Every task leaves the next one easier.

It works for anyone, in any position:

- **a person** keeping the context of their own work and life in one place;
- **an employee** carrying decisions, stakeholders, metrics, and lessons across projects and managers;
- **a freelancer or consultant** keeping each client's context inside its own boundary;
- **a team** building shared memory without giving up personal ownership.

Minetique runs with any agent that reads `AGENTS.md`, such as Claude Code and Codex; `.claude/skills` and `.agents/skills` expose the same skills to both. No server, database, or account is required.

## How it works

A vault separates four kinds of knowledge so an agent loads only what a task needs:

| Layer | Home | Holds |
| --- | --- | --- |
| Domain playbooks | `wiki/<domain>/` | Transferable mechanisms, platform behaviors, decision rules, failure modes |
| Entity accounts | `wiki/<entity>/` | Current state of an employer, client, team, project, or personal area, with a declared privacy scope |
| Evidence and deliverables | `sources/`, `outputs/` | Primary evidence kept for provenance; deliverables still in use |
| Procedures | `skills/<name>/` | Repeatable workflows with verification checks and approval gates |

The control plane tells agents how to behave: [`AGENTS.md`](AGENTS.md) (startup, learning, priorities, constraints), [`workflows.md`](workflows.md) (retrieval, evidence, editing, verification), [`ARCHITECTURE.md`](ARCHITECTURE.md) (canonical homes), [`SOUL.md`](SOUL.md) (taste and judgment), and [`index.md`](index.md) (routing).

Every claim carries an evidence state (verified, supported, reported, or inferred) and its provenance. Corrections rewrite the account in place, so the vault holds one current view of each subject. Learning happens during work, at meaningful checkpoints, without a separate request.

## Quick start

1. Make your own **private** copy. Clone this repository, keep it as `upstream` for later updates, and push your copy to an empty private repository on any Git host:

   ```bash
   git clone https://github.com/99ways-io/minetique.git my-vault
   cd my-vault
   git remote rename origin upstream
   git remote add origin <your-private-repository-url>
   git push -u origin main
   ```

   A clone keeps Minetique's history, so `git merge upstream/main` brings in later improvements. Don't fork it on GitHub: a fork of a public repository is public, and so is everything you later put in it.
2. Open the folder with your agent, for example by running `claude` or `codex` in its root.
3. Ask the agent to set up the vault. It runs `python3 scripts/contributor.py whoami`, finds an empty registry, and walks you through [`$vault-setup`](skills/vault-setup/SKILL.md): it registers you as the owner, creates your personal page, registers the contexts you work in with their privacy scopes, and helps you make `SOUL.md` yours.
4. Bring what you already know. Point the agent at your old wiki, notes vault, `CLAUDE.md` or `AGENTS.md` files, chat exports, or a handoff document, or just ask it to look. [`$knowledge-migration`](skills/knowledge-migration/SKILL.md) finds your sources, including ones you didn't mention, and moves them into the vault. Where an old system conflicts with the vault's rules, it keeps what you needed and drops what didn't work. It also checks that you no longer need the old systems before anything is retired.
5. Work as usual. Ask the agent to remember a decision, onboard a client or a project, document an experiment, or harvest past conversations; it files what it learns in the right layer.

Requirements: git and Python 3.12 or newer (standard library only). Check the vault at any time:

```bash
python3 scripts/validate_structure.py --audit
```

## Bundled skills

| Area | Skills |
| --- | --- |
| Running the vault | `vault-setup`, `knowledge-migration`, `context-intake`, `post-project-learning`, `knowledge-change-review`, `pending-change-triage`, `conversation-harvest` |
| Data and product analytics | `analysis-mode`, `tracking-plan-authoring-qa`, `post-release-tracking-validation`, `cross-platform-analytics-architecture` |
| Experimentation | `experiment-documentation`, `cro-compounded-uplift-sheet` |
| Delivery and utilities | `technical-proposal-development`, `fetch-loom-transcript` |

Descriptions are in [`indexes/skills.md`](indexes/skills.md). Two seed domain playbooks back the analytics and experimentation skills: [analytics and tracking](wiki/analytics-and-tracking/analytics-and-tracking.md) and [experimentation](wiki/experimentation.md). Delete what you don't need and add your own skills under `skills/`.

## Privacy

- Keep your vault private. This repository holds no personal or client data; yours will.
- Each entity's profile declares who owns its information and whether it is `private`, `shared`, or `public`. Agents keep entity context inside that boundary and carry a lesson out of it only as an anonymized mechanism, with the owner's approval.
- If you work for an employer, check its policy on where company information may be stored before putting any in a personal vault.
- Credentials never belong in the vault.

## What Minetique believes

- People should own the record of themselves.
- Shared knowledge is shared deliberately, never extracted by default.
- Remembering less, but remembering truer, beats storing everything.
- Knowledge keeps its provenance, uncertainty, contradictions, and history of change.
- Human judgment decides what matters; agents maintain coherence and make it useful.
- A collection becomes valuable when it improves the next decision.

Minetique begins with one person and succeeds when that person becomes more capable over time because their context no longer disappears. Then it connects people into teams that build shared understanding without dissolving personal ownership, and organizations whose knowledge survives growth and turnover while staying accountable and current.

## Updating from upstream

The engine (`AGENTS.md`, `workflows.md`, `ARCHITECTURE.md`, `scripts/`, and the bundled skills) stays context-independent so improvements can travel between vaults. Pull them with `git fetch upstream` and `git merge upstream/main`, resolving conflicts in the files you have personalized.

## Contributing

Improvements to the engine are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Contributions carry mechanisms, never anyone's private context.

## Origins

Minetique grew out of LLM Wiki, the knowledge system a small analytics and experimentation practice ran its daily client work on, itself built on the idea that a language model can write and maintain a persistent wiki between a person and their sources. The name joins *mine* and *antique*: knowledge you own, valued like an antique for its provenance, condition, and age.

## License

Minetique belongs to 99Ways (Nazari Ecom Solutions) and is free to use under the [PolyForm Shield License 1.0.0](LICENSE). You may use, change, and share it for any purpose except providing a product that competes with Minetique or with a product 99Ways provides using it; a hosted Minetique service counts as competing. Because of that limit, Minetique is source-available and does not meet the OSI definition of open source. What you write into your own vault is yours.

Versions published before 1 December 2026 were released under the MIT license.
