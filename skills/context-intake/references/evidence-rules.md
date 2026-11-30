# Context Evidence Rules

Use these rules for claims in canonical entity context. Source discovery belongs to [context-building.md](context-building.md), analytics-source eligibility to [analytics-source-verification.md](analytics-source-verification.md), and archive structure to [template-guide.md](template-guide.md). The evidence states below refine the general labels in [workflows.md](../../../workflows.md#source-handling) for structured records.

Useful provisional notes and generated artifacts can be retained before this standard is met. Mark their status, source, and limitations in the relevant topic note; apply these rules when using their contents as maintained entity knowledge. Conversation evidence is valid within its scope: identify the speaker, date, and relevant excerpt or observed action when no stable link exists. Silence is not confirmation, and several summaries of one source are not independent support.

## 1. Record supported claims

Record a value only when evidence supports it. Never fill gaps with assumptions, common practice, industry averages, or likely answers. Use `unknown` instead of `0`, `none`, or an empty value unless a source supports those values; retain only unknowns that could change a decision. Unknowns do not block context completion.

Classify every material known claim:

- `confirmed` — an authoritative source directly verifies it;
- `observed` — it was directly visible or retrieved;
- `calculated` — documented inputs and a reproducible calculation produce it;
- `reported` — a person, organization, document, or third party stated it without independent verification;
- `inferred` — evidence implies it without directly stating or measuring it;
- `unknown` — no reliable value is available.

Do not promote reported evidence to confirmed. Add `high`, `medium`, or `low` confidence to inferred or materially incomplete claims based on evidence strength, not plausibility.

Keep facts, interpretations, and proposed actions distinct. Mark interpretations as inferred and cite their factual premises; never present an interpretation or recommendation as observed or confirmed fact.

## 2. Make claims atomic and evidence adjacent

Give every material known value, row, page-section description, calculation, factual statement, and factual or interpretive list item adjacent evidence. Put it in the row's `Evidence` column or on the same sentence or bullet.

Split compound claims when their source, state, period, population, definition, or confidence differs. A citation on a heading, introduction, or another list item does not support uncited claims.

Unknowns and open questions need no citation merely for existing. Cite them when asserting that a source was checked, evidence is absent, or a specific gap exists.

The root `<entity-slug>.md` profile is the only exception: add no footnotes and never cite it for substantive claims. Follow its links to the evidenced canonical record or direct source.

## 3. Cite direct sources once

Cite the narrowest authoritative source: the exact public page and observed state, supplied-document section, `__legacy/` file and heading, or the analytics tool's exact saved report, event or action definition, experiment, or reproducible query. Do not cite a website root, directory, dashboard list, source inventory, or copied summary when the exact original source exists. Cite an analytics project or property URL only for project-level claims, or when no exact object exists and the canonical record contains the reproducible query. Cite a private document by its location and section; never copy credentials, account numbers, or personal identifiers into a citation or claim.

Use file-local footnotes in the template pattern:

```md
[^1]: [<source name — exact page, object, or section>](<direct URL or exact local path#section>) — <retrieved, observed, issued, or preserved YYYY-MM-DD>. <relevant claim or measurement context>.
```

Define each distinct source location and evidence scope once per file, then reuse its footnote. Create a new footnote when the location, retrieval date or observed version, period, population, filters, definition, or conflict differs. State a limitation only when it materially affects interpretation.

For migrated claims, cite `__legacy/`, preserve the source's original state and date, and distinguish what the archived document said from current truth. Reverify changeable website, product, pricing, analytics, and operational claims when freshness matters.

## 4. Record numbers and analytics reproducibly

Use only the precision the source supports. Preserve qualifiers, units, currency, and the relevant date or period.

For every calculated value, record the result, formula and material inputs, source and retrieval date, period and timezone, population and counting unit, filters and exclusions, production boundary, applicable conversion window, and any consequential rounding.

For analytics evidence, prefer:

1. an exact saved report whose definition matches the claim;
2. a fresh reproducible query preserved with the finding when no exact saved report exists;
3. an exact event, action, or metric definition for semantic claims;
4. an exact experiment object for experiment claims;
5. an authoritative warehouse, commerce, billing, or ledger source for financial truth.

A report name or URL alone does not preserve a result. Record the observed result and enough definition to reproduce it, including project, timezone, period, population, counting unit, events or steps, filters, exclusions, breakdowns, production boundary, and funnel ordering and conversion window when applicable.

Prefer the system of record over a downstream copy. Do not treat tracking events such as `purchase`, `order_completed`, or `subscription_started`, a dashboard tile, or an aggregator's import as definitive financial evidence when the authoritative billing, ledger, or bank record is available. Mark calculations that cannot be reproduced or separated from test, internal, staging, or unrelated activity as `caveated`, `directional`, or `not ready`.

## 5. Preserve uncertainty and time

When credible sources disagree, retain each value with its source, state, and date; mark the property conflicted and any working interpretation inferred. Do not silently choose one value.

Keep historical, current, proposed, and superseded states distinct. New evidence may update the current state without erasing dated history.

For a material unknown, record only the sources checked, why it remains unresolved, the next authoritative source when known, and the decision affected.

## 6. Validate evidence

Before completion, verify that:

- every material known claim outside the root profile has adjacent evidence;
- every footnote is defined once, used, and not duplicated for the same scope;
- every link resolves to the intended page, object, file, or section;
- broad citations are replaced by exact sources when available;
- calculated claims are reproducible;
- inferred claims have justified confidence when needed;
- conflicts, material limitations, and historical states remain visible;
- no credentials, account numbers, or unneeded personal identifiers were copied into claims or citations.
