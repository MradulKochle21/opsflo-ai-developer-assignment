"""The one place that talks to an LLM. Both tasks use it.

The client speaks the OpenAI chat completions format, so the provider can be
changed with environment variables and no code changes.
"""

import logging
import os

from dotenv import load_dotenv
from openai import (
    APIConnectionError,
    InternalServerError,
    NotFoundError,
    OpenAI,
    OpenAIError,
    RateLimitError,
)

load_dotenv()

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
# Tried in this order. Google limits free use per model, so a busy model is not the end.
DEFAULT_MODELS = "gemini-3.5-flash-lite,gemini-3.1-flash-lite,gemini-3.8-flash"

# Another model may still work after these. Any other error, such as a bad key, stops at once.
TRY_NEXT_MODEL = (APIConnectionError, InternalServerError, NotFoundError, RateLimitError)


class LLMError(Exception):
    """The LLM could not be reached or is not configured."""


class LLMClient:
    def __init__(self):
        api_key = os.getenv("LLM_API_KEY")
        if not api_key:
            raise LLMError("No LLM is configured. Set LLM_API_KEY, for example in .env.")
        names = os.getenv("LLM_MODEL") or DEFAULT_MODELS
        self._models = [name.strip() for name in names.split(",") if name.strip()]
        self.model = self._models[0]  # the model that answered last
        self._client = OpenAI(
            api_key=api_key,
            base_url=os.getenv("LLM_BASE_URL") or DEFAULT_BASE_URL,
            timeout=20,
            max_retries=0,
        )

    def chat(self, messages: list[dict], tools: list[dict], tool_choice="auto"):
        """Send one turn and return the assistant message."""
        # Stay with the model that answered last, so one conversation keeps one model if it can.
        for model in [self.model] + [name for name in self._models if name != self.model]:
            try:
                response = self._client.chat.completions.create(
                    model=model,
                    messages=messages,
                    tools=tools,
                    tool_choice=tool_choice,
                    max_tokens=1500,
                )
            except TRY_NEXT_MODEL as error:
                logger.warning("%s is not available: %s", model, error)
                last_error = error
                continue
            except OpenAIError as error:
                raise LLMError(f"The LLM request failed: {error}") from error
            if not response.choices:
                raise LLMError("The LLM returned an empty response.")
            self.model = model
            return response.choices[0].message
        raise LLMError(f"No model is available: {last_error}") from last_error


def as_tool(name: str, description: str, schema: dict) -> dict:
    """Wrap a JSON schema in the format the chat completions API expects."""
    return {
        "type": "function",
        "function": {"name": name, "description": description, "parameters": schema},
    }
