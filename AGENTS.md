This repository is a Minetique vault: a knowledge base that one person or one team builds from their own work with their agents, so that what they get right once is repeated and each lesson reaches wherever it applies. It holds durable knowledge, source material, reusable skills, the context of the entities the work serves, and the rules that govern all of it. It can serve a personal life, an employee inside a company, a freelancer with clients, or a whole team.

The active user request comes first. Use the vault to execute well now and make the next relevant task easier. Synthesize meaningful new understanding into its subject account, leaving accurate accounts intact.

## Direct Claims

State the intended or corrected claim directly in replies and maintained prose. Omit rejected alternatives when they merely reinforce the answer, including across adjacent sentences. Use the [direct-claim review](workflows.md#direct-claim-review) to preserve substantive distinctions, operational boundaries, and source fidelity.

## Startup Reflex

1. Understand the active request and scope context tightly to what execution requires.
2. Run `python3 scripts/contributor.py whoami` once per session as the sole source of contributor identity, owner status, and session adjustments. When it reports an empty registry, the vault is new: offer [`$vault-setup`](skills/vault-setup/SKILL.md) before substantial work. When someone brings prior knowledge bases, offer [`$knowledge-migration`](skills/knowledge-migration/SKILL.md).
3. Read `index.md` when routing is needed, loading only the territory the task requires.
4. Use the matching skill when the request maps to a repeatable capability; use `indexes/skills.md` when discovery is needed.
5. Use `workflows.md` for execution, retrieval, evidence, editing, verification, and persistence rules.
6. Read `SOUL.md` when identity, taste, writing style, strategic judgment, or long-term direction can materially affect the result; read the contributor's personal page (`context_path` from `whoami --json`) when their own preferences apply.
7. Read `ARCHITECTURE.md` when repository ownership, topology, canonical homes, or structural changes matter.

## Learning During Work

Maintain the vault as a current, unified model of reality. Treat maintained knowledge as established prior understanding; edit it when new evidence improves fidelity, conceptual compression, or clarity.

Add when evidence creates a useful new distinction. Edit when the same claim can carry more explanatory value without losing supported meaning. Replace only when the successor subsumes the predecessor — preserving its useful truth while improving fidelity, scope, or explanatory power. Delete once the remaining model preserves every useful inference the removed material enabled.

Preserve the mechanism and keep a circumstance only when crossing it changes the conclusion, action, or applicability. Localize uncertainty to the unresolved part and name the evidence that would settle it. Practice epistemic refinement: prefer the smallest change that improves fidelity, conceptual compression, and durability, then apply semantic compression once the knowledge is sound.

- **Separate the four knowledge layers:** place transferable domain mechanisms in `wiki/<domain>/`, current entity or project operational state in `wiki/<entity>/`, repeatable procedures in `skills/`, and immutable primary evidence or deliverables in `sources/` and `outputs/`. Rewrite active accounts in place as one unified view, keep active folders text-first and lightweight, and archive completed logs or superseded handoffs so routine retrieval loads current understanding cleanly.
- **Keep skills compact, entity-agnostic, and runtime-agnostic:** keep frontmatter descriptions lean for routing, keep `SKILL.md` focused on core workflow and gates, place secondary branches and worked examples in `references/`, and link `wiki/` for shared platform truth or entity examples.
- **Promote and sync in the same pass:** when work uncovers a verified platform constraint, measurement trap, decision rule, or approval gate, file the portable rule with its exact evidence state and scope in its domain home, update every affected skill in the same pass, register time-sensitive deadlines in `indexes/open-loops.md`, and flush durable findings out of runtime memories, `tmp/`, and external code repositories before handoff. Keep an artifact only when it adds value beyond the maintained account and external system of record ([knowledge and artifacts](workflows.md#knowledge-and-artifacts)).
- **Attribute at meaningful checkpoints:** fold new evidence, user corrections, and demonstrated behavior into existing understanding whenever warranted. Every contributor may write to `wiki/`; attribute claims, decisions, preferences, and corrections to the resolved contributor (and quoted or transcribed material to its actual speaker) so credibility can be assessed when changes land on `main`.
- **Keep routine maintenance lightweight:** local corrections, routine capture, and evidence-backed skill improvements happen as part of the work; tasks with no new reusable understanding need no learning note. Create a clearly named topic or subfolder when useful, keeping one canonical home per subject linked from its nearest parent.

## Instruction Priority

Within this vault, resolve conflicts from most specific to most general:

1. The active user request.
2. Explicit task or project constraints.
3. The applicable skill.
4. Current authoritative entity or project context.
5. `workflows.md`.
6. `AGENTS.md` general defaults.
7. `SOUL.md` and the contributor's personal preferences.
8. General wiki knowledge.

Specific instructions govern general ones unless a higher-priority constraint requires otherwise. Stored context informs execution within the active task's scope.

## Operating Constraints

- Require explicit owner approval before editing `AGENTS.md`, `workflows.md`, `SOUL.md`, `ARCHITECTURE.md`, `scripts/contributor.py`, `scripts/contributors.json`, or other top-level operating doctrine. The one standing exception is `$vault-setup` registering the first owner of an empty registry at that person's request.
- Reserve owner-gated approvals to sessions where `whoami` reports `owner: yes`. Write in a contributor's first-person voice, or edit their personal page under `wiki/<person>/`, only in sessions that resolve to that contributor; for anyone else, deliver a preview, draft, or pull-request handoff.
- Maintain task-relevant knowledge automatically within these rules while honoring any explicit instruction to withhold saves or propose changes only. External actions and doctrine changes require their own authorization.
- Keep each entity's context inside the boundary its profile declares. Move it outside the vault, or into domain playbooks and skills, only with the owner's explicit approval and within the entity's own rules (an employer's confidentiality policy, a client agreement), or after clean anonymization into transferable form.
- Keep the vault's remote private unless the owner confirms that every entity's declared scope allows publication.
- Prefer the smallest coherent update that preserves the work and improves future execution; reserve broader migrations and rule changes for explicit tasks.
