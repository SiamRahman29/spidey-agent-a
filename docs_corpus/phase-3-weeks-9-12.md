# Phase 3 — Weeks 9–12: The Eval Loop, Then Ship

**Status:** Planned
**Prerequisite:** Phase 2 complete — SDK, template, and compose bundle validated by rebuilding all three agents
**Next phase:** Maintenance, and whatever agent #4 from a stranger teaches you

---

## The point of this phase

Two jobs, in strict order.

**First, build the thing that differentiates you.** Everyone has tracing. Everyone has a `run_eval()` function. Almost nobody has a clean, working path from *a failing production trace* to *a golden test case* to *a CI gate that blocks the prompt change*. That loop is your headline feature, and Grab's own framing supports it — they name "vibe check is not an evaluation strategy" as a founding pain and say the eval endpoint is "the thing we most wished the support bot had."

**Second, ship it.** Publicly, with numbers, with an honest scope, and with the capacity to support it.

The order matters. Launching a distribution whose distinguishing feature is half-built means your first hundred visitors evaluate you on the parts that are commodity.

---

## Exit criteria

- [ ] Golden dataset per agent, **seeded from real production failures**, not synthetic cases
- [ ] Trace → test case capture is a **single command**
- [ ] CI gate demonstrated blocking a real prompt regression, and passing a real improvement
- [ ] Judge-vs-human agreement **measured and published**, whatever the number turns out to be
- [ ] Gate flake rate under 2% across 20 consecutive runs on an unchanged codebase
- [ ] Held-out eval set that never appears in prompt-tuning iterations
- [ ] Docs: quickstart, concepts, and an explicit **"who this is wrong for"**
- [ ] Scope document written **before** launch
- [ ] Launched, with two clear weeks of maintainer availability behind it

---

## The loop

Six steps. You are building steps 2 and 5; the rest you adopt.

1. **Production trace shows a bad answer** — already done in Phase 2, OTLP flowing to your trace backend
2. **Capture: trace → test case** — one command, dropping a case into the dataset ← *you build this*
3. **Dataset** — Langfuse datasets, Opik, or plain YAML in-repo
4. **Evaluators run** — promptfoo, DeepEval, or Inspect AI
5. **CI gate** — blocks the merge on a real regression, doesn't flap ← *you build this*
6. **Baseline versioned alongside the prompt** — so "better" is measurable rather than asserted

Step 2 is the under-solved one, and it is under-solved for a structural reason: it requires your trace format and your dataset format to agree. A pile of separately-chosen tools can't guarantee that. **A distribution can.** This is the clearest single argument for why your project should exist at all, and it deserves to be the first thing in the README after the GIF.

The same discipline as the previous phases applies: do not build an eval framework. Build the wiring between an eval framework and your trace layer.

---

## Evaluator tiers

Run cheap things always, expensive things selectively.

| Tier | Examples | When |
|---|---|---|
| **Deterministic** | schema validity, tool-call correctness (right tool, right args), latency, cost per run, termination | Every commit |
| **Reference-based** | ROUGE, BLEU, embedding similarity | Every commit |
| **LLM-as-judge** | groundedness, helpfulness, safety | Subset per commit, full set nightly |
| **Trajectory** | did it take a sensible path, not just reach a sensible answer | Nightly |

Note that ROUGE and BLEU are weak signals for agent output — they're in Grab's template and worth shipping because they're cheap and familiar, but do not let them carry the gate. Tool-call correctness and trajectory quality will tell you far more about an agent regression than n-gram overlap will.

Your three agents give you three genuinely different eval shapes, which is the second dividend from Phase 1's insistence on different agent shapes:

- **Agent A (RAG):** groundedness, citation accuracy, retrieval recall@k
- **Agent B (tools/writes):** correct tool selection, correct arguments, asked for approval when it should have, avoided the destructive path
- **Agent C (long-running):** trajectory quality, cost per run, did it terminate at all

If your eval design only fits Agent A, you've built a RAG eval harness and mislabelled it.

---

## Validating the judge

An LLM judge you haven't validated is a random number generator with good manners.

Hand-label 50–100 cases. Measure agreement between your judge and those labels. Publish the number. If agreement is poor, either fix the rubric or stop gating on that judge — but do not ship a gate whose reliability you've never measured, because the whole value proposition of this phase is that people can trust the gate.

This step gets skipped almost universally. Doing it, and being public about the result, is a credibility differentiator that costs you two days.

---

## Making the gate not flap

Agents are non-deterministic. A naive "score must not decrease" gate flaps within a week, gets disabled within two, and leaves you with *false confidence* — strictly worse than having no gate at all.

What it takes:

