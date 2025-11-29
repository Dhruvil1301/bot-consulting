import logging
from qdrant_client import QdrantClient
from langchain_community.vectorstores import Qdrant
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from ..config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()


def get_qdrant_client() -> QdrantClient:
    logger.info("Creating Qdrant client (url=%s)", settings.qdrant_url)
    return QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key or None,
    )


def get_embedding_model():
    logger.info("Creating GoogleGenerativeAIEmbeddings model")
    return GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        google_api_key=settings.gemini_api_key,
    )


def get_qdrant_vectorstore(
    collection_name: str = "botgpt_docs",
) -> Qdrant:
    logger.info("Initializing Qdrant vectorstore (collection=%s)", collection_name)
    client = get_qdrant_client()
    embeddings = get_embedding_model()

    vectorstore = Qdrant(
        client=client,
        collection_name=collection_name,
        embeddings=embeddings,
    )
    return vectorstore
logger.debug("Vector store service initialized successfully")