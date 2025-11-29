import logging
from typing import List
from .vector_store import get_qdrant_vectorstore

logger = logging.getLogger(__name__)

"""
Minimal RAG helper.

In real use:
- You'd have another script/endpoint to load documents, chunk them,
  embed them, and store into Qdrant collection "botgpt_docs".
"""


def retrieve_context_for_conversation(
    conversation_id: int,
    user_input: str,
    k: int = 3,
) -> List[str]:
    """
    Retrieve top-k similar docs from Qdrant (if collection exists).
    """
    logger.info(
        "Retrieving RAG context (conv_id=%s, k=%d, query_len=%d)",
        conversation_id,
        k,
        len(user_input),
    )
    vs = get_qdrant_vectorstore(collection_name="botgpt_docs")

    try:
        docs = vs.similarity_search(user_input, k=k)
        logger.info("Retrieved %d docs from Qdrant", len(docs))
    except Exception as exc:
        logger.warning(
            "RAG retrieval failed for conversation %s: %s. Returning mock context.",
            conversation_id,
            exc,
        )
        return [f"(No real context yet for conversation {conversation_id})"]

    return [d.page_content for d in docs]


def build_prompt_with_context(user_input: str, contexts: List[str]) -> str:
    logger.debug(
        "Building prompt with %d context chunks (user_len=%d)",
        len(contexts),
        len(user_input),
    )
    ctx_text = "\n\n".join(contexts)
    prompt = (
        "Use the following context to answer the question.\n\n"
        f"Context:\n{ctx_text}\n\n"
        f"User: {user_input}"
    )
    return prompt
