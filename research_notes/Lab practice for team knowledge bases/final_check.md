# Final check of the finished report

After the report was written, two readers went through the finished text. One checked its quotations, numbers and dates against the saved source pages, the research notes and the proposal (the fact check, findings F1 to F20). The other read it cold for consistency and fairness, using the notes only to settle doubts (the cold read, findings C1 to C25). Both were read-only. File names in their evidence refer to saved copies of the source pages and of the proposal in the review's working folder, which is not part of this repository.

None of the 45 findings changed a verdict. Several were made by both readers (C1 and F4, C7 and F6, C16 and F11, C23 and F9; F10 overlaps C1). Each finding is listed below with what was done about it. Every finding that could be checked was confirmed against the saved pages before the report was changed.

## Other corrections made in the same pass

- **A date the finding also had wrong.** OpenAI's guide on managing AI investments is dated 14 July 2026 on the page; see F20.
- **Anthropic's recipe for agent-written knowledge.** The report had called it "the labs' recipes". It is one Anthropic cookbook recipe, which asks agents to note when and how each fact was verified, to keep exact identifiers and values, and to show conflicts with their dates and sources. The sentence now says so.
- **Depth labels.** arXiv 2609.30813 and arXiv 2607.26497 are now labelled as read in abstract, since only their abstracts are saved and every figure used is in them. The bullet on the retrieval study under What could not be verified was changed to match.
- **Which Wiki.js version.** The proposal names none. The report now says it is read as version 3 because the built-in MCP server the proposal describes is documented for that version, and the 2.x pages opened describe none.
- **The first-hand observation** in the fact table now says how and when it was made.

## Quotation checks

- **Before the verdicts were fixed.** A script searched the saved source pages for the 44 quotations in the structured findings of four research threads and found every one.
- **On the final text, after these corrections.** A script extracted every quoted string of 18 characters or more from the report (125 distinct strings) and searched the saved pages and the proposal (423 files). 108 were found verbatim. The 17 not found are: five headings that give the critiques in the report's own English, one phrase of the report's own, five artefacts of pairing quotation marks across a sentence that contains a nested quotation, and six cells of the proposal's comparison tables whose text wraps across lines in the extracted text. Each of the six was confirmed by reading the proposal.
- **Privacy and authorship.** The report and every note were searched for the name of the proposal's author, the company's name and domain, and the user's name and address: no match. No placeholder, scratch path or statement of authorship by an AI tool remains.

## Fact check: summary

I read the whole report, the proposal text, the full Wiki.js fact-check note, the opening sections of the other two fact-check notes, the summary of the opposing reviews, and searched the saved pages and notes for about 110 quotations, numbers and dates (28 of the 45 tool calls used). Almost every quotation, number and date is on disk and says what the report says: all proposal quotes match the proposal, the Wiki.js statements match the saved documentation and API description, and the fact table matches the three fact-check notes. I found no high-severity error. There are 20 findings: six of medium weight (a conventions page longer than the 6,000 characters the Guidelines Page passes to agents, one study used against embeddings when its abstract blames the keyword half, advice from one lab attributed to "the labs", a branch-protection rule that does not account for the wiki's own commits, a percentage quoted without its condition, and one statement firmer than the report's own caveat) and fourteen low ones (small overstatements, two internal inconsistencies, a wrong page cited). Nothing in the saved pages I opened read like an instruction to me.

## Fact check: findings

### F1 (medium). Critique 1: "there is no ontology" (What to do); also What to add, item 6

- Sentence: Write one conventions page of 100 to 200 lines (where each kind of page goes, naming, what agents may create or edit, quote or link sources instead of summarising them) and register it as the Guidelines Page.
- Problem: Asks for something the tool does not carry as written. The Guidelines Page passes at most 6,000 characters to an agent, and only if the token's owner can read the page. A page of 100 to 200 lines will normally be longer than that, and the report never mentions the limit. The phrase "handed to every connected agent" elsewhere has the same gap.
- Evidence: wj/dev_mcp.txt: "Up to 6,000 characters are included. An assistant receives the page only if its token's owner can read it." Same point in factcheck_wikijs.md, L7.
- Suggested fix: Write one conventions page that fits in about 6,000 characters, because that is all the Guidelines Page passes to an agent, and only when the token's owner can read the page; put longer rules on linked pages and register the short page as the Guidelines Page.
- What was done: Applied. The conventions page now has to fit the 6,000 characters the tool passes to an assistant and be readable by everyone (critique 1, What to add item 7); critique 1's description of the Guidelines Page and critique 2's "instructs every connected agent" were reworded.

### F2 (medium). Critique 4: "why keyword search only, isn't best practice hybrid?"

