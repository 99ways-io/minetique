---
type: domain-playbook
status: active
created: 2026-05-02
updated: 2026-11-30
tags: [analytics, attribution, meta, google-ads, gtm, pixels, data-source-category, conversion-api]
---

# Attribution & Ad Signals

Attribution accuracy decays unless URL parameters, click IDs, tracking scripts, multi-pixel boundaries, tag-manager staging rules, platform category restrictions, and server-side conversion feeds are actively maintained across launches and site edits.

## Cross-Channel Maintenance Rules

- **Campaign URL parameters and click IDs:** Enforce platform templates on every launch checklist and preserve `gclid`, `gbraid`, `wbraid`, `fbclid`, `fbc`, `ttclid`, `sccid`, `rdt_cid`, and `epik` across redirects, landing pages, signup, checkout, and identity merges. Use numeric IDs in UTMs when joining analytics back to ad exports; use readable labels only when human dashboard browsing is the sole goal.
- **Google Ads tracking templates:** Hand-typed custom parameters (`{_campaign}`, `{_adgroup}`) copy stale labels when campaigns are duplicated, and campaign-level templates silently override account templates (e.g., `utm_medium=demand-gen` breaking `utm_medium=cpc` filters). Standardize on account-level ValueTrack parameters (`{campaignid}`, `{adgroupid}`, `{creative}`) and recognize Google clicks by all three click IDs (`gclid`, `gbraid`, `wbraid`); some campaign types, such as Demand Gen, arrive mostly with `wbraid` or `gbraid`.
- **Redirect chains and link-redirect plugins:** Every redirect hop must forward query parameters; combining fixed destination parameters with query forwarding appends duplicate `utm_*` keys.
- **Per-page pixel drift audits:** Audit landing, upsell, and checkout pages separately; secondary pages often initialize extra unmanaged Meta pixels that cause silent cross-pixel conversion leaks and deduplication failures. When several Meta pixels share a page, send each event to one pixel explicitly (`fbq('trackSingle', pixelId, ...)`); a bare `fbq('track', ...)` fires on every pixel on the page.
- **Re-verify after every change:** Check scripts, parameters, and destination delivery logs after theme edits, plugin updates, funnel-page additions, token rotations, and schema changes. Prefer server-side conversion pipelines where browser loss, ad blockers, or payment-app redirects degrade client-side tracking.

## Meta Data Source Categories

A restricted Meta website category can lock browser pixels and silently drop server events while the sending pipeline or Conversions API logs HTTP 200 OK.

- **Host-level scope:** Category locks bind to specific hostnames: an apex domain and its `www` and campaign subdomains can stay locked across several pixels, including a brand-new dataset, while the same site's checkout subdomain stays unlocked. Rotating pixels or datasets on a restricted host does not clear the restriction; brief initial server acceptance on a new dataset reflects only a linking delay.
- **Diagnostics:** Check Events Manager → Dataset Settings → Manage data source categories per website. For a quick client-side probe, fetch `https://connect.facebook.net/signals/config/<pixel_id>?v=<version>&r=stable&domain=<host>` and look for `prohibitedPixels` (`lockWebpage: true`, `blockReason: "source_category"`). Recheck live responses per visitor region, because US and EU responses differ, and treat the config endpoint as an undocumented diagnostic.
- **Response:** Keep payload cleanup (removing sensitive or health parameters from URLs, omitting `fbc` on renewals) separate from lifting a category lock. Use Meta's formal category-review process, optimize only on signals the account currently accepts, and keep source and host labels accurate.

## Tag-Manager Staging, Destination Swaps & Headless QA

Google Tag Manager patterns:

- **Non-production destination swap:** Route pixel and account IDs through lookup-table variables keyed on an environment variable, so staging and development send to dummy IDs while every tag and trigger stays inspectable in Preview; blocking tags outside production hides them from Preview.
- **Headless CSP-locked sandbox testing:** Serve a local HTTPS page whose Content-Security-Policy allows only `gtm.js`, launch Chrome with `--host-resolver-rules` and a GTM preview environment (`gtm_auth`, `gtm_preview=env-N`), and capture every attempted outbound ad-network request without transmitting real traffic.
- **Preserve SPA checkout query parameters:** Never rewrite `window.location` in a cleanup tag when the checkout SPA reads values such as `email`, `id`, or `stage` from the URL; strip sensitive parameters only inside outgoing pixel payloads at initialization.

## Server-Side Conversion Feedback

Server-side feeds to ad platforms rest on verified semantic source events, complete identity enrichment, original-action timestamps, conversion-grain deduplication, strict URL scrubbing, and continuous observability. Per-event contracts are specified with [cross-platform-analytics-architecture](../../skills/cross-platform-analytics-architecture/SKILL.md).

| Layer | Standard | Why it matters |
|---|---|---|
| Source of truth | Web, app, and server billing events in one production project or one joined warehouse model. | Joins browser attribution to downstream revenue. |
| Semantic events | Only completed business actions (signup completed, trial started, paid purchase). | Broken source events deliver bad optimization signals at scale. |
| Identity and enrichment | Click IDs, UTMs, URL, referrer, IP, and user agent captured at first touch and persisted on the user before server billing events arrive. | Server events need web-session context to match buyers. |
| Timestamps | Original business-action time, verified for units, clock skew, and platform upload windows. | Delivery time distorts attribution; future or expired timestamps fail. |
| Deduplication | Stable conversion-grain IDs shared by browser and server, reused on retries. | Prevents double reporting while keeping distinct orders separate. |
| Value model | Actual revenue on paid events; a documented value lookup for pre-purchase events. | Enables value-based bidding without silent catalog drift. |
| Match-quality gates | Skip or log clearly when mandatory match fields are missing. | Avoids silent rejections and low match quality. |
| Observability | Delivery logs and platform diagnostics after every launch, token rotation, schema change, or replay. | Summary charts undercount runs and hide payload rejections. |

Traps:

- **Transport success is not acceptance:** A 2xx from the sending pipeline does not prove the platform kept the event (see category locks above); read platform diagnostics when received counts fall.
- **Server IP leakage:** Server events sent without the visitor's IP can carry the sending server's IP, which destinations forward as the client IP and which poisons matching. Send the visitor IP only when consent allows, and check each platform's regional rules for IP and user-data fields (EEA, UK, and Swiss traffic among them).
- **Programmatic add-to-cart:** Some checkout builders add items on page load or on bundle toggles, inflating add-to-cart counts many times over; exclude those sources from ad `AddToCart` mappings.
- **Sensitive URL parameters:** Strip them by exact name inside each destination's URL field. Built-in masking features can keep the key, miss user-level URL properties, or substring-match unrelated names (a rule for `id` also masks `fbclid`).
- **Click-ID timing:** When building `fbc` from `fbclid`, stamp it with the original event time, never the send time, or a delayed server event carries a click newer than its conversion. Omit click IDs on renewals that fall outside the platform's click window (90 days for Meta), which otherwise trigger expired-click diagnostics.
- **Browser-server dedup bridges:** An analytics SDK's capture callback can fire before network delivery, so a browser pixel keyed on it can fire even when the server event never arrives.
- **Irreversibility:** Deleting an event in the analytics tool never retracts a delivered ad-platform event, and test events sent to a production pixel can still feed targeting.
- **Late and offline uploads:** Platforms cap how late website events can arrive (Meta: 7 days); offline uploads deduplicate only against offline events and must not carry website conversions.
- **Retries:** Know whether the pipeline retries failed deliveries; resend failed conversions through the destination itself, and only where the platform deduplicates on an order or event ID.

## Related

- [Analytics & Tracking hub](analytics-and-tracking.md)
- [Event Taxonomy & Semantic Tracking](event-taxonomy.md) — conversion-grain IDs and semantic conversion rules.
