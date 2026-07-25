# Phase 2 — Weeks 5–8: Extract the SDK, Template, and Bundle

**Status:** Planned
**Prerequisite:** Phase 1 complete — three agents in production, friction log, extraction report
**Next phase:** Weeks 9–12 — The eval loop, then ship

---

## The point of this phase

Phase 1 produced evidence. Phase 2 turns it into three artifacts and then tries to break them:

1. **`agent-kit`** — the glue SDK. Boring, thin, ten functions or fewer.
2. **The Copier template** — the production wrapper people generate and then own.
3. **The compose bundle** — the ten-minute quickstart that *is* the product.

The central mechanic of this phase is not construction. It is **falsification by regeneration**: you rebuild all three Phase 1 agents on top of the platform. If they don't get meaningfully smaller, the SDK isn't earning its place. If they get smaller but harder to follow, you've built a framework instead of a library.

Your three agents are no longer products. They are the test suite for the platform.

---

## Exit criteria

- [ ] All three agents rebuilt on the SDK, each measurably smaller (track LOC before/after)
- [ ] Agent C rebuilt with a **countable, small** number of escape hatches (see below)
- [ ] `agent-kit` has **no import of any agent framework** — not LangGraph, not Pydantic AI, nothing
- [ ] SDK public surface ≤ 10 functions
- [ ] `copier update` tested across at least two template versions on a live generated project
- [ ] Cold-start quickstart under **10 minutes**, timed on someone who has never seen the repo
- [ ] Every heavy dependency removed from the default compose file

---

## The SDK/template boundary

This is the highest-leverage decision in the project and it gets made in week 5. Get it wrong and either people fight your SDK forever, or your template ossifies and updates can't propagate.

The heuristic that actually works:

> **If I changed this and pushed it to 100 services without asking, would they be angry or relieved?**
> Relieved → SDK. Angry → template.

Applied:

| Goes in the SDK | Goes in the template |
|---|---|
| Trace format and instrumentation | Agent logic and graph structure |
| Config loading and secret resolution | Tools and prompts |
| Gateway endpoint/key resolution | Routes and API surface |
| Health probe and metrics conventions | Dockerfile |
| Structured logging with trace injection | CI pipeline definitions |
| MCP client bootstrap | Database schema and migrations |

The pattern: the SDK owns *how your agent talks to infrastructure*. The template owns *what your agent does*. The moment the SDK starts having opinions about how you write your reasoning loop, you have crossed the line. Grab was explicit that LLM-Kit is "intentionally not a new agent abstraction or DSL," and that discipline is most of why it survived two years of the ecosystem churning underneath it.

**The test for whether you've held the line:** can someone write an agent using a framework you have never heard of, and still use your SDK for config, tracing, and gateway access? If no, you built a framework.

---

## The ten functions

Your extraction report from week 4 defines this list. These are the likely candidates — validate each against the friction log rather than adopting them because they appear here:

```python
load_config()                    # pydantic-settings + secret interpolation
resolve_model_client()           # gateway base_url + key, per env
instrument(app)                  # one call: OTel across HTTP, LLM, MCP, tools
get_logger()                     # structured, trace/span IDs auto-injected
mount_health(app)                # liveness/readiness, standard shape
mcp_tools(*server_names)         # pull tool schemas from registry at runtime
```

That's six. If your report says eight, fine. If it says eighteen, go back to the friction log and ask which of those actually appeared in two or more agents — the rest are speculative.

**Deletion budget:** during week 6 you should be *removing* things from the SDK, not only adding. An SDK that only grows during the rebuild is an SDK that isn't being tested; it means you're bending the agents to fit rather than the reverse.

---

## Escape hatches

Every time a rebuilt agent has to bypass the SDK to do something, that's an escape hatch. Count them explicitly, per agent.

- **Zero escape hatches** — either your SDK is trivial, or you bent the agents to fit it. Suspicious.
- **Many escape hatches, scattered** — wrong abstraction. Stop and reconsider the boundary.
- **A few, in predictable places** — healthy. Document them as supported extension points.

Agent C is where this matters most. The long-running/scheduled shape is the one most frameworks handle worst, and if it needs escape hatches everywhere while A and B are clean, your abstraction is quietly shaped around the request-response case. That's a finding worth a week of rework now and a year of pain later.

---

## Schedule

**Week 5 — SDK v0 + rebuild Agent A.**
Write the SDK from the extraction report. No template yet. Rebuild Agent A on it, because A is simplest and gives the fastest signal on whether the boundary is right. Expect to rewrite the SDK once during this week.

