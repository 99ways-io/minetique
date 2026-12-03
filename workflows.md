# Workflows

This file is the execution manual for active work. It defines retrieval, source authority, knowledge retention, editing, verification, and checkpoint learning.

## Execution Principle

Serve the active request first:

1. Identify the exact task and scope.
2. Gather the smallest context set needed to act accurately.
3. Choose the matching skill, source, or tool.
4. Execute the work.
5. Verify with concrete evidence.
6. Preserve useful work and reconcile changed understanding.
7. Report what changed, what was verified, and any remaining uncertainty.

Prefer direct inspection and verification over plausible reconstruction.

## Context Retrieval

Retrieve progressively using the smallest context that completes the task reliably:

- Route from `index.md` into the single relevant territory.
- Start with maintained topic summaries and hubs; open `sources/`, `outputs/`, and `__legacy/` only when primary evidence, exact wording, or deliverables are required.
- Use exact search for known names, slugs, events, metrics, and properties; use semantic search (for example [qmd](wiki/qmd.md)) when wording is uncertain.
- Read actual source pages before relying on search snippets; leave gitignored `files/` unindexed by default.

Stop retrieving once you have:

1. the authoritative object involved;
2. the relevant execution procedure, if one exists;
3. enough current evidence to act accurately; and
4. no unresolved uncertainty likely to change the result.

## Skill Selection

Use the matching skill when the request maps to a repeatable capability; consult `indexes/skills.md` for discovery. Compose focused skills cleanly. When no skill applies, rely on maintained domain knowledge, primary sources, tools, and sound engineering judgment.

## Source Handling

Treat raw sources and `__legacy/` archives as immutable unless explicitly asked to edit them. Open raw sources when exact wording, implementation detail, provenance, contested facts, or an entity-authoritative artifact matters.

When sources disagree about the same object, period, and definition, resolve authority in this order:

1. directly observed live system state;
2. current authoritative entity or project record;
3. dated entity or project synthesis;
4. legacy material;
5. general wiki inference.

Reverify volatile operational facts against live systems whenever the decision depends on current state. Source authority matches the claim type: a person is authoritative on their own preferences and decisions; observed runtime state establishes what ran. A newer observation may reflect changed conditions rather than invalidating an earlier snapshot; keep genuine unresolved disagreements visible.

Label evidence states accurately and preserve them without silent promotion:

- **verified** — directly observed or confirmed from current authoritative evidence;
- **supported** — backed by credible stored evidence without fresh re-verification;
- **reported** — stated by a person or source without independent confirmation;
- **inferred** — deduced from available context.

Attach provenance to consequential claims, or explicitly flag missing provenance. User acceptance establishes a decision or preference in context; independent verification establishes factual accuracy. Multiple summaries of one conversation count as a single source.

## Knowledge And Artifacts

The vault retains understanding. For every artifact ask: **what will a future agent need from this that the maintained subject account and external system of record cannot provide?** Absorb what it establishes and remove the artifact when nothing remains unique.

