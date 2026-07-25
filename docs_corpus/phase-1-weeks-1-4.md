# Phase 1 — Weeks 1–4: Build Three Agents, No Framework

**Status:** Planned
**Prerequisite:** None (greenfield)
**Next phase:** Weeks 5–8 — Extract the SDK and template

---

## The point of this phase

**You are not building three good agents. You are manufacturing the requirements list for the SDK.**

Grab's LLM-Kit works because it was extracted from a real support bot after real failures. Every component in it is a scar. You have no scars yet, and a framework designed from imagination will encode the wrong abstractions — which you will discover only after other people have adopted them and you can no longer change them.

So the deliverable of this phase is not code. It is a **friction log** and an **extraction report**. The three agents are instruments for generating those.

The corollary, which is the hardest rule here: **you will see duplication in week 2 and you must not act on it.** Extraction happens in Phase 2. Not before.

---

## Exit criteria

Do not proceed to Phase 2 until all of these are true:

- [ ] Three agents running in production, each with at least one real user who is not you
- [ ] At least one documented incident per agent — a wrong answer you had to debug, a cost spike, a crash, a tool that broke
- [ ] Friction log with **50+ entries**
- [ ] Time ledger showing agent-logic hours vs. wrapper hours per agent
- [ ] Extraction report written (contents defined below)
- [ ] Proposed v0 SDK surface: **10 public functions or fewer**

That last one is a forcing constraint. If your proposed SDK is bigger than ten functions after building only three agents, you are designing speculatively and Phase 2 will produce a wrapper nobody wants.

---

## The three agents

They are chosen to span the axes that stress different parts of a platform. Do not build three variations of the same shape — if you do, your SDK will overfit to it and break on the fourth agent someone else writes.

| | Agent A | Agent B | Agent C |
|---|---|---|---|
| **Shape** | RAG / support bot | Multi-step tool use with writes | Long-running / scheduled |
| **Axis** | Retrieval-heavy | Side-effect-heavy | Duration-heavy |
| **Interaction** | Synchronous, chat | Synchronous, approval-gated | Async, no requester present |
| **Framework** | LangGraph | Pydantic AI | Plain provider SDK loop |
| **Tracing** | **None (deliberate)** | Hand-rolled OTel | Hand-rolled OTel, done differently |

### Agent A — Support bot (Week 1)

Index your own documentation, repos, and issue tracker. Answer questions in a real Slack or Discord channel.

Stresses: chunking and embedding decisions, vector store choice, citation and grounding, latency budget, and the "why was this answer wrong" debugging loop.

**Build this one with no tracing at all.** This is intentional. You will hit exactly the wall Grab describes — the answer is wrong and figuring out why means grepping logs across the agent, the tool calls, and the model call, with nothing tying them together. It is the single most valuable scar in this phase and you cannot get it secondhand. Do not shortcut it.

### Agent B — Tool-calling agent with real side effects (Week 2)

Something that writes. An issue triage agent that reads, labels, and comments is a good shape. It must call at least two external APIs with different auth schemes.

Stresses: tool schema design, per-tool credentials and secret handling, flaky third-party errors, retries and idempotency, partial failure mid-plan, human approval gates for destructive actions, and cost blowup from a loop that won't terminate.

Set a hard token budget cap before you start. Not to avoid the lesson — to avoid a $3,000 version of it.

### Agent C — Scheduled / long-running agent (Week 3)

A nightly job that scans something and produces a report, or a multi-hop research agent with runs measured in minutes rather than seconds.

Stresses: there is no request-response, so where does the trace even go? Durable state, resumption after a crash, timeouts far beyond any HTTP limit, queue and worker topology, observing a 30-minute run, per-run cost, and notifying someone who isn't waiting.

This is the shape most agent frameworks handle worst, which is why it belongs in the sample.

---

## Rules of engagement

**1. Three separate repos. Zero shared code.**
Not a shared utils file. Not a private package. Not a git submodule. Copy-paste only. This rule is the entire mechanism of the phase — shared code hides duplication, and duplication is the data you're collecting.

**2. Different people if you have them.**
If three people build these independently, the *common subset* across their solutions is strong evidence. If one person builds all three, they will unconsciously converge and the finding is much weaker. Solo builders should deliberately try to solve the same sub-problem differently each time, and should note where doing so felt forced.

**3. Different framework per agent.**
This directly tests the "framework-pluggable template" opinion. By week 4 you'll know whether the seams are real or whether pluggability is a fantasy that will cost you six months.

**4. No gateway until it hurts.**
Hardcode a provider in Agent A. When you first want to compare two models, or first want a fallback, adopt LiteLLM or Bifrost then — and **log the date and the trigger**. That moment is your evidence for where the gateway belongs in the stack, and it's a good line in the eventual README.

