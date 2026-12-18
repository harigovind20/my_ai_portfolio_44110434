# Prompt 5 - Strict JSON extraction (the project's core prompt)

**Skill practised:** getting machine-readable output with explicit rules and a closed list of allowed values.
**Evidence:** `evidence/JSON Formatting.pdf` (reason for JSON instead of CSV), `../4-ai-mini-project/core.py`

## Original weak prompt (`PROMPT_WEAK` in core.py)
```
Extract the action items from these meeting notes:

<notes>
```
Weaknesses: free-text answer, no fixed fields, nothing stops invented owners or dates, cannot be loaded into a table.

## Improved prompt (`PROMPT_STRICT` in core.py, summarised)
- Gives the attendee list and meeting date.
- Owner must be one of the attendees, else "Unassigned".
- Deadline only as `YYYY-MM-DD` for explicit dates, else "Not stated" (no guessing relative dates).
- Priority High / Medium / Low; "do not invent tasks, people or dates"; discussed-only topics are not tasks.
- Returns ONLY JSON in a fixed shape: `summary` (3 lines), `action_items`, `unanswered_questions`.
- Used with `temperature=0.2` and `response_format=json_object`.

## Measured result
Both prompts are run on the same 50 meetings by the project's test runner, so the numbers are not typed by hand:
```bash
cd ../4-ai-mini-project
python run_tests.py --variant weak
python run_tests.py --variant strict
```
Copy the two result tables from `../4-ai-mini-project/test-log.md` into this one:

| Metric (50 meetings) | Weak prompt | Strict prompt |
|---|---|---|
| Usable JSON returned | | |
| Invalid JSON | | |
| Owners not in attendee list (before validation) | | |
| Non-real due dates (before validation) | | |
| Matches the 3 hand-written references | | |

Conclusion (write after the runs; if the strict prompt did not help, say so): ______________________