- **Synthesize into one unified current account.** Merge new or migrated evidence directly into the owning account: present-tense state, decisions and reasons, constraints, failure modes, and open questions. Rewrite live baselines and statuses in place, omit empty template scaffolding, and retire duplicated predecessors once every distinct fact is carried forward. Move completed registers, round logs, and archived reviews kept for provenance into `sources/`, move active deliverables into `outputs/`, and remove superseded temporary handoffs. When an active wiki page exceeds ~15–20 KB or blends reusable principles with logs or deliverables, split portable rules into `wiki/<domain>/`, history into `sources/`, and deliverables into `outputs/`.
- **Keep active subject folders text-first and lightweight.** Store synthesized prose and live reusable code/queries in active paths; reference large raw exports, API JSON dumps, dashboards, and media at their system of record or external archive (such as a shared drive). Keep an image only when the visual itself carries unrecoverable knowledge that nothing live shows, keeping tracked files compact.
- **Defer to the system of record.** Reference external homes — code repositories, pull requests, deployed systems, CMS revisions, vendor objects, documents, packages — by exact locator (URL, ID, path, version, or checksum). Capture in the wiki what the external system lacks: rationale, safe operating procedures, and observed failure modes.
- **Keep conclusions over receipts.** Record what QA runs, probes, readbacks, and screenshots proved (claim, evidence level, date, method, scope, remaining gaps) and remove the raw receipt. Retain raw primary evidence in `sources/` only when it is unrecoverable and a future decision may need to re-examine it directly (a stakeholder's exact words, a rich primary source, or contested high-stakes evidence). Keep the single primary source and drop duplicate summaries.
- **Keep code where it runs.** Retain standalone code only when it backs a running system with no other repo or is a reusable tool; keep one copy in its owning subject or skill. Fold one-shot scripts into a sentence on what they established; turn recurring procedures into a runbook or skill.
- **Preserve useful inference.** Remove an artifact only after the account carries every inference it enabled, localizing uncertainty to the affected claim.

Keep unfinished work resumable inside its subject with explicit status until finished or absorbed. Treat `/tmp/`, gitignored `files/` and `output/`, and runtime caches as temporary staging: fold durable findings into tracked `wiki/` and `skills/` before handoff. Create `sources/` or `outputs/` only when retained material earns a place.

When resuming a subject, recover accessible conversation history that would otherwise be stranded, retaining decisive speaker-attributed excerpts with dates in the account or `sources/`. For batch recovery across many past sessions, use [`$conversation-harvest`](skills/conversation-harvest/SKILL.md); to bring a person's or team's earlier knowledge bases into the vault, use [`$knowledge-migration`](skills/knowledge-migration/SKILL.md).

Runtime memories (such as Claude auto-memory or Codex memories) are single-machine caches, and `tmp/` files are gitignored staging. Whenever a session records a durable rule, user correction, approval gate, or empirical finding there, fold it into the owning `wiki/` account and affected `skills/` in the same task before handoff so the vault remains the canonical copy.

Keep credentials out of Git and redact capability URLs and personal data beyond what evidence requires. For large external artifacts, record exact location and retrieval instructions. Report saved local files, commits, and pushes accurately.

When commits are authorized, set authorship with `python3 scripts/contributor.py author-args`. In a shared vault, work on a branch, run `python3 scripts/contributor.py audit --range origin/main..HEAD`, and open a pull request to `main`; in a personal vault, commit to `main` when the owner prefers. Cite Git history only through reachable commits (on `main`, tags, or merged pull-request refs).

## Editing Rules

Prefer updating existing canonical files over creating parallel ones. Keep edits scoped to the active task, preserve one canonical home per subject, keep relative links and indexes valid, and place large primary material in `sources/` or skill `references/` to keep synthesis concise.

### Knowledge-change discipline

Maintained knowledge has inertia; refine it deliberately:

- **Create for epistemic fidelity** — capture a genuinely new observation, distinction, or open question without forcing premature merging.
- **Edit for conceptual compression** — increase explanatory density while preserving supported distinctions.
- **Replace by subsumption** — replace prior guidance only when the successor carries its useful truth with higher fidelity, broader valid scope, or clearer explanatory power.
- **Consolidate for coherence** — unify fragmented accounts while preserving every condition that changes action.
- **Delete by conceptual distillation** — remove residue, redundancy, or scaffolding once the remaining model preserves every useful inference.

Apply semantic compression once knowledge is sound. When correcting a claim, rewrite the current explanation cleanly in place, add a brief dated correction note with provenance only when the former belief could still mislead, and keep genuine unresolved disagreements visible.

For code, configuration, workflow, or doctrine edits: state consequential assumptions upfront, match repository conventions, verify with tests and structural validation (`python3 scripts/validate_structure.py`), and surface blockers early.

### Direct-claim review

Before saving or sending prose, scan each paragraph, heading, and table cell for corrective restatement (`Y, not X`, `not X but Y`, `not just/only/merely X`, `Y rather than/instead of X`, and negative openings paired with a positive replacement).

Test whether the rejected alternative adds information the reader genuinely needs. Remove filler contrasts so the claim stands directly; when both sides carry real information, state both positively. Preserve factual negations, evidence boundaries, metric definitions, safety/operational prohibitions, exact quotations, archived records, and recorded experiment or page copy. Apply contextual judgment rather than mechanical search-and-replace. Consult [direct-claims review examples](wiki/learning-system/direct-claims-review.md) for borderline cases.

## Execution Loop

For substantial work:

1. State a short plan.
2. Inspect current files or live sources.
3. Make the smallest coherent edits.
4. Verify against the user request and structural checks.
5. Clean up stale references introduced by the change.
6. Report outcomes, verification, and open uncertainty concisely.

## Learning At Meaningful Checkpoints

Capture durable understanding during investigation, after material corrections, when the user confirms a result is right, and before handoff. A confirmed result shows the standard to repeat: record what made it right (the decisions, checks, thresholds, sequence, and details that separate it from a default attempt) and route it like any other lesson, so the next run of that work starts from it. Provisional observations may enter a subject account explicitly marked provisional; promote them to guidance once evidence warrants reliance.

### Distill maintained knowledge

1. **Start from evidence (delta to competence).** Record non-inferable context, source-of-truth rules, consequential sequencing, surprising failure modes, and triggers for human judgment; let ordinary engineering competence and code carry generic practices.
2. **Extract the mechanism.** Distill incidents into transferable rules, retaining a boundary only when crossing it alters the conclusion, action, or applicability.
3. **Match claim to evidence.** Test wording against counterevidence; keep explanations provisional when competing causes remain indistinguishable.
4. **Route by layer and promote verified mechanisms upward.** File verified or explicitly scoped platform constraints, measurement traps, and decision rules directly into `wiki/<domain>/` with exact evidence state, scope, and provenance; keep entity-specific metrics, live IDs, and active queues in `wiki/<entity>/`; register urgent time-bound commitments in `indexes/open-loops.md`.
5. **Sync executable skills in the same pass.** Whenever a learning adds or changes a decision rule, failure mode, verification check, or approval gate, inspect `indexes/skills.md` and update every affected skill immediately. Package mature multi-step workflows that recur across entities into compact, entity-agnostic skills under `skills/` referencing `wiki/<domain>/` for domain truth.
6. **Localize uncertainty.** Attach uncertainty to the exact claim it affects and state what evidence would settle it.
7. **Maximize future retrieval value.** Edit as the next agent: increase correct inference while shrinking required reading and reconstruction.

Keep observations, reported facts, preferences, inferences, and proposed actions distinct with source, date, scope, and material limits. When no stable link exists, identify the session and preserve the exact attributed excerpt. Store preferences at their observed scope. Mention material knowledge updates briefly in the handoff.

Use [`$post-project-learning`](skills/post-project-learning/SKILL.md) for substantial synthesis, recurring patterns, consequential corrections, and retrospectives. Routine updates to entity context, topic pages, and narrowly applicable skills proceed automatically within existing task authorization; live-system changes, publication, and doctrine edits require explicit approval.

## Learning Across Tasks

Resolve the active contributor with `python3 scripts/contributor.py whoami`. Store concise per-person session adjustments in `scripts/contributors.json` (or machine-local `~/.config/minetique/contributor.json`) and deeper reusable personal context on the contributor's page under `wiki/<person>/` (their `context_path`). Attribute reported facts, preferences, decisions, and corrections to their speaker so review on `main` can weigh credibility. In skills and accounts, `(Name, YYYY-MM-DD)` marks the provenance of a rule that came from a person's correction or decision; owner approval gates require `owner: yes`.

Consolidate a subject whenever retrieval misses useful knowledge, duplicate guidance accumulates, or corrections expose conflicting accounts. Checkpoint learning runs during active sessions; report automated background capture only where a configured scheduler actively runs.

## Structure And Maintenance

Give a subject a folder once supporting files, slices, or `sources/`/`outputs/` earn separate retrieval; keep single-topic subjects as one concise `.md` file. Keep root entity profiles compact, routing to one canonical folder per domain without duplicating every descendant link at the root.

While working in a topic, merge duplication, fix stale claims, verify links, and tighten structure when retrieval benefits. Scope reorganization to touched topics unless tasked with broader maintenance.
