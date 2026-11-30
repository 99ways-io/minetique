# Worked Example: Subscription App Tracking Plan

A synthetic example for Acme Lingo, a fictional language-learning subscription app with a web quiz funnel, web checkout, iOS and Android apps, and store billing. Every name, count, and ID is illustrative. Adapt columns to the recipient.

## Architecture Summary

| Source | Role | Example events |
|---|---|---|
| Web SDK | Acquisition context, quiz intent, paywall, checkout entry | `view_quiz_step`, `select_quiz_answer`, `view_paywall`, `tap_checkout` |
| Server (payment webhook) | Web purchase truth | `checkout_completed` with `order_id`, `revenue`, `currency` |
| App SDK | Activation, lessons, practice, community | `view_lesson`, `complete_lesson`, `play_audio`, `save_lesson_progress` |
| Billing system (server) | Store trials, renewals, refunds, cancellations | `trial_started`, `subscription_renewed`, `refund_issued` |

Canonical user ID: the auth user ID, identified at signup on the web and at login in the app. The anonymous web ID is aliased to it at signup, the billing system stores it as its customer ID, and click IDs and UTMs persist on the user before billing events arrive.

## Event Dictionary

Excerpt. Production project; 30 days to the refresh date; the source query counts events by name and SDK; internal users, test devices, and staging builds excluded; refreshed weekly.

| Event | Source | Count | Meaning | Key properties | Readiness | Linked IDs |
|---|---|---:|---|---|---|---|
| `view_paywall` | App SDK | 42,000 | Paywall became visible (inferred) | `paywall_id`, `placement`\* | caveated | REQ-001 |
| `save_lesson_progress` | App SDK | 310,000 | Playback progress autosaved | `lesson_id`, `played_duration_seconds` (cumulative) | directional | REQ-002 |
| `submit_practice_answer` | App SDK | 65,000 | Practice answer submitted | `exercise_id`, `answer_text` | not ready | REQ-003 |
| `screen_view` | App SDK (automatic) | 880,000 | Automatic screen view; redundant once explicit views are verified | `screen_name` | — | SUG-001 |
| `trial_started` | Billing | 1,500 | Store trial began | `product_id`, `period_type`, `store`, `transaction_id` | ready | — |

\* Present but malfunctioning: `placement` is always `home`.

Missing events, listed explicitly: `complete_placement_test`, `join_study_group`, `like_lesson`, `expand_replies`, `seek_audio`.

## Required and Suggested Changes

`REQ-*` holds confirmed defects against the agreed contract; `SUG-*` holds proposals awaiting approval.

| ID | Change | Trigger boundary | Properties | Validation |
|---|---|---|---|---|
| REQ-001 | Fix `view_paywall` false positives | Fires when the paywall is visible; never on app open or for subscribers routed past it | `paywall_id`, `placement`, `trigger` | Free test user opens a locked lesson: one event with `placement=lesson_lock`; subscribed test user: none |
| REQ-002 | Complete the playback payload under the existing event names | Unchanged | `unit_id`, `lesson_id`, `audio_id`, `media_duration_seconds`, `start_position_seconds`, `end_position_seconds`, `played_duration_seconds`, and both percentages; add `seek_audio` | A scripted play, seek, and autosave path matches the [redesign request](#redesign-request) |
| REQ-003 | Remove raw answer text | Unchanged | Replace `answer_text` with `answer_correct` and `attempt_number` | No free text in sampled payloads |
| SUG-001 | Retire automatic `screen_view` | After explicit `view_*` events cover every screen in production | — | Coverage table shows no uncovered screens |

## Metric Readiness

| Metric | Desired definition | Current proxy | Breakdowns and filters | Status | Needed to make it right |
|---|---|---|---|---|---|
| First-week activation | Trial starters completing a lesson within 7 days of trial start | `trial_started` → `complete_lesson` | Platform, acquisition source; internal excluded | ready | — |
| Paywall-to-trial rate | Trial starters ÷ users shown a paywall | `view_paywall` users → `trial_started` | Placement | caveated | REQ-001 |
| Weekly listening time | Audio seconds played per active user per week | `save_lesson_progress`, sequence-aggregated | Unit | directional | REQ-002 |
| Answer accuracy | Correct answers ÷ submitted answers per exercise | None | — | not ready | REQ-003 |

## Action Tables

Event audit:

| Event | Business properties present | Required fix |
|---|---|---|
| `view_paywall` | `paywall_id`, `placement`\* | REQ-001 |
| `complete_lesson` | `unit_id`, `lesson_id`, `score` | |

Fix report:

| Issue | Plan | Changes by system | Remaining gap | Owner |
|---|---|---|---|---|
| Subscribers counted as paywall viewers | Fire only from the paywall's visible callback | App: move the call; dashboards: none | Older builds over-fire until users update | App team |

Developer specification:

| Wanted property | Source field | Example value |
|---|---|---|
| `lesson_id` | `lesson.id` | `ls_0412` |
| `lesson_title` | `lesson.title` | `Ordering at a café` |

## Redesign Request

Problem: `save_lesson_progress` carries only a cumulative `played_duration_seconds`, so analysts cannot tell where an attempt started, how far the learner got, or how a seek changed the count, and summing saves counts 150 s for 90 s of listening.

| Property | Meaning |
|---|---|
| `start_position_seconds` | Position where this playback attempt started; a seek keeps it. |
| `end_position_seconds` | Position at save time. |
| `played_duration_seconds` | Audio actually played in this attempt, excluding skipped spans. |
| `played_percentage` | `played_duration_seconds / media_duration_seconds × 100`. |
| `progress_percentage` | `end_position_seconds / media_duration_seconds × 100`. |

| User action (300 s audio) | Expected events |
|---|---|
| Plays from 0 s; autosave at 60 s | `save_lesson_progress`: start 0, end 60, played 60, played 20%, progress 20% |
| Seeks from 60 s to 120 s | `seek_audio`: from 60, to 120 |
| Plays to 150 s; autosave | `save_lesson_progress`: start 0, end 150, played 90, played 30%, progress 50% |

Aggregate listening time as the first value plus positive deltas: 60 + 30 = 90 s.

## Validation Report

- **REQ-001:** As a free test user, I opened a locked lesson; one `view_paywall` arrived with `placement=lesson_lock`. As a subscribed test user, I opened the same lesson; none arrived. Passes.
- **REQ-002:** Passes; payloads and the `seek_audio` event match the redesign request.
- **REQ-003:** Passes; sampled `submit_practice_answer` payloads carry `answer_correct` and `attempt_number` and no free text.
