---
name: tracking-plan-authoring-qa
description: Author, audit, and QA analytics tracking plans, measurement contracts, event dictionaries, required-change lists, validation evidence plans, and instrumentation handoffs across web, app, server, billing, attribution, and ad-platform feedback. Use to turn observed events or product requirements into an implementation-ready plan, define how data is interpreted and aggregated, grade event quality and readiness, specify required changes, or review a plan before developer handoff.
---

# Tracking Plan Authoring QA

## Purpose

Produce tracking plans as implementation contracts. A useful plan connects product behavior, identity, attribution, billing, ad-platform feedback, metric definitions, readiness, required changes, and QA evidence. Shared standards live in the [analytics and tracking playbook](../../wiki/analytics-and-tracking/analytics-and-tracking.md); `references/worked-example.md` shows every artifact shape on a fictional subscription app.

Use `$analysis-mode` for metric and readiness reasoning and `$cross-platform-analytics-architecture` for identity, source-of-truth, and ad-feedback architecture. After the implementation ships, use `$post-release-tracking-validation` to decide what the released behavior lets you trust, measure, analyze, and report.

## Workflow

1. Define the business journey.
   - Map surfaces, user states, funnel steps, lifecycle events, and downstream decisions.
   - Separate web, app, billing, server-side, ad-platform, and warehouse sources.
   - Identify the canonical user ID and how anonymous IDs, auth IDs, billing IDs, and ad click IDs join.

2. Inventory current tracking.
   - Query or read observed events by source, library, count window, category, volume, and key properties.
   - For app audits, separate app-SDK events from web events and include server-side billing lifecycle events.
   - Preserve the source query, count window, and exclusions so the audit can be reproduced.

3. Define event and analytical contracts.
   - For each event, specify category, trigger boundary, when it must not fire, required properties, user-level property updates, source, and business use.
   - Define the analytical grain: user, session, attempt, object, transaction, state change, or another explicit unit.
   - Define counting and aggregation semantics: uniqueness, idempotency, deduplication key, delta versus cumulative value, snapshot versus final value, and which record is canonical.
   - Name the source of truth when several events or systems describe the same behavior.
   - State the identifiers and shared context required to join related records.
   - Define expected relationships between adjacent events, including ordering, shared state, and mutually exclusive or suppressive behavior.
   - Prefer stable object IDs over display labels.
   - Keep raw user-generated content out of analytics unless explicitly approved.
   - Remove redundant automatic or lifecycle noise once explicit semantic events are verified.

4. Evaluate quality and readiness.
   - Grade important metrics and events on the four-tier scale (`ready`, `caveated`, `directional`, `not ready`) in [readiness evaluation](../../wiki/analytics-and-tracking/readiness-evaluation.md), and align event contracts with the [event taxonomy](../../wiki/analytics-and-tracking/event-taxonomy.md).

5. Produce required changes.
   - Give each required change a stable ID such as `REQ-001`.
   - A required change names a confirmed, consequential problem: a needed property is absent or unusable, triggers contradict the contract, or the data cannot support an agreed analysis. Existing user, session, or object context and timestamps suffice when they uniquely identify the needed sequence; require an additional attempt or playback ID only when ambiguity changes the answer. Ordered before/after events in one session can establish a behavior loop without an attempt ID, while aggregating playback duration across repeated plays has a different grain.
   - State the exact event to add, remove, rename, or fix.
   - Include trigger timing, required properties, user-level property updates, privacy constraints, and validation criteria.
   - Keep confirmed defects separate from proposed definition or scope changes, using stable `REQ-*` and `SUG-*` IDs when the entity uses that convention; never renumber or reuse an ID. A defect established against the approved contract stays confirmed when an agent discovered it. Implementation follows the task's authorization. Where the entity's register reserves `REQ-*` for requirements a stakeholder supplied or approved, file agent findings as `SUG-*` until approval assigns a new `REQ-*` ID; apply that convention only where the register uses it.

