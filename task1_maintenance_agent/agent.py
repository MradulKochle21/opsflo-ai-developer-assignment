"""The Task 1 workflow: complaint in, stored record out."""

from common.llm import LLMClient
from task1_maintenance_agent.classifier import classify
from task1_maintenance_agent.database import save_complaint
from task1_maintenance_agent.models import ComplaintRecord

MAX_COMPLAINT_LENGTH = 2000


def process_complaint(complaint: str, llm: LLMClient | None) -> ComplaintRecord:
    complaint = complaint.strip()
    if not complaint:
        raise ValueError("The complaint is empty.")
    if len(complaint) > MAX_COMPLAINT_LENGTH:
        raise ValueError(f"The complaint is longer than {MAX_COMPLAINT_LENGTH} characters.")
    result, classified_by = classify(complaint, llm)
    return save_complaint(complaint, result, classified_by)
