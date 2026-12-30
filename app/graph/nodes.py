from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import get_settings
from app.graph.state import RagState
from app.reporting import parse_markdown_sections
from app.retrieval.models import SearchResult, Source
from app.retrieval.qa import _source_from_metadata, resolve_search_mode, search_knowledge_base
from app.retrieval.vector_store import fetch_chunks_by_sources

MIN_RELEVANCE_SCORE = 0.25
VALID_TASK_TYPES = {"qa", "summarize", "compare", "draft_report"}


def route_intent(state: RagState) -> RagState:
    """Validate task_type, initialize step_count=0, enforce AGENT_MAX_STEPS."""
    settings = get_settings()
    task_type = state.get("task_type") or "qa"
    if task_type not in VALID_TASK_TYPES:
        raise ValueError(
            f"Unsupported task_type '{task_type}'. Must be one of {sorted(VALID_TASK_TYPES)}."
        )

    requested_max = state.get("max_steps")
    if requested_max is not None:
        max_steps = max(1, min(int(requested_max), int(settings.agent_max_steps)))
    else:
        max_steps = max(1, int(settings.agent_max_steps))

    return {
        **state,
        "task_type": task_type,
        "step_count": 0,
        "max_steps": max_steps,
        "selected_sources": list(state.get("selected_sources") or []),
        "workflow_steps": [
            *state.get("workflow_steps", []),
            f"routed intent: task_type={task_type} (max_steps={max_steps})",
        ],
    }


def route_by_intent(state: RagState) -> str:
    """Conditional edge selector after route_intent."""
    task_type = state.get("task_type") or "qa"
    if task_type not in VALID_TASK_TYPES:
        raise ValueError(f"Unsupported task_type '{task_type}'.")
    return task_type


def retrieve_context(state: RagState) -> RagState:
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    step_count = min(int(state.get("step_count", 0)) + 1, max_steps)

    search_mode = state.get("search_mode", "auto")
    resolved_mode, router_reason = resolve_search_mode(state["active_question"], search_mode)

    # Use pre-loaded matches from qa.py on the first pass (avoids double retrieval).
    # On rewrite attempts (attempts > 0) the question changed, so re-retrieve.
    preloaded = state.get("preloaded_matches") if state.get("attempts", 0) == 0 else None

    search_response = search_knowledge_base(
        state["active_question"],
        top_k=state["top_k"],
        search_mode=resolved_mode,
        access_filter=state.get("access_filter"),
        preloaded_matches=preloaded,
    )

    reranker_note = (
        f"reranked via {settings.reranker_backend}"
        if resolved_mode == "hybrid" and settings.reranker_backend != "none"
        else "no reranking"
    )

    return {
        **state,
        "step_count": step_count,
        "results": search_response.results,
        "workflow_steps": [
            *state["workflow_steps"],
            f"router: {router_reason}",
            f"retrieved {len(search_response.results)} chunks via {resolved_mode} + {reranker_note}",
        ],
    }


def grade_context(state: RagState) -> RagState:
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    step_count = int(state.get("step_count", 0))
    best_score = _best_score(state["results"])
    # Rewrite -> retrieve -> generate takes 3 additional steps; keep strictly bounded.
    has_budget = (step_count + 3) <= max_steps
    needs_rewrite = best_score < MIN_RELEVANCE_SCORE and state["attempts"] == 0 and has_budget

    return {
        **state,
        "needs_rewrite": needs_rewrite,
        "workflow_steps": [
            *state["workflow_steps"],
            f"graded retrieval best_score={best_score:.3f}",
        ],
    }


