---
type: experiment-story
status: active
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
tags: [<entity-slug>, experimentation, <surface>, <platform>]
---

<!--
Template description
Purpose: Preserve an evidence-backed experiment account so its rationale, implementation, evidence, result, decision, and learning remain reusable.
Creation gate: Create a maintained story when substantive evidence beyond platform metadata supports useful experiment context. A supplied report or an agent's synthesis of actual conversations, artifacts, implementation, and results can supply it. Otherwise keep the experiment inventory-only in `experiments.md` and retain useful provisional work separately.
Preserve decision-useful context, exact material wording, results, uncertainty, decisions, learnings, caveats, and TODOs without inventing missing narrative. Write facts and findings in the record's own voice; name a source (recording, transcript, platform comment, email) only in Provenance or footnotes. Mark new plans as proposed; do not infer a historical hypothesis from a later result. Reconcile later findings into the relevant current sections, retaining dated source evidence and a short correction or supersession note where needed. Use `Additional findings after migration` for useful dated detail, not as a substitute for correcting stale guidance above.
-->


# <Experiment number or name> - <Surface> - <Change>

Provenance: < who supplied the context, source system or document, and relevant dates>.

## Backstory

< Why the experiment existed, the problem or opportunity, relevant prior experiments, implementation context, and what the control experience was before the test.>

< Preserve exact headlines, CTA labels, product claims, UI copy, placement, screenshots, assets, and operational context when they affect interpretation.>

## Hypothesis

If <specific change>, then <primary business outcome> will <direction> because <behavioral or business mechanism>.

## Experiment Design

### Control

< Exact control experience.>

### Test Group 1 - <Name>

< Exact treatment experience. Add more treatment subsections when needed.>

## Facts

<!-- End every known fact with its evidence state and an adjacent footnote, for example `— Observed [^1]`. Reuse the same footnote across facts supported by the same source. For an unknown value, end with `—` and do not cite it. -->

- Status: <planned, running, stopped, completed, invalid, inconclusive, or unknown> — <state> [^1].
- Date launched: <YYYY-MM-DD or unknown> — <state> [^1].
- Date ended: <YYYY-MM-DD, running, or unknown> — <state> [^1].
- Surface: <page, component, journey stage, or unknown> — <state> [^1].
- Platform: <experimentation platform or tool, or unknown> — <state> [^1].
- Experiment ID: <exact platform ID or unknown> — <state> [^1].
- Feature flag or key: <exact key or unknown> — <state> [^1].
- Audience and eligibility: <definition or unknown> — <state> [^1].
- Assignment unit: <person, session, account, order, or unknown> — <state> [^1].
- Exposure: <event and trigger definition or unknown> — <state> [^1].
- Exclusions: <test users, staff, bots, prior exposure, or unknown> — <state> [^1].
- Control: <concise exact experience> — <state> [^1].
- Test group 1: <concise exact experience> — <state> [^1].
- Primary metric: <name and exact definition or unknown> — <state> [^1].
- Secondary metrics: <names and exact definitions or unknown> — <state> [^1].
- Guardrails: <names and exact definitions or unknown> — <state> [^1].
- Decision rule: <threshold, Bayesian probability, business rule, or unknown> — <state> [^1].
- Sample: <exposures or participants by variant, or unknown> — <state> [^1].
- Primary result: <effect, units, uncertainty/confidence, and variant> — <state> [^1].
- Secondary and guardrail results: <all available results; do not keep only the winning metric> — <state> [^1].
- Platform conclusion: <won, lost, inconclusive, invalid, none recorded, or unknown> — <state> [^1].
- Business decision: <ship, retain control, iterate, stop early, or unknown> — <state> [^1].

## Supporting Metrics

<!-- Optional section: Use when several variants or metrics need a readable table. Keep every reported metric, numerator, denominator, rate, uplift, confidence/probability, revenue measure, and validity signal. Do not select only the headline result. -->

| Metric | Control | Test Group 1 | Test Group 2 | Effect | Confidence or uncertainty | Decision role | Evidence |
| --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| <metric> | <value> | <value> | <value or —> | <value> | <value or unknown> | <primary, secondary, guardrail, diagnostic> | <state> [^1] |

## Platform Configuration

<!-- Optional section: Include when available: assignment, feature-flag variants and rollout, exposure event, metric and action definitions, conversion windows, filters, exclusions, statistical method and settings, minimum sample or stop rules, and any remaining active flag state. -->

## Launch Notes

<!-- Implementation status, QA, blockers, overlapping tests, launch safeguards, sample-ratio concerns, theme or variant conditions, and operational decisions. -->

## Analysis

< Explain what happened, why the decision followed from the complete metric pattern, what mechanism is supported, plausible alternatives, validity limitations, and where the result does and does not generalize.>

< Do not describe a decision as contradictory until downstream metrics, guardrails, business rules, and historical comments have been reconciled.>

## Generalized Learning

<!-- Optional section: Include reusable learning supported by this experiment. Omit when the evidence is immature or insufficient. A legacy source's interpretation may be retained with attribution and its limits; do not promote it to current guidance merely because it was previously written down. -->

## Future Experiments

- < A concrete follow-up derived from the result or remaining uncertainty.>

## Related

- [<Experiment inventory>](experiments.md)
- < related experiment, page, offer, audience, or funnel record>

## Evidence

[^1]: [<source name — exact page, object, or section>](<direct URL or exact local path#section>) — <retrieved, observed, issued, or preserved YYYY-MM-DD>. <relevant claim or measurement context>.

## Additional findings after migration

<!-- Optional section: Retain useful dated snapshots, conflicts, and reconciliation detail here. Update the affected current account above when evidence changes it; preserve original sources and distinguish a changed state from a corrected claim. Adapt the structure to the material unless strict template compliance was explicitly requested. -->

### Verified platform snapshot - <YYYY-MM-DD>

< New platform metadata, current state, or result snapshot with direct evidence.>

### Reconciliation

< Any historical-source versus platform conflict. Preserve both values and explain their different source, date, or meaning.>

### Additional analysis

< New decision-useful interpretation that does not rewrite the historical analysis.>

### Additional evidence

[^2]: [<source name — exact page, object, or section>](<direct URL or exact local path#section>) — <retrieved, observed, issued, or preserved YYYY-MM-DD>. <relevant claim or measurement context>.
