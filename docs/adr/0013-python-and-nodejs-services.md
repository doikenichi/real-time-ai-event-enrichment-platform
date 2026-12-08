# ADR-0013: Python and Node.js services, split by what each service does

- **Status:** accepted
- **Date:** 2026-12-02

## Context and problem
The learner wants to become a backend developer in both Python and Node.js. Until now every backend service was Python, and TypeScript appeared only in the Next.js dashboard and one planned service, the `gateway`. The Foci full stack role and most QA/SDET postings expect both a server-side TypeScript stack and Python.

Which services should be written in Node.js, which in Python, and which new services does the product need? The answer must follow the Lean Inception features (`docs/product/lean-inception.md`), not add services for their own sake.

## Considered options
1. **Python only, TypeScript only in the browser.** Simplest, but leaves the Node.js backend gap open.
2. **Rewrite some Python services in Node.js.** Throws away working code and teaches nothing new about the domain.
3. **Split by what the service does.** Python for AI, data and anything that needs the ML ecosystem. Node.js for I/O-heavy edge services: many connections, many small messages, timers and streaming. Services talk only through Kafka events and HTTP contracts, so the language stays a private choice of each service.

## Decision outcome
**Option 3.** A new service exists only when it has its own reason to fail, scale or deploy separately (a different failure mode, load profile or runtime fit). Otherwise the feature is a module inside an existing service.

| Service | Language | Feature (wave) | Why it is its own service | Why this language |
|---|---|---|---|---|
| `ingest-api` (exists) | Python | F1, F6 (1–2) | The public front door: validation and the privacy guard | FastAPI and Pydantic; already built |
| `enricher` (planned) | Python | F4, F5, F7, F8 (2–3) | Slow, costly LLM work that scales on its own | The AI and ML ecosystem |
| **`camera-health`** (new) | **Node.js** | **F3 (1)** | An offline alert must fire even when the enricher is backlogged behind the LLM | Timers and many idle streams suit the event loop |
| `mqtt-bridge` (planned; language now set) | Node.js | F1 (1) | Speaks MQTT to cameras; must keep up with bursts | MQTT.js is the standard MQTT client |
| `gateway` (planned) | Node.js | F2 (1) | Holds thousands of open browser connections (SSE) | Streams and backpressure are core Node.js strengths |
| **`notifier`** (new) | **Node.js** | **F11 (4)** | Calls outside services that fail and rate-limit; retries must not slow anything else | Web Push and webhook libraries are Node.js-first |
| **`assistant`** (new) | Python | F9, F12 (4–5) | Users wait for answers, so it needs its own latency budget, apart from the enricher's batch work | Agents, retrieval and evals |
| `webhook-receiver` (planned; language now set) | Node.js | F14 (6) | Must answer GitHub within 10 seconds and verify signatures before anything else | GitHub's Octokit webhook tools are TypeScript |
| **`build-analytics`** (new) | Python | F16, F17 (7) | Batch jobs over the CI history, run on a schedule | Polars and statistics |
| `ops-agent` (planned) | Python | Phase 6 | An AI SRE agent | Agents |

**Kept as modules, not services:** deduplication and correlation stay in `enricher` (they share the incident state); the privacy guard stays in `ingest-api` (identity attributes are removed at the door, ADR-0007); the review queue (F10) is an endpoint on the incident API.

**Node.js stack** (versions are checked again when each piece lands):
- Node.js 26 LTS runs `.ts` files directly through type stripping (stable since Node.js 25.2 and 24.12), so there is no build step. `tsc` only checks types, with `noEmit`, `erasableSyntaxOnly` and `verbatimModuleSyntax`, which also rules out enums and parameter properties.
- **Fastify 5** for HTTP: Node.js-native, JSON-schema validation, pino logging built in, and a zod type provider. Hono was the alternative; its advantage, running on edge platforms, isn't needed here. Express 5 is slower and does less.
- **Kafka:** Confluent's `@confluentinc/kafka-javascript` (built on librdkafka, with a KafkaJS-compatible API). KafkaJS still appears in many tutorials but is no longer actively maintained. Its Node.js 26 support is checked in the dev container before the first Kafka challenge; if prebuilt binaries are missing, the dev container builds them, and the result is recorded here.
- Tests: Vitest, including fake timers for time-based rules; Testcontainers for Kafka and Postgres; the same failure-mode tests as Python consumers (`distributed-event-testing`).
- Ports and adapters exactly as in Python (*Node.js Design Patterns*: the design-pattern and messaging chapters; *Architecture Patterns with Python* for the Python side).

**Layout:** Node.js services live in `services/<name>/` next to the Python ones. pnpm only includes folders with a `package.json`, so `pnpm-workspace.yaml` adds `services/*`. uv's `members = ["services/*"]` would also match Node.js folders, so when the first Node.js service lands, the root `pyproject.toml` lists its Python members explicitly.

**Learning tracks:** Track A stays Python backend. Track B becomes "Node.js backend and the dashboard": B challenges alternate between a Node.js service and the dashboard, both TypeScript, so each one reinforces the other. Track C is unchanged.

## Consequences
- Two backend stacks to keep current: Dependabot, CodeQL and Semgrep already cover both.
- Contracts carry the weight: every event is defined once in AsyncAPI and every endpoint in OpenAPI, validated by Pydantic in Python and zod in TypeScript, with Pact contract tests between them.
- Traces must cross languages: the W3C `traceparent` header travels in Kafka headers (Phase 4).
- More services means more to run locally; compose profiles keep the default stack small.
