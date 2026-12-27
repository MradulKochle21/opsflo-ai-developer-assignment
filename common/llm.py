"""The one place that talks to an LLM. Both tasks use it.

The client speaks the OpenAI chat completions format, so the provider can be
changed with environment variables and no code changes.
"""

import os

from dotenv import load_dotenv
from openai import OpenAI, OpenAIError

load_dotenv()

DEFAULT_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
DEFAULT_MODEL = "gemini-3.8-flash"


class LLMError(Exception):
    """The LLM could not be reached or is not configured."""


class LLMClient:
    def __init__(self):
        api_key = os.getenv("LLM_API_KEY")
        if not api_key:
            raise LLMError("No LLM is configured. Set LLM_API_KEY, for example in .env.")
        self.model = os.getenv("LLM_MODEL") or DEFAULT_MODEL
        self._client = OpenAI(
            api_key=api_key,
            base_url=os.getenv("LLM_BASE_URL") or DEFAULT_BASE_URL,
            timeout=30,
            max_retries=1,
        )

    def chat(self, messages: list[dict], tools: list[dict], tool_choice="auto"):
        """Send one turn and return the assistant message."""
        try:
            response = self._client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=tools,
                tool_choice=tool_choice,
                max_tokens=1500,
            )
        except OpenAIError as error:
            raise LLMError(f"The LLM request failed: {error}") from error
        if not response.choices:
            raise LLMError("The LLM returned an empty response.")
        return response.choices[0].message


def as_tool(name: str, description: str, schema: dict) -> dict:
    """Wrap a JSON schema in the format the chat completions API expects."""
    return {
        "type": "function",
        "function": {"name": name, "description": description, "parameters": schema},
    }
