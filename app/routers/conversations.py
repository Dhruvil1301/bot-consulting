import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..db import get_db
from .. import models, schemas
from ..services.llm_client import generate_reply
from ..services import rag as rag_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/conversations", tags=["conversations"])


def _get_conversation_or_404(
    db: Session, conversation_id: int
) -> models.Conversation:
    logger.debug("Fetching conversation id=%s", conversation_id)
    conv = (
        db.query(models.Conversation)
        .filter(models.Conversation.id == conversation_id)
        .first()
    )
    if not conv:
        logger.warning("Conversation not found id=%s", conversation_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found",
        )
    return conv


@router.post("/", response_model=schemas.ConversationWithMessages)
def start_conversation(
    payload: schemas.ConversationCreate, db: Session = Depends(get_db)
):
    logger.info(
        "Starting new conversation for user_id=%s (mode=%s)",
        payload.user_id,
        payload.mode,
    )

    user = db.query(models.User).filter(models.User.id == payload.user_id).first()
    if not user:
        logger.warning("Cannot start conversation. User not found id=%s", payload.user_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    conv = models.Conversation(
        user_id=payload.user_id,
        title=payload.title or payload.first_message[:50],
        mode=payload.mode,
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    logger.info("Conversation created id=%s", conv.id)

    user_msg = models.Message(
        conversation_id=conv.id,
        role=models.MessageRole.user,
        content=payload.first_message,
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)
    logger.debug("First user message saved id=%s", user_msg.id)

    if conv.mode == models.ConversationMode.rag:
        logger.info("Conversation id=%s is in RAG mode. Retrieving context.", conv.id)
        contexts = rag_service.retrieve_context_for_conversation(
            conversation_id=conv.id,
            user_input=payload.first_message,
        )
        final_user_input = rag_service.build_prompt_with_context(
            payload.first_message, contexts
        )
    else:
        final_user_input = payload.first_message

    history: List[models.Message] = []

    assistant_text = generate_reply(
        history_messages=history,
        user_input=final_user_input,
    )

    assistant_msg = models.Message(
        conversation_id=conv.id,
        role=models.MessageRole.assistant,
        content=assistant_text,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)
    logger.debug("Assistant first reply saved id=%s", assistant_msg.id)

    conv.messages = [user_msg, assistant_msg]
    return conv


@router.get("/", response_model=List[schemas.ConversationListItem])
def list_conversations(user_id: int, db: Session = Depends(get_db)):
    logger.info("Listing conversations for user_id=%s", user_id)
    convs = (
        db.query(models.Conversation)
        .filter(models.Conversation.user_id == user_id)
        .order_by(models.Conversation.created_at.desc())
        .all()
    )
    logger.debug("Found %d conversations for user_id=%s", len(convs), user_id)
    return convs


@router.get("/{conversation_id}", response_model=schemas.ConversationWithMessages)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    logger.info("Getting conversation id=%s with messages", conversation_id)
    conv = (
        db.query(models.Conversation)
        .filter(models.Conversation.id == conversation_id)
        .first()
    )
    if not conv:
        logger.warning("Conversation not found id=%s", conversation_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found"
        )
    return conv


@router.post(
    "/{conversation_id}/messages",
    response_model=schemas.ConversationWithMessages,
)
def add_message(
    conversation_id: int,
    payload: schemas.MessageCreate,
    db: Session = Depends(get_db),
):
    logger.info("Adding new user message to conversation id=%s", conversation_id)
    conv = _get_conversation_or_404(db, conversation_id)

    history: List[models.Message] = list(conv.messages)
    logger.debug(
        "Conversation id=%s currently has %d messages", conversation_id, len(history)
    )

    user_input = payload.content
    if conv.mode == models.ConversationMode.rag:
        logger.info("Conversation id=%s in RAG mode. Retrieving context.", conv.id)
        contexts = rag_service.retrieve_context_for_conversation(
            conversation_id=conv.id,
            user_input=user_input,
        )
        user_input = rag_service.build_prompt_with_context(user_input, contexts)

    assistant_text = generate_reply(
        history_messages=history,
        user_input=user_input,
    )

    user_msg = models.Message(
        conversation_id=conv.id,
        role=models.MessageRole.user,
        content=payload.content,
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)
    logger.debug("User message saved id=%s", user_msg.id)

    assistant_msg = models.Message(
        conversation_id=conv.id,
        role=models.MessageRole.assistant,
        content=assistant_text,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)
    logger.debug("Assistant message saved id=%s", assistant_msg.id)

    db.refresh(conv)
    return conv


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    logger.info("Deleting conversation id=%s", conversation_id)
    conv = _get_conversation_or_404(db, conversation_id)
    db.delete(conv)
    db.commit()
    logger.info("Conversation deleted id=%s", conversation_id)
    return None
