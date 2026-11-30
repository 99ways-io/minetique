---
name: knowledge-change-review
description: Review proposed documentation or knowledge-base changes before they are committed, merged, or treated as canonical. Use when an agent has already edited maintained knowledge and the changes need epistemic review for fidelity, conceptual compression, subsumption, consolidation, distillation, uncertainty, scope, and preservation of useful prior knowledge.
---

# Knowledge Change Review

Review proposed knowledge edits as a model update. Aim for the smallest coherent change that leaves the repository knowing more, carrying less retrieval weight, and assuming less.

Read the canonical account and proposed diff; load [references/review-method.md](references/review-method.md) for the full review protocol.

## Review Contract

Classify every changed knowledge unit by operation:

- **create** — a genuinely new distinction enters the model;
- **edit** — existing knowledge becomes denser, clearer, or better scoped;
- **replace** — a successor assumes the role of prior guidance;
- **consolidate** — fragmented accounts unify into one coherent model;
- **delete** — material leaves the maintained model.

Judge each operation by its own bar; replacement additionally requires **subsumption** (the successor preserves the predecessor's useful truth while improving fidelity, scope, or explanatory power).

## Governing Properties

Optimize in order:
1. **Epistemic fidelity** — matches evidence, preserves provenance, and localizes uncertainty accurately.
2. **Conceptual compression** — fewer concepts carry equal or greater explanatory power.
3. **Durability** — knowledge stays valid across incidental wording or implementation shifts.

## Decision Rule

Approve a change when the resulting account measurably improves the model for future agents. Request revision (or recommend reverting to prior text) when a change:

- rewrites prose without an epistemic, structural, or clarity gain;
- drops a supported distinction, boundary, provenance cue, or material uncertainty;
- overgeneralizes a narrow observation without supporting transfer evidence;
- compresses by omission or merges claims whose different conditions still change action;
- deletes material that enabled a useful inference not preserved elsewhere;
- leaves template or migration scaffolding (empty placeholder tables, duplicated predecessor blocks) or episode diaries inside an active account;
- places large raw exports, receipts, or binary dumps inside active `wiki/` folders instead of `sources/` or an external system-of-record link;
- strands a verified transferable mechanism inside one entity folder when a domain playbook (`wiki/<domain>/`) can hold it;
- moves private entity context outside its entity boundary without approval or clean anonymization, or leaks entity snapshots, phantom `$skill` names, or bloated secondary workflows into `skills/`;
- alters a domain decision rule, verification check, or approval gate without syncing affected skills and `indexes/open-loops.md` deadlines;
- introduces filler corrective restatements (`Y, not X`) that fail the [direct-claim review](../../workflows.md#direct-claim-review).

## Output

Return a compact review covering:
1. **Verdict** — `ready`, `revise`, or `revert selected changes`.
2. **Material findings** — only issues affecting model fidelity, layer hygiene, privacy, or future inference.
3. **Recommended patch** — exact conceptual and structural fixes required.
4. **Preserved value** — prior distinctions or evidence the revision must retain.
