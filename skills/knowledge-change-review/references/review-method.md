# Knowledge Change Review Method

Use this method when proposed edits already exist. Review the delta between the prior canonical model and the proposed model, then inspect the evidence that justified the change when needed.

## 1. Reconstruct both models

Read the previous canonical text and the proposed text as competing representations of the same subject.

For each changed unit, recover:

- what the prior version allowed a future agent to infer;
- what the proposed version allows it to infer;
- which distinctions, conditions, uncertainty, rationale, or provenance changed;
- whether the change reflects new evidence, stronger synthesis, or only new wording.

Do not reward novelty. The previous formulation has informational value simply because it already survived earlier synthesis.

## 2. Classify the operation

### Create

A creation is justified when the model gains a distinction that was previously absent and that can change a conclusion, action, retrieval path, or interpretation.

Review for:

- evidence level: observation, report, inference, decision, or verified fact;
- scope: narrow enough for the evidence;
- placement: one canonical home;
- premature abstraction: whether a local observation has been promoted into a general rule too early.

Creation can remain provisional. Fidelity matters more than elegance at intake.

### Edit

An edit should improve the representation of substantially the same knowledge.

Look for conceptual compression: the new account should carry equal or greater explanatory value with less reconstruction cost. Compression may make text shorter or longer; the measure is explanatory density, not character count.

A strong edit often turns:

- examples into a mechanism;
- scattered conditions into a boundary;
- repeated consequences into one causal explanation;
- vague claims into precise scope.

Reject edits that merely paraphrase, smooth style, rename concepts without gain, or make a claim sound more certain than its evidence.

### Replace

Replacement requires subsumption.

Ask:

1. What useful truth did the predecessor contain?
2. Does the successor preserve all of it?
3. What additional fidelity, scope, explanatory power, or evidence does the successor add?
4. Which old assumptions become unnecessary because the new model explains them?

A successor that is merely newer, cleaner, shorter, broader, or more confident does not subsume the predecessor.

If only part of the old claim is superseded, replace that part and preserve the still-valid remainder.

### Consolidate

Consolidation should reduce fragmentation while preserving meaningful boundaries.

Ask whether the merged account lets a future agent recover every distinction that could change action or interpretation. Preserve separate cases when different conditions produce different conclusions.

Good consolidation reduces the number of knowledge objects without reducing the model's resolution.

### Delete

Deletion is justified by distillation: the removed material contributes no unique useful inference to the maintained model.

Candidates include:

- duplicate implications;
- process residue;
- obsolete scaffolding;
- examples fully represented by a stronger principle;
- implementation details recoverable from an authoritative source and unnecessary for reasoning;
- superseded prose whose history remains available through source evidence or version control.

Preserve material when its removal would erase a boundary, caveat, rationale, provenance dependency, historical interpretation needed for old artifacts, or evidence of unresolved disagreement.

## 3. Test the three governing properties

### Epistemic fidelity

Compare every consequential claim with its evidence and scope.

Ask:

- Is the claim still at the evidence level actually earned?
- Did certainty increase without new support?
- Did a local fact become a global rule?
- Did a changed condition get mistaken for a contradiction?
- Is unresolved disagreement still visible where it matters?

Fidelity outranks compression.

### Conceptual compression

Ask whether the proposed model makes more correct inference possible per concept consumed.

Strong compression:

- exposes mechanism;
- unifies repeated cases under one useful abstraction;
- removes reconstruction steps;
- retains boundaries that affect applicability;
- replaces several dependent facts with a model that explains them.

Weak compression merely removes words or hides distinctions.

### Durability

Ask what in the proposed knowledge would survive a change in tool, implementation, wording, entity, or nearby circumstance.

Prefer mechanism, invariant, decision criterion, and meaningful boundary over incidental sequence, temporary state, or one implementation's surface form.

Do not strip context that actually controls applicability.

## 4. Run loss tests

For every replacement, consolidation, or deletion, perform these tests explicitly.

### Inference loss

List the useful conclusions a future agent could draw from the old version. Verify that the new version still supports them or that evidence now shows they should no longer be supported.

### Boundary loss

Check conditions, exceptions, populations, time periods, scopes, definitions, and uncertainty. If crossing one changes the conclusion or action, preserve it.

### Provenance loss

Check whether the claim still exposes the source dependency needed to judge reliability or freshness.

### Mechanism loss

Check whether the rewrite preserves why the rule works. A compressed rule without its mechanism may become brittle or overgeneralized.

### Retrieval loss

Check whether consolidation or renaming makes the knowledge harder to find from likely future tasks.

## 5. Run gain tests

A change should earn its disruption. Identify the specific gain:

- stronger evidence;
- corrected fact;
- sharper scope;
- explanatory mechanism;
- broader valid generalization;
- fewer independent facts to remember;
- clearer boundary;
- localized uncertainty;
- reduced duplication or contradiction;
- better routing or retrieval.

If the gain cannot be named, preserve the prior knowledge.

## 6. Distinguish conceptual from semantic compression

Semantic compression improves the expression of a sound model while preserving its meaning, scope, evidence, and uncertainty. A wording-only edit must materially improve understanding or retrieval to earn its change.

Relevant wording issues include:

- a qualifier changes scope;
- a heading changes retrieval or ownership;
- a synonym blurs a technical distinction;
- brevity removes mechanism or uncertainty;
- verbosity duplicates implications and lowers signal density;
- corrective restatement preserves residue rather than current understanding.

Ignore cosmetic preference that leaves the model unchanged.

## 7. Review uncertainty productively

Uncertainty belongs on the smallest unresolved claim.

Prefer:

- known observation + provisional explanation;
- current conclusion + explicit boundary;
- competing explanations only when they alter what should be tested or done next.

Avoid spreading uncertainty across settled material or converting uncertainty into vague prose.

## 8. Review interaction with surrounding knowledge

A locally strong edit can still weaken the repository.

Check:

- dependent guidance that now contradicts the proposed model;
- duplicate canonical formulations created by the change;
- links and indexes affected by moves or consolidation;
- terminology whose meaning changed elsewhere;
- principles that became too broad after a local rewrite.

Update only the dependencies materially affected by the model change.

## 9. Produce the review

Use this structure:

### Verdict

`Ready`, `Revise`, or `Revert selected changes`.

One sentence explaining the epistemic reason.

### Material findings

For each finding:

- name the affected knowledge unit;
- classify the operation;
- state the gain or loss;
- state the required correction.

Order findings by expected damage to future reasoning, not by file position.

### Recommended patch

Give the smallest coherent correction. Prefer preserving strong existing text and changing only what earns a model update.

### Preserved value

Name prior distinctions, boundaries, evidence, or mechanisms that must survive the final version. Omit this section when nothing is at risk.

## 10. Final compression pass

Before returning the review, compress the review itself.

Remove:

- repeated reasons;
- prose that merely restates the diff;
- terminology that does not change the judgment;
- speculative improvements unrelated to the proposed changes;
- procedural narration.

Every remaining sentence should help decide whether a knowledge change improves the maintained model.
