import logging
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.memory import ConversationBufferMemory
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from ..config import get_settings
from ..models import Message, MessageRole

logger = logging.getLogger(__name__)

settings = get_settings()

logger.info("Initializing Gemini Chat LLM via LangChain")
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",  # or gemini-1.5-pro
    google_api_key=settings.gemini_api_key,
    temperature=0.3,
)


def _build_memory_from_messages(messages: List[Message]) -> ConversationBufferMemory:
    logger.debug("Building ConversationBufferMemory from %d messages", len(messages))
    memory = ConversationBufferMemory(return_messages=True)

    for msg in messages:
        if msg.role == MessageRole.user:
            memory.chat_memory.add_message(HumanMessage(content=msg.content))
        elif msg.role == MessageRole.assistant:
            memory.chat_memory.add_message(AIMessage(content=msg.content))
        elif msg.role == MessageRole.system:
            memory.chat_memory.add_message(SystemMessage(content=msg.content))

    return memory


def generate_reply(
    history_messages: List[Message],
    user_input: str,
) -> str:
    """
    Use LangChain ConversationBufferMemory + Gemini to generate a reply.
    """
    logger.info(
        "Generating reply with %d history messages. User input length=%d",
        len(history_messages),
        len(user_input),
    )

    try:
        memory = _build_memory_from_messages(history_messages)
        memory.chat_memory.add_message(HumanMessage(content=user_input))

        messages_for_llm = memory.chat_memory.messages
        logger.debug("Invoking Gemini with %d messages", len(messages_for_llm))

        response = llm.invoke(messages_for_llm)
        logger.info("Received response from Gemini (length=%d)", len(response.content))
        return response.content
    except Exception as exc:
        logger.exception("Error while generating reply from Gemini: %s", exc)
        raise
