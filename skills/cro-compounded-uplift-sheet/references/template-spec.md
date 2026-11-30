# CRO Compounded Uplift template specification

This specification is sufficient to build the workbook from scratch in Google Sheets or Excel. Build both tabs as described; when adapting a copy, change only the title, outcome wording, threshold, and rows.

## Why this structure is intentionally small

The design deliberately omits:

- baseline conversion rate;
- implied conversion rate;
- eligible visitors;
- expected incremental conversions;
- fixed outcome-metric column;
- evidence or note column;
- formula-driven lookup from the experiment backlog.

Those omissions separate two responsibilities:

1. experiment review determines the approved primary-outcome lift and whether the change was deployed;
2. this workbook qualifies and compounds those approved inputs.

Manual Relative Lift prevents brittle source-sheet joins, accommodates different experiment platforms and result formats, and makes analyst judgment explicit. Do not add the omitted machinery.

## Workbook structure

Two tabs, in this order: `Instructions`, then `CRO Compounded Uplift`. Hide gridlines on both, give both the dark green tab color, and wrap text in every used cell.

### Palette

| Token | Hex | Used for |
|---|---|---|
| Dark green | `#1E4C3A` | title and result bars (white bold text), label and header text, tab color |
| Pale green | `#E8F4ED` | subtitle bars and the two headline result cells |
| Pale yellow | `#FFF4CC` | the editable threshold and its Instructions row |
| Blue-gray | `#E8EDF2` | section and table headers |
| Note gray | `#F7F8F9` | note cells, with 9 pt `#3F474C` text |
| Body text | `#1E2328` | input rows and Instructions body |

### `CRO Compounded Uplift` tab

Column widths in pixels: A 280, B 160, C 95, D 141, E 145, F 89, G 20 (an empty spacer column).

| Cell(s) | Content | Format |
|---|---|---|
| A1:F1 merged | `{Business} — CRO Compounded Uplift` | dark green fill, white bold 16 pt |
| A2:F2 merged | `Primary-outcome impact across deployed CRO experiments` (name the outcome when adapting) | pale green fill, dark green 10 pt |
| A3 | `Qualification threshold` | bold dark green 10 pt |
| B3 | threshold, default `7%` | pale yellow fill, bold dark green 11 pt, centered, `0%` |
| D3:F3 merged | `How it works` | blue-gray fill, bold dark green 10 pt |
| A4 | `Qualified compounded uplift` | bold dark green 10 pt |
| B4 | qualified headline formula | pale green fill, bold dark green 12 pt, centered, `0.00%` |
| D4:F4 merged | `Qualified uplift includes deployed experiments whose approved relative lift meets or exceeds the selected threshold. All deployed uplift also includes smaller and negative effects.` | note |
| A5 | `All deployed compounded uplift` | bold dark green 10 pt |
| B5 | all-deployed headline formula | as B4 |
| D5:F5 merged | `Compounding rule` | blue-gray fill, bold dark green 10 pt |
| D6:F6 merged | `Combined uplift = PRODUCT(1 + each included relative lift) - 1.` | note |
| A7:F7 merged | summary formula | dark green fill, white bold 12 pt, centered |
| A8:F8 | `Experiment`, `Relative lift`, `Deployed?`, `Included in qualified uplift?`, `Applied factor`, `Cumulative qualified uplift` | blue-gray fill, bold dark green 9 pt, centered |
| A9:A108 | experiment name or ID (manual) | bold 10 pt body text, left |
| B9:B108 | relative lift (manual) | centered, `+0.00%;-0.00%;"—"` |
| C9:C108 | deployed (manual checkbox, default FALSE) | centered |
| D9:D108 | included in qualified uplift (derived) | centered |
| E9:E108 | applied factor (derived) | centered, `0.000` |
| F9:F108 | cumulative qualified uplift (derived) | bold dark green, centered, `+0.00%;-0.00%;"—"` |

