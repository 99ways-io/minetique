---
type: domain-playbook
status: active
created: 2026-05-01
updated: 2026-11-30
tags: [experimentation, statistics, cro, product-experiments, aa-testing, holdouts]
---

# Experimentation

Decision-useful principles for designing, running, reading, and documenting controlled experiments: conversion (CRO) tests, product feature experiments, pricing and policy tests, and holdouts. Define every metric with the [metric and window policy](analytics-and-tracking/metrics-and-windows.md); write experiment records with [`$experiment-documentation`](../skills/experiment-documentation/SKILL.md) and compounded uplift with [`$cro-compounded-uplift-sheet`](../skills/cro-compounded-uplift-sheet/SKILL.md).

## Program Start: Prove the System

1. Validate measurement of the agreed metrics; this phase lasts as long as the tracking gaps require.
2. Run an A/A (zero) experiment. It proves that the setup measures the target metrics end to end, revenue included, and gives each metric's noise level and time to a conclusive result, the reference for judging every later experiment ([A/A noise](#aa-noise--stabilization)).
3. Launch the first real experiment once the A/A shows no bias, and keep the A/A running for a while.
4. Prepare each experiment while the previous one runs. When few conversions a month reach the primary outcome, or a trial delays them, run about two concurrent experiments, on separate surfaces and roughly six weeks each.

## Design & Isolation