**5. Ship each one to a real user.**
Demo agents generate demo pain. An agent nobody depends on never teaches you about retries, cost, or being wrong in public.

**6. Under-engineer on purpose.**
When you are tempted to build the general version, build the specific one. You are trying to accumulate friction, not avoid it.

---

## The friction log

The primary artifact. One append-only file per repo, `FRICTION.md`, or a shared CSV if you prefer tallying.

Log an entry every time you:
- copy-paste something from another agent
- spend more than 30 minutes on something that is not agent logic
- get stuck
- discover something is wrong in production

Format:

```
| date | agent | category | what happened | min lost | copied from |
|------|-------|----------|---------------|----------|-------------|
| 03-04 | B | secrets | no pattern for per-tool API keys, invented a third one | 90 | — |
| 03-05 | B | tracing | copied OTel setup from A, had to rewrite for async | 45 | A |
```

Categories: `auth`, `secrets`, `config`, `tracing`, `eval`, `tool-schema`, `deploy`, `model-switching`, `retrieval`, `cost`, `state`, `other`.

Log it the moment it happens. Reconstructed-from-memory logs are systematically biased toward the dramatic and away from the boring repetitive work — which is exactly the work an SDK should absorb.

---

## Schedule

**Week 1 — Agent A.** Ship to a real channel by Friday. No tracing.

**Week 2 — Agent B.** Different framework. Ship. You will now feel the absence of tracing acutely; add it by hand, and log how long that took.

**Week 3 — Agent C.** Different framework again. Ship. Expect this to be the hardest of the three and expect your Agent A and B patterns not to transfer.

**Week 4 — Synthesis. No new agent code.**

Week 4 is the actual payload of this phase. Read the three repos side by side. Run literal diffs. Produce:

1. **Duplication inventory** — every function or file that appears in two or more repos, each with a verdict: *goes in the SDK* / *goes in the template* / *neither*. The distinction matters: SDK is code you call, template is code you own and edit. Getting this boundary wrong is the most common way platform projects fail.
2. **Divergence map** — where the three differ and why. Genuine divergence means a template variation point, not an SDK abstraction. Resist the urge to unify.
3. **Time ledger** — hours on agent logic vs. hours on the production wrapper, per agent. Grab's claim is an afternoon versus two weeks. Measure your own ratio. It's both your prioritization signal and, eventually, your headline number.
4. **Framework comparison** — three frameworks, three verdicts. Is a pluggable template real or not? Decide now, in writing.
5. **The "didn't need it" list** — everything you assumed you'd need and didn't. This becomes the *don't build* list, and it is worth as much as the duplication inventory.
6. **Proposed v0 SDK surface** — function signatures only, no implementations. Ten or fewer.

---

## Explicitly out of scope

Do not, in weeks 1–4:

- create the shared repo or package
- write the Copier template
- set up Backstage or any scaffolder
- stand up an MCP registry or gateway
- publish anything or announce anything
- build a control plane
- optimize anything

Every one of these is Phase 2 or later. Doing them now means doing them from imagination.

---

## Risks

**Premature extraction.** The strongest failure mode. Around day 10 the duplication becomes obvious and building the shared package feels overwhelmingly correct. It isn't — three data points from a single mind, taken at the moment of maximum irritation, produce the wrong abstraction. Write it in the friction log and keep going. *Mitigation: make "no shared repo before week 5" an explicit team commitment, not a preference.*

**Toy agents.** Agents with no real users produce no real pain, and the SDK you extract from them will be a toy SDK. *Mitigation: the "real user who is not you" exit criterion is non-negotiable.*

**Convergence.** One builder solving the same problem the same way three times, then mistaking their own habit for a platform requirement. *Mitigation: staff independently if possible; if solo, force variation and note when it feels forced.*

**Framework paralysis.** Losing four days comparing LangGraph, Pydantic AI, Strands, and the OpenAI Agents SDK. *Mitigation: timebox selection to two hours per agent. The point is to try three, not to pick the best one.*

**Cost surprise.** A non-terminating loop in Agent B. *Mitigation: hard spend cap per project before the first run.*

---

## What this buys you

At the end of week 4 you'll have three working agents, an empirically-derived SDK surface, a documented list of what not to build, and a decision on framework pluggability backed by evidence rather than preference.

More importantly, you'll have the origin story. Grab's platform is credible because it came from a support bot that hurt. An open-source project that opens with *"we built three agents, here is the friction log, here is what we extracted"* is far more persuasive than one that opens with an architecture diagram.
