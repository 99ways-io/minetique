<!--
Template description
Purpose: Maintain the current evidence-backed event inventory and the semantic, identity, source-of-truth, privacy, and counting rules needed to trust analytics.
Include: scope and architecture, one row per observed or explicitly planned event, exact event and property names, trigger meaning, source, bounded counts, business uses, readiness, counting rules, and evidence-backed open questions. Preserve identity, join, deduplication, idempotency, ordering, suppression, and value semantics when known.
Keep current observations, proposed requirements, and post-release validation separate. Required changes and validation evidence are human-owned and must remain empty unless supplied or explicitly approved by a real person.
-->

# Event Tracking Plan

## Scope and architecture

| Field | Value | Evidence |
| --- | --- | --- |
| **Journey or surface** | unknown | — |
| **Analytics system** | unknown | — |
| **Canonical user ID** | unknown | — |
| **Required join IDs** | unknown | — |
| **Attribution source** | unknown | — |
| **Privacy boundary** | unknown | — |

## Inventory boundary

Use one shared boundary for event counts. Record a row-level exception in the event inventory when an event uses a different period, population, or filter.

| Field | Value | Evidence |
| --- | --- | --- |
| **Source project or dataset** | unknown | — |
| **Reporting timezone** | unknown | — |
| **Inventory period** | unknown | — |
| **Included production boundary** | unknown | — |
| **Excluded environments or traffic** | unknown | — |
| **Missing boundary-property handling** | unknown | — |
| **Counting unit** | unknown | — |
| **Inventory query or method** | unknown | — |

## Event inventory

<!--
Use one row per observed or explicitly planned event. Put unresolved issues in `Related questions`; do not convert them into approved requirements.
`Inventory count` uses the shared boundary above. State any row-level period, population, or filter exception in the row and its evidence.
-->

| Event | Category | Source | Inventory count | Meaning | Key properties | Related questions | Business notes / use cases | Readiness | Evidence |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| `<event_name>` | <category> | <web, app, server, billing, or other> | <count or unknown> | <observed or approved semantic meaning> | `<property>` | <question ID(s) or —> | <decision, metric, or operational use> | <ready, caveated, directional, or not ready> | <state> [^1] |

## Counting and source-of-truth rules

| Field | Value | Evidence |
| --- | --- | --- |
| **Canonical conversion event** | unknown | — |
| **Deduplication key** | unknown | — |
| **Idempotency rule** | unknown | — |
| **Ordering or suppression rule** | unknown | — |
| **Value semantics** | unknown | — |

## Required changes

<!-- Human-owned. Do not populate this table automatically. Add a row only when a real person supplied or explicitly approved the requirement. -->

| ID | Event or scope | Approved change | Acceptance condition | Owner | Evidence |
| --- | --- | --- | --- | --- | --- |

## Validation evidence

<!-- Human-owned and post-release. Do not populate this table automatically or treat current observations as validation. -->

| Requirement | Test path | Known input | Expected events and order | Expected properties or state | Pass or fail condition | Evidence artifact | Validator |
| --- | --- | --- | --- | --- | --- | --- | --- |

## Open questions

<!-- Questions may also be referenced from individual event rows. -->

| ID | Related event(s) | Question | Why it changes implementation or interpretation | Owner or next source | Evidence |
| --- | --- | --- | --- | --- | --- |
| `Q-001` | `<event_name>` | <question> | <decision affected> | <person, system, or source> | <state or unknown> [^2] |

## Evidence

[^1]: [<source name — exact page, object, or section>](<direct URL or exact local path#section>) — <retrieved, observed, issued, or preserved YYYY-MM-DD>. <relevant claim or measurement context>.

[^2]: [<source name — exact page, object, or section>](<direct URL or exact local path#section>) — <retrieved, observed, issued, or preserved YYYY-MM-DD>. <relevant claim or measurement context>.
