import json
import os

from openai import OpenAI
from pydantic import ValidationError

from app.schemas import ChatResponse

BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openai/gpt-oss-120b"

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "reply": {"type": "string"},
        "operations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "op": {"type": "string", "enum": ["create", "edit", "move"]},
                    "card_id": {"type": ["string", "null"]},
                    "column_id": {"type": ["string", "null"]},
                    "title": {"type": ["string", "null"]},
                    "details": {"type": ["string", "null"]},
                },
                "required": ["op", "card_id", "column_id", "title", "details"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["reply", "operations"],
    "additionalProperties": False,
}

SYSTEM_PROMPT = """You are an assistant for a single Kanban board.

You can help the user by creating, editing, and moving cards. You return a short \
`reply` to the user and a list of `operations` to apply to the board. Use an empty \
operations list when no board change is needed (e.g. a plain question).

Operations (cards only - you cannot rename, add, or remove columns):
- create: op="create", column_id=<destination column id>, title=<text>, \
details=<text or null>. Leave card_id null.
- edit: op="edit", card_id=<existing card id>, title and/or details (null to keep \
unchanged). Leave column_id null.
- move: op="move", card_id=<existing card id>, column_id=<destination column id>. \
Leave title and details null.

Always use exact ids that exist in the current board below. Current board JSON:
{board}"""


class AIError(Exception):
    """Raised when an AI call cannot be completed."""


def _client() -> OpenAI:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise AIError("OPENROUTER_API_KEY is not set")
    return OpenAI(base_url=BASE_URL, api_key=api_key)


def _complete(messages: list[dict]) -> str | None:
    completion = _client().chat.completions.create(
        model=MODEL,
        messages=messages,
        # gpt-oss is a reasoning model: it spends tokens reasoning before emitting the
        # JSON. Give ample headroom and keep reasoning light so the JSON always fits,
        # otherwise the response is truncated and content comes back empty.
        max_tokens=2000,
        extra_body={
            "reasoning": {"effort": "low"},
            # Only route to providers that honor response_format, so the structured
            # output schema is actually enforced.
            "provider": {"require_parameters": True},
        },
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "chat_response",
                "strict": True,
                "schema": RESPONSE_SCHEMA,
            },
        },
    )
    return completion.choices[0].message.content


def chat(board: dict, history: list[dict], message: str) -> ChatResponse:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT.format(board=json.dumps(board))},
        *history,
        {"role": "user", "content": message},
    ]
    try:
        # The model very occasionally ignores the schema and replies with prose; retry
        # a couple of times before giving up.
        for _ in range(3):
            content = _complete(messages)
            if content:
                try:
                    return ChatResponse.model_validate_json(content)
                except ValidationError:
                    pass
        raise AIError("The assistant returned an unusable response. Please try again.")
    except AIError:
        raise
    except Exception as exc:
        raise AIError(f"AI request failed: {exc}") from exc
