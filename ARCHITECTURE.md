# Architecture

This document is the canonical structural contract for a Minetique vault. It defines layer ownership, routing, and canonical paths.

## Design Goal

Preserve useful work and compound understanding through use while minimizing the tokens an agent consumes before acting accurately. Each repository role — operating doctrine, identity, navigation, reusable knowledge, operational state, executable procedures, primary evidence, and tooling — has a distinct home:

1. operating instructions;
2. identity and judgment;
3. navigation;
4. reusable domain knowledge;
5. entity and project operational context;
6. executable skills;
7. primary evidence and deliverables;
8. repository maintenance tooling;
9. runtime compatibility adapters.

## Engine And Vault Content

A vault starts as a copy of the Minetique engine and grows its own content:

- **Engine** — the operating doctrine (`AGENTS.md`, `workflows.md`, `ARCHITECTURE.md`), the bundled skills, `scripts/`, CI, hooks, and adapters. These stay context-independent so improvements can travel between vaults and back upstream.
- **Vault content** — `SOUL.md` as personalized, the routes in `index.md` and `indexes/`, everything under `wiki/`, the contributor registry, and any skills the vault adds for itself.

Keep entity data out of engine files. A rule learned inside one entity reaches the engine only as an anonymized, transferable mechanism.

## Control Plane

Root control-plane files govern system operation (domain and entity facts belong in `wiki/`):

- `AGENTS.md` — startup behavior, routing, core discipline, and instruction priority.
- `workflows.md` — execution, retrieval, evidence, editing, and maintenance rules.
- `SOUL.md` — identity, taste, communication preferences, and judgment principles shared by everyone in the vault.
- `index.md` — live navigation entry point.
- `ARCHITECTURE.md` — canonical ownership and topology.

## Durable Knowledge

### `wiki/`

Owns maintained understanding and supporting material, including private entity context and shared synthesis. Reliability depends on each claim's explicit evidence state. Drafts and hypotheses belong here when their scope and status are explicit.

Typical contents: concepts, entities, people, reusable methods and standards, platform knowledge, and synthesis that is safe to share across entities.

