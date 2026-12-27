# Task 5: Structured Tool Calling

An LLM reads a request and decides whether one of three Python functions is needed. The program validates the arguments, runs the function, gives the result back to the model and returns structured output.

| Function | Result |
| --- | --- |
| `calculate_downtime(hours, cost_per_hour)` | Total downtime cost |
| `estimate_repair_cost(parts_cost, labor_cost)` | Total repair cost |
| `generate_summary(report_text)` | The two most representative sentences of the report |

## Files

| File | Job |
| --- | --- |
| `main.py` | Command line |
| `llm_handler.py` | The loop between the model and the tools |
| `executor.py` | List of tools, argument checks, function calls |
| `schemas.py` | Pydantic schemas for arguments and output |
| `functions.py` | The three functions |
| `logger.py` | JSON Lines log |

## Usage

Run from the repository root, after the setup in the [main README](../README.md). This task needs `LLM_API_KEY`.

```bash
python -m task5_tool_calling.main                 # asks for requests
python -m task5_tool_calling.main "Calculate the downtime cost for 8 hours at 1500 per hour"
python -m task5_tool_calling.main --file task5_tool_calling/sample_inputs/requests.txt
```

Samples: [inputs](sample_inputs/requests.txt), [outputs](sample_outputs/).

## How it works

1. The request goes to the model with the name, description and JSON schema of each tool.
2. The model either answers directly or asks for one or more tools.
3. `executor.py` looks the name up in a fixed list. An unknown name is an error. No text from the model is ever run as code.
4. Pydantic checks the arguments in strict mode. Missing, extra, negative and wrongly typed values are rejected, and the function does not run. `"5"` is not accepted as a number.
5. The result, or the validation error, goes back to the model, which writes the final answer.
6. The loop stops after four turns if the model never finishes.

The same Pydantic schema describes the tool to the model and validates its arguments, so the two cannot drift apart.

## Log

Each request adds lines to `logs/execution_logs.jsonl`. Set `TOOL_LOG_PATH` to change that. The `event` field is one of:

- `user_query`
- `model_decision`: call tools or answer, and which tools
- `tool_arguments`: the exact text the model sent
- `tool_result`: the validated arguments with the result, or the error
- `final_response`: the complete structured output
- `stopped` or `error`: the request did not finish

## Limitations

- The numbers come from Python, but the final sentence comes from the model. Use `tool_calls` when an exact value matters.
- The summary picks existing sentences and does not rephrase them.
- Amounts have no currency field.
