import logging
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
from models import ConversationMode, MessageRole

logger = logging.getLogger(__name__)
logger.debug("Defining Pydantic schemas")


# ---------- User ----------

class UserCreate(BaseModel):
    email: str
    name: Optional[str] = None


class UserRead(BaseModel):
    id: int
    email: str
    name: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True


# ---------- Message ----------

class MessageRead(BaseModel):
    id: int
    role: MessageRole
    content: str
    created_at: datetime

    class Config:
        orm_mode = True


class MessageCreate(BaseModel):
    content: str


# ---------- Conversation ----------

class ConversationCreate(BaseModel):
    user_id: int
    first_message: str
    title: Optional[str] = None
    mode: ConversationMode = ConversationMode.open_chat


class ConversationRead(BaseModel):
    id: int
    user_id: int
    title: Optional[str]
    mode: ConversationMode
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ConversationWithMessages(ConversationRead):
    messages: List[MessageRead]


class ConversationListItem(BaseModel):
    id: int
    title: Optional[str]
    mode: ConversationMode
    created_at: datetime

    class Config:
        orm_mode = True
logger.debug("Pydantic schemas defined successfully")