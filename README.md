# OpsFlo AI Developer Intern Assignment

Two AI tools for a maintenance team, written in Python, with a command line and a small web app.

| Selected task | What it does | Details |
| --- | --- | --- |
| Task 1: Intelligent Maintenance Agent | Classifies a complaint, sets a priority, returns JSON and stores it in SQL | [README](task1_maintenance_agent/README.md) |
| Task 5: Structured Tool Calling | An LLM picks a Python function, the arguments are validated, the function runs and every step is logged | [README](task5_tool_calling/README.md) |

This is one task from each group, as the assessment requires.

## Technologies

Python 3.11+, Google Gemini through its OpenAI-compatible API, Pydantic, SQLite, FastAPI, pytest. The web page is plain HTML, CSS and JavaScript.

## Folder structure

```
common/llm.py              LLM client used by both tasks
task1_maintenance_agent/   Task 1 code, sample inputs and outputs
task5_tool_calling/        Task 5 code, sample inputs and outputs
app.py                     Web API for both tasks
web/                       Web page
tests/                     Automated tests
documentation/             Architecture, assumptions, trade-offs, production improvements
```

## Installation

```bash
git clone https://github.com/MradulKochle21/opsflo-ai-developer-assignment.git
cd opsflo-ai-developer-assignment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env            # Windows: copy .env.example .env
```

## Configuration

Set `LLM_API_KEY` in `.env`. The default provider is Google Gemini, and a [free key](https://aistudio.google.com/apikey) is enough. To use another provider, also set `LLM_BASE_URL` and `LLM_MODEL`; the provider must support the OpenAI chat completions format with tool calling. `LLM_MODEL` can list several models separated by commas. If one is busy or over its limit, the next one is tried.

Without a key, Task 1 uses keyword rules and says so in its output. Task 5 needs an LLM and stops with a clear message.

## Running

Run these from the repository root.

```bash
python -m task1_maintenance_agent.main "Motor wiring is damaged"
python -m task5_tool_calling.main "Calculate the downtime cost for 8 hours at 1500 per hour"
uvicorn app:app --reload        # web app at http://localhost:8000
```

## Testing

```bash
python -m pytest
```

The tests replace the LLM with scripted replies, so they need no key or network. They cover validation, SQL storage, the fallback rules, tool execution, logging and the web API. They do not measure how well a real model classifies.

## Documentation

- [Architecture](documentation/architecture.md)
- [Assumptions](documentation/assumptions.md)
- [Trade-offs](documentation/tradeoffs.md)
- [Production improvements](documentation/production_improvements.md)
