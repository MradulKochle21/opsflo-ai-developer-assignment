"""Command line entry point for Task 5.

python -m task5_tool_calling.main                 ask for requests
python -m task5_tool_calling.main "Downtime cost for 8 hours at 1500 per hour"
python -m task5_tool_calling.main --file requests.txt
"""

import argparse
import sys
from pathlib import Path
from uuid import uuid4

from common.llm import LLMClient, LLMError
from task5_tool_calling.llm_handler import run
from task5_tool_calling.logger import ExecutionLog


def main() -> None:
    parser = argparse.ArgumentParser(description="Answer maintenance requests with tool calling.")
    parser.add_argument("query", nargs="?")
    parser.add_argument("--file", type=Path, help="a text file with one request per line")
    args = parser.parse_args()

    try:
        llm = LLMClient()
    except LLMError as error:
        sys.exit(str(error))

    if args.file:
        queries = [line for line in args.file.read_text(encoding="utf-8").splitlines() if line.strip()]
    elif args.query is not None:
        queries = [args.query]
    else:
        queries = iter(lambda: input("Enter request (blank to quit): ").strip(), "")

    for query in queries:
        try:
            print(run(query, llm, ExecutionLog(uuid4().hex)).model_dump_json(indent=2))
        except (ValueError, LLMError) as error:
            print(f"Error: {error}", file=sys.stderr)


if __name__ == "__main__":
    main()