def rewrite_query(state: RagState) -> RagState:
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    step_count = int(state.get("step_count", 0))
    if step_count >= max_steps:
        return {
            **state,
            "needs_rewrite": False,
            "workflow_steps": [
                *state["workflow_steps"],
                f"skipped query rewrite: step budget reached ({step_count}/{max_steps})",
            ],
        }

    llm = _chat_model()

    history = state.get("conversation_history", [])
    history_block = _format_history(history)

    system_prompt = (
        "You are a query rewriter for an enterprise document search system.\n"
        "Rewrite the user's question into a self-contained search query that can be "
        "understood without any conversation context.\n"
        "Resolve pronouns and references like 'it', 'that', 'what about X' using the "
        "conversation history below.\n"
        "Return only the rewritten query, nothing else."
    )
    if history_block:
        system_prompt += f"\n\nConversation so far:\n{history_block}"

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=state["question"]),
    ])

    rewritten = str(response.content).strip() or state["question"]
    return {
        **state,
        "active_question": rewritten,
        "attempts": state["attempts"] + 1,
        "step_count": min(step_count + 1, max_steps),
        "workflow_steps": [
            *state["workflow_steps"],
            f"rewrote query: '{rewritten}' (model={settings.openai_chat_model})",
        ],
    }


def generate_answer(state: RagState) -> RagState:
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    step_count = min(int(state.get("step_count", 0)) + 1, max_steps)

    if not state["results"]:
        return {
            **state,
            "step_count": step_count,
            "answer": "I do not know because no relevant context was found.",
            "sources": [],
            "workflow_steps": [
                *state["workflow_steps"],
                "skipped generation because no context was found",
            ],
        }

    context = _format_context(state["results"])
    history = state.get("conversation_history", [])
    history_block = _format_history(history)

    system_content = (
        "You are an internal company knowledge assistant.\n"
        "Answer only from the provided context. If the context does not contain the "
        "answer, say you do not know.\n"
        "Include concise citations using the source names from the context.\n"
        "When a conversation history is provided, maintain continuity — refer back "
        "to prior answers when relevant, but never invent facts not in the context."
    )
    if history_block:
        system_content += f"\n\nConversation history:\n{history_block}"

    llm = _chat_model()
    response = llm.invoke(
        [
            SystemMessage(content=system_content),
            HumanMessage(
                content=f"Question: {state['active_question']}\n\nContext:\n{context}"
            ),
        ]
    )

    return {
        **state,
        "step_count": step_count,
        "answer": str(response.content),
        "sources": _answer_sources(str(response.content), state["results"]),
        "workflow_steps": [
            *state["workflow_steps"],
            "generated answer from retrieved context",
        ],
    }


def summarize_documents(state: RagState) -> RagState:
    """Summarize selected documents with an Executive Summary and cited Key Bullet Points."""
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    current_steps = int(state.get("step_count", 0))
    selected = list(state.get("selected_sources") or [])

    if current_steps >= max_steps:
        return {
            **state,
            "answer": "Stopped before summarization because step budget was reached.",
            "sources": [],
            "structured_output": {"task_type": "summarize", "sources": selected, "summary": ""},
            "workflow_steps": [
                *state["workflow_steps"],
                f"summarize_documents stopped: step budget reached ({current_steps}/{max_steps})",
            ],
        }

    step_count = current_steps + 1
    results = _load_scoped_results(state, limit_per_source=10)
    if not results:
        return {
            **state,
            "step_count": step_count,
            "results": [],
            "answer": "I do not know because no accessible content was found for the selected documents.",
            "sources": [],
            "structured_output": {"task_type": "summarize", "sources": selected, "summary": ""},
            "workflow_steps": [
                *state["workflow_steps"],
                "summarize_documents skipped: no accessible context",
            ],
        }

    focus = (state.get("active_question") or state.get("question") or "").strip()
    focus_clause = f"\nFocus area: {focus}\n" if focus else "\n"
    context = _format_context(results)

    system_content = (
        "You are an enterprise document summarization assistant.\n"
        "Summarize ONLY the provided context. Never invent facts outside the context.\n"
        "Structure your response in Markdown with:\n"
        "## Executive Summary\n"
        "A concise synthesis of the selected document(s).\n\n"
        "## Key Bullet Points\n"
        "- Clear factual bullet points with inline citations like [source, p.X] "
        "(or [source] when no page number is provided)."
    )
    llm = _chat_model()
    response = llm.invoke(
        [
            SystemMessage(content=system_content),
            HumanMessage(
                content=(
                    f"Selected documents: {', '.join(selected) or 'all accessible'}"
                    f"{focus_clause}\nContext:\n{context}"
                )
            ),
        ]
    )
    answer_text = str(response.content)
    sources = _answer_sources(answer_text, results)
    structured = {
        "task_type": "summarize",
        "sources": selected,
        "focus": focus or None,
        "sections": parse_markdown_sections(answer_text),
        "markdown": answer_text,
    }

    return {
        **state,
        "step_count": step_count,
        "results": results,
        "answer": answer_text,
        "sources": sources,
        "structured_output": structured,
        "workflow_steps": [
            *state["workflow_steps"],
            f"summarized {len({r.source.source for r in results})} document(s) ({len(results)} chunks)",
        ],
    }