Each subject has **one canonical folder or file** and **one unified current account**, organized around what is true now and why. Active subject folders stay text-first and lightweight: retain synthesized prose and live reusable code/queries in active paths, place immutable primary evidence in `sources/`, place deliverables still in use in `outputs/`, and reference large exports, raw API payloads, and media at their system of record or external archive ([knowledge and artifacts](workflows.md#knowledge-and-artifacts)). Keep private entity material inside its entity boundary.

#### Separation of knowledge layers

Four distinct layers keep retrieval targeted so an agent loads reusable learnings independently from project history, and current project state independently from general playbooks:

- **Domain playbooks (`wiki/<domain>/`)** — transferable, context-independent mechanisms, platform and tool behaviors, decision rules, and failure modes (for example `wiki/analytics-and-tracking/` or `wiki/experimentation.md`). Split a growing domain into a compact hub plus task-specific slices so retrieval loads only what the task needs; cite entity accounts briefly for provenance while keeping project queues and episode logs in entity folders.
- **Entity and project accounts (`wiki/<entity>/`)** — present-tense operational state, active baselines, live IDs and assets, scheduled reads, open decisions, and links to systems of record. Link domain playbooks for shared principles. Group multi-file operational areas under one subject subfolder with a compact `overview.md` router (for example `wiki/<entity>/<area>/overview.md`). Register time-sensitive deadlines centrally in `indexes/open-loops.md`.
- **Historical evidence, logs, and deliverables (`sources/` and `outputs/`)** — primary evidence, completed registers, round logs, archived reviews retained for provenance, and deliverables in use. Storing them under `sources/` or `outputs/` keeps default retrieval focused on current understanding.
- **Executable procedures (`skills/<capability>/`)** — single-responsibility workflows, diagnostic trees, verification checks, and human-approval gates.

File directly by subject under `wiki/` (`wiki/<subject>.md` while single-page; `wiki/<subject>/` once supporting files or slices earn a folder).

### Entities

An entity is any organization, employer, team, client, project, product, or personal area whose context the vault keeps. [The entity index](indexes/entities.md) registers each one, and each profile declares the entity's relationship to the vault, who owns its information, its privacy scope, and its reuse limits; child material inherits that declaration unless explicitly classified otherwise. Privacy is enforced by explicit classification and routing boundaries.

Privacy scopes:

- **private** — visible to the owner only; never leaves the vault.
- **shared** — visible to the vault's contributors; leaves the vault only with approval under the entity's own rules.
- **public** — may be published.

Each entity has one canonical profile at `wiki/<entity-slug>/<entity-slug>.md`, routing to concise domain summaries. Business entities can use the organization pack from [`$context-intake`](skills/context-intake/SKILL.md) (`1-business/`, `2-marketing/`, `3-funnel/`, `4-experiments/`, `5-audience/`); personal and project entities instantiate only the subject folders their work needs. Keep one canonical folder per domain, instantiate only the domains and files that carry substantive content, and synthesize updates directly into one unified account without stacking empty template scaffolding or duplicated predecessors.

Historical archives may remain in an entity's `__legacy/` tree strictly for provenance. Dated claims stay historical until reverified against current systems.

### People

Each contributor may keep a personal page at `wiki/<person>/<person>.md` (registered as `context_path` in `scripts/contributors.json`): role, goals, working preferences, voice, and runtime notes. Personal pages belong to their person; other contributors propose changes through review.

## Reusable Capability

### `skills/`

Canonical source tree for reusable executable capabilities. Every skill directory `skills/<name>/` contains `SKILL.md` and `agents/openai.yaml`, plus optional `references/`, `templates/`, `scripts/`, and `assets/`.

Skill design standards:
- **Progressive disclosure:** keep YAML frontmatter descriptions crisp for routing, keep `SKILL.md` focused on core rules, workflow, and gates (~12 KB ceiling), and place secondary workflows, detailed checklists, and worked examples in `references/`.
- **Entity-agnostic and runtime-agnostic:** link `wiki/<domain>/` for shared platform mechanics and `wiki/<entity>/` for concrete entity records; keep private entity IDs, snapshots, and runtime-specific names out of shared skills unless the procedure literally operates on that runtime.
- **Valid composition:** every `$<skill-name>` cross-reference resolves to a canonical directory in `skills/` and is registered in `indexes/skills.md`.

### Agent compatibility paths

`.agents/skills` and `.claude/skills` are each a single directory symlink to `../skills`, exposing every canonical skill to all runtimes from one source tree. Make all skill edits directly under `skills/`.

## Repository Tooling

### `scripts/`

Owns deterministic, context-free repository tooling: structural invariant validation (`validate_structure.py`), contributor identity, authorship, and review signals (`contributor.py` with its registry `contributors.json`), migrations, and index maintenance. Skill-specific scripts live inside their owning skill's `scripts/` directory.

## Raw And Working Material

Work produces material; the vault retains what that material establishes. Synthesize findings into the owning subject account, and retain an artifact only when it passes the [knowledge and artifacts](workflows.md#knowledge-and-artifacts) test. Place dates inside content or metadata unless filenames distinguish independent snapshots.

- **`files/`** (gitignored): local staging area for raw inputs and exports; copy only material that earns retention into its owning topic.
- **`output/`** (gitignored): tool staging area; move durable outputs to their owning topic's `outputs/` before handoff.
- **`tmp/`** (gitignored): scratch space for long research that must survive a session.
- **`log.md` and `logs/entries/`** (gitignored): local chronological activity logs.

## Canonical Ownership Rules

Every piece of maintained understanding has one canonical home, linked from indexes and parent accounts:

- Repeatable procedure → `skills/<capability>/`
- Transferable domain mechanisms, rules, and platform behaviors → `wiki/<domain>/` (or `wiki/<subject>.md` while single-page)
- Present-tense entity or project operational state → `wiki/<entity>/` (registered in `indexes/entities.md`)
- A contributor's own preferences and context → `wiki/<person>/`
- Time-sensitive cross-vault deadlines and open commitments → `indexes/open-loops.md` (linked to the owning entity page)
- Material with an authoritative external home (code repository, deployed system, vendor object, document archive, package) → linked with exact locator from the owning account; portable rules discovered in external repos belong in `wiki/<domain>/` and `skills/`, while code repos hold repo-specific contracts and local build guards
- Standalone executable assets with no other home → one current copy in the owning subject or skill
- Retained primary evidence, completed registers, and round logs → `<subject>/sources/`
- Deliverables and draft queues still in use → `<subject>/outputs/`
- Agent operating doctrine → root control plane
- Repository integrity tooling → `scripts/`
- Runtime compatibility shim → adapter symlink

## Retrieval Shape

Retrieve progressively:

`active request → route → canonical profile/index → relevant page or skill → raw/live evidence only if needed`

As the vault grows, selective routing and layered synthesis keep startup and task context small and constant.

## Change Discipline

Structural changes preserve:

- one canonical home and one unified current account per subject;
- clear progressive routing from the control plane;
- strict entity privacy boundaries across `wiki/` and `skills/`;
- single-source canonical skills under `skills/` with symlinked adapters;
- provenance of migrated material;
- explicit evidence status (`verified`, `supported`, `reported`, `inferred`) and currency of claims.

Keep architecture documentation synchronized whenever structure changes.
