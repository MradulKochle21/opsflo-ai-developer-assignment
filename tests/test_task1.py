import sqlite3

import pytest

from common.llm import LLMError
from task1_maintenance_agent.agent import process_complaint
from task1_maintenance_agent.classifier import classify_with_rules
from task1_maintenance_agent.database import _connect, list_complaints
from tests.conftest import tool_call

VALID = {"category": "Sensor", "priority": "Medium", "reason": "No readings."}


@pytest.mark.parametrize("complaint, category, priority", [
    ("Motor wiring is damaged", "Electrical", "High"),
    ("Conveyor belt is making noise", "Mechanical", "Medium"),
    ("Temperature sensor is not responding", "Sensor", "Medium"),
    ("Motor is overheating", "Electrical", "High"),
    ("Something is wrong with the machine", "Unknown", "Medium"),
    ("Minor scratch, repaint when convenient", "Unknown", "Low"),
])
def test_rules(complaint, category, priority):
    result = classify_with_rules(complaint)
    assert (result.category, result.priority) == (category, priority)


def test_llm_result_is_stored(scripted_llm):
    record = process_complaint("Probe shows nothing", scripted_llm(tool_call("record_classification", VALID)))
    assert record.classified_by == "scripted"
    assert list_complaints() == [record]


def test_invalid_priority_is_retried(scripted_llm):
    bad = tool_call("record_classification", VALID | {"priority": "Critical"})
    good = tool_call("record_classification", VALID)
    assert process_complaint("Probe shows nothing", scripted_llm(bad, good)).priority == "Medium"


def test_two_invalid_answers_fall_back_to_rules(scripted_llm):
    bad = tool_call("record_classification", VALID | {"category": "Plumbing"})
    assert process_complaint("Belt is slipping", scripted_llm(bad, bad)).classified_by == "rules"


def test_llm_outage_falls_back_to_rules(scripted_llm):
    record = process_complaint("Belt is slipping", scripted_llm(LLMError("down")))
    assert (record.category, record.classified_by) == ("Mechanical", "rules")


@pytest.mark.parametrize("complaint", ["", "   ", "x" * 2001])
def test_bad_input_is_rejected(complaint):
    with pytest.raises(ValueError):
        process_complaint(complaint, None)
    assert list_complaints() == []


def test_sql_in_a_complaint_is_only_text():
    complaint = "'); DROP TABLE maintenance_complaints; --"
    process_complaint(complaint, None)
    assert list_complaints()[0].complaint == complaint


def test_database_rejects_unknown_priority():
    with pytest.raises(sqlite3.IntegrityError), _connect() as connection:
        connection.execute(
            "INSERT INTO maintenance_complaints VALUES (1, 'x', 'Sensor', 'Critical', 'x', 'x', 'x')")
