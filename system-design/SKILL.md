---
name: system-design
description: Use when: designing before any code - data flow first, architecture tier (1/2/3, monolith vs services), scale/consistency expectations, USER selects language, framework, database ("design the system first", "how should we build this"); also design reviews of existing systems. Do not use for: implementing, debugging, or reviews. Its approval gates any build; standalone or via /dev.
---

# System design

Design is a discussion, not a monologue: present options with trade-offs, collect the user's decisions, freeze the architecture, then hand off. This skill builds nothing - it produces the approved inputs that `backend-design` and `frontend-development` execute, and it feeds `agent-lifecycle` Stage 1 when the pipeline is in use.

## Position in the loop

`system-design` -> `backend-design` -> `frontend-development` -> verify with `browser-automation`, gated by `agent-lifecycle`, with `code-review` and `debugging` at the gates. Never start implementation inside this skill.

## Research before deciding

Check current, official sources first and log what you used (source, date checked, what it changed in your design) in `.dev/worklog.md` and the research ledger:

- **Official docs and repositories of candidate technologies** - trusted orgs only (the language's, framework's or database's own GitHub organization and official site; not random forks or gists).
- **Google Chrome / web platform guidance** - developer.chrome.com and web.dev: performance, Core Web Vitals, HTML/CSS/UX patterns.
- **Meta's official documentation** (React, React Native) when those are candidates.
- **Google's Material Design guidance** when a Material-style UI is a candidate.
- **OWASP** for security-relevant architecture choices (Top 10 as awareness, ASVS for verifiable requirements; re-check current versions when planning).
- **Cloud/platform official docs** for any managed service considered: limits, pricing, regions, runtime behavior - never from memory.

If the environment cannot reach the network, mark research BLOCKED and every unverified fact INFERRED, and say so. Never design on remembered versions, remembered limits or guessed APIs.

## Order of reasoning

1. **Requirements and constraints** from the user. Missing info: ask only when it materially affects architecture, cost, security or data; otherwise mark ASSUMED. Never invent requirements.
2. **Domain and scale**: entities, data volume, concurrency, availability, growth. Do not over- or under-engineer - state the trade-off either way.
3. **Data flow first** (before any box-and-arrow "architecture"): for each core flow trace entry -> processing -> storage -> external systems -> response. For every hop name: the data, its owner, its shape, what fails if it is late or wrong, and whether the hop is sync or async. Diagram the flows (Mermaid) - these diagrams are the backbone of the design.
4. **Architecture tier**: compare 1-tier (single process), 2-tier (client/server), 3-tier (presentation / application / data) and their distributed forms (monolith, modular monolith, microservices, serverless) against the ACTUAL scale, team and deployment reality - not fashion. Recommend one, show what it costs and what it buys. Distribution needs a stated reason (independent scaling, fault isolation, team autonomy); "it looks modern" is not a reason.
5. **Consistency, latency, failure priorities**: what must be strongly consistent; what may be eventually consistent; what the user tolerates as slow; what happens when each dependency dies (timeout, retry, degradation, queue).
6. **Boundaries**: modules/services, data ownership, dependency direction, and what may never call what.
7. **Non-functional**: security posture, performance budgets (or `TARGET: NOT SPECIFIED`), observability, backup/recovery expectations, compliance constraints.
8. **Stack selection is the user's decision.** Propose 2-3 viable stacks (language, framework, database class, hosting) as a decision matrix - fit to requirements, maturity, documentation, security, performance, maintenance, cost, lock-in - then the **USER selects**. Record the selection. Never pick a language, framework or database for taste, habit or resume value; later skills must not assume any language.
9. **Scope gate**: what to build now vs explicitly DEFERRED. No placeholders, no speculative scaling infrastructure, no scaffolding "for later" - only what the approved plan needs.

## Design choices the user owns

Where the design touches product identity, cost or lock-in - language, framework, database (SQL/NoSQL), hosting - ask the user and present options with trade-offs. Do not silently choose. (Colors, fonts and icons are asked in `frontend-development`.)

## Decisions and rationale (the worklog)

Every non-obvious choice is recorded in **`.dev/worklog.md`** at the project root: what was decided, why, what alternatives were rejected and why, who asked, and what it affects. The file is temporary, local-only and gitignored (see README) - the user opens it at any time to see exactly what the agent has done and reasoned. Approved artifacts themselves (diagrams, matrices, ledgers) go to the blueprint / artifact root, not the worklog.

## Outputs

- Context and per-flow data-flow diagrams (Mermaid), true to what is actually proposed.
- Tier/architecture recommendation with rejected alternatives and the why.
- Module/service map: each unit's responsibility and reason to exist.
- Scale, consistency and failure assumptions.
- User-confirmed stack selection (language, framework, database, hosting).
- Research ledger: source, date checked, what was learned, decision, limitations.
- Explicit not-building-now list (deferred items with reasons).

## Rules

- No code, no schemas, no scaffolding - discussion artifacts only.
- No placeholders and no future prediction: unplanned things are DEFERRED with a reason, never pre-built or pre-modeled.
- UNKNOWN stays UNKNOWN; a diagram is a claim - verify it against requirements before presenting.
- Stop and ask when requirements conflict, a choice is costly or irreversible, or security/privacy implications are unclear.

## Exit

The user has explicitly approved the architecture and stack. Under `agent-lifecycle`, these outputs become Stage 1 inputs; otherwise hand off to `backend-design`. Do not start implementing here.

## References

- `references/design-playbook.md` - data-flow question list, tier options, distribution test, scalability levers, research source checklist.

## Read next

> 📖 `_shared/protocol.md` — response rules, artifact paths, preview rule, and this skill's
> limits. Start at `dev/SKILL.md` for full project work. This skill also works standalone.
