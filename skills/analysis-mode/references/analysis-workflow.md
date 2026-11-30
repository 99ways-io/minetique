# Analysis Workflow

## Reading Order

Start with the vault's operating instructions and the entity account (memory, metric definitions, event dictionary, readiness matrix), then the domain playbook's analysis principles, then issue and change artifacts. When source dashboards or raw queries exist, read their saved definitions before changing them.

## Context Rules

- Treat the vault as durable working memory: preserve confirmed facts, corrected conclusions, and rejected assumptions.
- Keep reusable reasoning rules in the domain playbook and current entity facts, IDs, decisions, and validation gaps in the entity account.
- Keep stakeholder-facing issue and change files clean: no internal caveats, drafting history, or tool notes.

## Analysis Setup

1. State the business question.
2. Identify the eligible population.
3. Decide whether the population belongs in a cohort or filter, the denominator, or a funnel step.
4. Identify the behavioral start event.
5. Choose the reporting window and conversion window.
6. List filters, breakdowns, and exclusions.
7. Identify proxy caveats before building the chart.
8. Save or update the metric spec.

## Dashboard Building

- Use discovery tables while the relevant objects, labels, or common paths are unknown, and ordered funnels only after the intended path is explicit. Keep "what do users see?" and "do users progress in this order?" in separate charts.
- For app-first buyer activation, take the eligible population from billing-system buyer-entry events (trial start, initial purchase), then start the behavioral funnel with app or product usage. Web payment authorization belongs in an app-first activation funnel only when the question is the web-to-app handoff.
- For narrative baseline metrics, prefer a 30-day reporting window unless the story is about volatility, launch behavior, or an experiment. Match conversion windows to the story: 1 day for first-day activation and 7 days for first-week activation unless the product lifecycle implies another window.
- Prefer line charts for time-series rates, including rates broken down by program, source, segment, or product; use bar charts for ranked or comparison snapshots.
- Stack bars only when the series are mutually exclusive and additive, such as revenue by plan cadence. A unique-user trend broken down by a non-exclusive dimension (users active in several programs) uses grouped bars, because a stack's height would count people more than once.
- Format percentage and rate axes as percentages.
- In a SQL insight, write out every filter a standard UI insight would apply (date bounds, internal and test exclusions); claim standard filters only when the query contains them or the results verify them.
- Sanity-check impossible outputs, especially 100% completion rates, duplicated counts, and joins that can return default non-null values ([query traps](../../../wiki/analytics-and-tracking/metrics-and-windows.md#query-traps)).
- Write each card's description as its business definition plus any setting the card hides, such as the conversion window; omit what the tool already displays (steps, reporting window, chart type, test-account filtering).
- Name every funnel step so it reads without opening the insight; steps that reuse one event with different filters otherwise show identical raw names.
- Keep diagnostic SQL tables off a decision dashboard unless the table reconciles with the funnel and runs reliably as a saved insight.

### Conversion Dashboards

Build the core conversion dashboard for a funnel or product surface as a spine, then extend it:

1. **Volume context:** unique entry users and key milestones as grouped bars or lines, since these populations overlap; show a mutually exclusive split, such as one declared intent per person, as shares of unique users. When traffic lands on several pages, break the trend down by landing path.
2. **Full-funnel conversion trend:** weekly from main entry to main success; daily only for high-volume or launch monitoring.
3. **Ordered funnel snapshot:** current drop-off and the largest loss point. When users declare an intent or segment, start at the semantic selection event broken down by its property; omit steps that follow automatically from the previous one, and add per-path funnels only for paths with distinct downstream milestones.
4. **Boundary pairs:** for each major boundary, a current-rate card ("where are we now?") and a trend card ("is this changing?"). A daily health dashboard keeps time on every card: conversion trends for the stage pairs that localize a failure and disqualification-rate trends, each broken down by originating landing page.
5. **Extensions:** quality, revenue, retention, renewal, sales, or lead-quality metrics, added after the spine is clear. Give trend cards enough history to show a baseline (often 180 days for a mature health check).

For conversion trends segmented by device or acquisition source, recreate the native funnel trend in SQL with identical steps, ordering, conversion window, and filters; assign each entrant's segment at the entry step; plot the top segments plus "All others" and a weighted baseline of total converters divided by total entrants per period (a mean of segment rates misweights small segments); reconcile the segment lines with the native trend before saving.

### Experiment Dashboards

Build an experiment dashboard as a decision argument: decision frame → denominator proof (user-visible exposure or eligible population) → primary effect → downstream validation → mechanism → guardrails → uncertainty. Remove every card that cannot change the decision. Show each comparison with its tolerance (interval or no-difference band), pair each table row with a trajectory chart whose final point equals the row, report lift as relative lift (variant rate ÷ control rate − 1), and label absolute differences `pp`. Exposure, calling, and A/A rules live in [experimentation](../../../wiki/experimentation.md); experiment records follow `$experiment-documentation`.

## Dashboard Handoff

Run these gates before presenting any dashboard as decision-ready. Confirm the workspace or project before every decisive read and write; results from another project can look plausible.

| Gate | Pass condition |
|---|---|
| Decision framing | States the decision, variants or segments, primary metric, and whether the tool's default views are trusted. |
| Denominator or exposure | Uses user-visible exposure, the eligible population, or true funnel entry, checked against adjacent events. |
| Metric contract | Each decision-critical card passes the one-sentence [acceptance check](../../../wiki/analytics-and-tracking/metrics-and-windows.md#window-reconciliation-and-acceptance-check). |
| Saved-definition integrity | Every saved event definition behind a decision-critical card is read directly: its name matches its business boundary, every branch and property filter is intentional, and source-system filters cover every branch. |
| Reconciliation | SQL tables and funnel cards claiming the same metric agree on attribution, ordered-path semantics, test-account filters, date bounds, timezone, conversion window, maturity exclusions, and breakdown; intentional differences are named on the cards. |
| Business-volume sanity | Surprising totals reconcile with known volume. Split unique users, user-periods, first-time users, and returning users before calling a chart wrong, and separate object-family from instance participation for recurring programs, courses, or campaigns. |
| Data-quality exclusions | Internal, QA, preview, localhost, simulator, and invalid source rows are excluded or declared. |
| Outcome maturity | Delayed outcomes exclude cohorts without full conversion, renewal, or retention time. |
| Sample usefulness | Duplicate, broken, or low-volume cards are removed or labeled directional. |
| Evidence-story order | Denominator → primary outcome → downstream validation → mechanism → guardrails → trend stability → caveats. |
| Revenue semantics | Each value card says observed, modeled, gross, net, LTV proxy, or adjusted index, and whether refunds are included. |
| Fresh execution | Every saved card reruns after the last edit through its saved-query path under the dashboard's real date and interval overrides, with totals identical across intervals; hand-substituted SQL can pass where the saved path fails. |
| Durable record | Dashboard, card, and saved-definition IDs, windows, removed cards, caveats, and open loops are recorded in the entity account. |

When a saved definition's boundary is wrong, list its dependents, then correct it in place; add a parallel strict copy only when a dependent must keep the old definition. An edited definition re-scopes every dependent card and experiment metric on the next refresh, so record the change where decision-time results are kept.

## Interpretation

- State what the chart can support and what it cannot.
- Distinguish visibility, intent, start, play, save, completion, purchase, cancellation, and entitlement-state boundaries.
- Treat absent later events as inferred drop-off unless an explicit abandonment or exit event exists.
- Prefer source-system lifecycle events for lifecycle-state questions when product events are weaker handoff proxies.
- Treat observed event order and volume as supporting evidence; screenshots, content maps, and source code define sequence structure when they exist.

## Definition Of Done

An analytics task is complete once the relevant durable artifacts are updated:

- the entity account for new facts, decisions, lessons, open questions, and validation gaps;
- the event dictionary for changed meanings, categories, properties, or business uses;
- metric definitions for new or revised dashboard metrics;
- the readiness matrix for status changes or new instrumentation requirements;
- issue and change artifacts when stakeholder-facing lists should change;
- the domain playbook when the work established a transferable mechanism.
