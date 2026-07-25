"""Retrieval-augmented QA graph: retrieve -> generate. Two nodes, no tracing.

Deliberately the simplest possible LangGraph shape. This agent's job in
Phase 1 is to surface what a support bot needs, not to demonstrate LangGraph's
full feature set.
"""

from __future__ import annotations

from typing import TypedDict

from langchain_anthropic import ChatAnthropic
from langgraph.graph import END, StateGraph

from spidey_agent_a.indexer import get_collection

TOP_K = 5

SYSTEM_PROMPT = """You are a support bot answering questions about the Spidey \
agent platform project, grounded only in the provided context snippets. \
If the context does not contain the answer, say you don't know rather than \
guessing. Cite the source file(s) you used at the end of your answer."""


class QAState(TypedDict):
    question: str
    contexts: list[dict]
    answer: str


def _retrieve(state: QAState, *, persist_dir: str) -> QAState:
    collection = get_collection(persist_dir)
    result = collection.query(query_texts=[state["question"]], n_results=TOP_K)
    docs = result["documents"][0] if result["documents"] else []
    metas = result["metadatas"][0] if result["metadatas"] else []
    contexts = [{"text": d, "source": m.get("source", "unknown")} for d, m in zip(docs, metas)]
    return {**state, "contexts": contexts}


def _generate(state: QAState, *, llm: ChatAnthropic) -> QAState:
    context_block = "\n\n".join(
        f"[{c['source']}]\n{c['text']}" for c in state["contexts"]
    )
    messages = [
        ("system", SYSTEM_PROMPT),
        ("human", f"Context:\n{context_block}\n\nQuestion: {state['question']}"),
    ]
    response = llm.invoke(messages)
    return {**state, "answer": response.content}


def build_graph(*, anthropic_api_key: str, anthropic_model: str, persist_dir: str):
    llm = ChatAnthropic(model=anthropic_model, api_key=anthropic_api_key, temperature=0)

    graph = StateGraph(QAState)
    graph.add_node("retrieve", lambda s: _retrieve(s, persist_dir=persist_dir))
    graph.add_node("generate", lambda s: _generate(s, llm=llm))
    graph.set_entry_point("retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)

    return graph.compile()


def answer_question(compiled_graph, question: str) -> QAState:
    return compiled_graph.invoke({"question": question, "contexts": [], "answer": ""})
