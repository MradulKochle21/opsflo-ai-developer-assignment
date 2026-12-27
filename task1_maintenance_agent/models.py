"""Data shapes for Task 1. Pydantic rejects any value outside these sets."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class Category(StrEnum):
    ELECTRICAL = "Electrical"
    MECHANICAL = "Mechanical"
    SENSOR = "Sensor"
    UNKNOWN = "Unknown"


class Priority(StrEnum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Classification(BaseModel):
    """What the classifier decides. This is also the schema given to the LLM."""

    model_config = ConfigDict(extra="forbid")

    category: Category
    priority: Priority
    reason: str = Field(
        min_length=1,
        max_length=400,
        description="One sentence that names the words in the complaint that decided it.",
    )


class ComplaintRecord(BaseModel):
    """The JSON the agent returns, which matches one row in the database."""

    id: int
    complaint: str
    category: Category
    priority: Priority
    reason: str
    classified_by: str = Field(description="The LLM model name, or 'rules'.")
    created_at: str
