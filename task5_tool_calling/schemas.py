"""Argument schemas for the tools, and the shape of the final output."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

MAX_AMOUNT = 1_000_000_000


class ToolArguments(BaseModel):
    # strict: "5" is not accepted as a number.
    # extra="forbid": arguments the function does not take are an error.
    model_config = ConfigDict(strict=True, extra="forbid")


class DowntimeArguments(ToolArguments):
    hours: float = Field(ge=0, le=8784, description="Hours the equipment was down, at most one year.")
    cost_per_hour: float = Field(ge=0, le=MAX_AMOUNT, description="Cost of one hour of downtime.")


class RepairCostArguments(ToolArguments):
    parts_cost: float = Field(ge=0, le=MAX_AMOUNT, description="Total cost of parts.")
    labor_cost: float = Field(ge=0, le=MAX_AMOUNT, description="Total cost of labor.")


class SummaryArguments(ToolArguments):
    report_text: str = Field(
        min_length=20, max_length=5000, description="The full report, copied word for word."
    )


class ToolResult(BaseModel):
    """The outcome of one tool call the model asked for."""

    tool_name: str
    arguments: Any
    status: Literal["success", "error"]
    result: dict | None = None
    error: str | None = None


class AgentResponse(BaseModel):
    """The final structured output."""

    query: str
    model: str
    decision: Literal["called_tools", "answered_directly"]
    tool_calls: list[ToolResult]
    answer: str