def compare_documents(state: RagState) -> RagState:
    """Compare >= 2 selected documents side-by-side with per-claim citations."""
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    current_steps = int(state.get("step_count", 0))
    selected = list(state.get("selected_sources") or [])

    if len(selected) < 2:
        raise ValueError("compare_documents requires at least 2 selected documents.")

    if current_steps >= max_steps:
        return {
            **state,
            "answer": "Stopped before comparison because step budget was reached.",
            "sources": [],
            "structured_output": {"task_type": "compare", "sources": selected, "comparison": ""},
            "workflow_steps": [
                *state["workflow_steps"],
                f"compare_documents stopped: step budget reached ({current_steps}/{max_steps})",
            ],
        }

    step_count = current_steps + 1
    results = _load_scoped_results(state, limit_per_source=8)
    found_sources = {r.source.source for r in results}

    if len(found_sources) < 2:
        missing = [s for s in selected if s not in found_sources]
        return {
            **state,
            "step_count": step_count,
            "results": results,
            "answer": (
                "I do not know because fewer than two selected documents had accessible content "
                f"(missing or inaccessible: {', '.join(missing) or 'unknown'})."
            ),
            "sources": [],
            "structured_output": {
                "task_type": "compare",
                "sources": selected,
                "missing_sources": missing,
            },
            "workflow_steps": [
                *state["workflow_steps"],
                f"compare_documents skipped: accessible sources={sorted(found_sources)}",
            ],
        }

    aspect = (state.get("active_question") or state.get("question") or "").strip()
    aspect_clause = f"\nComparison aspect: {aspect}\n" if aspect else "\n"
    grouped_context = _format_grouped_context(selected, results)

    system_content = (
        "You are an enterprise policy comparison analyst.\n"
        "Compare ONLY the provided document excerpts. Never fabricate claims.\n"
        "Produce a structured Side-by-Side Comparison in Markdown containing:\n"
        "1. A Markdown comparison table summarizing key dimensions across the documents, "
        "including a Classification column (Similarity | Difference | Potential Policy Conflict).\n"
        "2. Explicit subsections for **Similarities**, **Differences**, and **Potential Policy Conflicts**.\n"
        "Include inline citations like [source, p.X] (or [source] if no page number) for every claim."
    )
    llm = _chat_model()
    response = llm.invoke(
        [
            SystemMessage(content=system_content),
            HumanMessage(
                content=(
                    f"Documents to compare: {', '.join(selected)}"
                    f"{aspect_clause}\nAligned Document Excerpts:\n{grouped_context}"
                )
            ),
        ]
    )
    answer_text = str(response.content)
    sources = _answer_sources(answer_text, results)
    structured = {
        "task_type": "compare",
        "sources": selected,
        "aspect": aspect or None,
        "sections": parse_markdown_sections(answer_text),
        "markdown": answer_text,
    }

    return {
        **state,
        "step_count": step_count,
        "results": results,
        "answer": answer_text,
        "sources": sources,
        "structured_output": structured,
        "workflow_steps": [
            *state["workflow_steps"],
            f"compared {len(found_sources)} document(s) ({len(results)} chunks)",
        ],
    }


