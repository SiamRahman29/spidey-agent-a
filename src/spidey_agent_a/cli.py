"""Two commands: `index` to build the Chroma collection, `serve` to run the bot."""

from __future__ import annotations

import sys

from spidey_agent_a.config import load_config
from spidey_agent_a.indexer import build_index


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in {"index", "serve"}:
        print("usage: spidey-agent-a [index|serve]", file=sys.stderr)
        sys.exit(1)

    command = sys.argv[1]
    config = load_config()

    if command == "index":
        count = build_index(config.docs_path, config.chroma_persist_dir)
        print(f"indexed {count} chunks from {config.docs_path} into {config.chroma_persist_dir}")
    elif command == "serve":
        from spidey_agent_a.slack_bot import main as serve_main

        serve_main()


if __name__ == "__main__":
    main()
