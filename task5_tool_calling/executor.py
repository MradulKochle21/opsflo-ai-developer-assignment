"""Checks a tool call from the model, then runs the matching Python function."""

import json
from collections.abc import Callable
from dataclasses import dataclass

from pydantic import ValidationError

from common.llm import as_tool
from task5_tool_calling import functions
from task5_tool_calling.schemas import (
    DowntimeArguments,
    RepairCostArguments,
    SummaryArguments,
    ToolArguments,
    ToolResult,
)


@dataclass(frozen=True)
class Tool:
    function: Callable[..., dict]
    schema: type[ToolArguments]
    description: str


# To add a tool, write its function and schema, then add one entry here.
TOOLS = {
    "calculate_downtime": Tool(
        functions.calculate_downtime,
        DowntimeArguments,
        "Calculate the total cost of equipment downtime from the hours and the cost per hour.",
    ),
    "estimate_repair_cost": Tool(
        functions.estimate_repair_cost,
        RepairCostArguments,
        "Estimate the total cost of a repair from the parts cost and the labor cost.",
    ),
    "generate_summary": Tool(
        functions.generate_summary,
        SummaryArguments,
        "Summarize a maintenance report that the user has provided.",
    ),
}


def tool_definitions() -> list[dict]:
    """Describe the tools to the LLM, using the same schemas that validate its calls."""
    return [
        as_tool(name, tool.description, tool.schema.model_json_schema())
        for name, tool in TOOLS.items()
    ]


def execute(name: str, raw_arguments: str) -> ToolResult:
    """Run one tool call. Problems come back as an error result, not an exception."""
    try:
        arguments = json.loads(raw_arguments)
    except json.JSONDecodeError:
        return ToolResult(tool_name=name, arguments=raw_arguments, status="error",
                          error="The arguments are not valid JSON.")

    # Only names in TOOLS can run. Nothing from the model is ever evaluated as code.
    tool = TOOLS.get(name)
    if tool is None:
        return ToolResult(tool_name=name, arguments=arguments, status="error",
                          error=f"There is no tool named '{name}'.")

    try:
        validated = tool.schema.model_validate(arguments)
    except ValidationError as error:
        problems = "; ".join(
            f"{'.'.join(map(str, item['loc'])) or 'arguments'}: {item['msg']}"
            for item in error.errors()
        )
        return ToolResult(tool_name=name, arguments=arguments, status="error", error=problems)

    values = validated.model_dump()
    return ToolResult(tool_name=name, arguments=values, status="success",
                      result=tool.function(**values))
