---
name: technical-proposal-development
description: Develop decision-ready technical proposals from discovery calls, transcripts, audits, investigations, or candidate solutions, whether a consultant proposes to a client or an employee to leadership or another team. Use to synthesize the business problem, evaluate options, recommend a direction, define outcome-based scope and responsibilities, estimate effort and cost, frame risks and next steps, or tighten proposal language before sending.
---

# Technical Proposal Development

## Purpose

Use this skill to move from raw discovery context to a proposal that helps the decision-maker decide: a client buying a project, leadership approving an investment, or another team agreeing to take on or support a change. The proposal should be practical, fact-grounded, scoped around outcomes, and free of implementation detail that belongs in a project plan.

Use domain skills alongside this one when needed: `$cross-platform-analytics-architecture` for analytics architecture and `$tracking-plan-authoring-qa` for tracking plans or event semantics.

## Workflow

### 1. Rebuild The Evidence

Read the actual source material before writing:

- call transcripts, notes, audits, existing proposal drafts, stakeholder messages, and relevant artifacts;
- current vault context, including the entity's profile (`wiki/<entity>/<entity>.md`) and related files, unless the user excluded them;
- official or primary documentation when platform behavior affects the recommendation, estimate, or scope.

Separate:

- source fact;
- stakeholder-stated requirement;
- inference;
- implementation assumption;
- unresolved risk;
- recommendation.

Do not turn a remembered thread summary into the proposal without inspecting the current files.

### 2. Synthesize The Discovery

Before proposing solutions, identify:

- business overview;
- primary and secondary problems;
- desired future state;
- current tools, processes, and infrastructure;
- stakeholders and priorities;
- constraints, objections, and decision criteria;
- bottlenecks preventing growth;
- signals or quotes that reveal what the decision-makers care about;
- what success looks like from their perspective.

Use the decision-makers' business language. Avoid tool-first framing unless the tool choice is itself the decision.

When the proposal includes a first look at a funnel or user journey, locate the large drops with rough counts, then for each drop reason from the user's position (why they arrived, what they are trying to solve, what makes them doubt the step or the product) and state a hypothesis about why it happens. The numbers locate the drops; the user's position explains them.

### 3. Evaluate Options

For each candidate path, answer:

- what it solves;
- what remains unsolved;
- implementation constraints;
- tracking, attribution, reporting, or operational implications;
- dependencies and assumptions;
- risks that materially affect feasibility, cost, or outcomes;
- why it is or is not recommended.

Use current source verification for unstable platform behavior. Do not rely on marketing pages for technical behavior when official docs, observed configuration, or test evidence are needed.

### 4. Keep An Internal Implementation Plan

Build the real implementation understanding before estimating. Include lifecycle, handoffs, edge cases, support ownership, and validation gates internally.

Then decide what belongs in the proposal. Keep edge cases in the project plan unless they affect the decision, cost, timeline, responsibility, or risk tolerance.

### 5. Translate Scope Into Outcome-Based Objectives

Convert technical phases into objectives with this shape:

```text
Objective title
Outcome: the result we are responsible for delivering.

We will:
- major workstream;
- major workstream;
- major workstream.

[Client or partner team] will:
- decision, access, approval, content, vendor, or operational responsibility.
```

Prefer outcomes over implementation mechanics. Say `send a reliable trial-start conversion to the ad platform` rather than naming the internal event transport, unless the transport choice matters to approval.

If a stated requirement is important, keep it in scope even when it needs additional implementation. Do not demote it to an optional future enhancement merely because the native integration does not provide it.

### 6. Estimate Practically

Start from implementation reality, then compress it into an estimate the reader can approve.