Rows 9:108 are the input area (100 experiments).

Checkboxes: in Google Sheets use Insert → Checkbox on C9:C108 (unchecked stores FALSE); a checkbox rule on D9:D108 also displays the derived result as a read-only checkbox. In Excel use Insert → Checkbox where the build offers it, otherwise a data-validation list `TRUE,FALSE` filled with FALSE.

### `Instructions` tab

Column widths in pixels: A 190, B–F 100. Body text is 10 pt, top-aligned; section header rows are shaded blue-gray across A:F with bold dark green 10 pt text.

| Row(s) | Content | Format |
|---|---|---|
| A1:F1 merged | `{Business} — CRO Compounded Uplift` (blank template: `CRO Compounded Uplift Template`) | dark green fill, white bold 16 pt |
| A2:F2 merged | `A simple register for the compounded impact of deployed experiments.` | pale green fill, dark green 10 pt |
| 4 | `What this sheet measures` | section header |
| A5:F6 merged | It summarizes the combined relative effect of experiment changes that were deployed. Use one consistent primary business outcome—such as completed purchases, qualified leads, paid subscriptions, or activated accounts—across every row. | body |
| 7 | `Manual inputs` | section header |
| 8 | A8 `Field`; B8:F8 merged `What to enter` | blue-gray table header |
| 9 | A9 `Qualification threshold`; B9:F9 merged: The minimum approved relative lift that counts as a qualified win. The template starts at 7%; change it for the business. | pale yellow fill, label bold |
| 10 | A10 `Experiment`; B10:F10 merged: A clear experiment name or ID. | body |
| 11 | A11 `Relative lift`; B11:F11 merged: The analyst-approved relative lift for the chosen primary outcome. Enter it manually as a percentage, including a minus sign for negative results. | body |
| 12 | A12 `Deployed?`; B12:F12 merged: Check only after the winning change—or the measured change you want represented—has actually been deployed. | body |
| 14 | `Qualification and calculation` | section header |
| A15:F16 merged | A row qualifies when it has a numeric relative lift, the lift meets or exceeds the threshold, and Deployed? is checked. Qualified compounded uplift = PRODUCT(1 + each qualifying lift) - 1. All deployed compounded uplift uses every deployed row with a numeric lift, including smaller and negative effects. | body |
| 18 | `How to interpret the outputs` | section header |
| A19:F21 merged | Three lines: Qualified compounded uplift shows the combined effect of deployed wins that clear the threshold. / All deployed compounded uplift shows the combined effect of every deployed experiment entered. / The cumulative column shows how qualified uplift builds in row order. | body |
| 23 | `Assumptions and limitations` | section header |
| A24:F27 merged | Use the same primary outcome, population, and conversion-window definition for every row. Compound only changes that were deployed sequentially so each later experiment was tested on the prior deployed baseline. Do not compound overlapping tests, different audiences, or unlike metrics. This is a directional performance summary—not causal ROI, statistical proof, or a substitute for guardrail and implementation review. | body |
| 29 | `Recommended workflow` | section header |
| A30:F33 merged | Four lines: 1. Set the threshold and define the primary outcome. / 2. Enter each concluded experiment and its reviewed relative lift. / 3. Check Deployed? only after implementation is live and verified. / 4. Read the two headline outputs; leave noncomparable experiments out of this compounding register. | body |

Replace generic primary-outcome wording with the business's exact outcome when adapting a copy, and keep the tab concise.

## Formulas

Type argument separators as the app's locale requires (`;` in locales with a decimal comma).

Qualified headline (`B4`, both apps):

```text
=IFERROR(PRODUCT(FILTER(1+$B$9:$B$108,$D$9:$D$108=TRUE))-1,0)
```

All-deployed headline (`B5`), Google Sheets:

```text
=IFERROR(PRODUCT(FILTER(1+$B$9:$B$108,$C$9:$C$108=TRUE,ISNUMBER($B$9:$B$108)))-1,0)
```

