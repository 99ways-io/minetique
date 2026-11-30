---
name: analysis-mode
description: Build evidence-bound product analytics analyses, metric systems, and dashboards. Use to define or revise metrics, design insights or SQL over event data, grade instrumentation readiness, maintain event dictionaries, separate eligible population from measured behavior in funnels, verify a dashboard before handoff, document tracking gaps, or keep analytics knowledge current across sessions.
---

# Analysis Mode

## Overview

Turn analytics requests, event inventories, dashboards, product context, and prior decisions into decision-ready analysis artifacts. Keep confirmed facts, inferred semantics, useful proxies, instrumentation gaps, and recommendations distinct.

Read `references/analysis-workflow.md` for analysis setup, dashboard shapes, handoff gates, and interpretation, and `references/event-metric-readiness.md` for event modeling, metric definitions, and readiness judgments. Shared standards live in the [analytics and tracking playbook](../../wiki/analytics-and-tracking/analytics-and-tracking.md). Use `$tracking-plan-authoring-qa` for event dictionaries, tracking plans, required-change lists, and instrumentation handoffs; use `$cross-platform-analytics-architecture` when the question depends on project boundaries, canonical identity, billing joins, or web/app/ad-feedback architecture.

## Core Loop

1. Build context first.
   - Read the entity account's metric definitions, event dictionary, readiness matrix, decisions, and open questions, plus any stakeholder-facing issue and change lists, before new analysis.
   - Update existing durable artifacts in place; avoid one-off notes.
   - Keep internal reasoning in the entity account; keep stakeholder-facing artifacts clean, direct, and implementation-ready.

2. Frame the analytical question.
   - Write the story question in plain language before selecting events or chart types.
   - Define the eligible population separately from the behavior being measured.
   - Start behavioral funnels with the first meaningful product behavior; acquisition, signup, or payment events open a funnel only when they are the behavior under analysis.

3. Specify the metric before building the chart.
   - Fill the [metric specification](../../wiki/analytics-and-tracking/metrics-and-windows.md#14-field-metric-specification): population source and use, behavioral start, steps or aggregation, reporting, conversion, and maturity windows, filters, breakdowns, attribution, proxy caveats, and status.
   - Match each window to the story and to the outcome's natural latency. Use stable baseline windows for narrative readouts unless the request concerns volatility, launches, or experiments.
   - For rates and percentages, make numerator, denominator, and eligibility explicit.

4. Model events by semantic trigger boundaries.
   - Define what each event means, exactly when it fires, when it must not fire, and which properties it requires.
   - Prefer stable object identifiers over display labels; use labels only as caveated proxies when IDs are missing.
   - Label a meaning `inferred` until source code or explicit documentation confirms it; names, properties, observed order, and volumes are supporting evidence.

5. Evaluate readiness.
   - Grade each metric on the four-tier scale (`ready`, `caveated`, `directional`, `not ready`) in [readiness evaluation](../../wiki/analytics-and-tracking/readiness-evaluation.md). The grade measures tracking capability: a metric that an operationally useful proxy or data source computes is `ready` while definitional choices remain open, and those choices are recorded as definition work.

6. Build analysis artifacts.
   - Build discovery views before sequence views while the path is unknown; use short ordered funnels only after the target sequence is defined.
   - Choose chart types by analytical shape: line charts for time-series rates, tables for ranked definitions or readiness, funnels for ordered conversion, bar charts for comparison snapshots.
   - Document filters, windows, exclusions, cohort logic, and dashboard defaults that materially affect interpretation.
   - Before trusting a SQL join, an empty result, an all-time count, or a row count equal to a default cap, check the [query traps](../../wiki/analytics-and-tracking/metrics-and-windows.md#query-traps): unmatched left-join columns can return type defaults instead of NULL, a query run outside the editor can lose its date and test-account filters, row caps truncate silently, and bare datetime literals can read in the project timezone.
   - Use `$cross-platform-analytics-architecture` before dashboarding a data model that spans web, app, billing, and ad platforms, and `$tracking-plan-authoring-qa` when the dashboard exposes missing events, weak event contracts, or required instrumentation changes.

7. Verify before handoff.
   - Present a dashboard as decision-ready only after every [handoff gate](references/analysis-workflow.md#dashboard-handoff) passes; a dashboard delivered with a failed gate states that failure.

8. Accumulate learning.
   - Record new facts, decisions, validation gaps, and IDs in the entity account.
   - Update the event dictionary when meanings, categories, properties, or business uses change; update metric definitions before or alongside dashboard changes; update the readiness matrix when proxies, statuses, or required instrumentation change.
   - Promote transferable mechanisms (a query trap, a window rule, a readiness failure mode) to the [analytics and tracking playbook](../../wiki/analytics-and-tracking/analytics-and-tracking.md), stripped of entity data.

## Documentation Roles

| Role | Holds | Vault home |
|---|---|---|
| Instructions | Operating rules, reading order, artifact boundaries, and writing standards. | Vault doctrine and the entity profile. |
| Memory | Stable facts, decisions, open questions, validation gaps, tool assumptions, IDs, and lessons. | Entity account. |
| Analysis principles | Reusable reasoning rules for metric and dashboard design. | Domain playbook. |
| Metric definitions | Canonical metric specs, written before or alongside insight creation. | Entity account. |
| Event dictionary | Event inventory, inferred or confirmed meanings, properties, taxonomy notes, and business uses. | Entity account. |
| Readiness matrix | Desired metric, current proxy, breakdowns, status, and instrumentation needed to improve trust. | Entity account. |
| Issues list | Stakeholder-facing observed problems and evidence, without drafting rationale. | Entity `outputs/`. |
| Changes list | Stakeholder-facing implementation requirements with stable IDs and exact trigger and property recommendations. | Entity `outputs/`. |

## Output Standards

- Name event names, property names, insight and dashboard IDs, date windows, cohorts, and assumptions when known.
- Use compact tables to compare events, metrics, readiness statuses, or required changes.
- Present an inferred mapping as inferred until implementation evidence confirms it.
- Keep consequential choices visible; a chart must not encode them silently through default windows, default filters, or accidental first steps.
- Route internal caveats to the entity account or analysis notes; stakeholder-facing change lists carry only the requirements.

## When To Ask For More Evidence

Ask for or search for stronger source evidence when:

- event semantics are inferred only from names or volumes;
- repeated titles or labels could over-match several objects;
- completion, save, view, and play events may represent different behavioral boundaries;
- a stakeholder-facing dashboard would depend on a proxy whose trigger is unclear;
- SQL joins, deduplication, or default filters could materially change the result.
