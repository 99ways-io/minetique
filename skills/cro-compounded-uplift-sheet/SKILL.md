---
name: cro-compounded-uplift-sheet
description: Build and adapt a small two-tab spreadsheet (Google Sheets or Excel) that compounds analyst-approved relative lifts from deployed experiments into qualified and all-deployed uplift. Use when a business or product team needs a simple experiment compounding register, a copy adapted to its primary outcome and threshold, or a validated sheet populated from reviewed experiment results.
---

# CRO Compounded Uplift Sheet

## Purpose

Build a clean spreadsheet that compounds analyst-approved relative lifts from deployed experiments (conversion tests or product experiments sharing one primary outcome) without rebuilding experiment analysis inside the workbook.

Preserve the template's deliberate simplicity:

- users manually enter experiment name, relative lift, and deployment status;
- the sheet calculates qualification, applied factors, running uplift, and headline outputs;
- documentation explains the few judgment calls that remain outside the formulas.

[references/template-spec.md](references/template-spec.md) defines the whole workbook: tabs, cells, formulas for each app, formatting, Instructions text, and the validation fixture. Read it before building or adapting a copy.

## Inputs

Resolve these from the request and available business context:

1. business or product name, or the desired file title;
2. exact primary outcome label;
3. qualification threshold;
4. target app: Google Sheets or Excel;
5. optional reviewed experiment rows to prefill.

Ask only for inputs that are missing and cannot be inferred safely. Do not ask for formula choices, helper columns, colors, or layout.

Use 7% only as an explicit default when the user has not supplied a threshold and immediate deployment is more useful than blocking. State that it is editable.

Each experiment row can contain only:

- experiment name or ID;
- manually entered relative lift for the chosen primary outcome;
- deployed checkbox.

For an experiment with multiple variations, enter the reviewed primary-outcome lift of the variation that was actually deployed. If no variation was deployed, leave `Deployed?` unchecked.

## Workflow

### 1. Confirm the measurement contract

Before building, state:

- the one primary outcome used across all rows;
- the relative-lift definition;
- the qualification threshold;
- that compounding represents sequentially deployed changes.

Relative lift is:

```text
(variation rate / control rate) - 1
```

Use the reviewed experiment result. Do not derive relative lift from unrelated cells or rebuild experiment statistics in the template.

Stop and resolve the source result when the outcome, denominator, variation, or deployment status is ambiguous. Never invent a lift.

### 2. Build the workbook

Build both tabs in the target app exactly as the specification defines them:

- `Instructions`
- `CRO Compounded Uplift`

Give the file a business-specific title such as:

```text
{Business} — CRO Compounded Uplift
```

Use the formula variant the specification gives for the target app; Excel needs `FILTER` (Microsoft 365 or Excel 2021 and later). When the vault already records a validated copy of this workbook (its locator in the owning entity's account), duplicate that file instead of rebuilding, and confirm the duplicate is a new file before editing.

### 3. Apply only business-specific adaptations

Update:

- spreadsheet title;
- primary-outcome wording in the subtitle, summary, notes, and Instructions tab;
- qualification threshold;
- optional reviewed experiment rows.

Keep Relative Lift manual. Do not add a lookup formula, source-tab dependency, or analytics-platform integration.

Do not add columns for:

- outcome metric;
- experiment status;
- evidence or notes;
- baseline conversion rate;
- eligible traffic;
- implied conversion rate;
- incremental conversion scenarios;
- statistical significance;
- guardrail status.

Those decisions belong in the upstream experiment review. The sheet records the approved inputs and compounds them.

### 4. Populate reviewed experiments

When source data is supplied:

1. Prefer the curated results and analysis over raw platform output.
2. Confirm the lift uses the selected primary outcome.
3. Enter a numeric percentage directly in `Relative lift`.
4. Check `Deployed?` only when the represented change is live and verified.
5. Preserve negative and sub-threshold deployed lifts; they belong in `All deployed compounded uplift`.
6. Leave unresolved lifts blank.

Do not enter a formula such as `=INDEX(...)`, `=FILTER(...)`, or a cross-tab lookup in Relative Lift. A literal-style entry such as `+12%` must be stored as a numeric percentage, not a source-dependent calculation.

### 5. Preserve qualification semantics

A row is included in qualified compounded uplift only when:

- Relative Lift is numeric;
- Relative Lift is at or above the threshold;
- `Deployed?` is checked.

All deployed compounded uplift includes every deployed row with a numeric lift, including negative effects and positive effects below the threshold.

The workbook does not prove that a result is statistically valid or safe to deploy. Before marking a row deployed, the analyst remains responsible for experiment validity, implementation verification, downstream guardrails, and comparability.

Compound only changes that are sequential and comparable:

- same primary outcome;
- same material population;
- same conversion-window definition;
- each later experiment tested on the baseline created by prior deployed changes.

Do not compound overlapping tests, different audiences, or unlike outcomes.

### 6. Validate before handoff

Perform all checks in the specification. At minimum:

1. Re-read formulas and computed values from the saved workbook; for a file written by a script, recalculate it in an engine that supports `FILTER` before reading values.
2. Confirm input cells are blank or contain only approved values.
3. Confirm checkboxes and row formulas extend through row 108.
4. Confirm conditional formatting covers rows 9:108.
5. Run the temporary calculation fixture.
6. Clear the fixture and confirm both headline outputs return to `0.00%` in a blank template.
7. Inspect both tabs for readable widths, wrapped text, consistent colors, and no clipped labels.

Do not hand off a template that merely looks correct; verify the calculated outputs.

## Handoff

Return:

- the workbook link or file path;
- the chosen primary outcome;
- the qualification threshold;
- whether any experiment rows were prefilled;
- one sentence confirming formula, checkbox, and fixture validation.

Explain only the material limitation: compounded uplift is a directional summary of sequential deployed effects, not causal ROI or a substitute for experiment review.