def draft_report(state: RagState) -> RagState:
    """Synthesize selected sources into a structured report ready for Markdown and .docx export."""
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    current_steps = int(state.get("step_count", 0))
    selected = list(state.get("selected_sources") or [])
    title = (state.get("report_title") or "Enterprise Knowledge Synthesis Report").strip()

    if current_steps >= max_steps:
        return {
            **state,
            "answer": "Stopped before drafting report because step budget was reached.",
            "sources": [],
            "structured_output": {"task_type": "draft_report", "title": title, "sections": []},
            "workflow_steps": [
                *state["workflow_steps"],
                f"draft_report stopped: step budget reached ({current_steps}/{max_steps})",
            ],
        }

    step_count = current_steps + 1
    results = _load_scoped_results(state, limit_per_source=8)
    if not results:
        return {
            **state,
            "step_count": step_count,
            "results": [],
            "answer": "I do not know because no accessible content was found for the selected documents.",
            "sources": [],
            "structured_output": {"task_type": "draft_report", "title": title, "sections": []},
            "workflow_steps": [
                *state["workflow_steps"],
                "draft_report skipped: no accessible context",
            ],
        }

    instructions = (state.get("active_question") or state.get("question") or "").strip()
    inst_clause = f"\nReport instructions: {instructions}\n" if instructions else "\n"
    grouped_context = _format_grouped_context(selected, results) if selected else _format_context(results)

    system_content = (
        "You are an enterprise executive report writer.\n"
        "Synthesize ONLY the provided evidence. Never invent facts not in the context.\n"
        "Output a structured Markdown report with these exact headings:\n"
        f"# {title}\n\n"
        "## Executive Summary\n\n"
        "## Key Findings\n\n"
        "## Comparison / Analysis\n\n"
        "## Traceable Citations\n\n"
        "Include inline [source, p.X] citations (or [source] if no page number) on every factual statement, "
        "and list all cited source documents under Traceable Citations."
    )
    llm = _chat_model()
    response = llm.invoke(
        [
            SystemMessage(content=system_content),
            HumanMessage(
                content=(
                    f"Report title: {title}\n"
                    f"Selected documents: {', '.join(selected) or 'all accessible'}"
                    f"{inst_clause}\nContext:\n{grouped_context}"
                )
            ),
        ]
    )
    answer_text = str(response.content)
    sources = _answer_sources(answer_text, results)
    structured = {
        "task_type": "draft_report",
        "title": title,
        "sources": selected,
        "sections": parse_markdown_sections(answer_text),
        "citations": sources,
        "markdown": answer_text,
    }

    return {
        **state,
        "step_count": step_count,
        "results": results,
        "answer": answer_text,
        "sources": sources,
        "structured_output": structured,
        "workflow_steps": [
            *state["workflow_steps"],
            f"drafted report '{title}' ({len(results)} chunks)",
        ],
    }


def check_grounding(state: RagState) -> RagState:
    answer = state["answer"].lower()
    source_names = {
        str(source.get("source", "")).lower()
        for source in state["sources"]
        if source.get("source")
    }

    cites_source = any(source_name in answer for source_name in source_names)
    says_unknown = "do not know" in answer or "don't know" in answer
    grounded = bool(state["results"]) and (cites_source or says_unknown)

    return {
        **state,
        "grounded": grounded,
        "workflow_steps": [
            *state["workflow_steps"],
            f"grounding_check grounded={grounded}",
        ],
    }


