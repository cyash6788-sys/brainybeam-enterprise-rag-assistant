from typing import Literal

from pydantic import BaseModel, Field

SearchMode = Literal["semantic", "hybrid", "auto"]
TaskType = Literal["qa", "summarize", "compare", "draft_report"]


class S3IngestRequest(BaseModel):
    bucket: str
    key: str                              # e.g. "hr/hr_policy_v2.pdf"
    event_type: str = "created"           # "created" | "updated" | "deleted"
    department: str | None = None         # from S3 object tag, overrides filename inference
    access_level: str | None = None       # from S3 object tag, overrides filename inference
    presigned_url: str | None = None      # optional: Lambda passes a pre-signed URL


class AccessFilter(BaseModel):
    """Resolved access policy passed into retrieval. Never constructed by the caller directly."""
    departments: list[str]    # e.g. ["hr", "all"]
    max_access_level: int     # e.g. 2 (confidential)


class Source(BaseModel):
    source: str
    page: int | None = None
    chunk_index: int | None = None
    score: float | None = None
    content_type: str | None = None
    excerpt: str | None = None


class SearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=4, ge=1, le=10)
    search_mode: SearchMode = "auto"
    user_role: str = "employee"


class SearchResult(BaseModel):
    text: str
    source: Source


class SearchResponse(BaseModel):
    question: str
    results: list[SearchResult]
    search_mode: SearchMode = "auto"     # reflects resolved mode, not "auto"


class FeedbackRequest(BaseModel):
    question: str
    rating: Literal["positive", "negative"]
    answer: str | None = None
    comment: str | None = None
    conversation_id: str | None = None
    sources: list[Source] = Field(default_factory=list)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=4, ge=1, le=10)
    search_mode: SearchMode = "auto"
    user_role: str = "employee"
    conversation_id: str | None = None   # omit on first turn; send back on follow-ups


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
    rewritten_question: str | None = None
    grounded: bool = False
    workflow_steps: list[str] = Field(default_factory=list)
    conversation_id: str | None = None   # client stores this and sends it on next turn


class SummarizeRequest(BaseModel):
    sources: list[str] = Field(min_length=1)
    focus: str | None = Field(default=None, max_length=1000)


class CompareRequest(BaseModel):
    sources: list[str] = Field(min_length=2)
    aspect: str | None = Field(default=None, max_length=1000)


class DraftReportRequest(BaseModel):
    sources: list[str] = Field(min_length=1)
    title: str = Field(min_length=1, max_length=300)
    instructions: str | None = Field(default=None, max_length=2000)
    export_docx: bool = False


class AgentWorkflowResponse(BaseModel):
    task_type: TaskType
    answer: str
    citations: list[Source] = Field(default_factory=list)
    sources: list[Source] = Field(default_factory=list)
    grounded: bool = False
    workflow_steps: list[str] = Field(default_factory=list)
    structured_output: dict | None = None
    docx_base64: str | None = None
    docx_filename: str | None = None