All-deployed headline (`B5`), Excel, whose `FILTER` takes one include array:

```text
=IFERROR(PRODUCT(FILTER(1+$B$9:$B$108,($C$9:$C$108=TRUE)*ISNUMBER($B$9:$B$108)))-1,0)
```

`IFERROR` returns `0` when no row qualifies, because `FILTER` errors on an empty result.

Summary (`A7`):

```text
="Current qualified result: "&TEXT($B$4,"0.00%")&" compounded primary-outcome uplift"
```

When adapting, replace `primary-outcome` with the outcome's name (for example `compounded purchase uplift`).

First derived row:

```text
D9 = IF(A9="","",AND(ISNUMBER(B9),B9>=$B$3,C9=TRUE))
E9 = IF(A9="","",IF(D9,1+B9,1))
F9 = IF(A9="","",PRODUCT($E$9:E9)-1)
```

Fill the row formulas through row 108 with relative row references and the fixed `$E$9` cumulative anchor. `C9=TRUE` keeps a blank deployment cell from counting as deployed; Excel's `AND` ignores empty references.

Compounding rule:

```text
combined uplift = PRODUCT(1 + each included relative lift) - 1
```

Example:

```text
+10% and +20% = 1.10 × 1.20 - 1 = +32%
```

Do not add lifts arithmetically.

## Conditional formatting

| Range | Rule | Format |
|---|---|---|
| `D9:D108` | custom formula `=$D9=TRUE` | fill `#E5F4E8`, bold `#137233` text |
| `B9:B108` | value greater than 0 | fill `#E5F4E8`, bold `#137233` text |
| `B9:B108` | value less than 0 | fill `#FCE8E5`, bold `#B2261E` text |

Do not add charts or decorative elements. The two headline values and cumulative column are sufficient.

## Qualification behavior

At a 7% threshold:

- deployed `+10%` qualifies;
- deployed `+3%` does not qualify but is included in all-deployed uplift;
- deployed `-10%` does not qualify but is included in all-deployed uplift;
- undeployed `+20%` is excluded from both outputs.

The `Deployed?` checkbox represents actual verified deployment, not merely an experiment marked won.

## Interpretation and baseline continuity

The output multiplies approved point estimates. It does not propagate their uncertainty or isolate program-level causality. Qualified uplift selects favorable results by definition; all-deployed uplift covers small and negative deployments but still inherits uncertainty and selection in what was tested and shipped. Preserve reviewed uncertainties in the upstream experiment records without expanding the workbook's input model.

A rollback of an earlier change can alter the baseline for every later experiment that depended on it. Unchecking one row does not establish that the later lifts apply without that change. Preserve the historical sequence and mark current comparability unresolved when needed; review a new sequence or validate the current combined experience before reporting a current aggregate.

## Required validation fixture

Temporarily enter:

| Row | Lift | Deployed | Expected qualification |
|---|---:|---|---|
| A | +10% | TRUE | included |
| B | +20% | TRUE | included |
| C | +3% | TRUE | excluded |
| D | -10% | TRUE | excluded |

Expected:

- qualified compounded uplift: `32.00%`;
- all deployed compounded uplift: `22.36%`;
- cumulative qualified uplift: `10.00%`, `32.00%`, `32.00%`, `32.00%`.

The all-deployed expectation is:

```text
1.10 × 1.20 × 1.03 × 0.90 - 1 = 22.364%
```

Also confirm that a fifth row with a `+20%` lift left undeployed changes neither headline.

After the check:

1. clear experiment names and lifts;
2. reset deployment checkboxes to FALSE;
3. confirm both headline outputs are `0.00%`;
4. confirm first and last row formulas and checkbox validation remain present;
5. scan formula cells for `#REF!`, `#DIV/0!`, `#VALUE!`, `#N/A`, `#NAME?`, and `#CALC!`.
