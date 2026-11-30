# Conflict resolution

How [knowledge migration](../SKILL.md) decides between an imported item and the vault, between two imported sources, or between an imported item and the vault's existing accounts.

## Why the doctrine wins on operation

The vault's doctrine encodes failures that a working knowledge system already paid for: duplicate pages, hidden uncertainty, stale claims presented as current, rules trapped in runtime memories, and context too large to load. A previous system usually differs because it optimized for something else, such as capture speed, a tool's features, or one person's habits, or because nobody had hit those failures yet. So imported operating rules enter as requirements. The vault keeps what each rule was for and serves it with its own mechanisms. The doctrine changes only when an imported rule meets a need the doctrine does not, through the owner-gated path in `AGENTS.md`.

The doctrine is not a reason to lose information. Facts follow evidence, preferences follow the person, and everything excluded or obsoleted keeps a recorded reason.

## Item types and their authority

| Type | Examples | Authority | Default resolution |
| --- | --- | --- | --- |
| Operating instruction | "log every chat in daily notes", "summarize each source on its own page", "never ask questions" | Vault doctrine | Translate: keep the requirement, use the vault's mechanism |
| Convention or structure | folder taxonomies, tags, IDs, templates, naming schemes, MOC pages | Vault structure | Translate into subject homes, links, and index routes; obsolete the scaffolding |
| Fact or state | metrics, owners, system settings, prices, statuses | Source authority and evidence states | Historicize or update by evidence; keep disagreements visible |
| Decision record | "we chose X over Y because Z" | The decider's record, for what was decided and when | Adopt with provenance; mark superseded decisions as such |
| Preference or voice | tone, format, language, detail level, review habits | The person, within the scope shown | Scope to the person's page or the entity profile |
| Procedure | runbooks, prompts, skills, checklists | Evidence of use, then vault skill standards | Merge into an existing skill, create a skill, or keep it as an entity runbook |
| Identity and values | mission, principles, taste | The person (or the team, for shared standards) | Personal page; `SOUL.md` proposal when it is a vault-wide standard |
| Primary evidence | a stakeholder's exact words, contracts, raw results | The source itself | Keep in `sources/` only if unrecoverable and decision-relevant; otherwise cite the archive |
| Sensitive material | credentials, account numbers, health or legal records | Vault privacy rules | Never copy secrets; record the location and controller; keep other sensitive data only on the owner's request |

## Resolution verbs

- **adopt**: the item fits the vault as it is; place it in its canonical home with provenance.
- **translate**: keep the requirement, replace the mechanism with the vault's own, and record the mapping.
- **merge**: fold the item into an existing account or skill as a delta; never append a parallel section.
- **scope**: keep the rule at the narrowest scope that serves it, such as the person's page, an entity profile, one skill's step, or a registry adjustment.
- **historicize**: keep the item as a dated, historical claim because it was true then and may matter, while current truth comes from a fresher source.
- **propose**: draft a doctrine, `SOUL.md`, or upstream change for the owner, with the evidence for it; until approved, apply the rule only at a narrower scope.
- **obsolete**: retire the item with a reason (wrong, unsafe, superseded, or serving no remaining need); nothing is obsoleted silently.

## Decision procedure

Ask in order, and stop at the first answer that settles the item:

1. **Does it cross a hard boundary?** Safety, credentials, privacy scope, evidence honesty, or an approval gate. If so, obsolete the violating part and keep any legitimate need at a scope that respects the boundary.
2. **What type is it?** Use the table to find its authority.
3. **What was it for?** Write the requirement in one sentence: the need it served or the failure it prevented. Skip only when the item is a plain fact.
4. **Does the vault already meet that requirement?** Cite the rule or account. If it does: translate (or adopt when the item adds nothing new), recording the mapping so the person sees where the need is served now.
5. **If not, what is the smallest scope that serves it?** A person, an entity, or a task type: scope it there. If the need is general and the evidence is strong, propose a doctrine change too.
6. **For facts:** rank by the source-authority order in `workflows.md`. If the conflict stays unresolved and a decision depends on it, keep both versions with provenance and add an open question naming what would settle it (a live check, a document, or the person).
7. **Is anything left with no need behind it?** Obsolete it with a reason. Ask the person first when they used it in the last three months, relied on it in conversations, or would lose a capability.