For ongoing work (a retainer, a standing program such as experimentation, a team's continuing capacity), answer questions about days or duration with throughput: how much runs in parallel, how often a unit of work concludes, and who does it. Waiting time the work cannot compress, such as an experiment's observation window, sets when results arrive; it adds no effort hours and does not turn ongoing work into a fixed-duration project.

For a bounded implementation project, estimates should include:

- 3-6 main phases;
- hour range for each phase;
- short coverage note;
- total hour range;
- pricing model and investment range when the proposal carries a price and rates are known (for an internal proposal, the people, time, budget, or tooling requested);
- exclusions and assumptions that materially affect scope.

Scope integration projects around the actual objective. Enterprise-rebuild edge cases can multiply an estimate without serving the decision; keep them inside the internal implementation plan. When proposing through an intermediary (an agency partner, a parent company, a platform team serving other teams), separate the intermediary's own systems from the end party's stack so system facts never cross entities.

### 7. Frame Uncertainty Correctly

Uncertainty in the proposal should help the reader decide.

Use:

- assumptions for normal project prerequisites;
- exclusions for out-of-scope work;
- validation only when a material platform limitation could change the recommendation, scope, price, or timeline.

Avoid phrases like `may be possible`, `needs investigation`, or `requires validation` when there is a reasonable implementation path and the work is included in scope. Commit to the outcome, then state any meaningful assumptions separately.

Do not promise facts that have not been verified. State confidence within the verified bounds.

### 8. Write The Proposal

A decision-ready technical proposal usually needs only:

1. Overview: the problem and the business goal.
2. Options considered: recommended and rejected paths with short rationale.
3. Recommendation: the chosen direction and why it fits the decision-makers' goals.
4. Scope: outcome-based objectives, included work, and the other side's responsibilities.
5. Effort estimate: phase ranges and total.
6. Investment: what approval commits, in the reader's terms: rates, allocation, and total range for a priced engagement; people, time, budget, or tooling for an internal one. Start from the dated rates or budget figures recorded in the vault and confirm the current figure with the owner before the draft states a price.
7. Assumptions/exclusions: only what affects scope or price.
8. Next steps: the access, approvals, and kickoff arrangements (who approves changes, the channel and meeting rhythm) that let the work start on day one.

Introduce people by the names and titles recorded on the entity's profile or the owner's personal page.

Let the reader picture the engagement; people commit more readily to work they can imagine living with. Describe how the work runs as the reader will experience it, the start most of all: the first weeks, who their contact is, how often and where decisions are made, how they see a change before it goes live, and what they receive. Describe only practices the team actually follows.

Keep facts, proof, and commitments tied to evidence and the owner's instructions. Develop the recommendation and structure within the authorized scope, and distinguish proposed ideas from agreed positions: a contract term, a staffing allocation, a proof section, or an extra research step the owner did not approve stays out of the draft. When the owner supplies their own ideas (test ideas, solution sketches), build on those. Follow each proposal's active brief and exercise editorial judgment within its scope.

Match numerical precision to verified definitions. When a first look rests on uncertain event definitions, describe rough counts that locate the bottlenecks and keep the exact figures and caveats in the internal baseline. Reserve tables for verified comparisons that help the intended reader.

Request access as one list, only for what the work needs and isn't already granted. For each system, name the identity that needs access, the role or permission level, and what that access enables. Prefer individual logins to shared accounts where the system allows. Keep your standard requests (the identities and roles you usually ask for) on the profile of the organization making the proposal so each proposal reuses them.

Omit or compress:

- long discovery summaries;
- exhaustive risk registers;
- implementation edge cases;
- platform documentation excerpts;
- detailed task breakdowns;
- repeated benefit lists.

## Review Gates

After drafting, review twice.

### Reader Review

Read as everyone who will receive the document, including an executive it is forwarded to who was not on the call. Keep your own storyline and drop call questions that do not serve it (a `how many days?` asked on the call), open with the business bottlenecks and keep technical detail out of the opening, and make every word informative to a knowledgeable reader.

Remove anything that:

- states a position, commitment, or section the owner did not state or approve;
- does not help the reader make a decision;
- repeats a point already made;
- sounds speculative without affecting the decision;
- raises a question the proposal does not need to raise;
- belongs in implementation planning;
- overexplains the mechanism instead of the outcome.

### Section Review

For each section, ask:

- Does this section need to exist?
- Does it justify the recommendation?
- Does it clarify the expected outcome?
- Does it define scope, responsibility, effort, price, or next action?
- Can it be said more simply?
- Is the same idea implied elsewhere?

## Final Proposal Audit

Before calling the proposal final, verify that it covers every stated requirement:

- primary business problem;
- desired outcomes;
- rejected options and reasons;
- recommended direction;
- scope;
- responsibilities on each side;
- effort and cost;
- tracking or reporting requirements;
- operational handoff;
- exclusions;
- concrete next steps.

Check internal consistency:

- recommendation matches scope;
- scope matches estimate;
- estimate matches investment range;
- required outcomes are not described as optional;
- assumptions do not undercut the recommendation;
- next steps request all required access.

## Designed Versions And Iteration

When a designed version is needed as an attachment (Word, PDF, or slides), start from the document's goal, its reader, and the path their attention should take, and derive the layout from that. Give each section one focal element, with enough space between sections that the next one does not compete for attention. Justify every visual or text format by what it does for the reader, and prefer visuals the reader already knows how to read (a funnel chart styled like the analytics tool they use) over prose. Keep approved wording unchanged, and keep a section from breaking across pages. A layout without a clear path of attention fails however polished it looks.

Iterate long documents in an editable copy the user can edit and comment on (a shared document). Read their edits first and revise in place instead of posting chat drafts for approval each round. Sending still needs the owner's approval.

## Output Standard

When writing files, create a new proposal file or revise the named draft as requested. In the final response, report:

- file path;
- what was added;
- what was removed;
- what was substantially revised;
- remaining confirmations needed before sending.
