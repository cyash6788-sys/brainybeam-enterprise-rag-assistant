from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import get_settings
from app.ingestion.models import SourceDocument, TextChunk


def chunk_documents(
    documents: list[SourceDocument],
    *,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
    keep_tables_intact: bool = True,
) -> list[TextChunk]:
    settings = get_settings()
    resolved_size = settings.chunk_size if chunk_size is None else chunk_size
    resolved_overlap = settings.chunk_overlap if chunk_overlap is None else chunk_overlap
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=resolved_size,
        chunk_overlap=resolved_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[TextChunk] = []
    for document in documents:
        if keep_tables_intact and document.metadata.get("content_type") == "table":
            # Tables must never be split mid-row — keep the entire markdown table
            # as one chunk regardless of size. A split table is unreadable and
            # produces wrong answers on row-based queries.
            chunks.append(
                TextChunk(
                    text=document.text,
                    metadata={**document.metadata, "chunk_index": 0},
                )
            )
        else:
            split_texts = splitter.split_text(document.text)
            for chunk_index, text in enumerate(split_texts):
                chunks.append(
                    TextChunk(
                        text=text,
                        metadata={**document.metadata, "chunk_index": chunk_index},
                    )
                )

    return chunks
