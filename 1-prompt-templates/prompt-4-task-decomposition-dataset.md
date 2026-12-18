# Prompt 4 - Task decomposition (one huge prompt vs small steps)

**Skill practised:** splitting a large request into focused prompts.
**Evidence:** `evidence/Task Decomposition.pdf`

## Original weak prompt (mine, 07-12-2026)
One very long prompt that asked, in a single request, for: the project overview, a 50-row CSV dataset, 15 scenario types, 13 test situations, 10 critical data rules and 9 output-format rules (full text in the evidence PDF).
Weakness: too many instructions at once; the AI can miss a constraint and I cannot tell which part failed.

## Improved approach - three focused prompts
```
Prompt A (overview):   Describe in one paragraph what the Meeting Notes Action Item Extractor does.
Prompt B (dataset):    Describe the meeting_notes.csv dataset: its 5 columns, scenarios and edge cases.
Prompt C (backend):    Describe how Python, Pandas and the Groq API process the data and validate output.
```
Then the CSV is requested separately, with only the column list, the data rules and the output format (valid CSV, no Markdown). The AI itself explained why this works: a single oversized prompt causes missed constraints and drift, and modular prompts give cleaner, more controllable results.

## Measured result
The generated dataset was checked automatically against the rules in the original prompt (checks run 18-12-2026):

| Rule in the prompt | Result |
|---|---|
| At least 50 rows | **50** |
| Exactly 5 columns, correct names | **Yes** |
| Unique meeting IDs | **50 / 50 unique** |
| Valid dates (YYYY-MM-DD) | **50 / 50 valid** |
| Loads with `pd.read_csv()` without error | **Yes** |
| Several teams | **7 teams** |
| Relative deadlines present ("tomorrow", "next Friday", "next week") | **12 notes** |
| Unresolved questions present | **5 notes with a question mark** |
| Owners are attendees | No violation found by a name-pattern check (the one hit, M033, is a question "Who will present...?", not an owner) |
| Notes are detailed | Notes are only **270-389 characters** long, so shorter than real meeting notes |

Comparison with the one-shot attempt: I did not record the output of the single oversized prompt, so there is no before/after number for it. This row is left honestly empty: ______ (fill in if you still have that attempt).
