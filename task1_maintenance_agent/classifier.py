"""Turns a complaint into a category and a priority.

The LLM is the main classifier. Keyword rules are the backup, so a complaint
is still recorded when the LLM is down. Each record says which one was used.
"""

import logging
import re

from pydantic import ValidationError

from common.llm import LLMClient, LLMError, as_tool
from task1_maintenance_agent.models import Category, Classification, Priority
from task1_maintenance_agent.prompt import build_messages

logger = logging.getLogger(__name__)

TOOL_NAME = "record_classification"
MAX_ATTEMPTS = 2

# Every entry matches from the start of a word, so "wir" finds "wire" and "wiring".
CATEGORY_KEYWORDS = {
    Category.SENSOR: ["sensor", "gauge", "probe", "reading", "calibrat", "thermocouple", "transmitter"],
    Category.ELECTRICAL: ["wir", "electric", "power", "voltage", "fuse", "breaker", "spark",
                          "short circuit", "burning smell", "cable", "motor"],
    Category.MECHANICAL: ["belt", "bearing", "gear", "roller", "pump", "valve", "leak", "vibrat",
                          "nois", "grinding", "jam", "shaft", "lubricat", "hydraulic"],
}
HIGH_KEYWORDS = ["stopped", "shut down", "smoke", "fire", "spark", "burning", "shock", "overheat",
                 "exposed", "danger", "injur", "emergency", "damaged wir", "wiring is damaged"]
LOW_KEYWORDS = ["minor", "slight", "cosmetic", "routine", "paint", "scheduled", "when convenient"]


def classify(complaint: str, llm: LLMClient | None) -> tuple[Classification, str]:
    """Return the classification and the name of whatever produced it."""
    if llm is not None:
        try:
            return classify_with_llm(complaint, llm), llm.model
        except LLMError as error:
            logger.warning("Using keyword rules instead of the LLM: %s", error)
    return classify_with_rules(complaint), "rules"


def classify_with_llm(complaint: str, llm: LLMClient) -> Classification:
    tool = as_tool(TOOL_NAME, "Record the triage decision.", Classification.model_json_schema())
    messages = build_messages(complaint)

    for _ in range(MAX_ATTEMPTS):
        # "required" with a single tool means the model has to call this one.
        message = llm.chat(messages, [tool], tool_choice="required")
        if not message.tool_calls:
            continue
        try:
            return Classification.model_validate_json(message.tool_calls[0].function.arguments)
        except ValidationError as error:
            # The model never gets to store a value outside the allowed sets.
            logger.warning("The LLM returned an invalid classification: %s", error)
    raise LLMError("The LLM did not return a valid classification.")


def classify_with_rules(complaint: str) -> Classification:
    """Pick the category with the most keyword hits. A tie goes to the first listed."""
    text = complaint.lower()
    hits = {category: _matches(text, words) for category, words in CATEGORY_KEYWORDS.items()}
    category = max(hits, key=lambda name: len(hits[name]))
    if not hits[category]:
        category = Category.UNKNOWN

    # High is checked first: a "minor fire" is still a fire.
    if urgent := _matches(text, HIGH_KEYWORDS):
        priority, priority_hits = Priority.HIGH, urgent
    elif minor := _matches(text, LOW_KEYWORDS):
        priority, priority_hits = Priority.LOW, minor
    else:
        priority, priority_hits = Priority.MEDIUM, []

    found = list(dict.fromkeys(hits.get(category, []) + priority_hits))
    reason = f"Matched keywords: {', '.join(found)}." if found else "No known keywords were found."
    return Classification(category=category, priority=priority, reason=reason)


def _matches(text: str, keywords: list[str]) -> list[str]:
    return [word for word in keywords if re.search(rf"\b{re.escape(word)}", text)]
