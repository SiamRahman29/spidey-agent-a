"""Slack bot: answers @mentions in threads using the QA graph.

Socket Mode is used so this can run anywhere (Railway worker, laptop) without
exposing an inbound HTTP endpoint. No tracing here, per Phase 1 rules for
Agent A -- if something goes wrong the only signal is Slack thread contents
and stdout logs. That absence is the point.
"""

from __future__ import annotations

import logging

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from spidey_agent_a.config import load_config
from spidey_agent_a.graph import answer_question, build_graph

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("spidey_agent_a")


def main() -> None:
    config = load_config()
    app = App(token=config.slack_bot_token)
    compiled_graph = build_graph(
        anthropic_api_key=config.anthropic_api_key,
        anthropic_model=config.anthropic_model,
        persist_dir=config.chroma_persist_dir,
    )

    @app.event("app_mention")
    def handle_mention(event, say):
        question = _strip_mention(event.get("text", ""))
        if not question:
            return
        thread_ts = event.get("thread_ts", event["ts"])
        try:
            result = answer_question(compiled_graph, question)
            say(text=result["answer"], thread_ts=thread_ts)
        except Exception:
            logger.exception("failed to answer question: %s", question)
            say(text="Something went wrong answering that -- check the logs.", thread_ts=thread_ts)

    logger.info("starting spidey-agent-a in Socket Mode")
    SocketModeHandler(app, config.slack_app_token).start()


def _strip_mention(text: str) -> str:
    # Slack mention format: "<@U123ABC> actual question"
    parts = text.split(">", 1)
    return parts[1].strip() if len(parts) == 2 else text.strip()


if __name__ == "__main__":
    main()
