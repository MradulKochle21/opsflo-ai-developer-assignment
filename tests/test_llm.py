import httpx
import pytest
from openai import AuthenticationError, RateLimitError
from openai.types.chat import ChatCompletion

from common.llm import LLMClient, LLMError


def api_error(kind, status):
    response = httpx.Response(status, request=httpx.Request("POST", "http://llm.test"))
    return kind("failed", response=response, body=None)


def reply(content):
    return ChatCompletion.model_validate({
        "id": "1", "created": 0, "model": "m", "object": "chat.completion",
        "choices": [{"index": 0, "finish_reason": "stop",
                     "message": {"role": "assistant", "content": content}}],
    })


@pytest.fixture
def client(monkeypatch):
    """A client with two models, whose network call is replaced by scripted outcomes."""
    monkeypatch.setenv("LLM_API_KEY", "test")
    monkeypatch.setenv("LLM_MODEL", "first, second")
    llm, asked = LLMClient(), []

    def script(*outcomes):
        queue = list(outcomes)

        def create(model, **_):
            asked.append(model)
            outcome = queue.pop(0)
            if isinstance(outcome, Exception):
                raise outcome
            return outcome

        monkeypatch.setattr(llm._client.chat.completions, "create", create)
        return llm, asked
    return script


def test_a_busy_model_is_replaced_and_the_working_one_is_kept(client):
    llm, asked = client(api_error(RateLimitError, 429), reply("one"), reply("two"))
    assert llm.chat([], []).content == "one"
    assert llm.chat([], []).content == "two"
    assert asked == ["first", "second", "second"]
    assert llm.model == "second"


def test_error_when_every_model_is_busy(client):
    llm, asked = client(api_error(RateLimitError, 429), api_error(RateLimitError, 429))
    with pytest.raises(LLMError):
        llm.chat([], [])
    assert asked == ["first", "second"]


def test_a_rejected_key_does_not_try_other_models(client):
    llm, asked = client(api_error(AuthenticationError, 401))
    with pytest.raises(LLMError):
        llm.chat([], [])
    assert asked == ["first"]
