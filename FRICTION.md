# Friction log — spidey-agent-a

Format: `| date | agent | category | what happened | min lost | copied from |`

Categories: auth, secrets, config, tracing, eval, tool-schema, deploy, model-switching, retrieval, cost, state, other.

| date | agent | category | what happened | min lost | copied from |
|------|-------|----------|---------------|----------|-------------|
| 2026-07-26 | A | retrieval | chromadb's default embedding function silently downloads a ~79MB ONNX model on first use, with a raw tqdm progress bar and no way to pre-warm without just triggering it once. In a real deploy (Railway) this means the first index build or first query after a cold start eats an unpredictable amount of time. | 15 | — |
| 2026-07-26 | A | config | `docs_corpus/` is a manual copy-paste snapshot of the Spidey repo's docs, not a live reference. No mechanism decided yet for keeping it in sync — re-running `cp` by hand is the whole process right now. | 10 | — |
