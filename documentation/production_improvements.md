# Production improvements

**Both tasks**

- Sign-in and roles, so each record shows who created it.
- A shared rate limit. The current one counts per server instance.
- A paid LLM plan, with higher limits and no use of input for training.
- Monitoring of LLM errors, response times and cost.
- Rules for how long complaint text and logs are kept.

**Task 1**

- PostgreSQL with migrations, so records survive restarts and several servers can write.
- A set of real complaints labelled by technicians, to measure accuracy before a prompt or model change.
- A review queue for Unknown and High complaints, where a technician can correct the result.
- An equipment list, so a complaint is linked to a machine and priority can reflect how critical it is.

**Task 5**

- Permission checks for each tool, and human approval for any tool that changes something.
- A comparison of the numbers in the final sentence with the tool results.
- A currency field and decimal arithmetic for amounts that go into accounts.
- Logs sent to central storage, with personal data removed.
