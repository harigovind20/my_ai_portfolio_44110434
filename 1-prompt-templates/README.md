# 1 - Prompt Templates

Five prompts from my own experiments. Each file has the **original weak prompt, the improved prompt and the measured result**.

| # | Prompt | Skill | Baseline measured | Re-test of improved prompt |
|---|---|---|---|---|
| 1 | [Trip expense split](prompt-1-expense-split.md) | Structured input and output | Yes (4 tools, 1-5 scores) | Table ready - fill after running |
| 2 | [Support reply + prompt injection](prompt-2-support-policy-injection.md) | Trusted rules vs untrusted text | Yes (4 tools) | Table ready - fill after running |
| 3 | [Research papers / hallucination](prompt-3-research-papers-hallucination.md) | Verifiable output, "I'm unsure" | Yes, and every source verified | Table ready - fill after running |
| 4 | [Task decomposition](prompt-4-task-decomposition-dataset.md) | Splitting big prompts | Dataset audited against the rules | No numbers for the one-shot attempt |
| 5 | [Strict JSON extraction](prompt-5-json-extraction.md) | Structured output | Run `run_tests.py` | Run `run_tests.py` |

## Evidence folder
Original write-ups of my experiments, kept unchanged in `evidence/`: tool comparison, hallucination log, JSON formatting, task decomposition, token calculation and the basic-prompt test.

**Token calculation takeaway (from `evidence/Token Calculation.pdf`, tool: platform.openai.com/tokenizer):** in my 5 samples, plain text was cheap (`hello good morning`: 18 characters -> 3 tokens), while code, symbols and mixed text and characters produced more tokens per character (`System.out.print("generative ai")`: 33 characters -> 9 tokens; `!@#$%^&*hello`: 13 characters -> 7 tokens). So clean, plain prompts cost fewer tokens than prompts full of symbols.
