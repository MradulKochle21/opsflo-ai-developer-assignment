import json
from types import SimpleNamespace

import pytest
from openai.types.chat import ChatCompletionMessage


@pytest.fixture(autouse=True)
def temporary_files(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("TOOL_LOG_PATH", str(tmp_path / "log.jsonl"))
    monkeypatch.delenv("LLM_API_KEY", raising=False)


def tool_call(name, arguments):
    """An assistant message that asks for one tool, in the real SDK type."""
    if not isinstance(arguments, str):
        arguments = json.dumps(arguments)
    return ChatCompletionMessage.model_validate({
        "role": "assistant",
        "tool_calls": [{"id": "call_1", "type": "function",
                        "function": {"name": name, "arguments": arguments}}],
    })


def text(content):
    return ChatCompletionMessage(role="assistant", content=content)


@pytest.fixture
def scripted_llm():
    """A stand-in for the LLM that replays messages. Tests need no key or network."""
    def build(*replies):
        queue, sent = list(replies), []

        def chat(messages, tools, tool_choice="auto"):
            sent.append(list(messages))
            reply = queue.pop(0)
            if isinstance(reply, Exception):
                raise reply
            return reply

        return SimpleNamespace(model="scripted", chat=chat, sent=sent)
    return build