- **One primary change per test:** a bundle shows that outcomes moved without identifying which ingredient caused the shift, and a losing bundle has to be retested piece by piece. When factors must ship together, use a factorial design (for example 2×2 crossing placement × copy) and compute pooled factor effects and interactions yourself; testing tools usually compare each cell only to control.
- **Below-the-fold treatments:** assign and record exposure at page load, and fire a separate "surface reached" event (within about 400 px of the section) as an activation filter that toggles between all exposed visitors and surface reachers. Deferring assignment until scroll starves exposure.
- **Step-skipping treatments:** when a treatment removes a funnel step, exclude both the skipped step and the step it lands on from arm comparisons; compare only downstream steps both arms reach the same way.
- **Split stability:** keep the variant split fixed (for example 50/50) and ramp traffic with the rollout percentage; shifting variant weights mid-run mixes day-level traffic differences into the comparison (Simpson's paradox).
- **Denominators follow eligibility:** trial conversion among trial starters, renewal among users due, step drop-off among users reaching the prior step; exclude users who converted before exposure.
- **Overlapping experiments:** run one pricing or trial-policy test per funnel, because concurrent pricing and trial-policy tests interact directly on plan selection and payment rate. Limit overlapping tests on low-traffic surfaces and document the concurrency risk in each record.

## Exposure, Assignment & Validity

- **Bucketing identity:** assign by device or browser identifier whenever identity continuity is anonymous, cookie-based, mixed, or unverified; assign by user ID only when a verified persistent ID exists and assignment happens after identification. Identifying shoppers mid-journey (at checkout, for example) changes the bucketing key, and excluding people seen in several variants then drops the crossovers, disproportionately buyers. Never change the bucketing identifier after launch; relaunch instead.
- **Semantic exposure:** count exposure at the first user-visible treatment boundary, with browser context. Server-side assignment calls include bots, crawlers, and prefetches that never render, and a variant property stamped on every later event across the site is not a scoped exposure. Under consent gating, assign only when tracking is allowed and render the default otherwise, so no visitor sees a variant without an exposure record.
- **Unassigned ≠ Control:** render baseline UI safely on failed, timed-out, or unassigned lookups without relabeling them Control, bootstrapping `control`, or firing a manual exposure. Preserve valid assignments when downstream rendering or tracking fails; dropping post-assignment failures creates selection bias.
- **Conditional assignment bias:** an aggregate 50/50 split or a passing sample-ratio check can hide slices that land disproportionately in one arm. Check asymmetric mechanisms first (evaluation failures defaulting to Control, arm-specific eligibility or delivery gaps), then balance by acquisition source, device, new versus returning, and identity transition, and inspect which identifier reaches the assignment hash on each runtime path.
- **Evenly split bots pass every health check:** automation that masks its user agent and automation flags splits cleanly between arms, passes the sample-ratio check, and pulls both arms toward its own rate. Detect it by exposure bursts and uniform country, browser, screen, and language profiles; exclude it on pre-assignment signals only.
- **Experiment window:** some tools keep an ended experiment's flag serving the kept variant to everyone and stamping events; bound analyses strictly to the formal experiment window, and retire the flag once its code is removed. Changing a stopped experiment's allocation invalidates its sample-ratio check.
- **Metric hygiene:** test-account filters may apply to exposures and skip metric events, so keep validity guards (non-null amount and currency, internal-user exclusions) inside metric definitions. When revenue per visitor rises while purchase rate and order value fall, check orders per purchaser and device IDs per person: one over-merged identity can carry much of an arm's revenue.

## Calling Winners & Statistical Discipline

- **Calling bar:** decide on the primary downstream outcome (completed purchases, paid starts, revenue or profit per visitor; for product experiments, the activation, retention, or paid outcome the decision rests on) once the variant holds at least a 90% chance to beat control (the Bayesian posterior probability that its true rate exceeds control's) for about two consecutive days, with the planned conversions per arm reached and the lift beyond A/A noise at that sample. Compare matched periods, and check outliers, devices, and platform labels before calling.
- **Keep-control default:** when the downstream outcome is indistinguishable from control, keep control unless shipping for a documented non-conversion reason (removing false scarcity, freeing layout space for the next test). Record loss, inconclusive, and broken build as distinct outcomes.
- **Small-sample streaks fire falsely:** a two-day 90% streak fires on pure noise in a material share of small-sample A/A checks, and less often over three days. Require the planned minimum conversions per arm and a lift beyond A/A noise before applying a streak call.
- **Multiple comparisons:** across many A/As and metrics, about one check in ten excludes zero at 90% (one in twenty at 95%) by chance alone.
- **Untouched-segment check:** when a change affects only one device or page type, inspect arm balance in the untouched segment; a gap there signals noise or assignment bias, so keep running until it converges.
- **Stop-loss while running:** track signed cumulative outcome impact per variation against control (`+` gained, `−` foregone). Benchmark each variation against control's cumulative rate up to the earlier of the reporting day and that variation's last traffic day; once a variation stops, freeze its participants, keep counting window-eligible late conversions, and never compare its frozen cohort with later control rates. The overall impact sums the variation-level impacts. Stop-loss and win probability inform the decision; neither stops or ships a variant automatically.
- **Mean metrics:** when reconstructing a Bayesian win probability for a mean metric such as revenue per participant, use the `n − 1` sample variance.

## A/A Noise & Stabilization

- **Three metrics:** the immediate metric (the earliest meaningful post-exposure behavior, once per person), unique purchasers, and revenue per participant. Keep revenue **uncapped** on A/As and low-conversion funnels: a 99th-percentile cap across all participants lands on the cheapest orders when only a few percent convert and on zero when fewer than 1% do, turning revenue into a second purchase count.
- **Daily and cumulative views:** daily per-arm rates swing and cross often; the cumulative relative gap (arm rate ÷ control rate − 1) sums those swings, so leads cancel and bounds narrow. Draw 90% bounds only once each arm has at least 5 converters and 5 non-converters (for revenue, at least 5 purchasers).
- **Reading:** the tolerance on day *d* is the 90% half-width of the comparable A/A; a metric has settled when its gap stays inside a pre-agreed margin across several completed days while the bounds narrow. Report gaps and bounds without an automatic verdict. Bias shows as a sustained same-sign gap outside the bounds, off-split allocation beyond chance, or mixed assignments; trace it stage by stage (eligible → assigned → delivered → exposed → outcome) before trusting later tests.
- **Non-transferable bands:** never apply one A/A's band to an experiment with a different sample size or base rate; compute the target experiment's own no-difference band and plot the same-day A/A gap beside it. Never average segment relative gaps to rebuild the overall gap; recombine numerator and denominator counts across all segments, Unknown included.
- **Late count start:** when exposure fires once per person per experiment, moving the analysis start forward (after a tracking upgrade, for example) drops returning pre-cutover entrants. Read exposures from launch and enter returning pre-cutover users on their first post-cutover qualifying visit, under their original arm.
- **Pooled A/As:** pool only A/As with identical definitions; count each person once, with the first enrollment across the pooled A/As fixing arm and outcome start; align days to each page's launch and show only days every A/A has begun; sum participants, outcomes, and sums of squares per arm before computing gaps; audit page mix without reweighting.
- **Reference A/A for a downstream experiment:** when a test enters users later in the funnel than the page A/As running on its pages, give each of its participants their first-seen A/A arm and compute the test's own metrics from its own exposure point. Independent hashing spreads both A/A arms evenly across the test's arms, so the A/A-arm gap is pure chance on the exact test population; confirm nearly every participant holds an A/A arm. While the A/A runs, the test's gap within each A/A arm should converge on the same effect; a persistent split flags interaction or assignment defects.

## Holdouts & Sparse Samples

- **Holdouts:** a holdout withholds a program, feature, or channel (lifecycle messaging, for example) from a random share to measure its incremental effect; credit for any single component stays untested. Exclude every person linked to several accounts, since dropping only the people whose accounts landed in different arms selects on assignment.
- **Sparse cells:** use the two-sided Fisher exact test alongside Wilson or Newcombe intervals when cells are small or zero.
- **Within-person change:** for continuous engagement, analyze each person's post-minus-pre change; at a pre/post correlation of 0.75 this cuts the standard error by about 30%, and regression adjustment on the pre-period (CUPED) does at least as well.
- **Stages before pooling:** keep lifecycle stages whose baseline rates differ by an order of magnitude or more separate before pooling them.

## Economics, Pricing & Promotion Readouts

- **Downstream and profit validation:** evaluate product, pricing, shipping, and reassurance tests on completed purchases, revenue per visitor, or profit per visitor; upstream add-to-cart and checkout clicks routinely diverge from them.
- **Fulfillment and shipping options:** compare profit per visitor when fulfillment costs differ across options, and check consumer law before pre-selecting a paid add-on (in the EU, Article 22 of the Consumer Rights Directive requires express consent to extra payments, so a pre-ticked paid option is refundable).
- **Subscription trial policy:** compare the expected-revenue index `P × (1 + S × L)`, where `P` is the matured first-payment rate, `S` the annual-plan share among payers, and `L` the assumed annual-over-monthly LTV premium, across `L ∈ {0%, 50%, 100%}`. Day-one payers often outperform trial converters in LTV, so state equal LTV between them as an explicit assumption.
- **Price-pair tests only (never UI tests):** normalize upfront annual cash to monthly-equivalent value per visitor, `paid-start rate × (monthly share × monthly price + annual share × annual price × M ÷ 12)`, where `M` is the annual LTV multiplier (1 + the premium), and label the result a modeled index, never observed revenue or LTV.
- **Conditional multi-item promotions** ("2nd item 20% off"): calculate margin break-even before repeating. Most of the discount cost can go to buyers who would have bought several items anyway, so break-even can demand an unusually high gross margin. Where bot traffic corrupts session conversion rate and no holdout exists, compare daily orders and add-to-cart people.

## Recurring Audience & UX Priors

Patterns that recurred across programs; treat each as a prior to test per site.

- **Clarify unfamiliar products by demonstration and concrete use:** for novel products, showing how the product works above the fold and rewriting copy around concrete everyday situations has outperformed generic audience or role labels.
- **Mobile product-page compactness:** minimizing vertical dead space and banner or timer height between the product image, variant selectors, and add-to-cart keeps the primary buying controls above the fold and has lifted mobile conversion.
- **Reassurance as decision architecture:** organize trust content around live buyer objections at the exact point they arise; consolidating and labeling existing answers beats bolting on generic trust badges or displacing product proof.
- **Static proof over review slideshows:** default to static, scannable proof that visitors read at their own pace over auto-advancing review carousels.
- **Funnel-stage copy and user agency:** match messaging to buyer readiness (economic justification at purchase, curiosity and learning earlier); preserve user agency when trust is fragile; treat form friction as a lead-quality lever as well as a cost.
- **Timers that survive background tabs:** store a countdown's start timestamp in local storage and compute elapsed wall-clock time, so urgency timers stay accurate in throttled background tabs; reveal booking widgets inline instead of redirecting.

## Experiment Documentation Standard

Document experiments as concise decision records with [`$experiment-documentation`](../skills/experiment-documentation/SKILL.md):

- **Analysis sequence:** (1) winner and the exact supporting data → (2) likely causal mechanism → (3) narrow, evidence-backed audience learning → (4) remaining context. Place unproven interpretations and follow-up ideas in a separate `Future Experiments` section.
- **Tracker fields (21 core + 9 recommended):** core — `Test Name`, `Status`, `Date Launched`, `Date Ended`, `Hypothesis`, `Control Version`, `Variant Version`, `Funnel Stage`, `Platform`, `Control Description`, `Variant Description`, `Screenshot Control`, `Screenshot Variant`, `Primary Metric`, `Uplift %`, `Confidence`, `Secondary Metrics`, `Result Status`, `Winner`, `Walkthrough`, `Analysis`. Recommended — `Experiment Owner`, `Sample Size`, `Traffic Allocation`, `Variant Mapping`, `Decision Taken`, `Implementation Status`, `Follow-up Experiment`, `Guardrail Metrics`, `Segment Notes`. `Control Version` and `Variant Version` name the build, theme, or release that served each arm; `Walkthrough` links a recorded explanation of the result. Feature experiments and holdouts use the same fields; for a holdout, `Winner` records whether the withheld program earned its keep.
- **Compounding:** multiply sequential, comparable deployed lifts on one primary outcome, never add them, and keep a qualified register (lifts at or above a threshold such as 7%) beside an all-deployed register with [`$cro-compounded-uplift-sheet`](../skills/cro-compounded-uplift-sheet/SKILL.md).

## Related

- [Metrics & Window Policy](analytics-and-tracking/metrics-and-windows.md)
- [Analytics Readiness Evaluation](analytics-and-tracking/readiness-evaluation.md)
- [Event Taxonomy & Semantic Conversion Tracking](analytics-and-tracking/event-taxonomy.md)
