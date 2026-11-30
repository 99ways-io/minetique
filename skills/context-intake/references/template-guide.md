# Context Template Guide

Use templates as a starting structure for entity context, with [evidence-rules.md](evidence-rules.md) governing claims and citations. Read [context-building.md](context-building.md) for a substantial intake or refresh; a local note does not require that process.

## Template sets

- **Entity profile, every entity:** [entity-profile.template.md](../templates/entity-profile.template.md) becomes `<entity-slug>.md`. It declares the entity type, relationship to the vault, information owner, privacy scope and reuse rule, context status, systems of record, and routing to domain or subject summaries.
- **Organization pack, optional for business entities:** the numbered domains `1-business/` through `5-audience/` cover the business model, market, offers, sales and operations, marketing, funnel and pages, event tracking, experiments, and audience. Use them when an employer, client, own company, or product is the subject of commercial, growth, or analytics work, and instantiate only the domains that carry substantive content.
- **Own subjects, any entity:** personal, team, and project entities instantiate only the subjects they need and define their own folders, such as `health/`, `finances/`, and `learning/` for a personal area, or `roadmap/`, `decisions/`, and `operations/` for a team or project. Borrow a pack template when its structure fits, for example `sales-and-operations.template.md` for a team's systems, ownership, and decision rights. Numbering belongs to the organization pack; other subject folders stay unnumbered.

## Starter structure

Keep the root profile named after the entity slug. Copy the relevant templates, remove `.template` from each filename, and create other useful topics as needed. An organization using the pack:

```text
<entity-slug>.md
1-business/
  business.md
  market.md
  offer.md
  sales-and-operations.md
2-marketing/
  marketing.md
3-funnel/
  funnel.md
  event-tracking-plan.md
  pages/
    pages.md
    <page>.md
4-experiments/
  experiments.md
  <experiment>.md
5-audience/
  audience.md
billing-audit/             # example of an optional new subject
  overview.md
  usage-query.sql          # reusable artifact belongs to the subject
  sources/                 # optional supporting evidence
  outputs/                 # optional generated deliverables
__legacy/
  <exact legacy tree relative to its original root>
```

A personal area or project with its own subjects:

```text
<entity-slug>.md           # for example finances.md
budget/
  budget.md
tax-2026/
  overview.md
  sources/                 # statements and forms, kept within the privacy scope
```

## Root profile

- Create `<entity-slug>.md` from the entity profile template with identity, relationship to the vault, information owner, privacy scope and reuse rule, context status, systems of record, and useful navigation. Register it in `indexes/entities.md` with the same privacy scope.
- Keep it consistent with `1-business/business.md` or the entity's main subject summary when that page exists. Link domain or topic summaries that route to their details. Remove links to absent records; do not duplicate every child link at the root.
- Include an analytics source section when a connected analytics source is relevant. Preserve an existing section's last verified state and date during unrelated edits. Store new identifiers only after [analytics-source-verification.md](analytics-source-verification.md) passes.
- Record where credentials and sensitive records live and who controls them; never store the credentials or identifiers themselves.

## Using templates

- Read and preserve each selected template's hidden description. It defines the file's purpose, contents, exclusions, and creation gates.
- Preserve the template's useful meaning, evidence requirements, and record identities. Adapt headings, omit irrelevant or unpopulated sections, and add useful fields without manufacturing values or empty `unknown`-only scaffolding. Synthesize existing material into one clean current account instead of stacking template headers above `## Preserved source detail` or duplicating prior text in a `## Preserved migration predecessor` tail. Preserve the established shape of existing records unless the active work benefits from a change.
- When exact template compliance is explicitly requested, retain required keys, headings, table columns, and their order; only sections marked `<!-- Optional section: ... -->` may be omitted. Use `--strict-templates` for this mode.
- Keep additions decision-useful. Add a field to a table when it describes the same rows; use a separate section or topic when it represents a different subject. A topic absent from the templates is still permitted.
- Keep field labels readable, preserve `Evidence` as the final column, and follow [evidence-rules.md](evidence-rules.md).

## File creation

- Start with one summary per domain or subject. Create only decision-useful files and split only when materially different objects make separate retrieval useful; empty directories are unnecessary.
- A new subject can start as one note and grow into its own folder. Link it from the nearest useful parent. Keep useful unfinished notes and reusable artifacts directly in that subject with their status; they need no template. Use `sources/` for evidence and `outputs/` for generated deliverables, only when needed.
- Use stable descriptive slugs. Create `experiments.md` when experiments exist and `pages/pages.md` only when individual page records are useful.
- Apply evidence-based creation gates. An individual experiment record needs substantive context beyond platform metadata, as defined in [SKILL.md](../SKILL.md) and [experiment.template.md](../templates/4-experiments/experiment.template.md). An agent may synthesize that context from actual conversations, artifacts, and results; it need not have been written as a human-authored report. Mark new plans as proposed and never reconstruct an unrecorded historical hypothesis as fact.

## Legacy-backed contexts

- Copy the complete legacy tree once under root-level `__legacy/`, preserving every relative path, entry type, and byte. Existing entries are immutable; append newly discovered files at their exact paths. Do not create `__legacy/` for native context without migration history.
- Keep maintained records outside `__legacy/`. Avoid domain-local `legacy-*.md` copies and transformed archives. Keep useful migration manifests and validation reports as working artifacts under [workflows.md](../../../workflows.md#knowledge-and-artifacts), never as current entity knowledge.
- Inspect archived content by headings, objects, facts, evidence, and relationships, not filenames alone. Route every decision-useful claim through template descriptions; one source may support several domains.
- Preserve unmatched content in `__legacy/` rather than adding sections solely to reproduce it. Cite exact archived files and sections according to [evidence-rules.md](evidence-rules.md).
- Before replacing legacy context, migrate required local dependencies, rewrite links to canonical peers, and leave no active dependency on the retired directory.

## Validation and readiness

After migration or structural refresh, run:

```sh
python3 skills/context-intake/scripts/validate_template_purity.py <entity-root>
```

The default checks profile presence and archive layout; it does not enforce template wording or certify evidence, links, or privacy. Add `--strict-templates` for an explicitly requested template audit and `--legacy-root <frozen-source-root>` for archive parity. Strict mode checks the profile, organization-pack summaries at their standard paths, page records headed `# Landing Page:` or marked `type: page-record`, and experiment records marked `type: experiment-story`; own subject folders are never forced into a template. Resolve errors within scope, check affected navigation, then apply [evidence-rules.md](evidence-rules.md) QA to maintained claims.

Use the shared readiness vocabulary from [readiness evaluation](../../../wiki/analytics-and-tracking/readiness-evaluation.md):

- **Ready** — defined, reproducible, and supported by an appropriate source.
- **Caveated** — usable with a material interpretive limitation.
- **Directional** — useful for relative movement or possible friction, not an exact result.
- **Not ready** — blocked by missing or unreliable definitions, identity joins, events, or source-of-truth data.