6. Design post-release validation evidence.
   - Convert every required change into an evidence contract before developer handoff.
   - Define a controlled qualifying path with known inputs, expected events, ordering, property values, and resulting state.
   - Define a non-qualifying or negative path where the event must not fire.
   - Cover material edge cases such as repeats, retries, cancellation, interruption, alternative paths, conditional properties, and related-event suppression.
   - Define population-level checks for coverage, missingness, type consistency, duplicates, value distributions, and incompatible implementations after release.
   - State the exact observation that would pass, fail, or leave the requirement unable to verify.
   - Name the evidence artifact to retain so acceptance is reproducible.

7. QA before handoff.
   - False positives: events firing when the surface or action did not happen.
   - False negatives: important states or actions missing from the inventory.
   - Trigger semantics: click, view, completion, save, submit, and purchase are not interchangeable.
   - First-value properties: before a start or enrollment event writes a set-once user property, check its repeat frequency at the intended user, entity, and transition grain. Short gaps (diagnostic windows of a few seconds to a minute) can mean duplicate capture, retries, or legitimate repeated actions; inspect state transitions before choosing the canonical source. A set-once write keeps the first value and leaves over-firing in place.
   - Analytical semantics: grain, deduplication, aggregation, canonical record, and source of truth are explicit.
   - Object context: the content, step, post, product, order, subscription, and campaign IDs each event acts on.
   - Attribution: UTMs and click IDs persist through redirects, signup, checkout, app open, and billing.
   - Billing: revenue, currency, product ID, transaction ID, period type, and subscription status are trustworthy.
   - Ad-platform feedback: before events feed ad platforms, the per-event destination contract in `$cross-platform-analytics-architecture` is complete.

## Quality Bar

A strong tracking-plan audit ([worked example](references/worked-example.md)):

- states the workspace or project, count window, source query, inclusion and exclusion rules, and refresh date before the event table, then lists event counts, meanings, key properties, and linked required-change IDs;
- separates app-SDK events from web-only events and includes billing lifecycle events;
- writes implementation-ready required changes: fix a false-positive trigger, complete an existing event's payload instead of renaming it, standardize object context across a domain, remove redundant automatic screen events only after explicit views are verified, and replace raw user text with IDs and context;
- lists missing events explicitly so later analysis does not have to infer them;
- ties metrics to readiness and known instrumentation gaps.

## Output

Return the smallest useful artifact set:

- tracking architecture summary;
- event dictionary table;
- required changes table;
- suggested changes table if useful;
- metric readiness table;
- QA checklist and post-release validation evidence plan;
- open questions that block implementation precision.

Three action-table formats serve handoffs ([worked example](references/worked-example.md#action-tables)); adapt them to the recipient's decision and the active brief:

- **Event audit:** one row per event, with `Business properties present` (an asterisk marks a present but malfunctioning property) and `Required fix`, empty unless a fix is confirmed. A compact handoff can omit release-status and journey-location columns; keep them when the task needs that context.
- **Fix report:** one row per independently actionable problem: issue, plan, changes by system, remaining gap, and owner. Include the validation facts the recipient needs; keep detailed receipts and investigation notes in the internal record.
- **Developer specification:** map each wanted property to its exact source field and an example value, with names and IDs separate. Establish feasibility before handoff and respect the requested edit boundary; a review of a developer's proposal can call for a separate specification.

Follow the entity's writing convention for tracking documents, such as a controlled language like ASD-STE100 Simplified Technical English, and record it in the entity account.

## Handoff Checklist

Before treating a tracking plan as ready:

- every event has a semantic trigger boundary;
- every event has an explicit analytical grain and counting rule;
- cumulative, delta, snapshot, and final values are distinguishable;
- overlapping signals identify a canonical source of truth;
- deduplication and idempotency rules are defined where repeat delivery is possible;
- every required property has a reason;
- every identifier needed for joining is named;
- every conversion event has an eligibility rule;
- redundant events are removed or deliberately retained;
- privacy-sensitive raw content is excluded or explicitly approved;
- required changes have stable IDs;
- validation evidence covers qualifying, non-qualifying, and material edge-case behavior with explicit pass/fail conditions;
- downstream dashboards and ad destinations have enough event quality to use the data.
