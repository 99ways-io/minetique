---
name: context-intake
description: Onboard, migrate, materially refresh, or validate an entity's structured context under wiki/<entity>/ (an employer, team, client, own company, project, product, person, or personal area such as health, finances, or learning). Declares ownership, privacy scope, and systems of record, and verifies connected analytics sources before use. Use the lightweight path for a local observation, correction, or new topic. Do not use merely to read entity context or answer a question about it.
---

# Context Intake

This package is the canonical contract for structured entity context. An entity is any subject whose operational context the vault maintains: an employer, team, client, the owner's own company, a project or product, a person, or a personal area such as health, finances, or learning. Keep the procedure and rules here, store instantiated context under `wiki/<entity-slug>/`, and create no parallel structure elsewhere. Register the root profile in `indexes/entities.md` with its privacy scope (`private`, `shared`, or `public`) and reuse rule; child material inherits both unless it declares its own.

### Add a local observation, correction, or topic

1. Find the entity's profile and the relevant topic. Update its current account, or create a clearly named topic such as `billing-audit/` or `sleep-tracking/` when the subject needs its own home.
2. Preserve the evidence, date, scope, and uncertainty beside useful findings. Keep useful provisional notes directly in the topic with their status; apply [evidence-rules.md](references/evidence-rules.md) when promoting claims into maintained context.
3. Use a template only when it helps. Do not start an onboarding, inventory all sources, fill unrelated sections, or test live connected-source access merely to save a note.
4. Verify a live source when the claim or decision depends on its current state. Follow [connected-source verification](#connected-source-verification) before asserting new analytics routing or live findings; leave unrelated verification dates unchanged.
5. Link a new topic from the profile or the relevant domain summary. Check affected links and the changed claims. Run structural validation when changing the profile or layout.

### Onboard an entity

1. Establish the entity's type, relationship to the vault, information owner, privacy scope, and reuse rule before capturing material. Ask when the request leaves any of them unstated, and treat the context as `private` until a scope is declared. Declaring or broadening a scope is an owner decision (`owner: yes` from `python3 scripts/contributor.py whoami`); other contributors propose it for review.
2. Read [evidence-rules.md](references/evidence-rules.md), [template-guide.md](references/template-guide.md), and [context-building.md](references/context-building.md).
3. Choose the layout. A business entity may start from the optional organization pack (`1-business/` through `5-audience/`); a personal, team, or project entity instantiates only the subjects it needs and may define its own folders.
4. If a legacy root is supplied, copy it exactly into `wiki/<entity-slug>/__legacy/` and use it as historical evidence.
5. Define the capture boundary and inventory the relevant evidence. Run [connected-source verification](#connected-source-verification) when an analytics or other connected data source feeds this intake.
6. Build the canonical context according to the template guide and evidence rules, starting with the profile from [entity-profile.template.md](templates/entity-profile.template.md).
7. Register the profile in `indexes/entities.md`, validate the completed context, and update repository navigation when its shape changes materially.
8. Report what was established, then the highest-impact contexts that stayed unresolved, each with the sources checked and the source or person that could settle it, ready for the next conversation with the information owner.

### Refresh or maintain an existing context

1. Open `wiki/<entity-slug>/<entity-slug>.md`, confirm that its privacy scope and reuse rule cover the new evidence, and identify the canonical records the new or changed evidence affects.
2. Run [connected-source verification](#connected-source-verification) when refreshing analytics findings or routing metadata, or when the requested analysis requires current connected-source evidence.
3. If an original legacy root is supplied for the refresh, compare it with `__legacy/`. Copy every newly added source file to the same relative archive path, treat it as new historical evidence, and route its decision-useful contents into the appropriate canonical records. Never overwrite an existing archived file; surface changed or deleted source paths as conflicts.
4. Read [evidence-rules.md](references/evidence-rules.md), [template-guide.md](references/template-guide.md), and the description blocks in the affected templates.
5. Read [context-building.md](references/context-building.md) only when the refresh requires renewed source discovery or a material analytical baseline.
6. Reconcile decision-useful context into the relevant accounts, marking provisional claims as provisional. Preserve dated historical states, cite new archived claims to their exact files and sections, and mark conflicts or superseded values explicitly.
7. Validate the affected files and navigation.

### Validate an existing structured context

Read only the rules applicable to the requested validation:

- New or refreshed context: read [evidence-rules.md](references/evidence-rules.md).
- Template and structure compliance: read [template-guide.md](references/template-guide.md).

Verify evidence, links, tables, placeholders, object reconciliation, material unknowns, the declared privacy scope and its match with `indexes/entities.md`, entity boundaries, and navigation.

Run `python3 skills/context-intake/scripts/validate_template_purity.py <entity-root>` for the root-profile and archive-layout checks. Add `--strict-templates` when exact template compliance is requested, and `--legacy-root <source-root>` to compare a frozen legacy source entry-for-entry and byte-for-byte. Neither mode verifies factual truth or privacy; check evidence, scope, and navigation separately. Resolve errors within the requested scope.

## Connected-source verification

When the task uses current evidence from an analytics, product-data, or warehouse source, or creates or refreshes its routing metadata:

1. Actively test whether the source is callable with a live tool call. Stored links or dated findings do not count as current access. If it is not callable, continue without it and state that its evidence was not refreshed.
2. When it is callable, read and follow [analytics-source-verification.md](references/analytics-source-verification.md) before using any finding or storing routing metadata.
3. Use its data as a current source only after verification. If the ownership match or production boundary is absent or ambiguous, exclude all findings from that source.

Apply the same identity, environment, population, and freshness checks, in proportion, to other connected systems such as a CRM, billing system, bank, or health app.

## Non-negotiable rules

- Preserve each legacy source file exactly once under root-level `__legacy/`; append newly discovered files without changing existing archive entries, and cite exact files or sections when they support historical claims.
- Do not create an individual experiment file from platform metadata alone; keep inventory-only experiments in `4-experiments/experiments.md` while preserving their original legacy source under `__legacy/`.
- Keep entity context inside its entity boundary. Reuse it in another entity, a domain playbook, a skill, or anything leaving the vault only as its privacy scope and reuse rule allow, and then only in the permitted form, such as an anonymized mechanism.
- Store no credentials, tokens, account numbers, or unneeded personal identifiers in entity context; record where they live and who controls them.
