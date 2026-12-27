# Trade-offs

| Decision | Alternative | Why |
| --- | --- | --- |
| LLM classifies complaints | Keyword rules only | People describe the same fault in many ways. The cost is a slower answer that can vary. |
| Keyword rules as a backup | Return an error | A rough classification is better than a lost complaint. `classified_by` shows when it happened. |
| Forced function call for Task 1 | Ask for JSON in the prompt | The API returns the arguments separately, so there is no text to clean up before parsing. |
| Gemini free tier | A paid model | It costs nothing to run or review. Models can be busy or over their limit, so the client tries three in turn. If all fail, Task 1 falls back to rules. |
| Plain OpenAI SDK | LangChain | The loop is about 40 lines and every step is visible. LangChain would help with many more tools or providers. |
| Pydantic strict mode | Convert `"5"` to `5` | The assessment asks for strict validation. The cost is an extra model turn when a type is wrong. |
| Summary picks sentences | A second LLM call | It is free, repeatable and cannot invent facts. The result reads less smoothly. |
| SQLite | PostgreSQL | No server to install. It does not suit several servers writing at once. |
| JSON Lines log | One JSON array | A new entry is added without rewriting the file. |
| Vercel | A server that is always on | Free and simple to deploy. The disk is temporary, so saved complaints on the public site disappear when the instance restarts. Locally they are kept. |
