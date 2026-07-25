# spidey-agent-a

Phase 1, Agent A of the Spidey agent-platform exercise: a RAG support bot.

- **Framework:** LangGraph
- **Shape:** retrieval-heavy, synchronous chat
- **Tracing:** deliberately none — see [`FRICTION.md`](./FRICTION.md)

Indexes the docs in `docs_corpus/` (a snapshot of the [Spidey](https://github.com/SiamRahman29/Spidey)
project's planning docs) into a local Chroma collection, and answers
questions about them when mentioned in a Slack channel.

## Setup

```
uv sync
cp .env.example .env   # fill in ANTHROPIC_API_KEY, SLACK_BOT_TOKEN, SLACK_APP_TOKEN
uv run spidey-agent-a index   # builds ./chroma_data from docs_corpus/
uv run spidey-agent-a serve   # starts the Slack bot (Socket Mode)
```

## Notes

- Embeddings use chromadb's bundled default (local ONNX MiniLM) — no
  embedding provider/API key needed. First run downloads a ~79MB model.
- `docs_corpus/` is a manual snapshot, not a live pointer to the Spidey repo.
  Re-run the copy + `index` command to refresh it. This is a known rough edge,
  logged in FRICTION.md rather than solved — Phase 1 is about collecting this
  kind of friction, not eliminating it early.
- This repo intentionally shares no code with `spidey-agent-b` or
  `spidey-agent-c`. See the Spidey repo's `docs/phase-1-weeks-1-4.md` for why.
