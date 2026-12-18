"""Core logic for the Meeting Notes Action Item Extractor.

No Streamlit imports here, so the validators can be unit-tested offline
and re-used by run_tests.py.

Design rule: the AI proposes, Python verifies.
  * An owner must be a listed attendee, otherwise "Unassigned".
  * A due date must be a real YYYY-MM-DD date, otherwise "Not stated".
"""
import json
import re
from datetime import datetime

MODEL = "openai/gpt-oss-20b"
UNASSIGNED = "Unassigned"
NOT_STATED = "Not stated"
VALID_PRIORITIES = ("High", "Medium", "Low")

# Values the model may return that already mean "nobody / no date".
_NONE_LIKE = {"", "none", "n/a", "na", "null", "tbd", "unassigned",
              "not stated", "not specified", "unspecified", "unknown"}

# ---------------------------------------------------------------- prompts
# Baseline prompt (version 0): used only to compare against the strict one.
PROMPT_WEAK = "Extract the action items from these meeting notes:\n\n<<NOTES>>"

# Final prompt (version 1): strict JSON, explicit rules, no guessing.
PROMPT_STRICT = """You are an AI meeting assistant.

Meeting date: <<DATE>>
Attendees: <<ATTENDEES>>

Meeting notes:
<<NOTES>>

Extract:
1. A summary of the meeting in exactly 3 short lines.
2. Every action item with task, owner, deadline and priority.
3. Open questions that were raised but have no owner or decision.

Rules:
- The owner MUST be exactly one of the attendees listed above. If the notes
  do not clearly name an attendee as responsible, use "Unassigned".
- The deadline MUST be written as YYYY-MM-DD and only if the notes state an
  explicit calendar date. For relative words such as "tomorrow", "next Friday"
  or "next week", or if no deadline is given, use "Not stated". Never guess.
- Priority is "High", "Medium" or "Low". Use "Medium" if unclear.
- Do not invent tasks, people or dates that are not in the notes.
- A topic that was only discussed, with no commitment, is not an action item.

Return ONLY valid JSON, with no Markdown and no explanations, in this shape:
{
  "summary": ["line 1", "line 2", "line 3"],
  "action_items": [
    {"task": "", "owner": "", "deadline": "Not stated", "priority": "Medium"}
  ],
  "unanswered_questions": []
}
"""


def build_prompt(notes, attendees="", meeting_date="", variant="strict"):
    template = PROMPT_WEAK if variant == "weak" else PROMPT_STRICT
    return (template.replace("<<NOTES>>", str(notes))
                    .replace("<<ATTENDEES>>", str(attendees))
                    .replace("<<DATE>>", str(meeting_date)))


# ------------------------------------------------------------ validators
def parse_attendees(text):
    """'A B; C D' -> ['A B', 'C D']"""
    return [a.strip() for a in str(text).split(";") if a.strip()]


def is_none_like(value):
    return str(value).strip().lower() in _NONE_LIKE


def match_owner(owner, attendees):
    """Return the attendee's full name, or 'Unassigned'.

    Accepts a full name (any case) or a first name that matches exactly one
    attendee. Anything else (invented people, groups like 'the team') is
    marked Unassigned.
    """
    if not isinstance(owner, str) or is_none_like(owner):
        return UNASSIGNED
    cleaned = owner.strip()
    for name in attendees:
        if name.lower() == cleaned.lower():
            return name
    firsts = [a for a in attendees if a.split()[0].lower() == cleaned.lower()]
    if len(firsts) == 1:
        return firsts[0]
    return UNASSIGNED


def validate_due_date(value):
    """Return 'YYYY-MM-DD' only for a real calendar date, else 'Not stated'."""
    if not isinstance(value, str):
        return NOT_STATED
    text = value.strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return NOT_STATED
    try:
        datetime.strptime(text, "%Y-%m-%d")
    except ValueError:          # e.g. 2026-02-30
        return NOT_STATED
    return text


def normalize_priority(value):
    if isinstance(value, str) and value.strip().title() in VALID_PRIORITIES:
        return value.strip().title()
    return "Medium"


def normalize_summary(value):
    """Always return a list of at most 3 non-empty lines."""
    if isinstance(value, list):
        lines = [str(v).strip() for v in value if str(v).strip()]
    else:
        parts = re.split(r"(?<=[.!?])\s+", str(value or "").strip())
        lines = [p for p in parts if p]
    return lines[:3]


def count_violations(data, attendees):
    """How many owners / dates in the RAW model output break the rules."""
    bad_owner = bad_date = 0
    items = data.get("action_items", []) if isinstance(data, dict) else []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        owner, due = item.get("owner", ""), item.get("deadline", "")
        if not is_none_like(owner) and match_owner(owner, attendees) == UNASSIGNED:
            bad_owner += 1
        if not is_none_like(due) and validate_due_date(due) == NOT_STATED:
            bad_date += 1
    return {"invalid_owners": bad_owner, "invalid_dates": bad_date}


def clean_result(data, attendees):
    """Validate raw model output. Raises ValueError if the structure is wrong."""
    if not isinstance(data, dict):
        raise ValueError("Model output is not a JSON object")
    items = data.get("action_items")
    if not isinstance(items, list):
        raise ValueError("'action_items' is missing or is not a list")
    cleaned = []
    for item in items:
        if not isinstance(item, dict):
            continue
        task = str(item.get("task", "")).strip()
        if not task:
            continue
        cleaned.append({
            "task": task,
            "owner": match_owner(item.get("owner", ""), attendees),
            "due_date": validate_due_date(item.get("deadline", item.get("due_date", ""))),
            "priority": normalize_priority(item.get("priority", "")),
        })
    questions = data.get("unanswered_questions", [])
    if not isinstance(questions, list):
        questions = []
    return {
        "summary": normalize_summary(data.get("summary", "")),
        "action_items": cleaned,
        "unanswered_questions": [str(q).strip() for q in questions if str(q).strip()],
    }


def strip_code_fences(text):
    text = str(text).strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    return re.sub(r"\s*```$", "", text).strip()


# ----------------------------------------------------------------- model
def call_model(client, prompt, json_mode=True):
    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        **kwargs,
    )
    return response.choices[0].message.content


def extract_meeting_details(client, row, variant="strict", retries=1):
    """Run the model on one meeting row and validate the result.

    Returns {"raw": dict, "clean": dict, "violations": dict}.
    Raises json.JSONDecodeError / ValueError / API errors to the caller,
    so the UI and the test runner can count them as failures.
    """
    attendees = parse_attendees(row["attendees"])
    prompt = build_prompt(row["notes"], row["attendees"], row["meeting_date"], variant)
    last_error = None
    for _ in range(retries + 1):
        text = call_model(client, prompt, json_mode=(variant != "weak"))
        try:
            raw = json.loads(strip_code_fences(text))
            clean = clean_result(raw, attendees)
            return {"raw": raw, "clean": clean,
                    "violations": count_violations(raw, attendees)}
        except (json.JSONDecodeError, ValueError) as exc:
            last_error = exc
    raise last_error


def tracker_rows(row, clean):
    """Flatten one meeting's action items into tracker rows."""
    return [{
        "meeting_id": row["meeting_id"],
        "team": row["team"],
        "meeting_date": row["meeting_date"],
        "task": item["task"],
        "owner": item["owner"],
        "due_date": item["due_date"],
        "priority": item["priority"],
    } for item in clean["action_items"]]
