# System design playbook

## Data-flow questions (answer per core flow)

1. What triggers the flow - user action, schedule, webhook, another service?
2. What is the entry point and protocol (HTTP, event, queue, job)?
3. What data enters, in what shape, who owns it after the hop?
4. Where is it validated - and again where it is authorized?
5. Which store is written/read, in what order, what if one write succeeds and the next fails (atomicity, saga, compensation)?
6. Sync or async - and why? What does the user see while it is in flight?
7. What is the volume (events/sec, payload size) and the latency budget?
8. What happens on timeout, duplicate delivery, out-of-order arrival (idempotency)?
9. What external systems are involved; what do they do when they fail or are slow?
10. What is logged/correlated (request ID) so the flow can be traced end to end?

A flow whose answers are guesses is not designed yet - mark UNKNOWN and ask.

## Tier options

| Form | What it is | Fits when | Costs |
|---|---|---|---|
| 1-tier | Everything in one process (desktop, single box) | Local tools, demos, single-user | No distribution complexity; no independent scaling |
| 2-tier | Client + database (fat client or direct queries) | Internal tools, simple CRUD, trusted networks | Client logic hard to update/secure centrally |
| 3-tier | Presentation / application / data separated | The default for web apps | One extra hop; needs session/state decisions |
| Monolith | One deployable, well-modularized | Most products, most teams, early stage | Scaling is whole-unit; discipline needed to keep modules honest |
| Modular monolith | Monolith with enforced module boundaries | Want structure without distribution | Boundary enforcement must be real (tests/linters), not a convention |
| Microservices | Independently deployable services | Measured need: independent scaling, fault isolation, team autonomy, genuine tech heterogeneity | Network failure modes, distributed data, ops overhead |
| Serverless | Functions + managed services | Spiky, event-shaped workloads within platform limits | Cold starts, vendor limits, hard-to-localize behavior; do not force a persistent/long-lived backend into short-lived functions without checking limits |

## The distribution test

Before splitting anything, require at least one: independent scaling requirement (with numbers), fault-isolation requirement, team-ownership boundaries, or a real polyglot-data need. If none apply, keep the modular monolith and note the trigger that would revisit this decision. Reject: "microservices are modern", "we might need it", résumé-driven design.

## Consistency / latency / failure questions

- Which reads must reflect writes immediately? Which may lag, by how much?
- What is acceptable latency for each interaction (p50/p95 if known; otherwise say NOT SPECIFIED)?
- For each dependency: timeout budget, retry policy (idempotent only), circuit/degradation behavior, queue-or-fail decision.
- What does the user see during a partial failure - and is that state honest?

## Scalability levers (use in order; stop at the measured need)

1. Correct schema/indexes/query (most "scale" problems are here first).
2. Cache with an explicit invalidation plan and TTL - state what can go stale.
3. Read replicas for read-heavy paths (mind replication lag for read-after-write).
4. Async: queue the slow/non-critical work off the request path.
5. Partition/shard by a documented key - only after 1-4 are insufficient.
Each lever: state why, what it costs (consistency, complexity, money), and how you would measure it worked.

## Research source checklist (run before freezing the design)

- [ ] Candidate stack official docs + official GitHub org (versions, config keys, limits) - recorded with date.
- [ ] developer.chrome.com / web.dev for web performance and platform behavior.
- [ ] Meta (React) official docs if React/React Native is a candidate.
- [ ] Google Material Design guidance if a Material-style UI is a candidate.
- [ ] OWASP (Top 10 awareness, ASVS for verifiable requirements) for security choices; re-check current versions.
- [ ] Hosting platform official docs for runtime, limits, regions, pricing of anything managed.
- [ ] Research ledger entry per source: source, date checked, what was learned, decision, limitations - or BLOCKED if no network.
