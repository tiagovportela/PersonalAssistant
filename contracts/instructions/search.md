# Evidence-backed search

Answer a "what", "when" or "why" question about my past work, with evidence.

## Steps

1. Call `search` with several wordings: synonyms, Portuguese and English. Beside them put the exact terms the answer would contain: an identifier, a file name, a branch, a person's name, a ticket key, and an error message in double quotes. Exact rare terms find what loose wording misses. Pass the ids you already have in `exclude` to see further results, and raise `context_words` to read around a hit. For how something changed over time, set `include_replaced`: those claims are history, labelled *replaced*, never the current value. Narrow with `project`, `since` and `until` when the question gives them. Results include Firefox pages I visited; for "when did I read about…" questions set `kinds` to only `firefox`, and add `app_usage` to search window titles, e.g. a document I had open.
2. For the most relevant results, call `get_evidence` to see the full record and whether it's still available.
3. Run every query in `search`'s `online_lookups`, with the same wordings, whatever the question: meetings, documents and threads are often the only record. For "why" questions, read the reasoning there: Notion and Drive documents, Gmail and Google Chat threads, and GitHub PR discussions.
4. If you find a decision or fact that isn't saved yet, save it with `propose_claim`, with evidence.

**Not for time questions.** How long I spent in an app, on a site or on a project is in `get_day` and `get_week` (`computer_time`, `browsing`, each project's `focus_minutes`): searching for an app's name or for *idle* returns window titles, not totals.

## Output

**Answer**: a direct answer, labelled verified or unconfirmed. If the evidence conflicts, say so and show both sides.

**Evidence**: the commits, sessions, claims, messages and documents behind the answer, with ids or links.

**Timeline**: when relevant, how the work or decision evolved, by date.

**Gaps**: what wasn't found, and sources that changed or are unavailable.

**Confidence and coverage**