**Week 6 — Rebuild Agents B and C.**
This is where the SDK gets beaten up, and the most important week of the phase. Rule: when the SDK doesn't fit an agent, the *default response is not to extend the SDK*. First ask whether that agent should just handle it in its own code. Bias hard toward the SDK staying small. Track escape hatches and LOC deltas as you go.

**Week 7 — Copier template + compose bundle.**
Variation points come from the divergence map, not from imagination. Generate a fresh project from the template and verify it actually runs end-to-end. Stand up the compose bundle: agent, gateway, Postgres/pgvector, OTel collector, a trace backend, one MCP server.

**Week 8 — The update path and the cold start.**
No new features. Two jobs, both of which are usually deferred and then never done:

1. **Test `copier update` for real.** Generate a project, make three realistic changes to the template, run the update against a project that has itself been modified. If the merge conflicts are brutal, your template has too much churn-prone surface and needs restructuring *now* — at 100 downstream repos it becomes unfixable.
2. **Cold-start test the quickstart.** Hand it to someone who has never seen it. Watch. Do not help. Record every point where they stall. Then fix those points, not the ones you assumed.

---

## The compose bundle is the product

Not documentation for the product. The product.

```
copier copy gh:you/agent-service my-agent
cd my-agent && docker compose up
```

Ten minutes later: a running agent, a gateway in front of it, traces flowing end-to-end across model and tool calls, pgvector behind it, and an MCP server it's pulling tools from. That's the README GIF and that's the entire pitch, because every individual component in it is already available elsewhere and the *assembly* is the thing nobody has done.

Which means the default compose file is a bounce-rate problem, and every heavy service in it costs you adopters:

- **Dex**, not Keycloak
- **Env vars + SOPS**, not Vault or OpenBao (document External Secrets Operator for the k8s path)
- **One** trace backend, not a choice of three
- Gateway behind a URL so it's swappable — LiteLLM as default, but Bifrost or Envoy AI Gateway should be a compose-file change, nothing more

That last point is architectural, not just convenient. Because everything speaks OpenAI-compatible HTTP and emits standard OTLP, you are never locked to any single upstream project. Say it loudly in the docs — it's what keeps you from being a wrapper that dies when its dependency does.

---

## Explicitly out of scope

Do not, in weeks 5–8:

- build the eval loop (Phase 3 — and it's your headline feature, so don't half-build it here)
- set up Backstage or any scaffolder UI
- build an MCP registry (consume an existing one; ContextForge or MCPJungle)
- publish, announce, or write a launch post
- support any agent shape you haven't personally built
- add a config flag to the SDK to unify a divergence

---

## Risks

**The SDK becomes a framework.** The slow, quiet failure. Symptom: it starts telling you how to structure your reasoning loop rather than how to reach infrastructure. *Mitigation: the "unknown framework" test, run at the end of each week, in writing.*

**Abstracting away real divergence.** Your three agents differed for good reasons. The temptation to unify them behind a config flag is strong and always wrong at this stage — divergence is a template variation point, not an SDK abstraction. Every flag you add to the SDK is a future bug and a future support thread. *Mitigation: flags in the SDK require written justification.*

**Deferring the update path.** `copier update` is the single reason to choose Copier over Cookiecutter, and it's worthless untested. Teams skip this because week 8 feels like a good time to add features. *Mitigation: it's an exit criterion, not a nice-to-have.*

**Building for imagined agent #4.** You have three data points. Build for three. Agent four will tell you what's missing, and it'll tell you something you would not have guessed. *Mitigation: the ten-function cap.*

**Scope creep into Phase 3.** The eval loop is the most interesting part of the whole project, which is exactly why it'll pull you in early. Building it before the SDK is stable means building it against a moving target. *Mitigation: nothing eval-related merges before week 9.*

---

## Repo hygiene to set up now

Publishing is Phase 3, but the plumbing should exist before there's anything to publish:

- **Apache 2.0**, not MIT — the patent grant matters to any corporate legal review, and corporate adopters are your target
- **Renovate or Dependabot on day one** — your real ongoing cost is tracking a half-dozen upstream projects that all release weekly
- Pin and lock everything; vendor carefully where the dependency sits in the credential path
- CI that runs the three rebuilt agents as integration tests against every SDK change

---

## What this buys you

At the end of week 8 you have a working platform, validated by the only test that matters — three real agents of genuinely different shapes running on it, each smaller than before, with a documented and small set of escape hatches.

You also have the numbers for the launch post: lines removed per agent, hours saved on the wrapper, and a measured cold-start time. Grab's "two weeks of wiring became about an hour" is compelling precisely because it's specific. Yours should be too, and it should be measured rather than estimated.
