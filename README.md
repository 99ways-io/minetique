# Minetique

**Document yourself. Scale yourself.**

![Minetique: the agent reads what worked, does the work, and files what it learned](.github/readme-loop.gif)

Get something right once, and your AI agents learn what made it right. Next time they can do it your way, down to the details, and the lesson carries into the rest of your work wherever it applies.

Minetique is the knowledge base that makes this work. You and your agents build it from your own work: how you reached your best results, the decisions behind them, the methods that hold across projects, and the procedures you repeat. It is a folder of markdown and small tools, kept in git, that your agents read before they act and update at the checkpoints of real work. Each result you get right raises the standard for the work that follows.

It works for anyone, in any position:

- **a person** keeping their standards and lessons, from work and life, private and in one place;
- **an employee** carrying what worked, and why, across projects and managers;
- **a freelancer or consultant** keeping each client's context inside its own boundary while the methods travel;
- **a team** where what one person gets right becomes everyone's standard, without giving up personal ownership.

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

When you confirm a result is right, the agent records what made it right where the next run of that work looks first. Each lesson is split where it is learned: facts that belong to one entity stay in its account, while the mechanism behind them goes straight into a domain playbook with its evidence state and scope, and every skill it changes is updated in the same pass. Learning happens during work, at meaningful checkpoints, without a separate request.

Claims that matter carry an evidence state (verified, supported, reported, or inferred) and their provenance, so the agent repeats what was proven and knows what was a guess. Corrections rewrite the account in place, so the vault holds one current view of each subject.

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
5. Work as usual. When something comes out right, say so, and the agent records what made it right. Onboard a client or a project, document an experiment, or harvest past conversations; the agent files what it learns in its layer.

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
- Each entity's profile declares who owns its information and whether it is `private`, `shared`, or `public`. Agents keep entity context inside that boundary and carry a lesson out of it only as a cleanly anonymized mechanism, or in another form with the owner's approval and within the entity's own rules.
- If you work for an employer, check its policy on where company information may be stored before putting any in a personal vault.
- Credentials never belong in the vault.

## What Minetique believes

- What you get right once should not have to be learned again.
- A lesson should travel as far as it holds.
- People should own the document of themselves.
- Shared knowledge is shared deliberately, never extracted by default.
- Remembering less, but remembering truer, beats storing everything.
- Knowledge keeps its provenance, uncertainty, contradictions, and history of change.
- Human judgment decides what matters; agents maintain coherence and make it useful.
- A collection becomes valuable when it improves the next decision.

Minetique begins with one person and succeeds when that person's best work becomes repeatable and their experience compounds. Then it connects people into teams where what one person gets right becomes the team's standard, without dissolving personal ownership, and organizations whose knowledge survives growth and turnover while staying accountable and current.

## Updating from upstream

The engine (`AGENTS.md`, `workflows.md`, `ARCHITECTURE.md`, `scripts/`, and the bundled skills) stays context-independent so improvements can travel between vaults. Pull them with `git fetch upstream` and `git merge upstream/main`, resolving conflicts in the files you have personalized.

## Contributing

Improvements to the engine are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Contributions carry mechanisms, never anyone's private context.

## Origins

Minetique grew out of LLM Wiki, the knowledge system a small analytics and experimentation practice ran its daily client work on, itself built on the idea that a language model can write and maintain a persistent wiki between a person and their sources. The name joins *mine* and *antique*: knowledge you own that holds its value the way an antique does, because its provenance, condition, and age are known.

## License

Minetique belongs to 99Ways (Nazari Ecom Solutions) and is free to use under the [PolyForm Shield License 1.0.0](LICENSE). You may use, change, and share it for any purpose except providing a product that competes with Minetique or with a product 99Ways provides using it; a hosted Minetique service counts as competing. Because of that limit, Minetique is source-available and does not meet the OSI definition of open source. What you write into your own vault is yours.

Versions published before 1 December 2026 were released under the MIT license.
