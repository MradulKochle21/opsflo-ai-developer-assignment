# Architecture

Both tasks can be used from the command line or the web app. The two entry points call the same functions.

## Task 1: Maintenance agent

```mermaid
flowchart TD
    A[Complaint] --> B[Check that it is not empty or too long]
    B --> C[LLM calls record_classification]
    C --> D{Valid category and priority?}
    D -- yes --> F[Insert into SQLite]
    D -- no, first time --> C
    D -- no, second time --> E[Keyword rules]
    C -- LLM not available --> E
    E --> F
    F --> G[JSON record]
```

## Task 5: Tool calling

```mermaid
sequenceDiagram
    participant U as User
    participant H as llm_handler
    participant M as LLM
    participant E as executor
    U->>H: Request
    loop At most 4 turns
        H->>M: Messages and tool schemas
        alt Model asks for a tool
            M-->>H: Tool name and arguments
            H->>E: execute(name, arguments)
            E->>E: Look up the name, validate the arguments
            E-->>H: Result or validation error
        else Model is done
            M-->>H: Final answer
        end
    end
    H-->>U: Structured output
```

`llm_handler` writes a log line at each step.

## Deployment

The web app runs as one Python function on Vercel. The LLM key is stored in the project's environment variables and is never sent to the browser.
