from typing import Literal

from pydantic import BaseModel


class Card(BaseModel):
    id: str
    title: str
    details: str


class Column(BaseModel):
    id: str
    title: str
    cardIds: list[str]


class BoardData(BaseModel):
    columns: list[Column]
    cards: dict[str, Card]


# AI structured output: card create/edit/move only. There is no column operation,
# so the AI cannot rename or add columns by construction.
class Operation(BaseModel):
    op: Literal["create", "edit", "move"]
    card_id: str | None = None
    column_id: str | None = None
    title: str | None = None
    details: str | None = None


class ChatResponse(BaseModel):
    reply: str
    operations: list[Operation] = []


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []
