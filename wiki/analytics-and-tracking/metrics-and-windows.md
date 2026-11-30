---
type: domain-playbook
status: active
created: 2026-05-12
updated: 2026-11-30
tags: [analytics, metrics, dashboards, experiments, conversion-windows, sql]
---

# Metrics & Window Policy

Define every product and experiment metric before building charts by separating eligible population, measured behavior, natural latency windows, filters, breakdowns, attribution credit, and proxy limits, then check the query that computes it against known traps.

## 14-Field Metric Specification

| Field | Purpose |
|---|---|
| Story question | Plain-language business decision the metric answers. |
| Eligible population | Users, accounts, subscriptions, sessions, or objects eligible to enter. |
| Population source | Events, cohorts, user properties, or billing lifecycle records defining eligibility. |
| Population use | Cohort or filter, denominator, or funnel step. |
| Behavioral start | First measured product behavior after eligibility. |
| Steps | Ordered funnel steps or aggregation rule. |
| Reporting window | Calendar or event-date span included in the read. |
| Conversion window | Maximum elapsed time allowed from denominator to outcome. |
| Maturity window | Minimum age required before a denominator row can enter a delayed outcome. |
| Filters | Event, user, platform, environment, and internal-user exclusions. |
| Breakdowns | Diagnostic dimensions explaining movement. |
| Attribution model | Rule assigning revenue or value credit across multiple objects or touches. |
| Proxy caveats | Known instrumentation limits affecting precision. |
| Status & insight | `draft` / `active` / `superseded` / `needs validation`, plus the saved insight reference. |

## Core Metric Rules

- **Separate eligibility from behavior:** Use cohorts or filters for who can be counted (acquisition, signup, paid status) and behavioral events for what they do afterward.
- **30-day default baseline:** Use 30 days for durable narrative metrics unless evaluating short-term launches, volatility, or formal experiment windows.
- **Stable IDs over titles:** Never infer day- or object-level progression solely from repeated display titles without labeling it a caveated proxy.
- **Engagement-weighted fractional attribution:** Assign customer value proportionally across meaningfully engaged objects (programs, products, content); give 100% credit to the first touch only when the question is first-touch acquisition. Reconcile totals at the customer level and report attributed users, total attributed value, value per attributed user, raw unique engaged users, and a data-quality indicator.

## Window Policy by Outcome Type

Keep reporting, conversion, maturity, and observation windows distinct; one generic "date range" hides the choices. Adjacent cards on one dashboard can share a reporting window while using distinct conversion and maturity windows matched to natural latency:

| Outcome class | Natural latency and window policy |
|---|---|
| Same-surface UI progression | Minutes to hours matched to session length; state explicitly on experiment cards. |
| Single-visit web-funnel progression | Same journey (8-hour default for web quiz and pricing funnels). |
| Activation / subscription start | Journey window when immediate; explicit multi-day horizon otherwise. |
| Paid subscription start | Trial length plus direct-purchase latency (e.g., 7 days when trials convert). |
| Observed revenue | Match the paid-outcome window; label explicitly as observed gross, net, modeled, or adjusted index, and never present short-window observed revenue as LTV. |
| Trial conversion | Trial length plus grace or billing delay; exclude immature trial starts. |
| Renewal | Billing cadence (weekly, monthly, annual) plus retry window; the denominator holds only users with a renewal opportunity. |
| Cancellation, refund, dispute | Early dissatisfaction uses D1 / 48 h / 7 d; lifecycle churn aligns with billing state. |
| Retention | Meaningful return cadence (D1, D7, D30, W1, M1), excluding immature entrants. |
| Sales-assisted conversion | Operational sales cycle (lead → booked → attended → closed → paid), never session windows. |

### Window Reconciliation and Acceptance Check

When two charts disagree on the same metric, check window differences before interpreting data. Align windows across SQL tables and visual funnels before handoff. Every decision-critical card must pass this one-sentence test:

> Among `[denominator]`, what share or value completed `[outcome]` within `[conversion/observation window]`, excluding `[immature or invalid population]`, over `[reporting window]`?

## Query Traps

Query semantics that silently change a metric. Run results through these checks before reporting an empty, all-time, or round-numbered result.

- **Context lost outside the editor:** A query run through an API, connector, or saved-query path can drop the editor's date range and internal or test-account filters, and many tools cap returned rows silently (often at 100). Write explicit timestamp bounds and exclusions, a deterministic `ORDER BY`, and a `LIMIT` sized for every row; after a fresh run, check truncation flags and the first and last plotted dates. Tile labels can misstate the applied range, so confirm final numbers with an explicitly date-bounded query.
- **Left joins that fill defaults:** Some engines (ClickHouse-based tools among them) return empty strings or zeros for unmatched right-side columns, so `IS NULL` tests misclassify rows. Use `IN (subquery)` membership or explicit match counts, and treat an impossible result (zero unmatched rows, 100% completion) as a join defect.
- **Timezone literals:** A bare datetime literal can be read in the project or warehouse timezone. State the timezone explicitly or use relative intervals, and add a count that proves the window holds data.
- **Raw SQL skips saved filters:** Saved funnels and trends can apply the project's internal and test-account filters automatically; raw SQL applies only the exclusions it writes. Copy them in when SQL repeats a saved card's metric.
- **Nullable values in catch-all branches:** A `CASE` or `multiIf` whose last branch catches everything absorbs nulls; when scroll depth is missing for part of the traffic, every unknown lands in the top band. Exclude nulls explicitly and report the unknown share beside the result.
- **Breakdown attribution:** A funnel broken down by an event property counts a person under every value they reached in the window, so people exposed to both variants appear in both rows; first-exposure SQL assigns each person once. Mirror the funnel's attribution and filters before reconciling the two.
- **Exclusion steps:** Funnel exclusion steps remove people from numerator and denominator alike, and a longer conversion window widens the exclusion. When a cancelled payer must count as not retained, use an ordinary step or explicit SQL.
- **Duplicate rows:** One event can appear twice with the same event ID, timestamp, and properties but different ingestion times; a resend awaiting asynchronous deduplication fits that pattern. Deduplicate by event ID before summing or counting, and do not report such pairs to developers as double-fires.
- **Unions and repeated CTEs:** Count each `UNION ALL` branch's rows before trusting a total built from them. Engines that inline CTEs re-run them at every reference; reference a heavy CTE once and pair rows with window functions or conditional aggregation instead of self-joins.
- **Version comparison:** Lexicographic comparison ranks `2.0.9` above `2.0.16`. Compare parsed numeric version tuples, coalescing missing versions first, and filter saved reports on a minimum version so later releases stay included.
- **Cross-system reconciliation:** Check that two systems hold the same order set without exporting rows by comparing `(count, sum(id), sum(id * id))`; localize mismatches by grouping on `id % N` buckets.

## Related

- [Analytics & Tracking hub](analytics-and-tracking.md)
- [Readiness Evaluation](readiness-evaluation.md)
- [Experimentation](../experimentation.md) — experiment exposure, calling bars, and A/A noise.