- **Run N times, compare distributions, not point estimates.** N=5 minimum for judge-based evaluators.
- **Gate on statistically meaningful deltas.** A 2% drop on 30 cases is noise.
- **Separate blocking from reporting evaluators.** Deterministic checks block. Judges report, and only block on large moves.
- **Track per-case flakiness and quarantine.** A case that fails 40% of the time on unchanged code is a broken case, not a signal.
- **Pin the judge model version.** Otherwise a provider-side model update silently reshapes your baseline.

That last one is a nasty failure mode and a good argument for routing judges through your own gateway, where the model is pinned centrally.

---

## Held-out set

Standard ML hygiene that LLM eval work routinely skips: keep a portion of cases that never inform prompt iteration. Otherwise you tune prompts until they pass the eval, which is not the same as tuning them until they work, and you will not be able to tell the difference from the inside.

---

## Schedule

**Week 9 — Eval primitives and datasets.**
Wire the trace → case capture command. Seed golden sets for all three agents from real Phase 1 and Phase 2 failures. Split held-out. Get `make eval` working locally.

**Week 10 — CI gate and judge validation.**
Build the gate. Hand-label and measure judge agreement. Run the gate 20 times on unchanged code and drive flake rate down. Demonstrate it catching a deliberately introduced regression.

**Week 11 — Docs and launch prep. Feature freeze.**
No new capability merges this week. Write concept docs, the scope document, CONTRIBUTING, and issue templates. Assemble the launch numbers. Record the GIF.

**Week 12 — Launch Tuesday, triage the rest of the week.**
Launching mid-week early gives you four working days of response time before the weekend. Do nothing else that week.

---

## The launch

**Positioning.** "An opinionated, batteries-included distribution for running agents on Kubernetes." Not "an agent framework" — that phrase puts you in a graveyard of a hundred competitors and describes the one thing you deliberately didn't build.

**Lead with the numbers, not the architecture.** You have them, and they're specific:

- lines removed per agent when rebuilt on the platform
- wrapper hours vs. agent-logic hours from the Phase 1 time ledger
- measured cold-start time to a running, traced, evaluated agent
- judge-vs-human agreement

Grab's "two weeks became about an hour" lands because it's concrete. Yours should be measured rather than estimated, and you should say which of the three agents each number came from.

**Publish the friction log and the "didn't need it" list.** Both are trust signals, and the second is rarer and more persuasive. A project that can articulate what it deliberately declined to build reads as engineering; one that lists only features reads as marketing.

**Write the scope document before launch, not after.** It should state plainly what you will and won't accept. This is not bureaucracy — it lets you decline feature requests by citing a policy rather than by relitigating the project's identity in a GitHub thread every week. Without it, your roadmap belongs to whoever files the most issues.

**Include an honest "who this is wrong for."** Anyone with an existing internal platform. Anyone who needs one specific cloud's managed everything. Anyone running a single agent who doesn't need a distribution. Saying this costs you nothing — those people were going to bounce anyway — and it buys real credibility with the people who stay.

---

## Risks

**Eval theater.** Metrics that improve while users are no happier. *The check: did your golden cases come from real production failures? If they're synthetic, you are measuring your imagination.* This is the single most common failure in this space.

**The flapping gate.** Ships, flaps, gets disabled, leaves false confidence behind. *Mitigation: the 2% flake-rate exit criterion is not negotiable — a gate that isn't trusted is worse than no gate.*

**The unvalidated judge.** *Mitigation: the agreement number is an exit criterion, and you publish it even if it's mediocre.*

**Launching without support capacity.** An abandoned platform project is worse than an unlaunched one, both for users and for your ability to launch anything else later. *Mitigation: don't launch before a vacation, a deadline, or a quarter boundary. Two clear weeks or it waits.*

**Week 11 feature creep.** "Just one more thing before launch" is how launches slip a month. *Mitigation: freeze means freeze; anything discovered in week 11 goes in the post-launch milestone.*

**The first external agent breaks your abstraction.** This is not a risk, it's a certainty, and it's the entire reason to launch. Agent #4 will be a shape you didn't imagine. *Mitigation: have a stated policy of not adding config flags in the first month. Collect the mismatches, look for the pattern, then decide once — the same discipline as Phase 1, applied to strangers' agents instead of your own.*

**Overfitting to the golden set.** *Mitigation: the held-out set, and never looking at it during iteration.*

---

## What this buys you

A distribution whose distinguishing feature actually works, launched with measured numbers rather than claims, and a scope document that lets you say no.

And the thing that's hardest to manufacture later: a credible origin story. Three agents, a friction log, an extraction, and a working loop from production failure to blocked merge. That narrative is why anyone believes the architecture — Grab's platform is persuasive for precisely the same reason, and it's the one asset a competitor can't fork.