def route_after_grade(state: RagState) -> str:
    settings = get_settings()
    max_steps = int(state.get("max_steps") or settings.agent_max_steps)
    step_count = int(state.get("step_count", 0))
    if state["needs_rewrite"] and (step_count + 3) <= max_steps:
        return "rewrite"
    return "generate"


def _load_scoped_results(state: RagState, limit_per_source: int = 10) -> list[SearchResult]:
    if state.get("results"):
        return list(state["results"])

    preloaded = state.get("preloaded_matches")
    if preloaded is not None:
        return [
            SearchResult(
                text=doc.page_content,
                source=_source_from_metadata(doc.metadata, score, doc.page_content),
            )
            for doc, score in preloaded
        ]

    selected = list(state.get("selected_sources") or [])
    if not selected:
        return []

    matches = fetch_chunks_by_sources(
        selected,
        access_filter=state.get("access_filter"),
        limit_per_source=limit_per_source,
    )
    return [
        SearchResult(
            text=doc.page_content,
            source=_source_from_metadata(doc.metadata, score, doc.page_content),
        )
        for doc, score in matches
    ]


def _chat_model() -> ChatOpenAI:
    settings = get_settings()
    kwargs = {
        "model": settings.openai_chat_model,
        "temperature": 0,
        "api_key": settings.openai_api_key or ("ollama" if settings.openai_base_url else ""),
    }
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url

    return ChatOpenAI(**kwargs)


def _best_score(results: list[SearchResult]) -> float:
    scores = [
        result.source.score
        for result in results
        if result.source.score is not None
    ]
    return max(scores, default=0.0)


def _format_context(results: list[SearchResult]) -> str:
    blocks = []
    for index, result in enumerate(results, start=1):
        source = result.source.source
        page = f", page {result.source.page}" if result.source.page else ""
        blocks.append(f"[{index}] Source: {source}{page}\n{result.text}")
    return "\n\n".join(blocks)


def _format_grouped_context(selected_sources: list[str], results: list[SearchResult]) -> str:
    grouped: dict[str, list[SearchResult]] = {src: [] for src in selected_sources}
    for r in results:
        grouped.setdefault(r.source.source, []).append(r)

    sections = []
    for src, items in grouped.items():
        if not items:
            continue
        chunks_txt = []
        for idx, item in enumerate(items, start=1):
            page = f", p.{item.source.page}" if item.source.page else ""
            chunks_txt.append(f"[{src}{page} | chunk {idx}]\n{item.text}")
        sections.append(f"=== Document: {src} ===\n" + "\n\n".join(chunks_txt))
    return "\n\n".join(sections)


def _answer_sources(answer: str, results: list[SearchResult]) -> list[dict]:
    answer_lower = answer.lower()
    cited_sources = [
        result.source.model_dump()
        for result in results
        if result.source.source.lower() in answer_lower
    ]
    if cited_sources:
        return _dedup_source_dicts(cited_sources)

    confident_sources = [
        result.source.model_dump()
        for result in results
        if result.source.score is not None and result.source.score >= MIN_RELEVANCE_SCORE
    ]
    return _dedup_source_dicts(confident_sources)[:2]


def _dedup_source_dicts(source_dicts: list[dict]) -> list[dict]:
    seen: set[tuple] = set()
    unique: list[dict] = []
    for s in source_dicts:
        key = (s.get("source"), s.get("page"), s.get("chunk_index"))
        if key not in seen:
            seen.add(key)
            unique.append(s)
    return unique


def _format_history(history: list[dict]) -> str:
    """Format conversation turns into a readable block for the LLM prompt."""
    if not history:
        return ""
    lines = []
    for turn in history:
        role = "User" if turn["role"] == "user" else "Assistant"
        lines.append(f"{role}: {turn['content']}")
    return "\n".join(lines)


def sources_from_state(state: RagState) -> list[Source]:
    return [Source(**source) for source in state["sources"]]
