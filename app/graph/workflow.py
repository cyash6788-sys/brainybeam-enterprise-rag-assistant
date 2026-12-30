import base64
import re
from functools import lru_cache

from fastapi import HTTPException
from langgraph.graph import END, StateGraph

from app.config import get_settings
from app.graph.nodes import (
    check_grounding,
    compare_documents,
    draft_report,
    generate_answer,
    grade_context,
    retrieve_context,
    rewrite_query,
    route_after_grade,
    route_by_intent,
    route_intent,
    sources_from_state,
    summarize_documents,
)
from app.graph.state import RagState, TaskType
from app.reporting import build_report_docx
from app.retrieval.models import AgentWorkflowResponse, AskResponse
from app.tracing import trace_span


def _assert_llm_configured() -> None:
    settings = get_settings()
    uses_openai_llm = (
        not settings.openai_base_url
        or "api.openai.com" in settings.openai_base_url.lower()
    )
    if uses_openai_llm and not settings.openai_api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY is missing. Add it to .env before asking questions.",
        )


def run_rag_workflow(
    question: str,
    top_k: int = 4,
    search_mode: str = "auto",
    access_filter=None,
    conversation_history: list[dict] | None = None,
    preloaded_matches=None,   # list[(Document, score)] already retrieved by qa.py
) -> AskResponse:
    _assert_llm_configured()
    settings = get_settings()

    with trace_span(
        name="rag_workflow",
        input_data={"question": question, "top_k": top_k},
        metadata={
            "operation": "rag_workflow",
            "top_k": top_k,
        },
    ) as span:
        initial_state: RagState = {
            "question": question,
            "active_question": question,
            "top_k": top_k,
            "search_mode": search_mode,
            "access_filter": access_filter,
            "conversation_history": conversation_history or [],
            "preloaded_matches": preloaded_matches,
            "attempts": 0,
            "results": [],
            "answer": "",
            "sources": [],
            "needs_rewrite": False,
            "grounded": False,
            "workflow_steps": ["started LangGraph RAG workflow"],
            "task_type": "qa",
            "selected_sources": [],
            "max_steps": settings.agent_max_steps,
            "step_count": 0,
            "report_title": None,
            "structured_output": None,
        }

        final_state = get_rag_graph().invoke(initial_state)
        response = AskResponse(
            answer=final_state["answer"],
            sources=sources_from_state(final_state),
            rewritten_question=(
                final_state["active_question"]
                if final_state["active_question"] != final_state["question"]
                else None
            ),
            grounded=final_state["grounded"],
            workflow_steps=final_state["workflow_steps"],
        )

        span["output"] = {
            "answer_length": len(response.answer),
            "sources_count": len(response.sources),
            "grounded": response.grounded,
            "workflow_steps": len(response.workflow_steps),
        }

        return response


def run_agent_workflow(
    task_type: TaskType,
    selected_sources: list[str],
    question: str = "",
    report_title: str | None = None,
    access_filter=None,
    export_docx: bool = False,
    max_steps: int | None = None,
    preloaded_matches=None,
) -> AgentWorkflowResponse:
    """Execute bounded agent workflows (qa | summarize | compare | draft_report)."""
    _assert_llm_configured()
    settings = get_settings()
    resolved_max_steps = max_steps if max_steps is not None else settings.agent_max_steps

    with trace_span(
        name=f"agent_workflow_{task_type}",
        input_data={
            "task_type": task_type,
            "selected_sources": selected_sources,
            "question": question,
        },
        metadata={"operation": f"agent_{task_type}"},
    ) as span:
        initial_state: RagState = {
            "question": question,
            "active_question": question,
            "top_k": 4,
            "search_mode": "auto",
            "access_filter": access_filter,
            "conversation_history": [],
            "preloaded_matches": preloaded_matches,
            "attempts": 0,
            "results": [],
            "answer": "",
            "sources": [],
            "needs_rewrite": False,
            "grounded": False,
            "workflow_steps": [f"started bounded agent workflow ({task_type})"],
            "task_type": task_type,
            "selected_sources": list(selected_sources),
            "max_steps": resolved_max_steps,
            "step_count": 0,
            "report_title": report_title,
            "structured_output": None,
        }

        final_state = get_rag_graph().invoke(initial_state)
        citations = sources_from_state(final_state)

        docx_b64: str | None = None
        docx_filename: str | None = None
        if export_docx and task_type == "draft_report":
            effective_title = report_title or "Enterprise Knowledge Synthesis Report"
            docx_bytes = build_report_docx(
                title=effective_title,
                markdown_text=final_state["answer"],
                citations=final_state["sources"],
            )
            docx_b64 = base64.b64encode(docx_bytes).decode("ascii")
            slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", effective_title).strip("_") or "report"
            docx_filename = f"{slug.lower()}.docx"

        response = AgentWorkflowResponse(
            task_type=task_type,
            answer=final_state["answer"],
            citations=citations,
            sources=citations,
            grounded=final_state["grounded"],
            workflow_steps=final_state["workflow_steps"],
            structured_output=final_state.get("structured_output"),
            docx_base64=docx_b64,
            docx_filename=docx_filename,
        )

        span["output"] = {
            "task_type": task_type,
            "answer_length": len(response.answer),
            "citations_count": len(response.citations),
            "grounded": response.grounded,
            "workflow_steps": len(response.workflow_steps),
        }
        return response


@lru_cache
def get_rag_graph():
    graph = StateGraph(RagState)

    graph.add_node("route_intent", route_intent)
    graph.add_node("retrieve", retrieve_context)
    graph.add_node("grade", grade_context)
    graph.add_node("rewrite", rewrite_query)
    graph.add_node("generate", generate_answer)
    graph.add_node("summarize_documents", summarize_documents)
    graph.add_node("compare_documents", compare_documents)
    graph.add_node("draft_report", draft_report)
    graph.add_node("grounding_check", check_grounding)

    graph.set_entry_point("route_intent")
    graph.add_conditional_edges(
        "route_intent",
        route_by_intent,
        {
            "qa": "retrieve",
            "summarize": "summarize_documents",
            "compare": "compare_documents",
            "draft_report": "draft_report",
        },
    )
    graph.add_edge("retrieve", "grade")
    graph.add_conditional_edges(
        "grade",
        route_after_grade,
        {
            "rewrite": "rewrite",
            "generate": "generate",
        },
    )
    graph.add_edge("rewrite", "retrieve")
    graph.add_edge("generate", "grounding_check")
    graph.add_edge("summarize_documents", "grounding_check")
    graph.add_edge("compare_documents", "grounding_check")
    graph.add_edge("draft_report", "grounding_check")
    graph.add_edge("grounding_check", END)

    return graph.compile()
