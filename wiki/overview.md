---
type: overview
status: active
created: 2026-11-30
updated: 2026-12-03
tags: [minetique, knowledge-base, llm-wiki]
---

# Minetique Overview

A Minetique vault is a knowledge base its owner and their agents build from their own work: a persistent, agent-maintained, compounding wiki. It records what made a result right so the next run can work to the same standard without reconstructing understanding from raw sources, and it files the mechanism behind each lesson where every later project can use it, so experience compounds across projects. It preserves decision context, preferences, domain playbooks, entity state, and executable procedures. It serves whoever owns it: one person documenting their own work and life, an employee carrying what worked across projects and managers, a freelancer with several clients, or a team where what one person gets right becomes everyone's standard.

## Division of Labor

- **Human direction:** curates sources, sets priorities and approval gates, corrects emphasis and interpretation, decides what stays private and what becomes shared, and owns final judgment calls.
- **Agent maintenance:** synthesizes new evidence in place, resolves contradictions and stale claims, maintains links and routing indexes, promotes verified cross-entity mechanisms into domain playbooks and skills, and retires superseded artifacts once absorbed.

## Repository Layers

The structural contract is [[ARCHITECTURE]], navigation starts at [[index]], and execution rules live in [[workflows]]:

- **Domain playbooks (`wiki/<domain>/`)** — transferable mechanisms, platform behaviors, and decision rules.
- **Entity accounts (`wiki/<entity>/`)** — current operational state, baselines, IDs, and open decisions for each organization, team, client, project, or personal area, with privacy boundaries declared in each profile and routed through [[indexes/entities]].
- **People (`wiki/<person>/`)** — each contributor's own context: role, goals, preferences, and voice.
- **Evidence and deliverables (`sources/`, `outputs/`)** — primary evidence retained for provenance and deliverables still in use, kept separate from active retrieval.
- **Executable capabilities (`skills/`)** — single-responsibility workflows, diagnostic checks, and human-approval gates.
- **Local staging (`files/`, `output/`, `tmp/`)** — gitignored scratch areas; durable findings move into tracked `wiki/` and `skills/` before handoff.

## What It Believes

- What you get right once should not have to be learned again, and a lesson should travel as far as it holds.
- People should own the document of themselves; shared knowledge is shared deliberately and never extracted by default.
- Remembering less, but remembering truer, beats storing everything.
- Knowledge keeps its provenance, uncertainty, contradictions, and history of change.
- Human judgment decides what matters; agents maintain coherence and make it useful.
- A collection earns its keep when it improves the next decision.

## Lineage

Minetique descends from LLM Wiki, a team knowledge system run on the pattern of a persistent wiki that a language model writes and maintains between a person and their raw sources. It began as a way to perfect repeated workflows by accumulating the details that separate good work from excellent work. Its doctrine, evidence levels, learning skills, and validators were proven in daily client work and then separated from that work so anyone can start from them. Current learning-system evaluation criteria and open design directions live in [[wiki/learning-system/review|Learning system review]].
