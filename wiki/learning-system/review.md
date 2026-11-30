---
type: design-review
status: active
created: 2026-11-30
updated: 2026-11-30
tags: [learning-system, minetique]
---

# Learning System Review

How a Minetique vault learns through work: the defaults it ships with, how to judge whether they work, and the design directions still open. Record your own vault's adopted changes here as dated entries, with the evidence that motivated each.

## Adopted Defaults

These defaults were adopted one at a time in a working team vault, each after a failure exposed the need for it.

- **Checkpoint learning with explicit evidence states.** Capture understanding during work, after corrections, and before handoff. Keep verified, supported, reported, and inferred claims distinct; silence is not acceptance. Apply the delta-to-competence bar: keep non-inferable context, sequencing constraints, source-of-truth rules, and preparation for human overrides; omit generic competence ([workflows](../../workflows.md#learning-at-meaningful-checkpoints)).
- **One subject, one canonical home.** File directly by subject under `wiki/`, with one unified current account per subject.
- **Synthesis over retention.** Synthesize work into the owning account in place, defer to external systems of record, and remove absorbed artifacts once every useful inference survives ([knowledge and artifacts](../../workflows.md#knowledge-and-artifacts)). Applying this to a large subject area typically shrinks it severalfold while the account gains inferences the raw material held but never stated.
- **Batch recovery of stranded sessions.** Finished work strands in worktrees, unmerged branches, runtime memories, and transcripts, and corrections recur until it is recovered. [`$conversation-harvest`](../../skills/conversation-harvest/SKILL.md) recovers sessions in batch; [`$pending-change-triage`](../../skills/pending-change-triage/SKILL.md) audits uncommitted working sets.
- **Four-layer separation and safe upward promotion.** Domain playbooks, entity state, evidence and deliverables, and executable procedures each have their own home. Verified or explicitly scoped mechanisms are promoted into domain playbooks immediately, while entity numbers and logs stay in entity accounts. Affected skills are synced in the same pass, runtime memories and `tmp/` findings are flushed before handoff, and `scripts/validate_structure.py --audit` reports bloat, residue, and broken links.

The failure modes these defaults answer recur in any vault: transferable rules buried in operational logs, empty template scaffolding above real content, one topic split across several homes, corrections that live only in a runtime memory, entity snapshots leaking into shared skills, and skills that grow past what an agent can load cheaply.

## Operating Evaluation Criteria

Judge the learning system on real subsequent tasks:

- Can an agent locate a subject's current state, decisions, and open work in one compact account without reading historical diaries or raw logs?
- Do corrections replace stale claims in place rather than appending contradictory notes?
- Do verified mechanisms transfer into shared domain playbooks and executable skills without leaking private entity data?
- Does retrieval stay selective as the vault grows?
- Can a reader distinguish verified observations, supported records, reported claims, and open inferences?
- Did the owner explain less this month than last?

## Open Design Directions

- **Scope as a first-class property.** Entity profiles declare privacy scope today; a manifest that assigns every path to exactly one scope (person, organization, commons) would let validation enforce it.
- **Composing vaults.** A person vault, one or more organization vaults, and the shared engine could be composed into the context an agent reads, so a contributor works from their own identity plus the organization's knowledge without inheriting anyone else's personal pages.
- **Promotion between scopes.** Moving a claim from a person to an organization, or from an organization to a public commons, should be a reviewed operation: extract the mechanism, drop identifying circumstances, check it against the target's existing account, and link provenance by reference. The agent prepares; a human decides.
- **Measuring compounding.** A local session ledger (contributor, harness, paths read and edited, skills invoked, corrections made) would show whether knowledge is retrieved, relied on, and corrected, and where retrieval misses.
