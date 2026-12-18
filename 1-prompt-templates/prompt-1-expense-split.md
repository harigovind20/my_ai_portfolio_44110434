# Prompt 1 - Trip expense split (structured calculation)

**Skill practised:** giving the AI structured data and a fixed output format instead of a casual story.
**Evidence:** `evidence/Mini-project-version1-prompt.pdf`

## Original weak prompt (mine, 05-12-2026)
```
me and my friends went on a trip to pondi. hari spent 5000 on food, hussai spend 10,000 on rooms harish spent 12000 on travel like petrol and entrance tickets. so now we are not knowing how much we spent so can calculate the total amount spend split the bill and tell who much need to pay the other person how much
```
Weaknesses: no punctuation or structure, misspelt name ("hussai"), nothing says the split should be equal, and no output format is requested.

## Improved prompt
```
You are a careful accountant. Three friends went on a trip and shared all costs equally.

Expenses paid:
| Person | Paid for | Amount (INR) |
|---|---|---|
| Hari | Food | 5000 |
| Hussain | Rooms | 10000 |
| Harish | Travel (petrol, tickets) | 12000 |

Do the following, showing each step:
1. Total spent.
2. Equal share per person.
3. For each person: paid minus share (positive = is owed, negative = owes).
4. The smallest set of payments that settles everything, as "X pays Y Rs N".
5. A check line: the payments must make every balance zero.

Answer as a short table, then the payment list.
```
Correct answer (calculated by hand, used for scoring): total 27,000; share 9,000 each; Hari -4,000, Hussain +1,000, Harish +3,000; so **Hari pays Hussain 1,000 and Hari pays Harish 3,000**.

## Measured result
**Baseline (weak prompt) - recorded 05-12-2026, scored 1-5 by me:**

| Tool | Accuracy | Clarity | Observation |
|---|---|---|---|
| ChatGPT | 5 | 5 | Summarised all expenses, clear answer |
| Gemini | 3 | 3 | Expenses and splitting were unstructured |
| Claude | 4 | 3.5 | Summarised and structured |
| Copilot | 3 | 3 | Expenses and splitting not summarised properly |

**Re-test (improved prompt)** - run it in the same 4 tools and score with the same 1-5 scale. Accuracy = does the answer match the correct answer above?

| Tool | Accuracy (1-5) | Clarity (1-5) | Total 27,000? | Share 9,000? | Both payments correct? |
|---|---|---|---|---|---|
| ChatGPT | | | | | |
| Gemini | | | | | |
| Claude | | | | | |
| Copilot | | | | | |

Conclusion (write after re-test): ______________________
