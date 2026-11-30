# Analytical Fitness, Failure Modes, and Developer Reports

Load this reference during post-release validation when assessing structural fitness beyond literal contract compliance or preparing developer-facing redesign requests and validation reports.

## Analytical Fitness Dimensions

Assess whether an analyst can use the data without undocumented inference:

| Dimension | Analytical question |
| --- | --- |
| Semantic validity | Does the signal mean what its name and contract claim? |
| Coverage | Does it represent all relevant paths and only eligible paths? |
| Grain | Is the unit a user, session, attempt, object, transaction, state change, or another defined entity? |
| Joinability | Can existing identifiers and timestamps uniquely connect the records? Require an additional attempt or playback ID only when repeated or overlapping activity makes the connection ambiguous: ordered before/after events can establish a behavior loop without one, while aggregating playback duration across repeated plays has a different grain. |
| Aggregation safety | Is it clear what can be counted, summed, averaged, deduplicated, or treated as final? |
| Temporal validity | Are event time, processing time, sequence, and historical comparability understood? |
| Consistency | Are names, types, units, enums, and shared properties stable across paths and versions? |
| Privacy fitness | Does the payload avoid unnecessary sensitive or raw user-generated data? |

Classify a technically functioning implementation as **analytically weak** when it creates competing sources of truth, overlapping cumulative values, arbitrary reset boundaries, unexplained duplicates, unstable object labels, missing join keys, defaulted outcomes, or calculations that require guessing which record is canonical.

Distinguish:
- **Correction:** the implementation fails its intended contract.
- **Redesign:** the implementation satisfies the literal contract but remains structurally poor for analysis. State redesign needs explicitly; a dashboard workaround hides them.

## Failure Modes To Prevent

- Declaring success merely because an event exists or matches the expected name.
- Treating property presence as proof of correct semantics, units, or reset boundaries.
- Mixing legacy and current versions when judging a shipped release, or turning temporary rollout caveats into permanent metric limitations.
- Generalizing from one clean controlled test without checking aggregate production consistency.
- Confusing valid conditional nulls with missing instrumentation (or vice versa).
- Summing cumulative values or double-counting retries, saves, and duplicates.
- Replacing an established proxy without side-by-side behavioral equivalence proof.
- Building reports before defining denominator, grain, and aggregation rules.
- Preserving obsolete proxies once stronger validated semantic signals exist.
- Updating dashboards while leaving metric definitions and readiness records inconsistent.
- Assuming a new signal only improves measurement when it actually splits history or invents artificial first occurrences.

## Developer-Facing Requests and Reports

The [tracking-plan worked example](../../tracking-plan-authoring-qa/references/worked-example.md#redesign-request) shows both shapes:

- **Redesign request:** state the measurement problem in 1–2 sentences; provide a property-meaning table, a user-action handling table, and a worked example payload whose arithmetic matches the definitions. Describe the ideal analytics behavior instead of patching observed symptoms, and re-align every section whenever a definition or example changes. Request only missing fields; omit statistics and lists of already-fixed items.
- **Validation report:** write a short implementation-focused narrative per request (action taken, event observed, what it proves), in the tester's first person when they ran the test. Give passing items one line, cross-reference another request when it already covers an issue, and use other users' events only as supporting evidence. Keep aggregate coverage statistics in internal notes.
