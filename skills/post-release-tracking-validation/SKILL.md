---
name: post-release-tracking-validation
description: Evaluate tracking implementations after release to determine which business questions, metrics, analyses, and reports the data can now support. Use when analytics instrumentation has shipped and you need to validate implementation intent against observed data, assess analytical readiness and measurement quality, find technically working but analytically weak designs, determine reporting impact, or define the evidence and corrections required before using the data.
---

# Post-Release Tracking Validation

## Purpose

Treat every tracking release as a change to the measurement system. The governing question is: **"What claims can now be made from the data, with what confidence?"**

Determine what behavior the implementation actually represents, which business questions and metrics became trustworthy (or degraded or invalidated), which reporting artifacts should change, which implementations need correction or redesign, and what evidence remains missing.

Load [references/validation-dimensions-and-reports.md](references/validation-dimensions-and-reports.md) when evaluating structural analytical fitness (joinability, grain, aggregation safety, failure modes) or drafting developer-facing redesign requests and direct-testing validation reports.

## Core Distinctions

Keep these five gates separate; passing one never proves the next:

| Layer | Question |
| --- | --- |
| Delivery | Is data emitted and ingested? |
| Implementation correctness | Does observed behavior satisfy the tracking contract? |
| Analytical fitness | Can analysts interpret, join, aggregate, and compare it without guesswork? |
| Metric readiness | Can the intended business metric be calculated with decision-useful accuracy? |
| Reporting impact | Which saved event definitions, metrics, funnels, dashboards, and downstream destinations change? |

## Workflow

### 1. Reconstruct the Decision Contract & Impact Map

Establish for each shipped change: intended user or system behavior, business decision supported, trigger boundary and prohibited false positives, required object, identity, state, time, source, and value context, aggregation grain, and dependent metrics and reports. Event-name similarity proves nothing. When no formal tracking plan exists, reconstruct assumptions explicitly from release notes, tickets, and product behavior.

Trace the release end to end:

```text
implementation change -> observable behavior -> measurement primitive -> metric calculation -> business question -> report / downstream use
```

Check for both gains and regressions (invalidated proxies, split historical series, altered denominators, artificial "first occurrences"). Update reporting artifacts only when the change makes a real business question answerable or more truthful.

### 2. Gather Multi-Layer Evidence

| Evidence | Best use |
| --- | --- |
| Requirement or tracking contract | Intended meaning and acceptance boundary |
| Controlled test with known behavior | Causality, ordering, conditional behavior, negative suppression checks |
| Recent production examples | Realistic payloads and surrounding journeys |
| Aggregate production analysis | Missing fields, type drift, duplicates, coverage gaps, variants |
| Version, build, or deployment segmentation | Separate the current release from rollout lag and legacy traffic |
| Saved reports and definitions | Downstream assumptions and continuity breaks |

Judge client-side (app or browser) fixes on the **latest shipped version**; treat older traffic as rollout evidence, and keep temporary rollout caveats out of permanent metric specs. Use controlled tests to verify negative suppression rules and blank or duplicate root causes. One clean test never outweighs population-level drift.

### 3. Validate Behavior & Prove Each Metric Through Its Query

Check behavioral truth beyond payload shape: exact semantic trigger boundary, suppression on cancelled, ineligible, or duplicate paths, correct grain, coherent cross-event sequence, conditional null versus missing instrumentation, and accurate units, formulas, and reset boundaries (deltas versus cumulative totals).

Prove one metric or state transition at a time:
1. State what is measured.
2. List the events and properties **actually observed** (never assume an identifier exists).
3. Write the query calculating the metric and list every property it depends on.
4. Verify reliable population of those dependencies in production.
5. Trace sequences across real user sessions.
6. Record what is valid today, what is missing, and any unresolved product-semantic choice that changes the conclusion. Classify confirmed defects versus proposed semantic changes with [`$tracking-plan-authoring-qa`](../tracking-plan-authoring-qa/SKILL.md#workflow) step 5.

Assess structural fitness (semantic validity, coverage, grain, joinability, aggregation safety, temporal validity, consistency, privacy) with [references/validation-dimensions-and-reports.md](references/validation-dimensions-and-reports.md), separating **correction** (violates the contract) from **redesign** (passes the literal contract but is structurally weak for analysis).

### 4. Determine the Readiness Delta

Grade both event and business-question readiness on the four-tier scale (`ready`, `caveated`, `directional`, `not ready`) in [readiness evaluation](../../wiki/analytics-and-tracking/readiness-evaluation.md).

Record the release delta (`newly measurable`, `more accurate/granular`, `unchanged`, `temporarily unverifiable`, `degraded/discontinuous`, `old proxy invalidated`). Judge against the actual product flow: never demand multi-step tracking for single-step flows, and never declare branching flows ready after testing one branch. Mark tracking capability `ready` when the data supports computation while definitional choices remain open, and leave remediation empty when nothing needs fixing.

### 5. Propagate Reporting Impact Safely

Audit every dependent object: saved event definitions, metrics, funnels, cohorts, retention and path analyses, dashboards, alerts, exports, ad destinations, CRM triggers, tracking plans, and event dictionaries. Decide per object: leave unchanged, update, add a parallel definition for continuity, replace an obsolete proxy, split an ambiguous metric, retire, or defer.

- **Side-by-side proxy replacement:** before swapping an older proxy for a new custom event, run both side by side comparing denominator, coverage, object IDs, timing, historical depth, and user overlap; keep the proxy while rollout lag explains continuity gaps.
- **Protect trend continuity:** bound new-event analyses so newly introduced signals do not create artificial first-time activations.
- **Version gating without future breakage:** filter saved reports on a minimum semantic version, comparing parsed numeric tuples with missing versions coalesced first (lexicographic comparison ranks `2.0.9` above `2.0.16`; see [query traps](../../wiki/analytics-and-tracking/metrics-and-windows.md#query-traps)), and drop exact build or version equality filters that silently exclude later releases.
- **Variable flows:** analyze variable-length journeys with path or sequence analysis; fixed-step funnels misrepresent them.

## Decision Outputs & Final Deliverable

For every released requirement, state:
1. **Implementation disposition:** `implemented correctly`, `needs correction`, `needs analytical redesign`, `missing`, or `unable to verify yet`.
2. **Analytical disposition:** answerable questions, affected metrics and readiness status, supported calculation and grain, permitted breakdowns and exclusions, reporting objects to update, confidence and evidence, and remaining gaps.

Deliver a concise release trust assessment covering **Trust boundary**, **Business-question impact**, **Metric-readiness delta**, **Implementation findings**, **Reporting impact**, and **Evidence record** (versions, windows, population coverage, caveats). Keep temporary rollout notes in validation evidence and structural rules in durable metric docs.

For developer-facing redesign requests or direct-testing validation reports, follow [references/validation-dimensions-and-reports.md](references/validation-dimensions-and-reports.md#developer-facing-requests-and-reports).

## Related Skills

- `$tracking-plan-authoring-qa`: author or revise implementation contracts.
- `$analysis-mode`: rebuild affected metrics, then run its dashboard handoff gates on every updated dashboard.
