from typing import Literal, NotRequired, TypedDict

from app.retrieval.models import AccessFilter, SearchMode, SearchResult

TaskType = Literal["qa", "summarize", "compare", "draft_report"]


class RagState(TypedDict):
    question: str
    active_question: str        # may be rewritten; used for retrieval
    top_k: int
    search_mode: SearchMode
    access_filter: AccessFilter | None
    conversation_history: list[dict]    # [{"role": "user"|"assistant", "content": "..."}]
    preloaded_matches: list | None      # (Document, score) pairs already retrieved
    attempts: int
    results: list[SearchResult]
    answer: str
    sources: list[dict]
    needs_rewrite: bool
    grounded: bool
    workflow_steps: list[str]
    task_type: NotRequired[TaskType]
    selected_sources: NotRequired[list[str]]
    max_steps: NotRequired[int]
    step_count: NotRequired[int]
    report_title: NotRequired[str | None]
    structured_output: NotRequired[dict | None]
