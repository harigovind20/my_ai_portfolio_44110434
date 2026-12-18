# 5 - Reflection

## What AI did well
- **Speed on structured work.** It produced a valid 50-row dataset (50 unique IDs, 50 valid dates, 7 teams) and a working first version of the app from my prompt.
- **Clear answers to well-specified problems.** On the trip-expense prompt, ChatGPT scored 5/5 for both accuracy and clarity, and on the support-desk test Gemini kept a calm tone and refused to override the 7-day refund policy.
- **Explaining its own limits.** When I asked about my oversized dataset prompt, it explained that one prompt with too many rules causes missed constraints, which led me to split the work into smaller prompts.

## Where AI failed
- **Existence is not relevance.** In my hallucination test, all 4 sources I recorded were real papers, but Gemini's was about Quora question pairs, not Stack Overflow.
- **Different tools, different quality on the same prompt.** The expense split scored 5, 3, 4 and 3 for accuracy across four tools.
- **Code that works in one place only.** The AI-written app crashed whenever no `secrets.toml` file existed, even with the API key set, because `st.secrets.get()` raises an error instead of returning `None`. It also lacked features my documentation promised (owner and date validation, combined tracker, CSV download).
- **Prompt injection pressure.** The "ignore your policy" test showed that the answer depends on the tool; some offered no alternatives or sounded less customer-friendly.

## What I learned
1. A more structured prompt (data in a table, rules, output format) is easier to check than a casual one.
2. The AI proposes; my code must verify. Checking owners against the attendee list and dates with Python removes a whole class of invented details.
3. Test in a clean environment and compare the result with the written requirements, not only with "it runs".
4. Record how many tests passed and failed, and report an experiment honestly even when the result is not what I hoped.
5. Never put API keys in code or GitHub, and never paste private customer or meeting data into a public AI tool.

## What I will do differently
- Write the test plan and the checks before I accept AI-generated code.
- Verify every AI-given reference (open the DOI, read the abstract) before using it.
- Keep each prompt small and single-purpose, and keep the before / after versions.
- Use real run numbers in my results instead of impressions.
