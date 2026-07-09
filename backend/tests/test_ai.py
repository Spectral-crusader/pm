import types

import pytest

from app import ai


def _fake_client(*contents):
    """A fake OpenAI client returning the given contents across successive calls."""
    calls = {"n": 0}

    def create(**kwargs):
        index = min(calls["n"], len(contents) - 1)
        calls["n"] += 1
        message = types.SimpleNamespace(content=contents[index])
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=message)])

    return types.SimpleNamespace(
        chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create))
    )


def _use(monkeypatch, *contents):
    # Reuse one fake client across retries (ai._client is called per attempt).
    client = _fake_client(*contents)
    monkeypatch.setattr(ai, "_client", lambda: client)


def test_chat_parses_valid_content(monkeypatch):
    _use(monkeypatch, '{"reply": "hi", "operations": []}')
    result = ai.chat({"columns": [], "cards": {}}, [], "hi")
    assert result.reply == "hi"
    assert result.operations == []


def test_chat_retries_then_succeeds(monkeypatch):
    # First response is prose (schema ignored); the retry returns valid JSON.
    _use(monkeypatch, "Sure, done!", '{"reply": "done", "operations": []}')
    result = ai.chat({"columns": [], "cards": {}}, [], "hi")
    assert result.reply == "done"


def test_chat_unusable_response_raises_clear_error(monkeypatch):
    # Both attempts return unusable content (e.g. reasoning-model truncation -> None).
    _use(monkeypatch, None, None)
    with pytest.raises(ai.AIError, match="unusable response"):
        ai.chat({"columns": [], "cards": {}}, [], "hi")