## Reading the old system

Signals that an old rule is wrong for the vault:

- it trades truth for convenience (hides uncertainty, presents stale numbers as current, merges distinct claims);
- it hoards (keep everything, duplicate summaries, raw dumps in active pages);
- it is mechanical where judgment matters (fixed templates filled with empty fields);
- it encodes a tool's limitation that the vault does not share;
- it conflicts with the person's own later corrections.

Signals that the old system knows something the vault does not:

- repeated, successful use across independent occasions;
- explicit corrections by the person that the rule captures;
- a domain or entity constraint (regulation, client contract, team process) the vault has no record of;
- a recurring routine (weekly reviews, standing reports) the doctrine leaves unspecified.

When these signals appear, scope the item to where its evidence holds; if it is general, scope it and also propose it.

## Evidence states for imported material

- Synthesized pages in an old knowledge base: **supported** when they cite sources or were carefully maintained, **reported** otherwise. Treat AI-written summaries as derived material and prefer the primary source. Several summaries of one conversation count as one source.
- The person's own statements, in documents or transcripts: authoritative for their preferences and decisions; **reported** for facts about systems and other people.
- Anything checked against a live system or authoritative record during migration: **verified**, with the date.
- Dated claims stay historical until refreshed; carry the original date, never the migration date.

## Decision ledger entry

`item (source locator) | conflicts with (vault rule, account, or other source) | resolution | requirement kept and where | reason | approved by`

Log every resolution except plain adopts that conflict with nothing, so the person can contest any choice later.

## Worked examples

These are synthetic, showing the reasoning on common cases.

1. **Daily log of everything.** The old system's rule: "Append a summary of every conversation to today's daily note." The requirement is to recall what happened and when. The vault already meets it with dated claims in subject accounts, git history, and `$conversation-harvest` for transcripts. Resolution: **translate**. Durable facts from past daily notes become cards. The daily notes stay in the external archive. The mechanism is **obsoleted**, and the ledger records where recall now comes from.
2. **"Never ask me questions, just do it."** It conflicts with the approval gates. The requirement is to cut interruptions. Resolution: **scope** it as a registry adjustment: "Ask only when ambiguity changes a name, number, deployment, or decision." The external-action and doctrine gates stay. The ledger notes that the absolute form was **obsoleted** because it crosses an approval boundary.
3. **Bullet-point answers.** The old instruction file says "Always answer in bullet points." This is a preference about chat replies. Resolution: **scope** it to the person's page, applying to replies to them. Maintained pages keep the vault's dense prose, because that is a different scope.
4. **Churn figure disagreement.** An old page says "Churn is 4%" (dated two years ago), and the live dashboard shows 6% today. Resolution: **historicize** the old figure with its date. The current figure comes from the live source and is **verified** with the check date. If the two use different definitions, record both definitions.
5. **Tag taxonomy.** The old vault files everything under #project, #area, and #resource tags. Resolution: **translate**. Projects and areas become entities, resources become domain playbooks or sources, and tags become links and index routes. The tag scheme is **obsoleted**.
6. **Secrets in notes.** An old page holds API keys "for convenience." Resolution: **obsolete** the practice. Record which secrets exist, where they should live (a password manager or the provider), and who controls them, never the values. Tell the person the keys were exposed in plain text so they can rotate them.
7. **Team deployment rule.** The old wiki says "Deploy only Tuesday to Thursday, after QA sign-off." This is an entity constraint with real authority. Resolution: **adopt** it into the entity's account as an operating rule, with provenance and its owner.
8. **Two definitions of an active user.** Two old sources define "active user" differently, and both are cited in reports. Resolution: keep both, labeled with their sources and periods. Add an open question for the metric owner, and keep any comparison across the two blocked until they choose.
9. **Weekly open-loop review.** The old system runs a Monday review of all open items. The doctrine has an open-loops index but no review cadence. Resolution: **scope** the routine to the person's page now. Then **propose** a doctrine or upstream addition with the evidence: open items there got closed, while unreviewed ones went stale.
10. **Personal prompt library.** There are forty saved prompts. Three describe multi-step procedures the person reused, and those become **skill** candidates (merged into an existing skill when one covers them). Prompts that encode voice or format become notes on the person's page. One-off prompts are **obsoleted** in the ledger as a group.
