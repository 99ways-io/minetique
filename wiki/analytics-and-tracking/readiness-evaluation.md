---
type: domain-playbook
status: active
created: 2026-05-12
updated: 2026-11-30
tags: [analytics, instrumentation, metric-readiness, tracking-plan, saas, plg]
---

# Analytics Readiness Evaluation

Classify instrumentation capability honestly while keeping usable proxies distinct from ideal future definitions. Executed by [analysis-mode](../../skills/analysis-mode/SKILL.md), [post-release-tracking-validation](../../skills/post-release-tracking-validation/SKILL.md), and [tracking-plan-authoring-qa](../../skills/tracking-plan-authoring-qa/SKILL.md).

## Readiness Scale

| Status | Meaning |
|---|---|
| `ready` | Existing events and properties support a reliable stakeholder-facing metric (optional refinements may still be noted). |
| `caveated` | Usable now for decisions, with documented instrumentation or definition limits affecting precision. |
| `directional` | Proxy supports internal exploration; inadequate for formal stakeholder decisions. |
| `not ready` | Missing trigger boundaries, identifiers, or lifecycle states prevent a trustworthy answer. |

For each metric, record: desired definition, current proxy or event set, recommended filters and breakdowns, readiness status, and required engineering or definitional work (keyed to stable requirement IDs when engineering changes are needed).

## Classification Rules

- **Readiness grades tracking capability:** When events and properties can compute a metric reliably, classify it `ready` even while definitional choices remain open (such as score weights, phase boundaries, or canonical completion rules), and record the open choice as definition work.
- **Pragmatic proxies:** Classify an operationally useful proxy as `ready` or `caveated` with improvements noted; reserve `not ready` for metrics current tracking cannot answer.
- **Common readiness failures:** Views standing in for starts or completions; ambiguous save or progress triggers; completions duplicating progress; display titles lacking stable IDs; partial event streams substituting for source-of-truth billing state; SQL omitting dashboard filters; inactivity standing in for explicit abandonment.

## B2B PLG / SaaS Experimentation Readiness Checklist

- **Per-user versus deployment-wide flags:** Verify feature flags can target individual users or workspaces; deployment-wide configuration toggles block in-app A/B experimentation.
- **Group identification:** Confirm registered group types (e.g., `organization`, `workspace`) actually receive group-identify calls and carry group context on events; empty group types block workspace-level activation and revenue analysis.
- **Multi-surface project boundaries:** When one analytics project receives the marketing site, the core app, and customer-published apps or forms, enforce strict host and route separation before counting traffic or conversions.
- **Invite-flow defaults:** Audit multi-user invite UX for silent friction traps such as a pre-selected `No role` default that breaks team activation.

## Related

- [Analytics & Tracking hub](analytics-and-tracking.md)
- [Metrics & Window Policy](metrics-and-windows.md)
- [Event Taxonomy & Semantic Tracking](event-taxonomy.md)
