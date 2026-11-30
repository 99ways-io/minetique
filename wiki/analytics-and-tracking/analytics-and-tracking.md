---
type: domain-hub
status: active
created: 2026-05-02
updated: 2026-11-30
tags: [analytics, tracking-plan, instrumentation, metrics, attribution]
---

# Analytics & Tracking Standards

Transferable standards for anyone who defines, instruments, or analyzes event data: data and product analysts, analytics engineers, and growth or marketing teams. Load only the slice the task needs; entity-specific IDs, baselines, and decisions belong in the entity account.

## Core Rules

- **Population before behavior:** define who can be counted separately from what they do. Acquisition, signup, and payment events usually set the denominator; behavioral funnels start at the first meaningful product action.
- **Specify before charting:** every decision metric has a written specification and passes a one-sentence acceptance check naming its denominator, outcome, windows, exclusions, and reporting window.
- **Semantic boundaries:** an event marks one business moment, with explicit fire and no-fire conditions, stable object IDs, and a deduplication key at its conversion grain.
- **Grade capability:** readiness measures whether tracking can compute a metric; open definitional choices are separate work.
- **Validate releases by claims:** after a tracking release, establish what the data now supports and with what confidence; delivery and well-formed payloads alone do not make a metric ready.
- **Privacy by default:** keep raw user-generated content and sensitive values out of payloads and URLs sent to analytics and ad platforms unless explicitly approved, and check the consent and data-protection rules of the jurisdictions involved.

## Slices

- [Event Taxonomy & Semantic Tracking](event-taxonomy.md) — semantic event naming, object context, conversion-boundary anti-patterns, producer-side deduplication, playback-progress and cumulative-value aggregation rules, and habit metrics.
- [Metrics & Window Policy](metrics-and-windows.md) — 14-field metric specification, 30-day baseline rule, engagement-weighted fractional attribution, natural-latency window policy with a one-sentence acceptance check, and query traps that silently change a metric.
- [Readiness Evaluation](readiness-evaluation.md) — four-tier readiness scale, tracking capability versus open definitions, common readiness failures, and B2B PLG/SaaS experimentation readiness checks.
- [Attribution & Ad Signals](attribution-and-ad-signals.md) — campaign parameter and click-ID maintenance, ad-platform tracking templates, redirect forwarding, multi-pixel audits, data-source category restrictions, tag-manager staging and sandbox QA, and server-side conversion feedback.

## Tracking Plan Contract

A tracking plan is an implementation contract connecting user journeys, exact trigger boundaries (when an event fires and when it stays silent), required event and user properties, canonical identity, attribution click IDs, billing lifecycle events, destination mappings, metric specifications, readiness status, privacy constraints, developer ownership, and recurring post-deploy QA. Every event answers: business meaning, exact fire and no-fire boundary, required event and user properties, dependent conversions and metrics, and QA verification method.

## Live Changes

Changes to live tracking (tag-manager publishes, SDK configuration, destination mappings, and saved definitions that dashboards or experiments depend on) follow backup → staging or draft → verification → rollback plan, with approval from the system's owner or the person accountable for it. Record what changed and which dependents it re-scoped in the entity account.

## Executable Skills

| Task | Skill |
|---|---|
| Define metrics, grade readiness, and build and hand off dashboards | [analysis-mode](../../skills/analysis-mode/SKILL.md) |
| Author, audit, and hand off tracking plans and event dictionaries | [tracking-plan-authoring-qa](../../skills/tracking-plan-authoring-qa/SKILL.md) |
| Decide what a shipped tracking release lets you trust and report | [post-release-tracking-validation](../../skills/post-release-tracking-validation/SKILL.md) |
| Design identity, billing, warehouse, and ad-feedback architecture | [cross-platform-analytics-architecture](../../skills/cross-platform-analytics-architecture/SKILL.md) |
| Record experiments and their results | [experiment-documentation](../../skills/experiment-documentation/SKILL.md) |

## Related

- [Experimentation](../experimentation.md) — experiment design and isolation, exposure, calling bars, A/A noise, and experiment economics.
