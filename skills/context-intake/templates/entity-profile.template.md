<!--
Template description:
Purpose: Provide the canonical root profile and navigation page for one entity: an organization, employer, client, own company, team, project, product, person, or personal area whose context the vault maintains.

Include: identity, relationship to the vault, information ownership, privacy scope and reuse rule, compact context status, systems of record, and navigation to existing domain and subject summaries. Include exact verified routing metadata for a connected analytics source, or an explicit unavailable or not-verified state, when that source is relevant.

Rules:
Treat this file as operational navigation and verified routing metadata, not as an evidentiary record. Do not add footnotes. Keep the definition consistent with `1-business/business.md` or the main subject summary when present, store new analytics routing metadata only after the skill's required verification, and never cite this profile as evidence for a substantive claim; follow its links to the evidenced canonical record or direct source instead. Store no credentials, tokens, account numbers, or unneeded personal identifiers; record where they live and who controls them.
Store this file as <entity-slug>.md, the same name as its parent directory, and register it in indexes/entities.md with the same privacy scope.
-->

# <Entity name>

<Private | Shared | Public> entity context. Child material inherits this privacy scope and reuse rule unless it declares its own; a broader scope needs the approval named below.

< Concise definition of what the entity is, what it does or covers, and why the vault maintains its context.>

## Relationship and ownership

| Field | Value |
|---|---|
| **Entity slug** | `<exact parent-directory name>` |
| **Entity type** | <organization, employer, client, own company, team, project, product, person, personal area, or other> |
| **Relationship to the vault** | <for example: the owner's employer, a client of the owner's business, the owner's own company, a team the contributors belong to, or an area of the owner's life> |
| **Information owner** | <who owns the underlying information: the entity, an employer, a client, the owner personally, or a named role> |
| **Privacy scope** | <private: owner only, never leaves the vault; shared: vault contributors, leaves the vault only with approval; public: may be published> |
| **Reuse rule** | <plain-language limit, for example "confidential to the employer; reuse only as anonymized mechanisms"> |
| **Approval for broader use** | <who approves sharing, publishing, or reusing this context beyond its scope> |

## Context status

| Field | Value |
|---|---|
| **Context scope** | <subjects, surfaces, systems, and period covered> |
| **Canonical status** | <active, partial, blocked, archived, or unknown> |
| **Last refreshed** | <YYYY-MM-DD> |
| **Legacy archive** | <present at __legacy/, absent, or not applicable> |
| **System access** | <systems this vault can currently reach and material access limits> |

## Systems of record

Name the authoritative system for each kind of fact this context depends on. Link the subject that holds detail; record locations and owners, never credentials.

| Fact or data | System of record | Owner | Access from this vault | Limits or routing |
| --- | --- | --- | --- | --- |
| <for example: revenue, orders, tasks, documents, analytics, health records, or account balances> | <system and the specific account, workspace, or file> | <role or person> | <available, read-only, unavailable, or unknown> | <freshness, known limit, or link to the subject that holds detail> |

## Context structure

Link existing domain or subject summaries. Let those summaries route to detailed records and working artifacts; direct links to every descendant are unnecessary. Do not link absent files. Give each row a concise purpose and add or remove rows as the context changes. The rows below are optional examples: the first ten are the organization pack for business entities, while personal, team, and project entities list only their own subjects.

| Area | Page | Contents | Last edit |
| --- | --- | --- | --- |
| Business | [Business](1-business/business.md) | High-level identity, model, priorities, constraints, and context | <YYYY-MM-DD> |
| Market | [Market](1-business/market.md) | Market definition, alternatives, dynamics, and demand | <YYYY-MM-DD> |
| Offers | [Offers](1-business/offer.md) | Products, services, pricing, packaging, and differentiators | <YYYY-MM-DD> |
| Sales and operations | [Sales and operations](1-business/sales-and-operations.md) | Constraints, systems, processes, capacity, and delivery | <YYYY-MM-DD> |
| Marketing | [Marketing](2-marketing/marketing.md) | Strategy, positioning, messaging, channels, and performance | <YYYY-MM-DD> |
| Funnel | [Funnel](3-funnel/funnel.md) | Buying journey, stages, transitions, and measurement | <YYYY-MM-DD> |
| Event tracking | [Event tracking plan](3-funnel/event-tracking-plan.md) | Event inventory, definitions, readiness, and open questions | <YYYY-MM-DD> |
| Pages | [Pages](3-funnel/pages/pages.md) | Page inventory, roles, contents, relationships, and performance | <YYYY-MM-DD> |
| Experiments | [Experiments](4-experiments/experiments.md) | Experiment inventory, states, evidence, and available stories | <YYYY-MM-DD> |
| Audience | [Audience](5-audience/audience.md) | Segments, needs, objections, triggers, and decision behavior | <YYYY-MM-DD> |
| <Subject> | [<Subject title>](<subject>/<subject>.md) | <Purpose of this subject, such as a budget, a health topic, a roadmap, or a workstream outside the organization pack> | <YYYY-MM-DD> |

## Analytics source profile
<!-- Optional section: Include when a connected analytics, product-data, or warehouse source is relevant to this entity's work; no live source check is needed merely to omit it when irrelevant. Preserve an existing section and its verification date during unrelated edits. Repeat the table for each verified source. -->

Use exact verified values. If the source is unavailable or the ownership or production match fails, retain this table, state `Unavailable` or `Not verified`, explain why, and do not store candidate identifiers as if they were verified.

| Field | Value |
|---|---|
| **Tool** | <analytics, product-data, or warehouse tool> |
| **Connection status** | <callable, unavailable, or not verified> — <last live check and concise reason when limited> |
| **Account or organization name** | <exact name, or unavailable> |
| **Account or organization ID** | `<exact ID, or unavailable>` |
| **Project, property, or dataset name** | <exact name, or unavailable> |
| **Project, property, or dataset ID** | `<exact ID, or unavailable>` |
| **Direct URL** | <direct project, property, or dataset URL, or unavailable> |
| **Reporting timezone** | <IANA timezone, or unknown> |
| **Verified production identifiers** | <exact domains, hosts, application IDs, or unavailable> |
| **Production boundary** | <production-only, mixed production-dominant, mixed ambiguous, or not verified> — <concise filter or limitation> |
| **Last live verification** | <YYYY-MM-DD, or not verified> |
