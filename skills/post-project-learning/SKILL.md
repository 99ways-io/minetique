---
name: post-project-learning
description: Distill evidence from completed work or a meaningful checkpoint into maintained knowledge or reusable procedures. Use for substantial synthesis, recurring patterns, user corrections, results the user confirms are right, capability discovery, or an explicit retrospective. Routine artifact retention follows workflows.md.
---

# Post-Project Learning

Turn completed work into the smallest supported model that improves future execution. [workflows.md](../../workflows.md) owns retention, evidence handling, canonical homes, and routine checkpoint learning; this skill owns deeper distillation and reconciliation. For batch recovery across many past sessions, use [`$conversation-harvest`](../conversation-harvest/SKILL.md).

## Start From Evidence

Start with demonstrated facts: decisions, corrections, failed attempts, sequencing dependencies, and outcomes, keeping observations, reports, preferences, and explanations at their exact evidence level.

Apply the **delta-to-competence test:** *Would a capable agent with the current task and repository act differently because it knew this?* If not, settle the artifact by [knowledge and artifacts](../../workflows.md#knowledge-and-artifacts) and stop.

## Synthesize And Distill Learning

Integrate new evidence with prior understanding. Extract a principle only when evidence supports a transferable mechanism:

`observation → pattern → mechanism → boundary → rule`

Preserve the mechanism and keep only boundaries whose crossing changes the conclusion, action, or applicability. State the narrowest rule the evidence supports; compare successful and failed attempts to separate essential decisions from incidental execution details. Focus on non-inferable context, source-of-truth rules, consequential sequencing, surprising failure modes, and triggers for human judgment.

## Route By Layer

Classify every durable finding before writing so transferable knowledge lands in domain playbooks, live state stays unified and current, and history stays out of routine retrieval:

| What the evidence established | Destination | Rule |
| --- | --- | --- |
| Verified or explicitly scoped platform behavior, measurement trap, or cross-project decision rule | `wiki/<domain>/` (or `wiki/<subject>.md`) | Promote upward immediately with exact evidence level, scope, and brief provenance; label narrow evidence provisional or single-entity inside the domain home. |
| Entity-specific baseline (organization, client, project, product, or site), live ID, active work, or open decision | `wiki/<entity>/` | Rewrite one unified current account in place; link domain playbooks for shared mechanics; remove superseded handoffs; register time-sensitive deadlines in `indexes/open-loops.md`. |
| Repeatable procedure, diagnostic tree, verification check, or approval gate | `skills/<capability>/` | Sync affected skills in the same pass, or create a compact, entity- and runtime-agnostic skill referencing `wiki/<domain>/` for domain truth. |
| Primary evidence, completed register, round log, or active deliverable | `<subject>/sources/` or `<subject>/outputs/` | Store outside active guidance/state pages; keep active folders text-first and reference large raw exports or media at their system of record. |
| Superseded draft, duplicate predecessor, or absorbed receipt | Remove (Git holds history) | Delete once the maintained account or system of record carries every useful inference. |

## Reconcile The Current Model

Open the canonical account before drafting. Reconcile by epistemic operation: create for genuinely new distinctions, edit for conceptual compression, consolidate compatible fragments into one unified account without stacking empty scaffolding or duplicated predecessors, and delete residue or redundancy. Replace existing guidance only when the successor subsumes it (preserving its useful truth while improving fidelity, scope, or explanatory power).

Keep a brief dated correction note only when a superseded belief could still mislead; Git and `sources/` preserve routine history. Merge equivalent claims and keep distinct conditions only when they change conclusions or actions. Leaving an accurate account unchanged is a valid outcome.

## Localize Uncertainty

Attach uncertainty to the exact claim it affects and state what evidence would settle it. When evidence supports an observation without proving its cause, retain the verified observation and keep the explanation provisional. Scale counterevidence scrutiny to consequence.

## Test Future Informational Value

Read the updated account as the next agent. Keep edits that increase correct inference, shrink reconstruction overhead, reduce ambiguity, and pass the [direct-claim review](../../workflows.md#direct-claim-review). Generalize a person's preferences only to the scope supported by explicit statements or repeated behavior across relevant contexts, and file them on that person's page (their `context_path` in `scripts/contributors.json`, normally `wiki/<person>/<person>.md`).

## Sync Or Create Skills

Check `indexes/skills.md` at every meaningful checkpoint:
- **Update existing skills in the same pass** whenever a learning adds or alters a decision rule, failure mode, verification check, or approval gate.
- **Create a new single-responsibility skill** (with `SKILL.md`, `agents/openai.yaml`, and registration in `indexes/skills.md`) when a domain accumulates a repeatable multi-step workflow that recurs across entities and has non-inferable gates. Keep frontmatter crisp, keep `SKILL.md` focused (~12 KB ceiling), place secondary branches in `references/`, and link `wiki/` for platform facts or entity examples.

Review adjacent skills when ownership shifts. When the active request calls for an explanation before implementation or a separate review of adjacent changes, honor that sequence.

## Finish

Before closing the checkpoint:
1. Flush any durable rule, correction, approval gate, or primary research from runtime memories, `tmp/`, or external code repos into `wiki/` and `skills/`.
2. Run `python3 scripts/validate_structure.py` to confirm skill/index parity and valid relative links.
3. Report material updates, remaining uncertainty, and affected files concisely while honoring any review-only or proposal-only boundary.
