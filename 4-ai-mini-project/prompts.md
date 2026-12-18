# Prompts used in this project

## A. Dataset-generation prompt (broken into smaller steps)
A single giant prompt asking for the dataset, rules and edge cases at once was too large to control, so it was split into three focused prompts: (1) the project overview, (2) the dataset specification, (3) the backend description. See `../1-prompt-templates/evidence/Task Decomposition.pdf` for the original text.

## B. Extraction prompt - baseline (`PROMPT_WEAK` in `core.py`)
```
Extract the action items from these meeting notes:

<<NOTES>>
```
Problems expected: free-text answer instead of JSON, no owner/date rules, nothing stops invented names or dates.

## C. Extraction prompt - final (`PROMPT_STRICT` in `core.py`)
Key design choices:
| Choice | Why |
|---|---|
| Attendee list and meeting date are included | Lets the model pick owners from a closed list |
| "Owner MUST be one of the attendees, else Unassigned" | Reduces invented owners |
| "Deadline only if an explicit calendar date, else Not stated" | Relative dates ("next Friday") cannot be resolved reliably |
| "Do not invent tasks, people or dates" | Direct anti-hallucination instruction |
| "A topic only discussed is not an action item" | Matches the dataset's "discussed but no decision" cases |
| JSON-only output with an example shape + `response_format=json_object` | Machine-readable result |
| temperature 0.2 | More repeatable answers |

The full text is in `core.py`; it is not copied here so there is only one source of truth.

## D. Workflow
CSV -> validate columns -> filter by date (Pandas) -> prompt per meeting -> Groq JSON -> Python validation (owner, date, priority, structure) -> combined tracker -> filters -> CSV download.
