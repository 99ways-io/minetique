---
type: domain-playbook
status: active
created: 2026-05-02
updated: 2026-11-30
tags: [analytics, event-taxonomy, conversion-tracking, tracking-plan]
---

# Event Taxonomy & Semantic Conversion Tracking

Events are trustworthy when names, trigger boundaries, object context, and conversion semantics match real business commitments; page loads and UI clicks are weaker proxies. Execute tracking-plan authoring and QA with [tracking-plan-authoring-qa](../../skills/tracking-plan-authoring-qa/SKILL.md).

## Naming & Object Context Standards

- Use semantic `snake_case` prefixes consistently: `view_*` (impressions), `tap_*` (UI taps), `select_*` (choices), `complete_*` (confirmed completions), `save_*` (persisted state).
- Attach stable object IDs alongside display titles (e.g., `course_id`, `lesson_id`, `lesson_title`, `step_id`, `day_number`, `post_id`) and the resulting state on toggles and likes.
- Keep raw user-generated content (post bodies, comments, form free text, search queries) out of analytics payloads unless explicitly approved.
- Retire noisy automatic screen and click events once explicit semantic events cover the journey.
- Mark event meanings inferred from naming, observed properties, or volumes as `inferred` until verified against source code or product documentation.

## Semantic Conversion Rules & Anti-Patterns

- Define exact fire and no-fire conditions before implementation; fire conversion events only when the business commitment completes.
- Carry conversion-grain deduplication IDs (`order_id`, `transaction_id`, submission ID) plus the user identifiers and click IDs downstream attribution needs.
- Where a producer can resend (retries, queues, backfills), give each event a deterministic ID derived from its business key (e.g., a UUIDv5) and a frozen timestamp so repeats merge downstream; backfill missing events through the capture path with those IDs, never by replaying fulfillment automations.
- QA real user paths, including direct entry, page refresh, back/forward navigation, and SPA route transitions.
- **Anti-patterns to eliminate:**
  - Firing `Lead` on a sales-video pageview, or gating it on a weak predicate such as `if (email)` while required fields (`name`, `phone`) are empty; verify the exact live DOM gating against the spec.
  - Counting plan-card clicks as checkout starts before checkout initializes.
  - Suppressing SPA pageviews in funnel reports or sending placeholder strings instead of real values.
  - Renaming events without updating downstream destinations and ad conversion actions.

## Verified Behavioral Event Patterns

- **Playback progress and seeks:** One playback attempt emits progress updates, and autosaves do not start a new attempt. `start_position_seconds` marks where the attempt started (seeks preserve it); `end_position_seconds` marks the position at save time; `played_duration_seconds` counts content actually played (it differs from end − start after a seek); `played_percentage = played_duration_seconds / media_duration_seconds × 100`; `progress_percentage = end_position_seconds / media_duration_seconds × 100` (current position). Emit seeks as separate events.
- **Cumulative-value sequence aggregation without attempt IDs:** Plain sums of cumulative progress values overcount watch time. Order saves per (user, session, content object, timestamp): add the first value, add positive deltas, add zero for unchanged repeats, and add the full value whenever the reading decreases, which marks a new run. Timestamps and order suffice without an extra attempt ID.
- **Habit and participation metrics:** Measure habit North Stars (e.g., at least 3 sessions per week for 4 consecutive weeks) from confirmed completion or playback events, never generic screen views; measure participation in a program or challenge from an explicit join event, never from indirect signals such as uploads.

## Related

- [Analytics & Tracking hub](analytics-and-tracking.md)
- [Metrics & Window Policy](metrics-and-windows.md)
- [Readiness Evaluation](readiness-evaluation.md)
