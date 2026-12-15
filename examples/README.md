# Try csv-audit
Install one version only. In an agent that supports local skills, add the folder v2/csv-audit to its skill directory. Open a fresh session in a separate folder containing only events.csv. Use the script below as a fallback outside an agent with native skill loading.

Prompt A: Use csv-audit to query events.csv in SQLite. Identical rows are event replays, eid identifies the event. How many view events occurred? Show the SQL and its result.
Expected: 284, versus 304 raw view rows.

Prompt B: Each day is a fixed calendar day. How many unique viewers appeared on days 2 through 6 inclusive? Show the SQL.
Use python3 examples/check.py for both answers. Never give this answer key to the model. A second instructed task in the same sitting is not spontaneous repeat use.
