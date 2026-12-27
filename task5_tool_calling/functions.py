"""The three tools. They are plain Python and know nothing about the LLM."""

import re
from collections import Counter

STOP_WORDS = set(
    "a an and are as at be been but by for from had has have in is it its of on or "
    "that the then this to was were which will with".split()
)
SUMMARY_SENTENCES = 2


def calculate_downtime(hours: float, cost_per_hour: float) -> dict:
    return {"total_cost": round(hours * cost_per_hour, 2)}


def estimate_repair_cost(parts_cost: float, labor_cost: float) -> dict:
    return {"total_cost": round(parts_cost + labor_cost, 2)}


def generate_summary(report_text: str) -> dict:
    """Keep the most representative sentences of the report, in their original order.

    A sentence scores higher when its words are common across the report. The
    summary only contains sentences from the report, so it cannot invent facts.
    """
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", report_text) if s.strip()]
    frequency = Counter(_important_words(report_text))

    def score(sentence: str) -> float:
        words = _important_words(sentence)
        return sum(frequency[word] for word in words) / len(words) if words else 0

    ranked = sorted(range(len(sentences)), key=lambda i: score(sentences[i]), reverse=True)
    kept = sorted(ranked[:SUMMARY_SENTENCES])
    return {
        "summary": " ".join(sentences[i] for i in kept),
        "sentences_kept": len(kept),
        "sentences_total": len(sentences),
    }


def _important_words(text: str) -> list[str]:
    return [word for word in re.findall(r"[a-z0-9]+", text.lower()) if word not in STOP_WORDS]
