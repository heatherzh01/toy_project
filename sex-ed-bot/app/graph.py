from __future__ import annotations

from typing import Awaitable, Callable
from langgraph.graph import StateGraph, END

from app.state import GlobalState
from app.nodes.ingress import ingress
from app.nodes.model_router import model_router
from app.nodes.short_term_memory import short_term_memory
from app.nodes.retrieval import retrieval
from app.nodes.safety import safety
from app.nodes.response import response
from app.nodes.egress import egress


NodeFn = Callable[[GlobalState], Awaitable[GlobalState]]


def build_graph():
    graph: StateGraph[GlobalState] = StateGraph(GlobalState)
    graph.add_node("ingress", ingress)  # type: ignore[arg-type]
    graph.add_node("model_router", model_router)
    graph.add_node("short_term_memory", short_term_memory)
    graph.add_node("retrieval", retrieval)
    graph.add_node("safety", safety)
    graph.add_node("response", response)
    graph.add_node("egress", egress)

    graph.set_entry_point("ingress")
    graph.add_edge("ingress", "model_router")
    graph.add_edge("model_router", "short_term_memory")
    graph.add_edge("short_term_memory", "retrieval")
    graph.add_edge("retrieval", "safety")
    graph.add_edge("safety", "response")
    graph.add_edge("response", "egress")
    graph.add_edge("egress", END)
    return graph.compile()
