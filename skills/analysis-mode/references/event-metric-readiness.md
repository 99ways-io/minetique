# Event, Metric, And Readiness Patterns

## Event Modeling

Use semantic trigger boundaries ([event taxonomy](../../../wiki/analytics-and-tracking/event-taxonomy.md)):

| Prefix | Meaning |
|---|---|
| `view_*` | A screen, page, object, or content impression became visible. |
| `tap_*` | The user tapped or clicked a CTA or UI control. |
| `select_*` | The user made a choice in the UI. |
| `complete_*` | A successful completion boundary occurred. |
| `save_*` | State or progress was persisted. |

For each important event, define:

- exact trigger;
- non-trigger cases;
- required event properties;
- user-level properties set or updated;
- downstream metric or dashboard use;
- QA method;
- known duplicate, false-positive, or missing-context risks.

Prefer stable IDs such as user, object, product, step, post, transaction, or subscription ID. Titles, labels, display names, and step names are weaker proxies when stable IDs are missing or repeated.

Keep raw user-generated content out of analytics unless explicitly approved; send object IDs, content type, source screen, and state fields instead.

## Metric Definition

Specify every metric with the [14-field metric specification](../../../wiki/analytics-and-tracking/metrics-and-windows.md#14-field-metric-specification) and pass its one-sentence acceptance check before building the chart. Record the saved insight or dashboard reference beside the status.

## Population Versus Behavior

Keep the eligible population separate from behavior unless the population event is itself the behavior under study. Acquisition, subscription, signup, purchase, and cohort-entry events usually belong in filters, cohorts, or denominators; behavioral funnels start with the first product action that answers the story question.

For app-first post-purchase behavior, billing-system lifecycle events (trial started, initial purchase) usually make better buyer-entry populations than a web checkout event. Use the web event only when the question is checkout or the web-to-app handoff.

## Proxy Selection

- Use view or detail events when they are the best available activity proxy and completion events are undercounted or inconsistent.
- Use completion events when trigger semantics and progress payloads are trustworthy.
- Use save or progress events for state persistence only after confirming when they fire.
- Use lifecycle events from billing, subscription, or other source systems for buyer entry, renewal, cancellation, entitlement, or revenue state.
- Mark title-based sequence analysis `inferred` until source code, content maps, or stable step IDs validate the mapping.

## Readiness

Grade on the four-tier scale in [readiness evaluation](../../../wiki/analytics-and-tracking/readiness-evaluation.md). When an operationally useful proxy exists, grade it `ready` or `caveated` and put the improvement in the "needed to make it right" field; reserve `not ready` for metrics current tracking cannot answer.

## Required Change Pattern

For implementation requests, use stable IDs and exact requirements:

- what to add, fix, remove, or validate;
- exact event name or canonical replacement;
- exact trigger boundary;
- required properties;
- privacy constraints;
- downstream metric affected;
- whether the change is required or suggested.

Use `required` for changes needed to make current metrics reliable and `suggested` for cleanup or future analytical value that does not block current reporting.