- Sentence: In the one study that compared real with synthetic questions, real ones averaged 6.8 words against 15.7 and the hybrid configuration chosen on synthetic questions did not pay (independent, abstract; [arXiv 2609.14579](https://arxiv.org/abs/2609.14579)).
- Problem: Setting described unfairly. The sentence sits under "Embeddings are not the only remedy, and they would not settle it", but the abstract says it was the keyword (sparse) half that failed to help short real questions. The research note itself says this cuts against keyword search for people.
- Evidence: corpus3/a14579.txt: "the sparse retrieval component benefited long synthetic questions but not short authentic ones". retrieval_search.md: "it was the keyword component, not the dense one, that stopped paying. That cuts against "keyword is enough for people"."
- Suggested fix: In the one study that compared real with synthetic questions, real ones averaged 6.8 words against 15.7, and the hybrid setup chosen on synthetic questions did not pay on real ones because its keyword half helped long synthetic questions and not short real ones. This is a reason to test with real questions, and it counts against keyword search for people, not against embeddings.
- What was done: Applied. The sentence now says that tuning on synthetic questions picked a slower hybrid retriever whose keyword half helped long synthetic questions and not short real ones, and that this counts against keyword matching for short questions, not against embeddings.

### F3 (medium). Opening summary (second paragraph); also the at-a-glance table, row 4

- Sentence: The labs pair keyword with semantic matching when they build an index for people, and they advise agents working over a small set of files to start without embeddings, which is what the proposal does.
- Problem: Wrong attribution by generalising. The advice to start with agent-driven search comes from one lab, Anthropic. No OpenAI, Microsoft or Google guidance saying this is cited, and the research note lists OpenAI's own data agent as using embeddings.
- Evidence: retrieval_search.md: "Anthropic's stated advice is "starting with agentic search, and only adding semantic search if you need faster results or more variations"", and its list of lab systems includes "OpenAI's own data agent (embeddings)". The quote is in corpus3/agentsdk.txt.
- Suggested fix: The labs pair keyword with semantic matching when they build an index for people. Anthropic advises people building agents to start with agent-driven search and add semantic search only when needed, and one independent study agrees at small sizes; that is what the proposal does.
- What was done: Applied in the opening, row 4 of the table, critique 4's verdict, What the proposal gets right (item 3) and the conclusion: the advice for agents is Anthropic's, with one independent study.

### F4 (medium). What to add to the proposal, item 2; also Critique 2 (What to do)

- Sentence: **A protected main branch.** A reviewed pull request for every direct commit, no force-push, secret scanning, because changes from Git are accepted even on locked pages (critiques 2 and 3).
- Problem: Not supported and unclear. The wiki itself writes every browser save to the main branch as a commit, so a rule that every commit needs a reviewed pull request would also stop the wiki's own sync unless its account is exempt. The report does not say this, the Git storage page is a stub, and nothing was tested. "A pull request for every direct commit" is also self-contradictory wording.
- Evidence: proposal.txt: "an edit in the wiki arrived on GitHub as a commit. Each wiki save is one commit under the editor's name." wj/admin_storage.txt: "Documentation coming soon". The report's own item 11: "Pull-request review does not cover edits made in the browser."
- Suggested fix: Protect the main branch: no force-push, secret scanning, and a reviewed pull request for changes that people or agents make through Git. The wiki's own sync account must still be allowed to push, and whether Wiki.js 3 works with a protected branch is undocumented and has to be tested first.
- What was done: Applied with C1, in critique 2's What to do and What to add item 2: changes made through Git reach main by reviewed pull request, the wiki's sync credential is the one identity allowed to push, and the arrangement is to be tested on the instance first.

### F5 (medium). Critique 2 (Review by people is necessary and weak by default)

- Sentence: 71.9% of the changes received no substantive review, people gave rubber-stamp approvals 18.9% of the time, and AI reviewers recovered 1.3% to 3.9% of the concerns people raised
- Problem: Number stated without its condition. The 18.9% applies only to the changes that did get a review, not to all changes.
- Evidence: ipp/instr_review.txt: "71.9% of changes receive no substantive review. Where review does occur, humans give rubber-stamp approvals 18.9% of the time".
- Suggested fix: 71.9% of the changes received no substantive review; where a review did happen, people gave rubber-stamp approvals 18.9% of the time; and AI reviewers run against a benchmark recovered 1.3% to 3.9% of the concerns people raised.
- What was done: Applied.

### F6 (medium). The risk the critiques did not raise (last paragraph)

- Sentence: Notifications from hosted scheduled tasks exist, tasks can be started by an HTTP request, and one outbound-only runner inside the VPN gives hosted sessions reach to internal systems.
- Problem: Stated more firmly than its source and than the report's own caveat. The fact table and "What could not be verified" both say it was not confirmed that notifications cover scheduled tasks on the Team plan.
- Evidence: The report's fact table: "Whether that covers scheduled tasks on the Team plan was not confirmed." factcheck_claude_selfhosted_agents.md lists as unverified "Whether push and email completion notifications for scheduled tasks are available on the Team plan specifically".
- Suggested fix: Notifications from hosted tasks are documented, though it was not confirmed that they cover scheduled tasks on the Team plan; tasks can be started by an HTTP request; and one outbound-only runner inside the VPN gives hosted sessions reach to internal systems.
- What was done: Applied with C7.

### F7 (low). Critique 4 (Two of the weaknesses are facts, not risks)

- Sentence: Each page is indexed with the dictionary of its own locale, so a Portuguese question matches an English page only on tokens that survive stemming unchanged: product names, codes, some cognates.
- Problem: Stated more firmly than the documentation. The search page names only trigram matching, the report itself says the ranking function is undocumented, how a query is parsed is not documented, and the fact-check note says stemming behaviour is general PostgreSQL knowledge. Nothing was tested.
- Evidence: wj/admin_search.txt: "It relies on PostgreSQL's pg_trgm extension for trigram text matching." factcheck_wikijs.md P4: "That PostgreSQL language dictionaries stem words is general PostgreSQL knowledge, not something opened in this session."
- Suggested fix: From the documentation, each page appears to be indexed with the dictionary of its own locale, so a Portuguese question should match an English page mainly on words that are the same in both languages (product names, codes, some cognates); how trigram matching changes this is undocumented and untested.
- What was done: Applied. The report now says the API documents a dictionary per locale, and that what trigram matching recovers is undocumented and untested.

### F8 (low). Critique 5: "where are the success metrics?"

- Sentence: Both OpenAI and Anthropic guard their own knowledge systems with fixed sets of questions and reference answers.
- Problem: Overstated for Anthropic. The OpenAI source describes a standing check on an internal system. The Anthropic source is a research experiment that used a question set, not a description of how Anthropic guards an internal knowledge system.
- Evidence: metrics_pilot_design.md A3: "Anthropic's wiki experiments used three direct measures"; corpus/memory.txt: "We created an evaluation set of 25 questions about this corpus". OpenAI: corpus/dataagent.txt, "curated sets of question-answer pairs".
- Suggested fix: OpenAI guards its in-house data agent with fixed sets of questions and reference answers, and Anthropic measured its wiki experiments with fixed question sets.
- What was done: Applied.

### F9 (low). The risk the critiques did not raise (What the labs put first) and Critique 2

- Sentence: because people approve "roughly 93% of permission prompts" (Anthropic)
- Problem: Internal inconsistency a reader will notice. Critique 2 gives 97% for the same behaviour from the same vendor. Both figures are in saved Anthropic pages, but the report does not say they are two figures from different dates.
- Evidence: Report, Critique 2: "People approved 97% of per-action permission prompts in one vendor's coding sessions". ipp/automode_default.txt: "users approve 97% of permission prompts in Claude Code"; corpus3/anth_contain.txt: "roughly 93% of permission prompts".
- Suggested fix: because people approve nearly all permission prompts (Anthropic reported roughly 93% in May 2026 and 97% in August 2026)
- What was done: Applied with C23, in critique 2 and in the security section.

### F10 (low). Critique 3 (What to do) against What to add, items 2 and 8

- Sentence: secret scanning on the mirror; force-push limited to an administrator; the steps for taking something out of the database, the mirror, clones and backups
- Problem: Internal contradiction. Item 2 of "What to add" says "no force-push", while Critique 3 says force-push is limited to an administrator, and the removal procedure in item 8 needs history to be rewritten.
- Evidence: Report, What to add, item 2: "A reviewed pull request for every direct commit, no force-push, secret scanning"; item 8: "The steps for taking something out of the database, the mirror, clones and backups".
- Suggested fix: Use one wording in both places: force-push is blocked for everyone except a named administrator, who uses it only for the removal procedure.
- What was done: Applied. One wording in critique 3 and What to add item 2: force-push blocked for everyone except one named administrator, who uses it only for removals.

### F11 (low). What the proposal gets right, item 6

- Sentence: **Mail, calendar and Drive stay in place behind per-person connectors, and nothing is ingested automatically.**
- Problem: Internal contradiction and not in the proposal. The proposal never says nothing is ingested automatically, and Critique 2 of the report says the proposal "already contains one automatic capture" (meeting notes and transcripts).
- Evidence: Report, Critique 2: "The proposal already contains one automatic capture. Turning on Claude Meetings makes an assistant join calls from the calendar". The proposal only says: "Org connectors; each person signs in with their own Google account."
- Suggested fix: Mail, calendar and Drive stay in place behind per-person connectors, and the proposal sets up no automatic ingestion into the wiki; meeting transcripts are the one automatic capture it turns on.
- What was done: Applied with C16.

### F12 (low). Critique 4 (It does not hold for an agent searching a small corpus)

- Sentence: Its often-cited hybrid result, a 49% cut in failed retrievals from combining embeddings with BM25, is measured against embeddings alone and never against keyword search alone
- Problem: Number attributed to the wrong cause. The 49% comes from adding generated context to each chunk and then combining embeddings with BM25; 35% of it comes from the context step alone. The baseline statement is correct.
- Evidence: corpus/dl_ctxret.txt: "Contextual Embeddings reduced the top-20-chunk retrieval failure rate by 35% (5.7% → 3.7%). Combining Contextual Embeddings and Contextual BM25 reduced the top-20-chunk retrieval failure rate by 49% (5.7% → 2.9%)."
- Suggested fix: Its often-cited result, a 49% cut in failed retrievals from adding context to each chunk and combining embeddings with BM25 (35% from the context step alone), is measured against embeddings alone and never against keyword search alone.
- What was done: Applied.

### F13 (low). Critique 1: "there is no ontology"

- Sentence: Graph indexes stayed below plain keyword ranking across 28 corpus sizes (independent, carried over from the earlier review's full-text reading; [arXiv 2607.26497](https://arxiv.org/abs/2607.26497)).
- Problem: Stated a little more firmly than the saved abstract. The study has 28 sizes, but graph indexes could not be built at the larger ones; only their scalable variants were compared, at the sizes they shared with BM25.
- Evidence: corpus3/a26497.txt: "graph-based RAG encounters construction walls before deployment scale and its scalable variants remain below BM25 at shared tiers".
- Suggested fix: In a study of 28 corpus sizes, graph indexes could not be built at the larger sizes, and their scalable variants stayed below plain keyword ranking wherever both were measured.
- What was done: Applied. The label was also changed from carried over to abstract, since the figures used are in the saved abstract.

### F14 (low). Critique 4 (The premise is true for products that build an index)

- Sentence: OpenAI's file search retrieves "through semantic and keyword search", with tunable weights and a reranker on by default ([OpenAI docs](https://developers.openai.com/api/docs/guides/tools-file-search)).
- Problem: Wrong page cited for one part. The saved file-search page has the quote and the weights but no mention of a ranker; the default ranker is in a different saved OpenAI page (the retrieval guide).
- Evidence: corpus/filesearch.txt has "embedding_weight" and "text_weight" and no "ranker". corpus/retrieval.txt: "The `ranker` field defaults to `auto`."
- Suggested fix: OpenAI's file search retrieves "through semantic and keyword search" with tunable weights (file search guide), and its retrieval guide says the ranking step is on by default.
- What was done: Applied. The retrieval guide is cited for the ranking default.

### F15 (low). Critique 1: "there is no ontology"

- Sentence: In the first systematic study of file-based agent memory, "no agent we measure converts organization itself into better answers" (independent, abstract; [arXiv 2607.26637](https://arxiv.org/abs/2607.26637)).
- Problem: "First systematic study" is the authors' own description, stated here as fact.
- Evidence: ipp/abs_2607.26637.txt: "We present the first systematic exploration of filesystem-based memory for LLM agents."
- Suggested fix: In what its authors call the first systematic exploration of file-based agent memory, "no agent we measure converts organization itself into better answers".
- What was done: Applied.

### F16 (low). Critique 3 ("With Git, nothing anyone does can erase the record" is wrong in both directions)

- Sentence: Inside the wiki, a page "can still be recovered from the history, unless the history has been purged by an administrator", and the audit log is kept 90 days by default ([Wiki.js docs](https://docs.js.wiki/admin/utilities)).
- Problem: Wrong page linked. Both facts are correct, but the quote is from the pages guide and the 90 days is from the audit-log page; the linked utilities page holds the purge description.
- Evidence: Quote found in wj/guide_pages.txt; "90 days" found in wj/admin_audit.txt; wj/admin_utilities.txt holds "a discarded version cannot be brought back".
- Suggested fix: Keep the sentence and cite the three pages: the pages guide for the quote, the audit-log page for the 90 days, and the utilities page for the purge.
- What was done: Applied. The pages guide, the utilities page and the audit-log page are each cited for their own statement.

### F17 (low). Critique 2 (What to do); also What to add, item 1

- Sentence: Keep agent tokens read-only by default, grant write scope per person and need, and never give an assistant a token from an administrator account.
- Problem: Asks for a control the tool does not document. The report itself says the choice of scope "is each member's". The documentation gives an administrator a switch per tool group for everyone and the power to delete a user's tokens, and no way to grant write scope per person; only page permissions limit what a token can write.
- Evidence: wj/dev_mcp.txt: "The user can further limit access by selecting specific access scopes."; "There is one switch per tool group"; "An administrator can also delete a user's tokens from the user editor."
- Suggested fix: Make it a written rule that agent tokens stay read-only unless a named person needs write scope, and back it with page permissions, because each member chooses a token's scope and an administrator can only switch write tools off for everyone or delete a token.
- What was done: Applied in critique 2's What to do and What to add item 1.

### F18 (low). Critique 3 (Most of the gap is in the proposal, and part is in the tool)

- Sentence: Ownership, lifecycle rules and page locks are recorded in no version, so they live only in the database and never reach Git.
- Problem: Internal contradiction in firmness. "Recorded in no version" is documented; "never reach Git" is an inference, and the report says elsewhere that how the Git mirror treats page properties is unknown.
- Evidence: Report, How far this evidence can be trusted: "how the Git mirror treats page properties, conflicting edits and history purges is unknown". factcheck_wikijs.md P7: whether metadata is "written into the Markdown files is undocumented (storage stub)".
- Suggested fix: Ownership, lifecycle rules and page locks are recorded in no version, so they almost certainly live only in the database and do not reach Git; the Git storage page is a stub and this was not tested.
- What was done: Applied in critique 3 (twice) and in the fact table.

### F19 (low). Critique 3 (Most of the gap is in the proposal, and part is in the tool)

- Sentence: An owner can mark a page reviewed without editing it, which clears the banner and restarts the clock.
- Problem: Narrower than the documentation. Anyone with edit rights on the page can do this, and it needs only a write-scoped token, so an agent with a write token could clear the stale banner too. This weakens the review rule the report recommends.
- Evidence: wj/api/openapi.json, "Mark a page as reviewed": "For one of the page's owners, or anybody holding `write:pages` or `manage:pages` on it." and "Personal access token scope: `pages:write`".
- Suggested fix: An owner, or anyone with edit rights on the page including an agent with a write token, can mark a page reviewed without editing it, which clears the banner and restarts the clock.
- What was done: Applied, with its consequence: an agent holding a write token could clear a stale banner.

### F20 (low). Critique 5: "where are the success metrics?"

- Sentence: (guidance, full text; [OpenAI, 2026-12-09](https://openai.com/index/managing-ai-investments-in-agentic-era/))
- Problem: Date unclear. The note records two page times for this source and the report uses the later one, which is probably the date of an update, while other sources are cited by publication date.
- Evidence: metrics_pilot_design.md: "page times 2026-11-19 and 2026-12-09".
- Suggested fix: Cite it as OpenAI, 2026-11-19, updated 2026-12-09.
- What was done: Not applied as suggested, because the suggested dates were also wrong. The page prints 14 July 2026 above its title; 2026-12-09 and 2026-11-19 are the dates of related posts listed under "Keep reading". The report now cites 2026-07-14, and metrics_pilot_design.md is corrected. The same check showed that the other OpenAI and Anthropic dates in the report match the dates printed on their pages.

## Fact check: checked and held

- Every quotation from the proposal in the report (about 30, including all fact-table rows) matches proposal.txt; nine pages, dated 15 December 2026, 40 people, pilot of 3 to 5.
- Anthropic wiki experiment figures (24 and 25 questions; 48%, 53%, 61%; 87% against 73%; 41 of 57 and 57 of 57; no clear gain where one document sufficed) match corpus/memory.txt.
- OpenAI harness quotes (system of record, about 100 lines, three to seven engineers, linters and doc-gardening, automerged tidying pull requests, "should not be assumed to generalize") match corpus/harness.txt.
- SharePoint Knowledge Base quotes and the four failure modes match corpus3/r_spkb.txt; the note records the page as updated 2026-11-02.
- Enterprise search, company knowledge, Copilot permission and connector quotes match ipp/s5, s4, s6 and s8 files; enterprise search is available on Team plans.
- Review study figures 2,870, 2,246, 71.9% and 1.3% to 3.9% match ipp/instr_review.txt and ipp/abs_2611.18582.txt.
- Paper figures hold: 0.97 to 0.99 (ipp/abs_2609.30813.txt), 94% and 39% to 77% (ipp/abs_2605.06635.txt), 70.3% (corpus2/arx10265.txt), over 20% (ipp/abs_2602.11988.txt), 13-48% (corpus3/a30612.txt), 6.8 and 15.7 words (corpus3/a14579.txt), 85-100% (corpus3/abs_2605.01970.txt).
- The developer trial figures (16 developers, 246 tasks, 20% estimated, 19% slower) match corpus2/metr_abs.txt.
- Scaling study quotes, 28 tiers, about 10 million tokens and 39 times the query tokens match corpus3/a26497.txt; GraphRAG at about a thousand times the lazy variant matches corpus/dl_lazy.txt (0.1%).
- Security section: 24 of 25 exfiltrations in an internal red-team exercise, the egress-control and capability-grant quotes (corpus3/anth_contain.txt), the resignation-letter demonstration (corpus3/oai_atlas.txt), the rule of two (corpus3/sw_ro2.txt), and both Hermes policy quotes (corpus2/hermes_SECURITY.txt) hold.
- Wiki.js search: "relies on PostgreSQL's pg_trgm extension" (wj/admin_search.txt), "Postgres full-text search over the pages of a site, ranked by relevance" (wj/api/openapi.json), no vector option and an open pgvector request (wj/api/ideas_all.jsonl).
- Wiki.js lifecycle and ownership: trigger on days since last content update, banner, owner notification, the 90-day example (wj/guide_page-properties.txt); rules set per page, one banner rule, no version records them (wj/api/openapi.json); per-path default is an open request (wj/ideas/automatic-rules-on-pages.txt).
- Wiki.js writes: token dialog read-only by default, write tool groups on by default, reason on every write, AI badge with token owner as author, version check, Guidelines Page an ordinary page (wj/dev_mcp.txt); agent-created pages published by default with a draft setting (wj/api/openapi.json).
- Wiki.js approvals, locks and history: suggestions only from read-only users on existing pages (wj/guide_suggest-edits.txt, wj/admin_approvals.txt); Git changes accepted on locked pages (wj/guide_page-properties.txt); history purge and 90-day audit log (wj/admin_utilities.txt, wj/admin_audit.txt); released 2026-11-01 as a complete rewrite, seven stub pages (wj/blog_release.txt).
- The fact table rows match the three fact-check notes (factcheck_wikijs.md, factcheck_claude_selfhosted_agents.md, factcheck_notion_drive_automation.md), and the report's account of the two opposing reviews matches opposing_reviews.md; all source dates in the report match the dates recorded in the notes.

## Fact check: not checked

Not checked, with reasons. (1) The claim that a script found all 44 quotations: no record of the count is on disk in the places I looked. (2) Statements that rest on search snippets only (Notion, Google Drive, Workspace Studio, Zapier, Make, OpenClaw advisory counts, EU regulators, GitHub Copilot Memory): the saved files for several of these are 109-byte refusal stubs, so I could only confirm the report matches the notes. (3) Meta's own page on the rule of two: refused; only the secondary source was checked. (4) arXiv 2609.30813 and 2607.26497 are labelled full text or carried over, but only their abstracts are saved; the figures I checked are in the abstracts. (5) Not searched for lack of budget: the Microsoft statement that every indexed item carries its access list, the description of Microsoft's IQ layers and Google's Knowledge Catalog, the cookbook wording on sources, dates and conflicts, the per-lab attributions in "What the labs put first" beyond the one note line that lists them, Hermes transport details, and the detail sections of the Notion, Drive and n8n note after N4 (I read its bottom line and verdict table, and the n8n integrations section). (6) The n8n pages in pages/ were not opened directly. (7) Nothing was run on a Wiki.js instance; whether a protected branch blocks the wiki's sync is my reading of the proposal's test description, not a tested fact. No saved page I opened contained text that read like an instruction to me; one note mentions a navigation banner for agents on the n8n documentation pages, which I did not open.

## Cold read: summary

I read the whole report and the whole proposal, compared every quotation the report takes from the proposal with the proposal text, and compared the report's verdicts, numbers and recommendations across its sections. I used the research notes and the saved Wiki.js pages only to settle doubts, in about 20 targeted searches. The body verdicts on the five critiques are consistent between the table, the sections and the opening, and the proposal quotations are exact. The problems are mostly in the conclusion and in the list "What to add to the proposal". The conclusion brings back two charges that the report's own method paragraph says were withdrawn, and names "three cheapest steps" that do not match the ranked list. Several recommendations cannot be carried out as written or conflict with each other, and one of them (a pull request for every commit to main) clashes with how the wiki itself writes to Git. I found no leftover placeholder, no name from the proposal, and no sentence that presents an AI tool as the author.

## Cold read: findings

### C1 (high). What to add to the proposal (Before the first stage starts, item 2)

- Sentence: **A protected main branch.** A reviewed pull request for every direct commit, no force-push, secret scanning, because changes from Git are accepted even on locked pages (critiques 2 and 3).
- Problem: Not actionable as written, and it conflicts with the tool and with another section. The wiki itself commits straight to main on every save, so a rule that every commit to main needs a reviewed pull request would also stop the wiki's own sync unless that one identity is exempted; the report never says so (no mention of an exemption anywhere). "A reviewed pull request for every direct commit" also contradicts itself, since a direct commit is one that does not go through a pull request. And "no force-push" here differs from the critique 3 section, which says "force-push limited to an administrator" and needs a history rewrite for its removal procedure.
- Evidence: proposal.txt: "an edit in the wiki arrived on GitHub as a commit. Each wiki save is one commit under the editor's name." Report, critique 3: "secret scanning on the mirror; force-push limited to an administrator; the steps for taking something out of the database, the mirror, clones and backups". Report, item 2 of 'What the proposal gets right': "the two-way sync the design depends on is not yet documented".
- Suggested fix: A protected main branch: changes made by people reach main only through a reviewed pull request, the wiki's own sync is the one identity allowed to push directly, force-push is limited to an administrator (the removal procedure needs it), and secret scanning is on. Check on the test instance that the two-way sync still works under these rules, because the Git sync is undocumented.
- What was done: Applied with F4.

### C2 (medium). Conclusion

- Sentence: The other three are right about the gap and outrun the evidence only where they reach for more machinery: a formal ontology, automatic publishing, a ledger of claims modelled on the reviewer's own single-owner system, or a semantic index before anything has been measured.
- Problem: Harsher than the sections, and it restates the critiques. Critique 1 says only "ontologia não existe" and never asks for a formal ontology. Critique 2 asks whether ingestion should be automatic ("A ingestão não devia ser automática?"), not whether pages should be published without review. Critique 4 is a question. The report's own method paragraph says this framing was found unfair and removed from the verdicts, and the critique 2 section calls the three questions fair.
- Evidence: Report, 'How far this evidence can be trusted': "Both found that the draft granted each critique its diagnosis and then called it an overreach for a remedy its author had not proposed, so the verdicts on critiques 1, 2, 3 and 5 were reworded." Report, critique 2 verdict: "the gap is real and the three questions are fair".
- Suggested fix: The other three are right about the gap. Critique 1 does not say which kind of ontology it means, and critiques 2 and 4 are put as questions. The evidence answers yes to a source for each fact and to automatic drafting behind a reviewer. It does not support a formal ontology, publishing without review, a ledger of claims for 40 writers, or a semantic index before anything has been measured.
- What was done: Applied in the conclusion.

### C3 (medium). Conclusion

- Sentence: The three cheapest steps come first: read-only agent tokens with a protected branch, a written decision rule for the pilot, and a bilingual question set.
- Problem: Internal contradiction and unsupported claim. In the ranked list the question set is item 9, under "Before the knowledge base widens beyond the software team", not in the first group. The first group has five items, including the connector approval policy and Meetings consent, which this sentence drops. "Cheapest" has no support: the report says none of the additions was costed.
- Evidence: Report, 'What to add to the proposal': "None has been costed here." Report, 'What could not be verified': "No estimate of hours was made". Item 9 sits under the heading "**Before the knowledge base widens beyond the software team**".
- Suggested fix: Three steps to start with: read-only agent tokens with a protected branch and a written decision rule for the pilot, both before the first stage, and a bilingual question set before the wiki widens beyond the software team. None of the steps has been costed.
- What was done: Applied. The conclusion now names three steps by the stage they belong to and says none has been costed.

### C4 (medium). What to add to the proposal (Before the first stage starts, item 5)

- Sentence: **One non-engineering topic in the first stage, with pages in Portuguese.**
- Problem: Conflicts with the grouping that follows. Putting a non-engineering topic with a restricted audience into the first stage is itself widening beyond the software team, yet the owner groups, the language setup, the conventions page and the decision on write paths (items 6 to 11) are all scheduled for "before the knowledge base widens beyond the software team". The critique 1 section also says structure "can hardly affect results" in the first stage, which is no longer true once this topic is added.
- Evidence: Report, item 5: "non-engineers writing, questions in Portuguese, a topic with a restricted audience". Report, heading before item 6: "**Before the knowledge base widens beyond the software team**". Report, critique 1: "What it owes before the wiki widens beyond one team is the short version below."
- Suggested fix: One non-engineering topic in the first stage, with pages in Portuguese. For that topic only, bring forward the owner group, the language setup and the decision on write paths (items 7, 10 and 11). This is a suggestion of this report, not a lab practice.
- What was done: Applied in What to add item 6, which brings items 8, 11 and 12 forward for that topic; critique 1 now says "the first stage as proposed".

### C5 (medium). What to add to the proposal (item 11)

- Sentence: And a path with a restricted audience cannot live in a repository that everyone can clone (critiques 2 and 3).
- Problem: An important flaw in the proposal appears only as a clause in a recommendation. No section shows the evidence, the fact table does not list it, and the opening does not mention it. The report also praises cloning ("coding agents can clone it and search the files") and recommends "an agent on a clone of the files" as a test arm without this caveat. The research notes treat it as a conflict between two of the proposal's own sentences.
- Evidence: proposal.txt: "a Git repository anyone on the team can clone, back up or move" and "Permissions are per group and per path, so a topic can be open to everyone or to one team." Notes, ingestion_provenance_permissions.md line 526: "A possible conflict between two of its own sentences."
- Suggested fix: Add to the fact table or to item 2 of 'What the proposal gets right': The proposal promises both a repository "anyone on the team can clone" and topics open "to one team". Anyone who can clone the repository reads every file, so the wiki's per-path read rules protect nothing from them. A restricted topic needs its own repository or has to stay out of the mirror. This is an inference from the design and was not tested.
- What was done: Applied: a new row in the fact table, flagged as inference, a sentence in What the proposal gets right item 2, a clause in the opening and a line in What to add item 17.

### C6 (medium). The five critiques at a glance (opening paragraph 3)

- Sentence: Most of what is missing is configuration of the tool already chosen, about a page of written rules, a decision rule for the pilot, and one fixed set of test questions.
- Problem: Understates the body. The same paragraph calls security the largest gap, and the security section's main controls for the pilot (limits on outbound traffic from each VM, logs kept off the VM, an inventory of credentials, a tested switch-off) are neither in this sentence nor anywhere in items 1 to 16 of 'What to add to the proposal'. The report itself quotes a source saying outbound control is the only defence that holds.
- Evidence: Report, security section: "The only defense that holds in this situation is the environment, specifically egress controls" and "outbound traffic from each VM limited to named hosts ... tool-call logs kept off the VM ... a switch-off procedure tested once". None of these appears under "**Before the first stage starts**".
- Suggested fix: For the wiki, most of what is missing is configuration of the tool already chosen, about a page of written rules and one fixed set of test questions. The self-hosted pilot needs more: a written decision rule, limits on outbound traffic from each VM, logs kept off the VM, and a tested way to switch an agent off. (Add the same controls as an item under "Before the first stage starts".)
- What was done: Applied. The opening now names the pilot's controls, and What to add has a new item 4 with them.

### C7 (medium). The risk the critiques did not raise (last paragraph)

- Sentence: Notifications from hosted scheduled tasks exist, tasks can be started by an HTTP request, and one outbound-only runner inside the VPN gives hosted sessions reach to internal systems.
- Problem: Firmer than the report's own fact table. The table and the list of unverified points both say it was not confirmed that notifications cover scheduled tasks on the company's plan, and the runner is described elsewhere as a beta feature. This sentence is the basis for saying the case for the pilot is narrower.
- Evidence: Report, fact table: "Whether that covers scheduled tasks on the Team plan was not confirmed." Report, 'What could not be verified': "Whether push and email notifications cover scheduled tasks on that plan was not confirmed." Report, critique 4: "a self-hosted environment that is in beta".
- Suggested fix: Hosted tasks can notify a phone, though it was not confirmed that this covers scheduled tasks on the Team plan. Tasks can be started by an HTTP request. One outbound-only runner inside the VPN, a feature still in beta, gives hosted sessions reach to internal systems.
- What was done: Applied with F6; the fact-table row on self-hosted environments also says the feature is in public beta.

### C8 (medium). Critique 3: "how do we keep it current and true?"

- Sentence: The critique asks how currency and truth are guaranteed, and no lab claims a guarantee.
- Problem: Restates the critique in a way that changes it, and contradicts the verdict. "Como garantimos que ... é o mais actual e verdadeiro" ordinarily means "how do we make sure", which is how the report's own heading translates it. Reading it as a demand for a guarantee lets the report rebut something the author did not ask. The opening says this critique holds "as stated" and the conclusion says it is right "without qualification", yet the table lists "A guarantee of truth" as the unsupported part.
- Evidence: Report heading: "Critique 3: \"how do we keep it current and true?\"". Report table, row 3, 'What has no support': "A guarantee of truth; an agent that rewrites pages unattended". Report opening: "The critiques on maintenance and on metrics hold as stated."
- Suggested fix: The critique asks how the company makes sure pages are current and true. No lab claims a guarantee, so the answer is a process and not a promise. (In the table, row 3, change the cell to: "An agent that rewrites pages unattended".)
- What was done: Applied. Critique 3's paragraph was reworded, and row 3 of the table no longer lists a guarantee of truth.

### C9 (medium). Opening paragraph 2 (and the table, row 4)

- Sentence: The critique is right today about people who type into the search box, about Portuguese questions against English pages, and about PDFs.
- Problem: Credits the critique with points it did not make, and one of them contradicts the section. Critique 4 asks only why search is keyword-only and whether hybrid is best practice. The PDF gap is one the proposal lists itself, and the critique 4 section says the remedy the critique points to would not fix it.
- Evidence: proposal.txt: "Text inside PDFs isn't searchable yet". Report, critique 4: "They would not fix PDFs" and "And the proposal itself says text inside PDFs is not searchable."
- Suggested fix: Keyword search alone falls short today for people who type into the search box and for Portuguese questions against English pages, and that is where the critique has force. Text inside PDFs is a separate gap, which the proposal lists itself and which hybrid search would not fix.
- What was done: Applied in the opening and the table; critique 4 now treats PDFs as a gap in extraction.

### C10 (medium). Conclusion

- Sentence: Its choices are the ones lab practice supports, and its arguments for them are overstated: history does not make a wiki true, keyword search is the only search the product has and not a demonstrated strength, and a tool released six weeks ago cannot yet carry a five-year promise.
- Problem: Brings back a charge the report says was withdrawn. "History does not make a wiki true" implies the proposal claimed it does. The method paragraph says the proposal's text does not say that, and the critique 3 section calls the history argument fair for choosing between the three tools.
- Evidence: Report, 'How far this evidence can be trusted': "the draft charged the proposal with treating history as a guarantee of truth, which its text does not say". Report, critique 3: "\"History is the deciding row\" is a fair way to choose between three tools".
- Suggested fix: Its choices are the ones lab practice supports, and its arguments for them are overstated or incomplete: its definition of trust covers durability and attribution and leaves out whether a page is still true, "nothing anyone does can erase the record" is too strong, keyword search is the only search the product has and not a demonstrated strength, and a tool released six weeks ago cannot yet carry a five-year promise.
- What was done: Applied in the conclusion.

### C11 (medium). What to add to the proposal (Before the first stage starts, item 1)

- Sentence: the AI badge stays visible, and the weekly report of agent-made versions is sampled against sources (critique 2, security).
- Problem: Refers to things the report never introduces. "The weekly report" and "the AI badge" appear nowhere else in the report, and the critique 2 section recommends no sampling. The saved Wiki.js documentation has no weekly report (the word "weekly" does not occur in it), so the reader cannot tell whether this is a feature to switch on or a routine to create.
- Evidence: Report, critique 2 'What to do': no mention of a report, a badge or sampling. Saved docs, wj/dev_mcp.txt: "This badge can be hidden in the Admin" (the badge exists; no report is described). A search of all 11 research notes for "weekly report" found nothing.
- Suggested fix: Keep the marker that the wiki puts on assistant-made versions switched on. Once a week a named person lists those versions and checks a sample against their sources. The wiki has no built-in report for this, so the list has to be taken from page history or the API.
- What was done: Applied. What to add item 1 now describes the marker on assistant-made versions and the administration API's list of them (last seven days, at most 50). The finding's statement that the wiki has no such report was not right: the API description has one.

### C12 (medium). Critique 2 (What to do)

- Sentence: A suggestion cannot create a page, so set agent-created pages to start as drafts, which only people with edit rights see, and have an owner publish them.
- Problem: Leaves a hole. The sentence before gives everyone except the owner group read-only rights. A person with read-only rights cannot create a page, and an agent acts only with its person's rights, so the draft setting helps only agents of people who already hold edit rights. A non-owner has no way to propose a new page. This also sits badly with "edits by non-engineers", which the report uses as a measure of success.
- Evidence: Report, same paragraph: "give everyone else read-only rights there, so that they and their agents can suggest changes to existing pages". Saved docs, wj/dev_mcp.txt: "They can only perform actions the user is allowed to perform." Saved docs contain an open request titled "allow-read-only-users-to-suggest-new-pages-through-approval" (wj/ideas/).
- Suggested fix: A suggestion cannot create a page, and a person with read-only rights cannot create one through an agent either. So say how a non-owner proposes a new page, for example by asking the section owner, or in a drafts section where everyone may create pages and an owner moves them. For people who do hold edit rights, set agent-created pages to start as drafts, which only people with edit rights see, and have an owner publish them.
- What was done: Applied in critique 2's What to do.

### C13 (medium). The risk the critiques did not raise

- Sentence: **The pilot agent combines the three things the labs say must not be combined unattended.**
- Problem: Wrong attribution. The only source the paragraph gives for this rule is one company, Meta, quoted through a secondary source, and Meta is not one of the four labs the report says it judges against. The OpenAI and Anthropic passages cited nearby say other things (injection is unsolved; outbound control is the defence that holds).
- Evidence: Report, next sentences: "Meta's rule, as quoted by a secondary source, is that an agent should have at most two of those three in a session". Report, 'What could not be verified': "Meta's page was refused; the rule is quoted from a secondary source." Notes, agent_deployment_security.md, source M1, attribute the rule to Meta only.
- Suggested fix: The pilot agent combines the three things that Meta's published rule says must not be combined without supervision.
- What was done: Applied.

### C14 (medium). Critique 3 (What to do)

- Sentence: Keep superseded statements out of what search and agents read: one canonical page per topic, old pages archived and switched out of search results, Git history as the home of the old text.
- Problem: Unclear and partly beyond what the tool is shown to do. "Archived" is not a state found in the saved documentation; the documented control is a page property that hides a page from search results. The report says page properties never reach Git, so an agent reading a clone, which the report recommends as a test arm, still sees the old page. "Git history as the home of the old text" implies deleting the page, which conflicts with the "superseded-by link" the critique 1 section asks for.
- Evidence: Saved docs, wj/guide_page-properties.txt: "Include in Search Results" / "Whether to show this page in search results." Report, critique 3: "Ownership, lifecycle rules and page locks are recorded in no version, so they live only in the database and never reach Git." Report, critique 1: "Keep a small status vocabulary and a superseded-by link for decisions and policies."
- Suggested fix: Keep superseded statements out of what search and agents read. Keep one canonical page per topic. For a superseded decision or policy, keep the old page, put a superseded-by line at its top, and switch off its "Include in Search Results" property. Delete other old pages, so that only Git history holds them. The search switch lives in the wiki's database, so an agent reading a clone still sees the old page; the line at the top is what warns it.
- What was done: Applied in critique 3's What to do.

### C15 (low). What to add to the proposal (In the document itself, item 16)

- Sentence: Replace "History is the deciding row" with the reasons versioned Markdown is the right store (checks, review, portability).
- Problem: Contradicts the critique 3 section, which calls the same sentence a fair way to choose between the three tools.
- Evidence: Report, critique 3: "\"History is the deciding row\" is a fair way to choose between three tools, and versioned text is what every upkeep mechanism below runs on."
- Suggested fix: Keep "History is the deciding row" as the reason for choosing between the three tools, drop "nothing anyone does can erase the record", and add the reasons versioned Markdown suits upkeep (checks, review, portability).
- What was done: Applied in What to add item 17.

### C16 (low). What the proposal gets right (item 6; also item 3)

- Sentence: **Mail, calendar and Drive stay in place behind per-person connectors, and nothing is ingested automatically.** This is what the labs' own products do.
- Problem: Kinder to the proposal than its text supports, and it contradicts the critique 2 section. The proposal states no rule about ingestion; it is silent. The report itself says the proposal follows this model "without saying so", that it "defines a write mechanism and no policy", and that Meetings is an automatic capture. Item 3 does the same thing: it credits "No knowledge graph, vector database or semantic-layer product", none of which the proposal mentions.
- Evidence: Report, critique 2: "The proposal already contains one automatic capture." Report, 'What the labs do': "The proposal already follows the first and fourth rows without saying so." Report, method paragraph: "the list of things the proposal gets right gave it credit for features it never mentions".
- Suggested fix: Mail, calendar and Drive stay in place behind per-person connectors, and the proposal describes no automatic ingestion into the wiki. This matches what the labs' own products do. The proposal does not state it as a rule, and it does not say where Meetings transcripts go.
- What was done: Applied with F11. Item 3 also no longer credits features the proposal never mentions.

### C17 (low). Critique 2

- Sentence: Turning on Claude Meetings makes an assistant join calls from the calendar and write "a summary, action items and a transcript".
- Problem: Leaves out something in the proposal that partly answers it. The proposal says each person switches on auto-join, so the capture is a per-person choice and not a consequence of turning the feature on.
- Evidence: proposal.txt: "Each person turns on auto-join;". Saved page corpus2/meet_blog.txt: "Claude joins when someone adds it or has auto-join on."
- Suggested fix: Once Claude Meetings is on and a person has switched on auto-join, which the proposal leaves to each person, an assistant joins that person's calls from the calendar and writes "a summary, action items and a transcript".
- What was done: Applied.

### C18 (low). Critique 3

- Sentence: **"With Git, nothing anyone does can erase the record" is wrong in both directions.**
- Problem: A careful reader will misread it, and it differs from the fact table, which gives the same statement the status "Partly wrong". The first half of the paragraph says the record can be erased. The second half says it is hard to erase and that this is a cost. The second is not a way in which the statement is wrong.
- Evidence: Report, fact table, first row: status "Partly wrong". Report, same paragraph: "In the other direction, permanence is a cost when something has to go."
- Suggested fix: "With Git, nothing anyone does can erase the record" is too strong, and where it is true it is a cost.
- What was done: Applied.

### C19 (low). The five critiques at a glance (row 2; also opening paragraph 2)

- Sentence: A source per fact: yes. Automatic drafting behind a reviewer: has lab precedent. Automatic publishing and a ledger of claims: no. Medium confidence
- Problem: The flat "no" is firmer than the section. The section says the finding is an argument from absence, that the documentation of three products that may write shared knowledge automatically could not be opened, and that a ledger of claims "may still be a good design".
- Evidence: Report, critique 2: "\"None found\" is also an argument from absence." and "It may still be a good design. It is not what the frontier labs do for shared knowledge".
- Suggested fix: A source per fact: yes. Automatic drafting behind a reviewer: has lab precedent. Automatic publishing and a ledger of claims: not found in lab practice for shared knowledge, which is an argument from absence. Medium confidence
- What was done: Applied in the table, the opening and critique 2's verdict.

### C20 (low). What the proposal gets right (closing paragraph)

- Sentence: One point is in the proposal's favour by luck and not by argument.
- Problem: "By luck" is a statement about what the proposal's author knew, and nothing shown supports it. The proposal reports testing the wiki's agent interface and lists its history tool, so its author may have known these features. What the evidence shows is only that the proposal does not argue from them.
- Evidence: proposal.txt: "search, read, history, and create or edit pages. Tested with 15 tools." Report, same paragraph: "The proposal mentions none of these and configures none of them."
- Suggested fix: One point is in the proposal's favour although the proposal does not argue it.
- What was done: Applied.

### C21 (low). Opening paragraph 1

- Sentence: This report judges both against what Anthropic, OpenAI, Google and Microsoft publish, ship and describe doing themselves, and against independent measurements from 2025 and 2026.
- Problem: Overstated for Google. The report says three times that Google's product pages could not be opened, and shows no Google account of its own internal practice. What it has from Google is DORA guidance and a mention of one product. The report also relies on Meta, which this sentence does not name.
- Evidence: Report: "Google's equivalent pages could not be opened."; "Google's enterprise search pages could not be opened either."; "The Notion and Google help centres ... were refused by the network".
- Suggested fix: This report judges both against what Anthropic, OpenAI and Microsoft publish, ship and describe doing themselves, against the guidance of Google's DORA programme (Google's product pages could not be opened), and against independent measurements from 2025 and 2026.
- What was done: Applied in the opening paragraph.

### C22 (low). Critique 4

- Sentence: That supports having no retrieval layer at pilot size, and it shows a lab adding one as the corpus grows.
- Problem: Unclear term. Everywhere else "the pilot" is the self-hosted agent pilot with three to five volunteers; here, and in "At the size of the pilot, the search engine can hardly affect the result either way", it means the wiki's first stage. The word "reviewer" has the same problem: it means the author of the critiques ("A reviewer raised five critiques"), the two people who argued opposite sides ("two reviewers were given a draft"), and a person who approves a page ("behind a reviewer").
- Evidence: Report, 'What to add', item 3: "A written decision rule for the self-hosted pilot." Report, critique 4: "At the size of the pilot, the search engine can hardly affect the result either way."
- Suggested fix: That supports having no retrieval layer at the size of the wiki's first stage, and it shows a lab adding one as the corpus grows. (Also call the author of the critiques "the critic" or "the critiques' author" throughout, and keep "reviewer" for the person who approves a change.)
- What was done: Applied. Critique 4 says "the wiki's first stage"; the author of the critiques is called a reader of the proposal or the critiques' author; "reviewer" is kept for people who approve changes and for the two opposing reviewers.

### C23 (low). The risk the critiques did not raise

- Sentence: a person approving sends and other consequential actions, as few approvals as possible and preferably as drafts the person sends, because people approve "roughly 93% of permission prompts" (Anthropic)
- Problem: Number differs between sections without explanation. The critique 2 section gives 97% for what reads as the same thing from the same vendor. Both figures are in the saved pages, from two different posts, but the report does not say so and a reader will take one of them for an error.
- Evidence: Report, critique 2: "People approved 97% of per-action permission prompts in one vendor's coding sessions". Saved pages: corpus3/anth_contain.txt "users approved roughly 93% of permission prompts"; ipp/automode_default.txt "users approve 97% of permission prompts in Claude Code".
- Suggested fix: a person approving sends and other consequential actions, as few approvals as possible and preferably as drafts the person sends, because people approve nearly every prompt: Anthropic reports "roughly 93% of permission prompts" in one post and 97% in a later one (both vendor-reported)
- What was done: Applied with F9.

### C24 (low). The five critiques at a glance (column heading)

- Sentence: What has no support
- Problem: A reader will take this column as the part of each critique that is wrong. It is not used that way. In row 4 it lists the proposal's own claims ("calling keyword search \"a strength\" or \"exact\""), and in rows 3 and 5 it lists things neither the critique nor the proposal asked for ("A guarantee of truth", "Proof of productivity from three to five volunteers").
- Evidence: Report table, row 4: "Adding embeddings now; calling keyword search \"a strength\" or \"exact\"". Row 5: "Proof of productivity from three to five volunteers". Critique 5 as given asks only where the success metrics are.
- Suggested fix: Rename the column "What the evidence does not support, whoever proposes it", and change the row 5 cell to "Reading productivity off three to five volunteers".
- What was done: Applied.

### C25 (low). The risk the critiques did not raise

- Sentence: (guidance, via [Simon Willison, 2025-11-02](https://simonwillison.net/2025/Nov/2/new-prompt-injection-papers/))
- Problem: This is the one place where the report names a person. He is the author of the secondary source, not a vendor, so it is reported here because the check asked for every such sentence. No name from the proposal appears anywhere in the report.
- Evidence: Report, security section, second paragraph. A search of the report for the proposal's person, company, domain and product-specific names found none.
- Suggested fix: If the report should name no individuals: (guidance, quoted in [an independent developer's blog post, 2025-11-02](https://simonwillison.net/2025/Nov/2/new-prompt-injection-papers/)). Otherwise leave it as a source credit.
- What was done: Kept as a source credit, as the finding allows.

## Cold read: checked and held

- The verdicts on critiques 1, 2 and 5 say the same thing in the table, in each critique's section and in the opening paragraphs (report only).
- Numbers agree across sections: 41 of 57 facts kept and 16 lost; question sets of 24 and 25; 30 to 50 test questions; three search arms plus a fourth; 3 to 5 volunteers; 40 people; six weeks; five measures; seven practices; six gaps (report only).
- The proposal is nine pages, dated 15 December 2026, with three priorities in the order the report describes (proposal.txt).
- Every quotation the report takes from the proposal is in the proposal, including "History is the deciding row", "With Git, nothing anyone does can erase the record", "Keyword search is a strength", "create or edit pages" and "Decide after the pilot whether the extra value justifies the API spend and the upkeep" (proposal.txt).
- The proposal names no goal, baseline, pass mark, duration, decider or stop condition, and lists the spend cap as an open question, as the critique 5 section says (proposal.txt).
- The proposal names no page owner, review date, staleness check or removal procedure, as the critique 3 section says (proposal.txt).
- The proposal does list the limits and open questions that item 7 of 'What the proposal gets right' credits it with: PDFs, links on GitHub, the database backup, security records, the single maintainer, who may edit, the spend cap (proposal.txt).
- The proposal treats prompt injection only as a risk between colleagues and states no outbound control, as the security section says (proposal.txt).
- "Ten research notes" plus opposing_reviews.md matches the 11 files in the notes folder (directory listing).
- The second reader's check of fifteen Wiki.js statements, with two sharpened, is recorded (factcheck_wikijs.md, 'Bottom line', point 3).
- A page an agent creates is published by default and a setting makes it a draft; drafts are visible only to people with write access (wj/api/openapi_dump.txt, newPagePublishState; wj/guide_page-properties.txt).
- Changes from a remote Git repository are accepted on a locked page (wj/guide_page-properties.txt).
- New agent tokens default to read-only while the groups of write tools are on by default (wj/dev_mcp.txt).
- A page owner can be a group, and the documented lifecycle example is a review every 90 days (wj/guide_page-properties.txt).
- No placeholder or note-to-self is left, no sentence presents an AI tool as the author, and each "above" or "below" points at something that is there (search of the report).

## Cold read: not checked

I used about 20 of the 45 tool calls. This was a cold read, so I did not check the report's quotations from lab pages, arXiv papers or vendor documentation against the saved copies, apart from the few listed above; the n8n pages were not opened at all. I searched the research notes by keyword and did not read them in full. The claim that a script found all 44 quotations could not be confirmed: I found no record of that check in the notes. The description of the critique author's personal system ("claims with labels computed at read time") could not be checked from the material given. The proposal says "Wiki.js" without a version number; the report treats it as version 3 throughout and does not say why (presumably the built-in MCP server), and I did not check whether earlier versions lack that server. The finding about branch protection rests on the proposal's statement that each wiki save is a commit and on plain logic; nothing was tested on GitHub or on a wiki instance. In the fact table, "(first-hand observation)" on the scheduled-task row does not say who observed it or how; I did not count it as presenting an AI tool as the author, but the author may want to say how it was observed. None of the saved-page text I opened read like an instruction to me.
