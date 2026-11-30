---
name: experiment-documentation
description: Document, review, and interpret experiment results (A/B and multivariate tests, product feature experiments, pricing tests, holdouts) from supplied evidence and stored context. Use for experiment records, tracker corrections, supported audience or user insights, and cumulative learning across an experiment corpus; honor requests for proposals or reviews without applying their conclusions.
---

# Experiment Documentation

## Overview

Create and maintain evidence-bound experiment records from mixed inputs: conversion (CRO) tests, product feature experiments, pricing and policy tests, and holdouts. The scope includes reconstructing context, reconciling facts and metrics, interpreting results, synthesizing cumulative learnings, and applying approved updates to related durable records.

When asked to document, correct, or maintain the record, apply evidence-backed local updates within that scope without a second approval. For a proposal or review, retain useful drafts with their status and present the recommendation without replacing the maintained record. Routine capture follows [workflows.md](../../workflows.md#knowledge-and-artifacts).

For live metric extraction, statistical computation, experiment configuration, dashboard construction, or production implementation, use the relevant platform or analytics skill first. Then use this workflow to document the resulting evidence. Calling rules, A/A noise, holdouts, and validity checks live in [Experimentation](../../wiki/experimentation.md).

For the preferred report skeleton and writing rules, read `references/experiment-report-template.md` when drafting a new experiment page or restructuring an existing one, and align tracker fields with the [experiment documentation standard](../../wiki/experimentation.md#experiment-documentation-standard).

## Workflow

1. Gather stored context.
   - Search the owning entity's folder (`wiki/<entity>/`), its experiment tracker, any existing standalone record, concept pages, and logs.
   - Identify stale tracker rows, missing standalone pages, mismatched platforms, wrong winner labels, and open fields.
   - When the entity has a documented experiment corpus, search for related earlier and later tests before drafting the analysis. Treat each experiment as one entry in a cumulative learning system.
   - Before writing a tracker's Results, Analysis, or Backstory cells, read that tracker's human-authored entries and any linked learnings document as the style reference, together with the tracker's writing standard when one exists; current human-authored entries outrank older wiki phrasing. This is the step most often skipped; do it every time.

2. Ingest user-provided data completely.
   - Preserve dates, variants, copy, transcripts, metrics, confidence values, tools, implementation notes, and user corrections.
   - Treat user corrections as higher-priority than prior inferred wiki content and than live platform state. When the user says an experiment has ended, with its outcome, record it as completed and decided even if the platform still shows it running or has no end date; leave only the missing date as `TODO`.
   - Keep older context unless the user explicitly supersedes it.

3. Analyze for documentation.
   - Separate `known facts`, `inference`, `hypothesis`, `generalized learning`, and `future-test ideas`.
   - Distinguish upstream engagement from downstream business validation.
   - Separate platform-reported winner labels from business-decision outcomes when they differ.
   - Compare the result against related experiments in the same corpus. State when newer evidence strengthens, weakens, narrows, or overturns an earlier interpretation.
   - If the experiment was rolled out for practical or strategic reasons despite weak metric evidence, document that as an implementation decision rather than a validated learning.
   - Keep the record about this experiment. Include later planning work or stakeholder feedback only when it changes this result's strategic implication for future action, and keep untested planning hypotheses separate from validated findings. The next test's idea, the messages proposing it, and its hypothesis appear only as a one-line Future Experiments pointer; supplied email or chat threads often mix one test's results with planning for the next, so filter them by experiment before drafting.
   - Treat an early-stopped variation as a lost variation unless the user explicitly says it was stopped for a non-performance reason. Do not reinterpret later aggregate conversion-rate movement as recovery for that variation; after traffic stops, changes in the overall conversion rate can make the frozen cohort look artificially better than still-running variants.
   - Mark missing data as `TODO`; never invent dates, metrics, or confidence. Write a single-change variant's hypothesis from the intervention itself: that change and its expected effect on the primary metric. A known intervention never leaves the hypothesis `TODO`.
   - For a holdout, the treatment is the program, feature, or channel withheld from the holdout group: record its incremental effect on the decision metric and leave credit for any single component untested.
   - Add a `Generalized Learning` section only when the hypothesis is well-defined, data quality is reliable, tracking accuracy is trustworthy, sample size is sufficient, and the result shows a meaningful, interpretable behavioral pattern.
   - If any of those conditions are missing, omit `Generalized Learning`; do not force one.
   - Generalized learnings must be true behavioral or strategic principles derived from the experiment itself, not lessons about statistical caution, data interpretation, analytics process quality, or tracking hygiene.
   - When the entity has an existing user, visitor, buyer, or audience profile document, identify whether the experiment adds a highly important or strongly supported insight about motivations, anxieties, trust patterns, decision-making behavior, sensitivities, friction points, or persuasion patterns.
   - Update the profile only when the new insight meets the same evidence bar as a generalized learning or is otherwise strongly supported by a decisive result or repeated pattern. Prefer omission over adding weak, ambiguous, or unsupported audience claims.

4. Choose the update scope.
   - Identify whether the evidence supports a standalone record, tracker correction, profile update, or reusable concept update.
   - Keep wording concise and evidence-bound.
   - If the user requested only a proposal or review, present the draft and proposed corrections without applying them to maintained records.

5. Apply authorized documentation updates.
   - Update the standalone experiment page.
   - Update the tracker and nearest relevant navigation when needed.
   - Update the entity's user or audience profile when the experiment creates or changes a strongly supported user insight.
   - Preserve provenance.
   - Use `draft` status when important dates, primary metrics, uplift values, or confidence figures are missing. An experiment the user has declared finished leaves `draft` even when its end date is missing.

## Scope Rule

Requests such as `document it`, `correct the record`, or `apply` authorize the corresponding local edits. Routine working-artifact retention and clearly evidenced corrections follow the vault's learning rules. A request for a proposal, review, or draft does not authorize adopting its conclusions in maintained records; keep its artifact marked as draft. Documentation does not authorize launching, stopping, or changing a live experiment; that decision belongs to the person accountable for the experiment.

## Writing Standards

- Use the minimum wording needed to preserve the decision correctly.
- Write the record in its own voice. State known outcomes and their reasons as findings; never attribute them to a medium or messenger ("the recording noted", "the transcript says", "the experiment comment says", "the team chose"). Include a recording's or thread's point only when it stands on its own evidence, and name the medium only in Provenance. This holds for migration snapshots and tracker cells too.
- Once the record has established its comparison method, state results plainly ("Variant B converted 10% lower") without repeating the method qualifier, and keep cutoffs, raw API fields, and reconciliation detail in notes unless they change the interpretation.
- State only claims the evidence supports.
- Frame unsupported explanations as possibilities or future hypotheses.
- Lead analysis with the winning variation and the business outcome that justified the decision. For commerce or acquisition funnels, prioritize purchases, paid starts, qualified leads, revenue, or other downstream business validation over upstream engagement; for product experiments, prioritize the outcome the decision rests on (activation, retention, paid conversion) over feature usage. Lead with an upstream event only when the experiment was explicitly optimized for it.
- When the evidence shows flat upstream movement but stronger downstream conversion, write that directly: the variation improved the quality or readiness of users entering the funnel. State the behavioral result before the metric mechanics.
- When the variant isolates one change, explain the causal mechanism in the user's or buyer's terms before analytics terms. Name what uncertainty, motivation, objection, expectation, or decision barrier the variation changed, and connect that mechanism to the observed downstream metric. When it bundles several changes, report the observed results and one sentence that no component can be credited; add no psychological mechanism, Generalized Learning, or audience-profile update, and keep the record short.
- Use cumulative synthesis when prior experiments clearly shaped the winning idea. State how the current result combines, strengthens, narrows, or operationalizes earlier learnings.
- Keep generalized learnings narrow, behavioral or strategic, and tied to the result.
- Leave out `Additional relevant context` by default; include extra context only when it changes interpretation or future action.
- Drop template sections that add little value. Preserve the decision, causal read, cumulative learning, and future-use implications in the smallest structure that makes the record useful.
- Prefer exact user wording when the user supplies approved copy.

## File Update Checklist

When applying documentation within the authorized scope:

- Update or create the experiment record in the entity's experiments folder (`wiki/<entity>/4-experiments/` in the standard entity layout).
- Update the aggregate experiment tracker if the row is stale or incomplete.
- Update the entity's user, visitor, buyer, or audience profile only when the experiment adds a highly important or strongly supported behavioral insight.
- Update the entity profile (`wiki/<entity>/<entity>.md`) and root `index.md` when navigation changes.
- Preserve useful working evidence near the experiment; no separate chronological log is required.
- Keep entity-specific context inside the entity's folder.
