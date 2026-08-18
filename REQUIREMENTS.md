# Requirements — Computer-Use Automation System (interface.ai take-home)

Extracted from `interfaceai_project.pdf`. This is a checklist of what the assignment requires,
not a design — no architecture or implementation decisions are made here.

See [SCENARIOS.md](SCENARIOS.md) for the candidate MiniWoB++ tasks chosen as the mock UI target
(Section 4's proxy-target choice).

## 1. Core requirements (Section 3 — must-have)

### 3.1 Goal-driven agent loop
- [ ] Accept a **natural-language goal** + a **target** (app/URL/entry point) as input.
- [ ] Run an **LLM-driven observe → decide → act loop** against a **live** surface until the goal
      is met or a stopping condition is hit (max steps, timeout, dead-end).
- [ ] The agent must **actually interact with a real UI** (click, type, navigate, read state) —
      mechanism is free choice (DOM automation, accessibility tree, screenshot + coordinates,
      OS-level automation, etc.), biased toward approaches that still work with no clean DOM.

### 3.2 Structured, versioned artifact (agent-invocable capability)
After a successful discovery run, emit a **typed, serializable, versioned** artifact with a clear
contract (not just a step list). At minimum it must express:
- [ ] The ordered steps/actions.
- [ ] How each target element/control is identified, with reasoning about robustness.
- [ ] **Typed input parameters** (what the agent supplies per invocation, e.g. a member ID).
- [ ] **Typed outputs / data to extract** and their shape (what the agent gets back).
- [ ] A **checkpoint / success condition**.
- [ ] Decoupled from the raw model transcript.
- [ ] **Reviewable** — a human reviewer and a calling agent should both understand what the
      capability does, needs, and returns.

### 3.3 Deterministic replay (production execution path)
- [ ] Given a saved artifact + input parameters, **replay without invoking the LLM for decisions**.
- [ ] Use **stable element/control targeting**.
- [ ] **Verify the checkpoint/success condition** and return declared outputs to the caller.
- [ ] Explicitly detect and handle runtime errors/exceptional states (validation error,
      "record not found," permission denial, unexpected dialog, session timeout, slow/failed
      load) — not just layout drift.
- [ ] Result contract must distinguish three outcome classes:
  - [ ] **Expected business outcomes** (e.g. "no such member" — a legitimate result, not a crash).
  - [ ] **Recoverable conditions** (e.g. dismiss a known interstitial, wait/retry a transient load).
  - [ ] **Hard failures** that stop and surface a clear, debuggable error (what step, what was
        expected, what was observed).
- [ ] Report a clear, structured result in all cases: success (with outputs), known business
      outcome, or failure with debugging detail.

### 3.4 Safety & policy guardrails
- [ ] Enforce an **explicit, configurable allowlist** (permitted domains/routes, permitted action
      types). The agent must not act outside it.
- [ ] Distinguish **safe/reversible** actions from **risky/irreversible** ones, and handle the risky
      class conservatively (block, require confirmation, or flag — justify the choice).
- [ ] **Never persist secrets or raw sensitive data** (credentials, tokens, full PII) into artifacts
      or logs — **redact** appropriately.

### 3.5 Evidence / observability
- [ ] Produce a **structured log** of what the agent did and why.
- [ ] Produce **at least one richer signal on failure** (screenshot, DOM snapshot, trace, etc.).

### 3.6 Human-in-the-loop escalation & handoff
- [ ] **Detect and route**: identify a stuck/blocked state and raise an intervention request to a
      human operator, carrying context (which capability/goal, current step, current
      state/screenshot, why it stopped).
- [ ] **Take control of the live session**: let a human operate the *same* live session (not a
      fresh one), perform manual steps, then **hand control back** so the run can resume/complete.
- [ ] **Preserve context and evidence across the handoff**, and record what the human did.
- [ ] Design must address the seam: automation can **pause, cede control, and resume** on the
      same session, with a clear way to know who is (or should be) in control.
- [ ] Scope note: a full real-time co-browsing operator console is **out of scope**. A minimal but
      real handoff (pause, expose live session for manual control — even a mock/bare operator
      surface, signal resume, capture human's actions) is sufficient, provided the handoff
      mechanism and control-transfer model are real and well-reasoned.

### 3.7 Design for heterogeneity & scale (design, not necessarily build)
Implementation targets one concrete surface; the **write-up** must address:
- [ ] **Surface abstraction**: how the artifact schema and replay engine would extend from the
      chosen surface to a legacy web app and/or desktop app — the seam between
      "how we perceive/act on a surface" and "the recorded flow."
- [ ] **Multi-tenant reuse**: how an artifact could be represented so it's reusable (or safely
      specialized/overridden) across tenants running the same vendor app, rather than
      re-recorded per tenant, plus how per-tenant/version drift is detected and managed.
- [ ] Multi-tenant and desktop support do **not** need to be implemented — but core
      abstractions must not preclude them.

## 2. Explicitly free choices (Section 4) — not requirements to check off, but constraints to note
- Language, runtime, frameworks — implementer's choice.
- LLM provider/model and agent-loop prompting/structure — implementer's choice.
- Computer-use technology (Playwright, Puppeteer, Selenium, CUA/agent SDK, screenshot+coords,
  accessibility APIs, OS automation, etc.) — implementer's choice.
- Target application — a proxy/stand-in only; never a real bank system, real credentials, or real
  PII. Must exercise a non-trivial multi-step flow (search → detail → action, or multi-field form
  with confirmation).
- Artifact schema, storage/serialization — implementer's choice.
- How determinism is achieved (locator strategy, fallbacks, waiting) — implementer's choice.
- Architecture/boundaries (single process vs. services, sync vs. queued) — implementer's choice;
  simpler is fine if justified.
- **Non-negotiable**: at least one **genuine LLM-driven discovery run against a live surface**
  must actually happen, with evidence in `/evidence/` proving it. A described-but-not-executed
  run is not acceptable.

## 3. Required deliverables (Section 6 — exact paths/headings required)

- [ ] **Source code** in a **public** git repository.
- [ ] **`/README.md`** covering:
  - [ ] How to set up and run the system (keys/config needed; how to run without live services
        if applicable).
  - [ ] A **demo path**: exact command(s) to run the agent on a goal, then replay the resulting
        artifact.
- [ ] **`/REPORT.md`** (~1–3 pages) using exactly these seven headings:
  1. [ ] Architecture — architecture and key decisions/trade-offs.
  2. [ ] Artifact schema — the schema and why it's shaped that way.
  3. [ ] Determinism & error handling — how replay is made deterministic; how runtime errors
         and exceptional states (and, secondarily, UI drift) are detected/handled.
  4. [ ] Heterogeneity & multi-tenant — how the design extends to legacy web/desktop surfaces
         and to reuse across institutions running the same app (see 3.7).
  5. [ ] Escalation & handoff — how "stuck" is detected, how a human takes control of the live
         session, how control is handed back.
  6. [ ] Safety — the guardrail model and its limits.
  7. [ ] Cuts — what was deliberately left out, and what would be built next.
- [ ] **`/evidence/`** — demonstration of the end-to-end flow:
  - [ ] A saved example artifact.
  - [ ] Logs from a **discovery run**.
  - [ ] Logs from a **replay run**.
  - [ ] Ideally, one replay that hits an error/exceptional state (bad input, not-found result, or
        injected/simulated failure) showing detection and reporting.
  - [ ] A short screen recording is welcome but optional.

## 4. Evaluation criteria (Section 7 — weighted roughly in this order)

1. System design — boundaries, data models, trade-offs, appropriate simplicity; artifact schema
   and replay contract are central.
2. Correctness of the core loop — agent completes a real goal; artifact replays deterministically
   and verifies success.
3. Robustness & error handling — detection/response to runtime errors and exceptional states;
   clean separation of business outcomes / recoverable conditions / hard failures; sound locator,
   wait, and checkpoint strategy.
4. Human-in-the-loop escalation — real mechanism to detect "stuck," route intervention with
   context, transfer live-session control to a human, resume afterward.
5. Generalization to the real environment — credible design story for heterogeneous surfaces and
   multi-tenant artifact reuse, without brittle assumptions or per-tenant rebuilds.
6. Safety & data handling — allowlist enforcement, risky/irreversible action treatment, redaction
   of regulated financial data.
7. Code quality — readable, reasonably typed and tested where it counts, easy to run.
8. Communication — write-up makes reasoning, trade-offs, and cut lines clear.

Explicitly **not** rewarded: feature breadth, framework name-dropping, or prematurely building
scaling infrastructure (queues, clusters, multi-tenant plumbing).

## 5. Optional stretch goals (Section 8 — pick at most one or two, only with a solid core)

- [ ] Agent-facing capability interface — expose saved artifacts as a catalog of callable
      capabilities (tool/function-calling surface or API endpoint) an AI agent could discover and
      invoke by name with typed args; show one being invoked.
- [ ] Code generation — emit a runnable test/automation snippet (page object, test file) from an
      artifact.
- [ ] Confidence & approval — score artifacts by replay reliability; gate unattended replay on an
      approval state (draft → approved).
- [ ] Assisted fallback — on replay failure, allow a bounded, policy-checked LLM recovery for a
      single step (never open-ended), recorded as evidence.
- [ ] Canonicalization / cross-tenant reuse — normalize concrete routes/values into parameterized
      patterns (`/item/12345` → `/item/:id`); demonstrate one artifact recorded on a "base" app
      applied to a second variant with per-variant overrides.
- [ ] Multi-run stability — replay N times and report a stability/flakiness signal.

## 6. Ground rules (Section 9)

- [ ] AI-assisted development is expected; the submitter must be able to explain/defend any part
      of what's submitted.
- [ ] Do not automate against sites where it would violate terms, harm the service, or require
      real credentials — prefer sandboxes, demo sites, or a local app for anything sensitive.
- [ ] Keep secrets out of the repo.
- [ ] Time-box the effort; document unfinished parts as next steps rather than over-extending.

## 7. Submission (Section 11)

- [ ] Push to a **public** GitHub repo.
- [ ] Email the repo link to `assignments@interface.ai`, URL on its own line, from the address
      applied with, no zip file.
