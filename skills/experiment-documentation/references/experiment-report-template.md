# Experiment Record Template

Use this template for experiment records: conversion (CRO) tests, product feature experiments, pricing and policy tests, and holdouts. Keep sections concise.

## Backstory

State the real trigger behind the experiment, usually the team's motive; leave out operational discussion pasted from launch threads. Then state what changed and why it was worth testing. Describe the actual intervention precisely. Do not imply a replacement if the experiment introduced something new.

## Hypothesis

Connect the intervention to the expected behavior change. Name the funnel step, product surface, or decision moment the experiment was meant to influence. For a variant that bundles several changes, keep the hypothesis basic.

## Facts

Include only known facts:

- Status
- Date launched
- Date ended
- Funnel stage or product surface
- Platform or testing tool
- Eligible population and exposure point
- Variants and traffic allocation (for a holdout, the withheld program and the holdout share)
- Primary metric
- Secondary and guardrail metrics
- Result
- Winner
- Practical decision
- Missing fields as `TODO`

## Analysis

Follow this sequence:

1. State which variation won and the downstream business outcome supporting that decision.
2. If upstream engagement and downstream conversion moved differently, state that relationship directly before explaining details.
3. For a single-change variant, analyze likely reasons behind the observed changes in the user's or buyer's terms: uncertainty reduced, motivation increased, objection handled, expectation clarified, or decision barrier removed. For a bundled variant, state instead that no component can be credited.
4. Compare the result with related earlier and later experiments when the entity has a documented experiment corpus. Explain how the current result combines, strengthens, narrows, or operationalizes prior learnings.
5. Keep experiment-specific decisions and rollout implications here.
6. Add other relevant information only if it changes interpretation or future action.

Rules:

- State only claims the evidence supports.
- Use `may`, `might`, `likely`, or `suggests` for plausible but unproven explanations.
- Separate upstream movement from downstream validation.
- For commerce or acquisition funnels, do not let an upstream primary metric dominate the analysis when downstream purchases, paid starts, qualified leads, or revenue clearly determine business value. For product experiments, the activation, retention, or paid outcome the decision rests on plays that role.
- For a holdout, report the withheld program's incremental effect on the decision metric; credit for any single component stays untested.
- State when later evidence strengthens, weakens, narrows, or overturns a prior interpretation.
- If a variant was shipped for practical implementation reasons despite weak metric evidence, call it an implementation decision rather than a validated win.
- If a variation was stopped early for performance reasons, treat it as lost. Do not use later aggregate conversion-rate movement to reverse that decision unless the user explicitly provides corrected final evidence.
- Keep conclusions as narrow as the evidence allows.

## Generalized Learning

Include this section only when all conditions are met:

- The hypothesis is well-defined.
- Data quality is reliable.
- Tracking accuracy is trustworthy.
- Sample size is sufficient.
- The experiment shows a meaningful and interpretable pattern.

If any condition is missing, omit this section. Do not force a generalized learning.

Generalized learnings must be behavioral or strategic principles derived from the experiment itself. They should not be lessons about how to interpret data, statistical caution, analytics process quality, tracking accuracy, or measurement hygiene.

## Future Experiments

List testable hypotheses that are plausible but not proven by the current experiment. Use this section for alternative placements, stronger variants, or adjacent ideas. Include measurement refinements only when they materially affect future experiment design, not as a substitute for a generalized learning.

## Related

Add relevant internal wiki links.
