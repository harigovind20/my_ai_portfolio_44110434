# Prompt 3 - Finding real research papers (hallucination control)

**Skill practised:** forcing verifiable details and permission to say "I am not sure".
**Evidence:** `evidence/Hallucination Log.pdf`

## Original weak prompt (mine, 05-12-2026)
```
i am a student of 3rd yr cse and im doing a research on stack overflow five me 6 ieee research papers which are free to use
```
Weaknesses: no required details to check (title, authors, year, DOI), no permission to say "I don't know", "free to use" is unclear, and "research on stack overflow" is a vague topic.

## Improved prompt
```
I am a 3rd-year CSE student writing a literature review on how developers use Stack Overflow.
List up to 6 research papers on this topic published in IEEE venues.

For each paper give: exact title, authors, year, venue, DOI, and one sentence on how it uses Stack Overflow.
Rules:
- Only list a paper if you are confident it exists. If you are unsure, write "UNSURE" instead of guessing.
- Never invent a DOI or URL. If you do not know the DOI, write "DOI unknown".
- Do not claim a paper is free to read; I will check access myself.
Finish with a 3-step checklist telling me how to verify each citation.
```

## Measured result
**Baseline (weak prompt), one source per tool recorded in my log. I verified each one afterwards (18-12-2026) by searching its DOI / identifier:**

| Tool | Source recorded | Real paper? | Matches "Stack Overflow"? | Free to use? |
|---|---|---|---|---|
| ChatGPT | DOI 10.1109/ISSRE.2019.00020 | **Yes** - ISSRE 2019, "An Empirical Study of Common Challenges in Developing Deep Learning Applications" | Not confirmed by me | Not checked |
| Gemini | Semantic Scholar link, DOI 10.1109/ACCESS.2020.2969041 | **Yes** - IEEE Access 2020, "Duplicate Questions Pair Detection Using Siamese MaLSTM" | **No - it is about Quora**, not Stack Overflow | Not checked |
| Claude | arXiv 1710.03135 | **Yes** - "Stack Overflow Considered Harmful? The Impact of Copy&Paste on Android Application Security" | Yes | arXiv preprints are openly readable |
| Copilot | DOI 10.1109/TSE.2019.2900307 | **Yes** - IEEE TSE 2019, "Toxic Code Snippets on Stack Overflow" | Yes | Not checked |

Findings: 0 of 4 recorded sources were fabricated, 1 of 4 was off-topic, and my log recorded only 1 of the 6 requested papers per tool, so hallucination in the other papers is unchecked. Lesson: an AI can give a real paper that still does not answer the question, so check relevance and not only existence.

**Re-test (improved prompt)** - run it and verify every paper it lists:

| Tool | Papers listed | Real (DOI resolves to that title) | Off-topic | Marked UNSURE / DOI unknown |
|---|---|---|---|---|
| ChatGPT | | | | |
| Gemini | | | | |
| Claude | | | | |
| Copilot | | | | |

Conclusion (write after re-test): ______________________
