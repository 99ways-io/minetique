# Analytics Source Verification

Use this procedure only after the live call required by [SKILL.md](../SKILL.md#connected-source-verification) confirms the source is callable. It covers event and product analytics projects, web analytics properties, and warehouse datasets. Findings are eligible only when the source belongs to the entity and the relevant production population can be isolated.

## 1. Select and verify the source

A project, property, workspace, or dataset name is only a clue.

For an existing entity, read the stored account and project IDs from its root profile. Select the stored account and project explicitly before retrieving anything; never assume the connector's current selection is correct or substitute a similarly named project. Some connectors keep the active selection per login rather than per conversation, so another session can move it: select at the start of each conversation, carry any session or conversation identifier the connector returns on later calls, and confirm the project ID with a call that reports it before relying on a result. If the stored project cannot be retrieved or conflicts with the entity, exclude the source until resolved.

The decisive identity check is the project's public ingestion key (project token, write key, or measurement ID) matching the key in the entity's production snippet or SDK configuration, then production hosts in recent activity. Run it before any name heuristic below; a production project can carry a name such as "Website Dev".

When no project ID is stored, enumerate accessible accounts and projects. Accept a candidate only when its account or project name reasonably matches the entity or a documented alias **and** recent activity contains a verified entity-owned production domain or application identifier. Reject weak, absent, foreign, or multiple matches.

When several projects plausibly belong to the entity and differ mainly by environment name, verify explicit `prod` or `production` candidates first, followed by candidates without an environment label. Treat `stage`, `staging`, `dev`, `development`, `test`, and similar labels as likely non-production and record them as excluded. Use a candidate only after recent activity confirms the entity's production domain or application. If none can be verified as production, exclude the source until resolved.

Treat every stored or discovered project as unverified until current metadata and entity-owned production activity confirm it. Treat these symptoms as a wrong project until checked: zero rows for a known person or event, a warning that an event does not exist in the project, a not-found error on a known ID, another entity's event names, flag keys, or hosts, or a foreign project ID in returned URLs. When a query result does not name its project, pair it with a call that does or with a count of a known event. Never report an event, table, or source as absent from a project you have not just confirmed. Bind entity-local identifiers, such as experiment numbers that repeat across entities, to their entity before searching.

## 2. Verify the production surface

Derive accepted production identifiers from the verified first-party website, supplied application configuration, or another authoritative entity source. Do not combine `www` and non-`www`, subdomains, regional domains, embedded checkout domains, applications, or marketing sites unless evidence shows they belong to the intended production journey.

When volume permits, inspect a recent and a broader window, normally 30 and 90 days. Break page or screen views down by host or application identifier and retain views, distinct analytics identities, first and last timestamps, and share of views. In a SQL-capable tool, run the equivalent of this query for each window, mapping the names to the tool's page-view event, host field, and resolved identity:

```sql
SELECT
    coalesce(host, '(missing)') AS hostname,
    count(*) AS views,
    count(DISTINCT identity_id) AS analytics_identities,
    min(event_time) AS first_seen,
    max(event_time) AS last_seen
FROM page_views
WHERE event_time >= :window_start
GROUP BY hostname
ORDER BY views DESC
```

In a report-based tool, build the same hostname breakdown over the same windows. Prefer an explicit host field; derive it from the page URL only as a documented fallback. Keep missing values visible. Classify every material host or application identifier as production, staging or preview, local development, development tunnel, third-party or embedded, or unknown. Never silently include or exclude unknown populations.

## 3. Classify the project boundary

Use one state:

- **Production-only** — no material non-production traffic was observed, and important events can be restricted to the verified production surface.
- **Mixed, production-dominant** — production is the largest material population, but other environments are present.
- **Mixed, ambiguous** — production cannot be isolated reliably for the required findings.
- **Not verified** — the expected production surface is absent, stale, immaterial, or not confidently connected to the project.

Record observed counts and shares; use no universal percentage threshold. Production requires recent, material activity from an expected identifier; being the largest hostname is insufficient.

`Mixed, ambiguous` and `Not verified` are hard stops. Use no metrics, events, experiments, flags, inventories, or other findings from that project in canonical context; record only that the source was checked and excluded.

## 4. Verify each metric population

Project verification does not make every event production-ready. For each decision-critical finding:

- inspect usable host, URL, path, session, application, environment, or equivalent boundary properties;
- use the production entry host for session metrics when available;
- restrict page funnels to the exact production host and path;
- inspect the environment distribution of important custom browser events;
- join server events through a defensible session, user, account, registration, order, or transaction key when needed;
- use source-specific production markers for commerce or billing data and record their freshness;
- mark the population unclassified when no reliable boundary exists.

Never apply a page-view production share to custom events, server events, or warehouse rows that cannot be joined to verified production activity. A mixed project supports a metric only when that metric's exact population is filterable; otherwise mark it `not ready`.

## 5. Establish identity and counting units

Before counting people, establish how the source resolves identity: when anonymous device or cookie identifiers merge into a known user (login, signup, purchase), whether merges apply retroactively, whether journeys stitch across devices, domains, and app and web, and whether server-side events carry the same identifier. Record the unit the source actually counts (devices, cookies, sessions, merged persons, accounts, or orders) and name results by that unit; a distinct-identifier count is a user count only when stitching supports it. When a join depends on an identifier that only some events carry, record the share that joins and mark the metric `caveated` or `not ready` accordingly.

## 6. Check freshness and completeness

Record the latest complete period, ingestion or processing delay, sampling, thresholding, or retention limits, and any backfill, reprocessing, or retroactive identity merge that can change past figures. Read figures only through the latest complete period, and refetch a figure before a decision that depends on its current value.

## 7. Record the locator

Only after identity and production verification pass, store in `<entity-slug>.md` the tool; account or organization name and exact ID; project, property, or dataset name, exact ID, and direct URL; reporting timezone; verified production identifiers; boundary state; and checked date. Re-read the saved IDs and confirm they match the verified source.

For each finding, record a locator a reviewer can reopen: the exact saved report or the reproducible query, project ID, reporting timezone, query window, population and counting unit, included production identifiers, excluded environments, missing-boundary handling, and the relevant event, path, property, and join definitions. Use verified findings according to [evidence-rules.md](evidence-rules.md).
