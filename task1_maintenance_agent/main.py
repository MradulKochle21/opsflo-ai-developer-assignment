"""Command line entry point for Task 1.

python -m task1_maintenance_agent.main                      ask for complaints
python -m task1_maintenance_agent.main "Motor wiring damaged"
python -m task1_maintenance_agent.main --file complaints.txt
python -m task1_maintenance_agent.main --list               show stored records
"""

import argparse
import json
import sys
from pathlib import Path

from common.llm import LLMClient, LLMError
from task1_maintenance_agent.agent import process_complaint
from task1_maintenance_agent.database import list_complaints


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify and store maintenance complaints.")
    parser.add_argument("complaint", nargs="?")
    parser.add_argument("--file", type=Path, help="a text file with one complaint per line")
    parser.add_argument("--list", action="store_true", help="show stored complaints")
    args = parser.parse_args()

    if args.list:
        print(json.dumps([record.model_dump() for record in list_complaints()], indent=2))
        return

    try:
        llm = LLMClient()
    except LLMError as error:
        print(f"{error} Using keyword rules.", file=sys.stderr)
        llm = None

    if args.file:
        complaints = [line for line in args.file.read_text(encoding="utf-8").splitlines() if line.strip()]
    elif args.complaint is not None:
        complaints = [args.complaint]
    else:
        complaints = iter(lambda: input("Enter maintenance complaint (blank to quit): ").strip(), "")

    for complaint in complaints:
        try:
            print(process_complaint(complaint, llm).model_dump_json(indent=2))
        except ValueError as error:
            print(f"Error: {error}", file=sys.stderr)


if __name__ == "__main__":
    main()
