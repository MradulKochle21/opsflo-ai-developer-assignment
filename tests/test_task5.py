import json

import pytest

from common.llm import LLMError
from task5_tool_calling.executor import execute, tool_definitions
from task5_tool_calling.llm_handler import MAX_TURNS, run
from task5_tool_calling.logger import ExecutionLog
from tests.conftest import text, tool_call

REPORT = (
    "The pump was leaking at the seal. The pump seal was replaced and the pump runs again. "
    "Lunch was late."
)


@pytest.mark.parametrize("name, arguments, expected", [
    ("calculate_downtime", {"hours": 5, "cost_per_hour": 2000}, 10000),
    ("calculate_downtime", {"hours": 0, "cost_per_hour": 2000}, 0),
    ("estimate_repair_cost", {"parts_cost": 5000, "labor_cost": 3000}, 8000),
])
def test_cost_tools(name, arguments, expected):
    outcome = execute(name, json.dumps(arguments))
    assert (outcome.status, outcome.result) == ("success", {"total_cost": expected})


def test_summary_keeps_sentences_from_the_report():
    result = execute("generate_summary", json.dumps({"report_text": REPORT})).result
    assert result["sentences_kept"] == 2
    assert "Lunch" not in result["summary"]


@pytest.mark.parametrize("name, raw, message", [
    ("calculate_downtime", '{"hours": -3, "cost_per_hour": 2000}', "hours"),
    ("calculate_downtime", '{"hours": "five", "cost_per_hour": 2000}', "hours"),
    ("calculate_downtime", '{"hours": "5", "cost_per_hour": 2000}', "hours"),
    ("calculate_downtime", '{"hours": NaN, "cost_per_hour": 2000}', "hours"),
    ("calculate_downtime", '{"hours": 5}', "cost_per_hour"),
    ("calculate_downtime", '{"hours": 5, "cost_per_hour": 1, "tax": 2}', "tax"),
    ("calculate_downtime", '[5, 2000]', "arguments"),
    ("calculate_downtime", '{"hours": 5', "not valid JSON"),
    ("delete_everything", '{}', "no tool named"),
])
def test_bad_calls_are_rejected(name, raw, message):
    outcome = execute(name, raw)
    assert outcome.status == "error" and outcome.result is None
    assert message in outcome.error


def test_definitions_forbid_extra_arguments():
    schemas = [tool["function"]["parameters"] for tool in tool_definitions()]
    assert len(schemas) == 3
    assert all(schema["additionalProperties"] is False for schema in schemas)


def test_full_loop_runs_the_tool_and_logs_every_step(scripted_llm):
    llm = scripted_llm(
        tool_call("calculate_downtime", {"hours": 8, "cost_per_hour": 1500}),
        text("The downtime cost 12,000."),
    )
    log = ExecutionLog("r1")
    response = run("8 hours at 1500", llm, log)

    assert response.decision == "called_tools"
    assert response.tool_calls[0].result == {"total_cost": 12000}
    assert json.loads(llm.sent[1][-1]["content"])["result"] == {"total_cost": 12000}
    assert [entry["event"] for entry in log.entries] == [
        "user_query", "model_decision", "tool_arguments", "tool_result",
        "model_decision", "final_response",
    ]


def test_validation_error_goes_back_to_the_model(scripted_llm):
    llm = scripted_llm(
        tool_call("calculate_downtime", {"hours": -3, "cost_per_hour": 10}),
        text("Hours cannot be negative."),
    )
    response = run("-3 hours at 10", llm, ExecutionLog("r2"))
    assert response.tool_calls[0].status == "error"
    assert json.loads(llm.sent[1][-1]["content"])["status"] == "error"


def test_unrelated_question_calls_no_tool(scripted_llm):
    response = run("Who invented the telephone?", scripted_llm(text("I help with maintenance.")), ExecutionLog("r3"))
    assert (response.decision, response.tool_calls) == ("answered_directly", [])


def test_endless_tool_calls_are_stopped(scripted_llm):
    call = tool_call("calculate_downtime", {"hours": 1, "cost_per_hour": 1})
    with pytest.raises(LLMError):
        run("loop", scripted_llm(*[call] * MAX_TURNS), ExecutionLog("r4"))
