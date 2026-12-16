# Two opposing reviews of the draft verdicts

Status: finished 2026-12-16. Two reviewers were each given the draft verdicts of the report and the research notes in this folder, with opposite briefs. One argued the proposal's side: where is the draft unfair to the proposal, and where do the critiques go too far. The other argued the critiques' side: where is the draft unfair to the critiques, and where is it too generous to the proposal. Each was asked to concede what it could not break. What follows is what each returned, reformatted and otherwise unedited. The proposal, the company and the reviewer are not named here on purpose.

How to read it. "The draft" is the draft of the report's verdicts as it stood before these reviews, and "the lead" is its author. "The reviewer" is the author of the five critiques. Lettered items (A to I) are the draft's list of things the proposal gets wrong or leaves out. File names such as `proposal.txt`, `corpus/harness.txt` or `wj/dev_mcp.txt` are saved copies of the proposal and of source pages in the review's working folder; the source addresses are in the other notes. "Strength" is the reviewer's own rating of its challenge, and "effect" is what it thinks the challenge does to the draft's statement.

What the report did with them. The verdicts on critiques 1, 2, 3 and 5 were reworded so that no critique is called an overreach for a remedy its author did not propose. Four recommendations that Wiki.js 3 cannot carry as first written were corrected. The statement that the proposal treats history as a guarantee of truth was withdrawn. The list of things the proposal gets right was trimmed and qualified. The recommended additions were ranked by trigger and cut to a short first list. Points both reviewers raised that the report had missed (the age of Wiki.js 3, two write paths with different controls, who can reach the wiki through an agent, meeting transcripts as automatic capture) were added.

## Review arguing the proposal's side

### Summary

Arguing the proposal's side honestly: its recommendations survive, and the draft is right in direction on all five critiques but overweighted in several places.

**What survives for the proposal.** Hosted seats first, a 3-5 person pilot, Markdown in Git, no embeddings now, a software-team MVP and automation last. None of the three fact-checks found anything that reverses a recommendation. The Claude errors understate the hosted option, which is the one the proposal already leads with.

**Where the proposal is simply wrong.**
- "Nothing anyone does can erase the record" is false.
- "Exact" keyword search is inaccurate, and "a strength" is unproven.
- The Drive history row describes uploaded files, not native Docs.
- "Widest integrations" is wrong as worded.
- The pilot has no decision rule.
- Agent write scope is unstated.
- Wiki.js 3.0 stable is six weeks old with its Git-sync documentation a stub, and the proposal does not say so.

**Where the draft overreaches.**
- Critiques 1, 2 and 5 are held to a design-document standard. The proposal is a staging memo that lists its own open questions, including who may edit.
- Item A says the proposal treats history as a guarantee of truth. The proposal defines trust as durability, attribution and speed, and never says history makes content current.
- Item C has three slips: new tokens default to read-only, "Git bypasses approvals" is an inference, and the product itself names the token owner as the author.
- Item D rests entirely on snippet-depth sources, one of them conflicting, and wrongly says leaving mail and Drive behind connectors "is not considered". That option is in Priority 0.
- Items B and G repeat the critique verdicts, so the "wrong" list counts the same gaps twice.
- The recommended additions come to roughly 50 items with no owner or hours. Several cannot be done in Wiki.js 3 as written: owner and review rules are not in Git, rules are set page by page, there is no zero-result search log, and approvals do not cover new pages.

**Critique 3** is the one I tried hardest to break and could not: upkeep is undefined.

I opened no web pages; everything rests on the notes and files on disk.

### Challenges

**1. Critique 1 verdict (no ontology): 'legitimate in a narrow form, overreach as worded'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: The narrow form is the analyst's rewrite, not the reviewer's critique, and 'no information model at all' overstates. The proposal has a topic tree, a path as each page's address, per-path permissions, tags, backlinks and a home page: the structure note's level (a). The support for level (b) is carried over from other settings: a code repository run by three engineers, and one lab's own test on 24 and 25 questions. The independent studies the draft cites against ontology also cut against its own remedy as an answer-quality lever. The case that remains is upkeep, which is a rollout matter and mostly switching on features the tool ships.
- Evidence: structure_ontology.md short answer 4: the case 'does not rest on independent proof that metadata makes agents answer better'; the proposal 'is silent on conventions rather than opposed to them'. OpenAI Harness engineering (corpus/harness.txt, lab_internal_practice, full text): 'should not be assumed to generalize without similar investment'; the structure came after a failed first attempt ('We tried the "one big AGENTS.md" approach. It failed'). arXiv 2607.26637 (2026-07-29, abstract): 'no agent we measure converts organization itself into better answers'. arXiv 2602.11988 (2026-02-12, abstract): context files do 'not generally improve task success rates, while increasing inference cost by over 20%'; 'repository overviews ... are not helpful'. Anthropic context engineering (corpus/ctxeng.txt, lab_guidance, full text): '"do the simplest thing that works" will likely remain our best advice'. Against my side: harness.txt also says structure is 'an early prerequisite' with coding agents, though that sentence is about code architecture.
- Suggested rewording: Overreaches as worded. What holds is smaller: the proposal has a topic tree and nothing else. Before the wiki widens beyond the software team it should switch on what the tool already ships (owner, template, guidelines page). The reason is upkeep, not answer quality: the only measurement of an answer gain is one lab's own small test, and two independent studies found none. This is a rollout step, not a defect of the proposal's design.

**2. Critique 2 verdict (ingestion): 'the diagnosis is legitimate; two of the three remedies overreach'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: The diagnosis half is too generous to the critique. The mechanism is defined: people write in the browser or in Git, agents write through MCP with a personal token, the MVP moves existing repositories, and mail and Drive stay behind per-person connectors in Priority 0. The ingestion note says the supported model is '(a) with (c)', and (a) is what the proposal describes. The missing policy is flagged by the proposal as an open question. The third remedy is also only partly supported: a source and a date per fact is lab practice for agent-written content, not for pages people write. The draft's 71.9% figure comes from agent instruction files in public code repositories, not from a company wiki.
- Evidence: proposal.txt open questions: 'Who outside engineering should be able to edit the knowledge base, and which topics?'; Option A table: 'Email, calendar, Drive: Org connectors; each person signs in with their own Google account.' ingestion_provenance_permissions.md short answer 3-4: 'the proposal already lists it'; 'For the wiki itself the supported model is (a) with (c)'. lab_practice_primary_sources.md verdict table: 'statements with a source and a date are lab practice for agent-written content only'. arXiv 2611.18582 (S39 in the ingestion note, full text there): '2,870 instruction-file pull requests across 2,246 repositories'; the same paper's rubber-stamp figure is 18.9%. Conceded: the proposal says agents 'create or edit pages' without saying which tokens get write scope or who reviews, and extracting PDF text into pages is unreviewed ingestion.
- Suggested rewording: Half legitimate. The mechanism is defined and matches what the labs' shared products do (people decide, agents draft on request, sources stay behind connectors). What is missing is three sentences of policy: which content belongs in the wiki, which tokens may write, and who reviews agent drafts on paths the person does not own. The proposal lists the question as open. None of the critique's three remedies is supported as stated: automatic ingestion and a claims ledger are not lab practice for shared knowledge, and a source and date per statement is supported for agent-written text only.

**3. Critique 3 verdict (maintenance): 'legitimate and the best supported of the five'**

- Strength: weak. Effect on the draft: strengthened.
- Challenge: I tried to break this and could not: the proposal names no owner, review date or removal procedure, and even the three imported repositories will go stale. Three qualifications. 'Guarantee' is unattainable and no lab claims it. The draft's remedy is not implementable as written in Wiki.js 3. OpenAI's doc-gardening agent checks documents against code behaviour, a ground truth a company wiki about freezers and Workspace administration does not have, so the transfer is partial.
- Evidence: maintenance_freshness_deletion.md short answer 1, 3 and 6: Anthropic says continuously checking all memory 'might not be practical'. factcheck_wikijs.md (API spec quotes): ownership is 'Not part of the page's content ... no version records it'; lifecycle rules are 'Not page content'; rules are set page by page, and an open request of 2026-11-07 asks for 'a default baseline on what rules should be present on a path'. So a CI lint on the Git mirror cannot see owners or review dates, and 'owner plus review rule per page' means a manual setting on every page or a script against the API. harness.txt: the gardening agent scans for documentation 'that does not reflect the real code behavior'. arXiv 2610.10265 is authors' own and about keyed memory slots; the maintenance note rates its transfer to prose pages as weak.
- Suggested rewording: Legitimate (high confidence) as 'upkeep is undefined'; overreach as 'guarantee'. Remedy sized to the tool: an owner and one review rule on each page, set by script through the wiki's API because rules have no per-path default; link checks in CI on the Git mirror (owner and review state must be checked through the API, since they are not in Git); a quarterly pass that proposes and never applies; a removal procedure. Label the stale-value study as the authors' own, on agent memory.

**4. Critique 4 verdict (keyword-only search): 'overreaches as stated; legitimate as an unmeasured risk'**

- Strength: weak. Effect on the draft: survives.
- Challenge: From the proposal's side the verdict survives, and the proposal's decision is the better supported one. At MVP size the question is moot, the chosen tool has no vector option so 'hybrid' means building a second system, and measured hybrid gains are small. Two things the proposal must concede: 'exact' is wrong, and 'a strength' is asserted without evidence. People typing in the browser box and Portuguese queries against English pages are facts, not risks. The draft's recommendation to 'log searches that return nothing' cannot be done in the wiki.
- Evidence: Anthropic contextual retrieval post (corpus/dl_ctxret.txt, lab_guidance, full text): 'If your knowledge base is smaller than 200,000 tokens (about 500 pages of material), you can just include the entire knowledge base in the prompt'. retrieval_search.md: 'the colleague's starting choice (no embeddings yet) is the better-supported one'; hybrid gains 0.008-0.051 nDCG@10; fusion below its better half on 13-48% of queries (arXiv 2610.30612, abstract). factcheck_wikijs.md: no vector search; the engine is PostgreSQL full-text search with a dictionary per locale, 'not exact-match'; 'Failed or zero-result searches are not recorded by the wiki'. The per-tier figures of arXiv 2607.26497 were not re-opened in this review and concern BM25, not this engine.
- Suggested rewording: The premise is true of one-shot indexes; the application to this wiki is unproven, and the proposal's choice not to add embeddings now is the better supported one. Its sentence should read 'keyword search is enough to start, and we will test it', not 'a strength' and not 'exact'. Two facts need an answer today: people searching in the browser have no agent rephrasing for them, and a Portuguese query does not match an English page. Cheap answers: 'ask Claude' as the default for questions, bilingual titles and tags. Zero-result logging is not available in the wiki; measure on the agent side. Shrink the test to about 30 questions and three arms until the wiki holds more than a few hundred pages.

**5. Critique 5 verdict (no success metrics): 'legitimate (high confidence)'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: The core holds and I concede it: 'decide after the pilot whether the extra value justifies the API spend and the upkeep' names no criterion and no decider. The draft goes further than a nine-page staging memo owes, demanding goal, baseline, pass mark, duration, decider and stop condition for all three priorities plus about twenty metrics. The stakes are seats already paid for, and one VM each for the wiki and n8n. The lab guidance cited is written for enterprises building AI products, and it allows early gates as light as adoption. The labs' own accounts rest on throughput and self-report.
- Evidence: proposal.txt: 'What it costs: nothing new. Seats are paid.' metrics_pilot_design.md short answer: 'The proposal's structure is closer to lab guidance than the critique implies'. OpenAI whitepaper (O3, 2025-11, lab_guidance, full text in that note): 'gated checkpoints (typically MVP, Pilot, and Phased Production rollouts)'; 'pre-defined OKRs, usually on tool adoption and performance'; 'Early metrics can track time saved or pilots launched'. DORA (2025-08-26): 'you shouldn't expect to measure everything'; DORA capability page (2026-01-12): 'Don't boil the ocean.' The same note, on the claim that labs measure rigorously: 'Their public accounts of internal use are mostly throughput and self-report'.
- Suggested rewording: Legitimate for the pilot and the knowledge base, at the size of half a page: who decides, on what, by when, a spend cap and stop conditions for the pilot; one fixed question set for the wiki. Not owed at proposal stage: baselines and pass marks for a rollout of seats already paid for, or per-workflow metrics for automations not yet requested. Cut the recommended metrics from about twenty to five: weekly active seats, the pilot task log against the spend cap, days from advisory to patch, the wiki question set, edits by non-engineers.

**6. Wrong list A: history as 'the deciding row' conflates recoverability with trust**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: The draft attacks a claim the proposal does not make. The proposal defines trust as three properties (nothing quietly disappears, authorship is known, engineers and agents work at full speed) and uses history to choose between three tools. It never says history makes content current or correct. As a selection criterion history is reasonable: every upkeep mechanism the draft recommends needs versioned text, and against Notion the row holds on confirmed numbers. Two things are conceded: the absolute 'nothing anyone does can erase the record' is wrong, and there is no removal procedure. Against Drive the row is weak, because it quotes the rule for uploaded files.
- Evidence: proposal.txt: 'A knowledge base is only worth building if we can trust it in five years: that nothing in it can quietly disappear, that we know who wrote every line, and that our engineers and agents can work in it at full speed.' maintenance_freshness_deletion.md short answer 3: 'The proposal's storage choice is nonetheless the one the upkeep mechanisms need.' factcheck_notion_drive_automation.md: Notion history of 7, 30 or 90 days confirmed (snippet); native Docs have 'no 30-day or 100-version rule', and the 'kept indefinitely' statement is 'a forum reply, not a policy page'. factcheck_wikijs.md: an administrator can purge history ('a discarded version cannot be brought back'); audit log 90 days by default.
- Suggested rewording: A. History is a sound reason to prefer Markdown in Git to Notion, and a precondition of upkeep, but it is not upkeep: the proposal defines trust as durability and attribution and leaves out currency. 'Nothing anyone does can erase the record' is false (history purge, 90-day audit log, force-push, database-only data), and there is no procedure for removing a secret or personal data. Against Google Docs the history row does not decide, because it describes uploaded files.

**7. Wrong list B and G: restatements of critiques 1, 2, 3, 5 and 4**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: B and G repeat the critique verdicts inside the 'wrong or missing' list, so the same gaps are counted twice and the list looks longer than the evidence warrants. On my reading above, two of the five are weakened and one is a rollout-step matter.
- Evidence: draft_verdicts.md: item B is 'No information model, ingestion policy, upkeep process or success metrics (critiques 1, 2, 3 and 5)'; item G repeats the critique 4 points on search engine, languages, people searching and PDFs.
- Suggested rewording: Fold B and G into the critique verdicts and keep the 'wrong or missing' list for points the reviewer did not raise. State once that the knowledge-base gaps are omissions of policy and configuration, not wrong design choices.

**8. Wrong list C: agent write rules, MCP write defaults, Git bypass, 'who wrote every line'**

- Strength: strong. Effect on the draft: weakened.
- Challenge: Three of the five statements are one-sided or unproven. 'Write tools are on by default' omits that a new token starts read-only, so write access is a deliberate choice per token. 'Direct Git commits bypass wiki approvals' is an inference; only the lock bypass is documented, and Git has its own gate, which the proposal names. 'We know who wrote every line' matches the product's own definition of authorship. What stands: the proposal states no write policy, and the guidelines page should be locked.
- Evidence: wj/dev_mcp.txt (product_docs, full text): 'This opens a dialog with read-only defaults preselected'; 'The groups with write tools are on by default'; 'The author is still the person who owns the token, because they are accountable for it'; the reason 'becomes the commit message on a Git storage target'; the badge 'can be hidden in the Administration Area'. wj/guide_page-properties.txt: on a locked page, changes from a remote Git repository are still accepted. factcheck_wikijs.md L10: 'Git-origin edits are undocumented and probably bypass them (inference from the lock rule)'. proposal.txt: 'clone, grep, edit, review in a pull request'.
- Suggested rewording: C. The proposal gives agents create and edit without saying which tokens get write scope or who reviews. The tool's default is safer than the proposal's wording: a new token starts read-only and write is chosen per token. Edits arriving through Git are documented to pass page locks and probably pass wiki approvals (undocumented), so the gate on that route is GitHub's pull-request review, which the proposal should make mandatory on the main branch. Authorship is recorded as the accountable person; whether a person or their agent typed a change shows in the wiki and is not documented for Git.

**9. Wrong list D: 'the comparison table is tilted'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: 'Tilted' implies slant; the evidence shows a few inaccurate cells, all established at snippet depth, in a table whose numbers the fact-check confirmed. One of the draft's corrections rests on conflicting sources. Its last sentence is inaccurate: leaving mail and Drive behind connectors is in Priority 0. The conclusion does not depend on the faulty cells: against Notion, the history, cost and Git-workflow rows hold. Conceded: the Drive history row is misapplied to a company that would use native Docs, 'only through Notion's editor or API' is outdated, and 'a fat-fingered delete is permanent' is too strong for Workspace.
- Evidence: factcheck_notion_drive_automation.md bottom line 1: 'The numbers in the Notion and Drive columns are accurate'; the note states that every Notion and Google item is at snippet depth because those hosts were refused. On SAML: 'Two search renderings report that an opening banner on the SAML help page, and an old snapshot of the pricing page, still label SAML SSO "Enterprise"'; and 'The proposal's cost row ... still holds'. proposal.txt Option A table lists org connectors for email, calendar and Drive with per-person sign-in. ingestion_provenance_permissions.md short answer 3: 'the proposal already lists it'.
- Suggested rewording: D. Four cells in the comparison are inaccurate or outdated (Drive history describes uploaded files; Notion SAML SSO is probably on Business as well, though sources conflict; Notion now has a hosted MCP server and Markdown export; Workspace administrators can restore for 25 days). All four were checked through search snippets only. The numbers are accurate and the choice of Markdown in Git over Notion does not depend on these cells. The proposal does keep mail and Drive behind connectors (Priority 0); it should add one sentence in Priority 1 saying what belongs in the wiki and what stays in Drive.

**10. Wrong list E: Claude product facts**

- Strength: moderate. Effect on the draft: survives.
- Challenge: The facts mostly stand, but none changes the recommendation, and every error understates Option A, the option the proposal already leads with. The notification correction is not verified for the Team plan. The triggers and self-hosted environments that 'narrow the case for Option B' do not supply Google Chat or sub-hourly proactive messages, the two things the pilot is for. The proposal already confines Option B to 3-5 volunteers with a decision afterwards.
- Evidence: factcheck_claude_selfhosted_agents.md short answer: 'where it is wrong it understates the hosted option'; could-not-verify list: 'Whether push and email completion notifications for scheduled tasks are available on the Team plan specifically'; the Cowork notification sentence is snippet depth; 'for this company the Google Chat gap stands'; self-hosted environments are 'in public beta on Team and Enterprise plans and are off by default'. proposal.txt lists 'self-hosted cloud environments (beta)' under internal systems.
- Suggested rewording: E. Several Claude statements are imprecise (completion notifications probably exist, unverified for Team; Claude Tag is a proactive team agent, in Slack only; the recap email and domain verification were not found; consent to transcription is omitted). They understate the hosted option and so reinforce the proposal's own order. The pilot question becomes narrower: what do volunteers need that an hourly task, an API-triggered task and a self-hosted runner cannot give? Google Chat and minute-level prompts remain.

**11. Wrong list F: Option B (self-hosted agent pilot)**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: The main charge, that prompt injection reaches the person's own mail, Drive and VPN reach, is true of the hosted option as well, so it is not a defect particular to Option B. The proposal's controls match both projects' own policies and it names both products' security records itself. The cost ranges are labelled estimates and the spend cap is an open question. 'Hundreds of CVEs' is a wording slip for advisories. 'No success or stop criteria' repeats critique 5. Stop conditions and a kill switch are not lab-stated controls.
- Evidence: agent_deployment_security.md: 'The same gap exists in the hosted option, and the proposal does not see it'; on kill switch and stop conditions: 'no lab page opened states them; ordinary operations practice'. factcheck_claude_selfhosted_agents.md: 'one VM or container per person' is 'what the authors themselves recommend'; snippets support hundreds of security advisories for OpenClaw. proposal.txt: 'Estimates run from $15-40'; open question 'How much API spend per person is acceptable for the pilot?'
- Suggested rewording: F. Any agent that reads mail and can act, hosted or self-hosted, exposes its owner's mail, Drive and credentials to injected instructions; the proposal addresses only the colleague-to-colleague case. For hosted seats the company must set connector approval policy; for the pilot it also carries patching, egress, skills review and the Chat router. Minor: 'hundreds of CVEs' should read 'hundreds of advisories', and the cost ranges are unsourced estimates.

**12. Wrong list H: n8n ('widest integrations', 'the only one that triggers on Chat messages')**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: Both are wording errors that do not affect the choice. The fact-check gives the accurate version as 'widest among the tools we can host ourselves', and the table excludes Zapier and Make for a stated reason. The Chat-trigger correction is snippet depth and the note concedes it may hold in practice for a VPN-only setup. The per-workflow owner and baseline is a fair addition, but only when a workflow is requested.
- Evidence: factcheck_notion_drive_automation.md: 'The accurate version is "widest among the tools we can host ourselves"'; vendor headline numbers are snippet depth and 'not like for like'; on Chat triggers: 'For a VPN-only setup that may still be true in practice'. proposal.txt: Zapier, Make 'Data goes through a third party ... Fallback only'.
- Suggested rewording: H. Two wording errors: n8n has the widest integrations among the self-hostable tools, not in the table as a whole; Workspace Studio is not the only tool listing Chat triggers (snippet), though it may be the only practical one for a VPN-only setup. Neither changes the choice. Add an owner and a timed manual baseline to the intake of each requested workflow.

**13. Wrong list I: nothing on personal data, secrets or EU data protection**

- Strength: weak. Effect on the draft: survives.
- Challenge: The item holds for Meetings: Anthropic itself says participants must agree to transcription, and the proposal's next step is simply 'turn on Claude Meetings'. For the wiki at MVP it is thin: the legal point is snippet depth, and the MVP content is freezer reports, robot guides and Workspace administration. A removal procedure is still owed (conceded under A).
- Evidence: factcheck_claude_selfhosted_agents.md, quoting the Claude changelog of 2026-11-12 (full text): 'make sure everyone on your calls is okay with being transcribed'. maintenance_freshness_deletion.md short answer 5: the EU retention point 'rests on snippets only'. proposal.txt lists the three test repositories.
- Suggested rewording: I. Meetings: get participants' agreement and decide the outside-guest setting before turning on auto-join (the vendor says so itself). Wiki: a content rule (no credentials, no personal data beyond work contact details) and a removal procedure before it widens beyond the software team. The EU legal basis was read at snippet depth only and should be checked by whoever handles data protection.

**14. Right list: omissions that favour the proposal**

- Strength: moderate. Effect on the draft: strengthened.
- Challenge: The 'right' list leaves out five points the notes support: mail and Drive stay behind per-person connectors; the proposal flags its own open questions and a 'still to solve' list; its MVP, pilot, decide staging is the shape OpenAI's guidance recommends; no embeddings now is the supported search choice at this size; and the person-as-author rule is the product's own design.
- Evidence: proposal.txt Option A table and open questions. metrics_pilot_design.md O3: 'gated checkpoints (typically MVP, Pilot, and Phased Production rollouts)'. retrieval_search.md: 'the colleague's starting choice (no embeddings yet) is the better-supported one'. wj/dev_mcp.txt: 'The author is still the person who owns the token, because they are accountable for it.'
- Suggested rewording: Add to the right list: 9. Mail, calendar and Drive are left in place behind per-person connectors. 10. The proposal names its own unsolved points and open questions, including who may edit. 11. Starting without embeddings is the supported choice at this size. Amend 1: the MVP, pilot, decide staging matches OpenAI's gated-checkpoint guidance; only the pre-set bar is missing.

**15. The draft's recommended additions taken together**

- Strength: strong. Effect on the draft: weakened.
- Challenge: Across the five verdicts and the three checks the additions come to roughly fifty items. No owner or hours total is given, while the draft faults the proposal for naming no owner per workflow. Several cannot be done in Wiki.js 3 as written. The evidence also says added process has costs: review is often absent or reflexive, over-prescribed guidance becomes 'non-guidance', and wikis most often fail for want of contributors. The contributor point comes from personal knowledge bases, so its transfer is limited.
- Evidence: factcheck_wikijs.md: owner and lifecycle rules are in no version and not in Git; rules are set page by page; no custom metadata ('Structured Data' is a feedback-board entry), so 'status' and 'superseded-by' would be free text; approvals cover only existing pages and only people without edit rights; no search analytics. metrics_pilot_design.md gives per-item costs ('A few hours to write', 'One afternoon per migration') but no total. harness.txt: 'Too much guidance becomes non-guidance'. Community views report (personal knowledge bases): 'The human side is the most common way personal knowledge bases fail'. gist.txt: 'Everything mentioned above is optional and modular'.
- Suggested rewording: Replace the lists with a one-page addendum of eight items tied to triggers. Before the MVP: (1) read-only tokens by default, write tokens named; (2) required pull-request review on the main branch; (3) a pilot decision rule with decider, date, spend cap and stop conditions; (4) connector approval policy and Meetings consent. Before widening beyond the software team: (5) an owner and one review rule per page, set by script; (6) a one-page conventions and content rule registered as the guidelines page and locked; (7) a 30-question bilingual test; (8) a removal procedure. Each item gets a named owner. Everything else waits for a measured need.

### Factual errors found in the draft

- Item C says 'the MCP server's write tools are on by default' and omits that a new personal token starts read-only. wj/dev_mcp.txt: 'This opens a dialog with read-only defaults preselected'; token scopes decide.
- Item C states as fact that 'direct Git commits bypass wiki approvals'. Only the page-lock bypass is documented (wj/guide_page-properties.txt). factcheck_wikijs.md L10 calls the approvals bypass an inference: 'undocumented and probably bypass them'.
- Item D says leaving mail and Drive in place behind connectors 'is not considered'. The proposal's Option A table lists org connectors for email, calendar and Drive with per-person sign-in, and the ingestion note says 'the proposal already lists it'. What is missing is a sentence in Priority 1 on what goes where.
- Item D states flatly that 'SAML SSO ... Enterprise only' is wrong for Notion. The fact-check is at snippet depth and records conflicting sources: a banner on the SAML help page and an old pricing snapshot 'still label SAML SSO "Enterprise"'.
- Critiques 1, 3 and 5 recommend owner and staleness checks 'in CI on the Git mirror'. In Wiki.js 3, ownership and lifecycle rules are 'Not part of the page's content' and 'no version records' them, so they are not in the Git mirror. Such a check must use the wiki's API.
- Critique 3 recommends 'owner plus review rule per page' without noting that rules are set page by page with no per-path default (an open feature request of 2026-11-07).
- Critique 4 recommends 'log searches that return nothing'. factcheck_wikijs.md: 'Failed or zero-result searches are not recorded by the wiki'. This is possible only on the agent side, which misses people using the browser search box.
- Critique 2 recommends agent drafting 'landing as a suggested edit for a human reviewer' without the tool's limits: approvals cover only existing pages and only people without edit rights (factcheck_wikijs.md L10).
- Critique 1 says the proposal 'defines no information model at all'. It defines a topic tree ('one folder per topic'), the path as each page's address, per-path permissions, tags, backlinks and a home page: level (a) in the structure note, not nothing.
- Critique 3 and item A say the proposal 'treats Git history as the guarantee of trust'. The proposal defines trust as non-disappearance, attribution and working speed, and nowhere says history makes content correct or current. The omission of currency is real; the attributed claim is not in the text.
- Critique 1 cites Anthropic's '57 of 57 against 41 of 57' and '87% against 73%' without marking them as the lab's own experiments on 24 and 25 questions. The 41 of 57 loss was caused by several agents writing one page at once ('agents had overwritten one another's work'), a concurrency failure and not a test of an information model.
- Critique 3 cites arXiv 2610.10265 as 'a measured failure' without the label 'authors' own' or its setting (keyed slots in agent memory). The maintenance note rates transfer to prose pages as weak.
- Critique 2 cites '71.9% of instruction-file pull requests had no substantive review' without the setting: agent instruction files across 2,246 public repositories. The abstract's wording is 'over 70%', and the same paper's rubber-stamp figure is 18.9%.
- Item E calls the notification statements 'partly wrong'. The fact-check lists as unverified whether push and email completion notifications are available on the Team plan; the evidence is tool text in a cloud session plus one snippet-depth documentation sentence.
- Critique 4 says 'the labs' own agents work this way' on evidence about grep and BM25-ranked indexes. Nothing was measured on PostgreSQL full-text search, and the per-tier figures of arXiv 2607.26497 were not re-opened in this review.

### Points neither side had raised

- Maturity of the chosen tool: Wiki.js 3.0 stable dates from 2026-11-01, is a complete rewrite, has shipped about ten minor versions since, and its Storage and Git-sync documentation is 'Documentation coming soon'. The proposal's central mechanism (two-way sync: authorship, conflicts, metadata) is therefore undocumented. The proposal mentions only the one-maintainer risk, the reviewer's critiques do not mention it, and the draft's wrong list omits it. This counts against the proposal and should be said plainly.
- Timing: at MVP size (three imported repositories, probably well under 200,000 tokens) the search-engine question and most of the structure question cannot affect results. Neither side ties each addition to a trigger: the first write token for an agent, widening beyond the software team, the first personal data, about 500 pages.
- Two write paths mean two review systems. Wiki approvals do not cover new pages, people with edit rights or (probably) edits arriving through Git; GitHub pull-request review does not cover browser edits. Someone must decide which gate applies to which path. Neither the proposal, the reviewer nor the draft says so.
- Owners, review rules, approvals, glossary and comments live only in the database. Every governance feature the draft wants switched on increases dependence on the database backup, and weakens the proposal's 'the Git repository is the record' argument. The proposal does list the database backup as unsolved.
- Hybrid search is not a setting in this tool: there is no vector option and the maintainer has no plan for one. Critique 4's remedy means building and maintaining a second system beside the wiki, a cost the reviewer has not acknowledged.
- The reviewer's standard comes from a single-owner personal system. The notes find that its claims ledger and automatic ingestion do not transfer to 40 writers, and that automatic ingestion would add an untrusted write path into a shared store. No source in the review describes a wiki shared by about 40 people, engineers and non-engineers, in two languages, so both sides argue from other settings.
- Security of agents that read mail and can act is the largest gap. It applies to the hosted seats as much as to the pilot, and none of the five critiques raises it.
- Cost of process: nobody measured whether required owners, sources and review steps reduce contributions from non-engineers. The proposal's stated aim is a wiki 'readable without GitHub' that others edit, so edits by non-engineers is the metric most at risk from added process.
- Proportionality of the stakes: Priority 0 Option A costs nothing new, and Priorities 1 and 2 cost one VM each, all reversible. The decision that carries real cost and risk is the self-hosted agent pilot, and that is where decision rules, stop conditions and security controls should concentrate.
- The proposal's own 'tested' claims (two-way sync, 15 MCP tools, each save one commit under the editor's name) were not reproduced by anyone in this review. They are first-hand claims by the author on a laptop instance.

### Overall

**Where the evidence points.** The proposal's recommendations are sound and its justifications are overstated. The order (hosted seats, small pilot, software-team wiki, automation last), Markdown in Git, no embeddings now, per-person tokens and one VM per pilot user are all supported. Nothing in the three fact-checks reverses any of them.

**What the proposal gets wrong.**
- It states several things as absolutes that are false or unproven: "nothing anyone does can erase the record", "exact" search, "a strength", "widest integrations", and the Drive history row.
- It omits four things it should not: a decision rule for the pilot, who may give an agent write access and who reviews, a removal procedure, and that the wiki product is a six-week-old rewrite with undocumented Git sync.
- It ignores that an agent reading mail can be turned against its own user, in the hosted option as much as the self-hosted one.

**Judging the critiques from the proposal's side.**
- Critique 3 stands; I could not break it.
- Critique 5 stands for the pilot and the wiki at half-page size, not as a demand for baselines and pass marks on all three priorities.
- Critique 2 is half right: the mechanism is defined and the policy is not. None of its three remedies is supported as stated.
- Critique 1 overreaches as worded. What remains is a rollout step, switching on features the tool ships, and its support for answer quality is weak.
- Critique 4 is correct about the labs' one-shot indexes and wrong as a requirement here. It scores two factual points the proposal must answer: people searching in the browser, and two languages.

**The draft.** It is right in direction on all five and should keep its verdicts on 3 and 4. It should be corrected on:
- the three slips in item C;
- item D's snippet-depth basis and its wrong statement about connectors;
- the double counting in B and G;
- the recommendations that Wiki.js 3 cannot carry as written.

It should also cut its additions from about fifty items to a one-page addendum of about eight, each with an owner and a trigger.

**Limits of this review.** I opened no web pages. Everything rests on the notes and files on disk, and all Notion and Google facts remain at snippet depth.

## Review arguing the critiques' side

### Summary

Arguing the reviewer's side, I could weaken four parts of the draft and could not break two. Critiques 3 and 5 stand as the draft has them; the "overreach only if..." clauses attached to both answer demands the reviewer did not make and should be cut. Critiques 1, 2 and 4 are labelled "overreach" mainly for remedies the reviewer did not state.

- **Critique 1:** as given it reads "no ontology (no information model)", and the structure note finds the proposal "below what every lab account of a working knowledge base describes".
- **Critique 2:** the reviewer asked two questions. One (citations) is supported by the review's own ingestion note. The other (automatic) is answered in the draft by an argument from absence that OpenAI's own practice partly contradicts.
- **Critique 4:** the premise is true. The proposal's defence ("understanding belongs to the agents") fails on the proposal's own text for anyone on claude.ai web or mobile, which cannot reach a VPN-only wiki.

What I concede against the reviewer:
- A formal ontology or knowledge graph is not supported at this size.
- Automatic publishing from mail or chat is not supported.
- A claims ledger with computed labels does not transfer to 40 writers.
- Adding embeddings now is not supported.
- "Plainly inadequate" search is unmeasured.
- The five critiques miss security, which the security check calls the largest unaddressed risk.

Four draft recommendations do not work in the chosen tool as written:
- logging zero-result searches (the wiki records no search events);
- CI checks of owners on the Git mirror (ownership is in no version);
- agent drafts of new pages as suggested edits (suggestions exist only for existing pages);
- owner and review rule per page as a cheap step (rules are set page by page, with no path default).

In the "gets right" list, items 1, 2, 5, 7 and 8 are too generous.

Web checks: three pages opened (SharePoint Knowledge Base, Claude Projects retrieval, and the GitHub Copilot Memory docs, which the proxy refused) and one search. The SharePoint page went against the reviewer: "There are no automated or scheduled updates."

### Challenges

**1. Critique 1 verdict: 'legitimate in a narrow form, overreach as worded'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: The overreach is charged to a remedy the reviewer did not state. The critique as given is 'There is no ontology (no information model)'. The draft's 'narrow form' lists seven missing things (types, owner, status, index, conventions page, glossary, checks), which is the whole critique. Calling it 'narrow' and then 'overreach' splits the difference on a point where the evidence runs one way.
- Evidence: structure_ontology.md short answer: level (a), the proposal's, 'is below what every lab account of a working knowledge base describes'. lab_practice_primary_sources.md: 'No source that describes a working system stops at storage.' The earlier report in the repository speaks of remedies the critiques 'imply (a formal ontology...)', so the formal reading is an inference. Conceded: in knowledge engineering 'ontology' does mean typed entities and relations. If the reviewer meant that, the evidence is against it (arXiv 2607.26637: 'no agent we measure converts organization itself into better answers'; graph indexes below BM25).
- Suggested rewording: Legitimate. The proposal defines no information model at all: a path tree, tags and backlinks. Read 'ontology' as 'information model'; the fix is a light schema. If a formal ontology or knowledge graph is meant, that part is not supported by any lab source or independent study at this size.

**2. Critique 1 evidence and recommendation ('an owner per page ... a few checks in CI on the Git mirror')**

- Strength: strong. Effect on the draft: weakened.
- Challenge: Two weaknesses. (1) The evidence is carried over from other settings and partly unlabelled: OpenAI's repository is three to seven engineers with agents writing everything; Anthropic's 57 of 57 and 87% against 73% are the lab's own numbers on 24 questions; arXiv 2602.11988 is abstract depth and about coding agents. (2) The recommended CI check cannot see owners in this tool.
- Evidence: harness.txt, author's own limit: 'should not be assumed to generalize without similar investment'. structure_ontology.md point 4: the case for a light schema 'does not rest on independent proof that metadata makes agents answer better'. factcheck_wikijs.md P7/L8: ownership, lifecycle rules and locks 'are recorded in no version' and are not page content; what metadata Git sync writes into files is undocumented (admin_storage.txt: 'Documentation coming soon').
- Suggested rewording: State that the case for a light schema rests on governance (you cannot check what has no owner, type or index) and on lab practice in engineer-only repositories, not on measured answer quality. Either keep owner and status in the wiki's own fields and check them through its API, or duplicate them as front matter in the files; say which, because the Git mirror alone does not carry them.

**3. Critique 2 verdict: 'the diagnosis is legitimate; two of the three remedies overreach'**

- Strength: strong. Effect on the draft: weakened.
- Challenge: The reviewer asked questions of a proposal that is silent ('should it be automatic? should statements carry citations?'). A question is not a remedy. Of the two things asked, the review's own note calls citations supported. The third 'remedy' (a claims ledger with computed labels) is the lead's description of the reviewer's personal system, not what was asked for the wiki. So the count 'two of three overreach' is wrong: one is supported, one is open, and one was not proposed.
- Evidence: ingestion_provenance_permissions.md short answer: 'Citations: supported. Every lab assistant examined cites its sources in answers, and the labs' recipes for stored knowledge ask for a source and a date on each fact'. Same note, section 7: 'Citing the source of a statement is recognised, shipped practice at every lab looked at.' Conceded, same section: a ledger of claims with computed trust labels 'is not something any lab ships or describes for shared knowledge', and Microsoft's claim-extraction systems are 'for research purposes only'.
- Suggested rewording: Legitimate. The proposal has no ingestion policy, and both of the reviewer's questions deserve an answer in it. Statement-level sourcing (a link and a date per fact, exact values quoted) is supported lab practice. Whether drafting should be automatic is open (see next item). A separate claims store with computed labels, as in the reviewer's single-owner system, is not supported for 40 writers.

**4. Critique 2, overreach (i): 'no lab product writes shared pages from company sources unattended'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: This is an argument from absence, stated more firmly than the note behind it, and it mixes products with practice. There is a real case for automatic drafting with review from pull requests, tickets and one-audience meeting records. The draft itself recommends a scheduled gardening agent that proposes changes, which is automatic drafting under another name.
- Evidence: Ingestion note section 12: two vendor statements 'may describe agent-written stores that a team shares' (ChatGPT shared project memory, Gemini agent) and their documentation could not be opened; 'The direction of travel is towards more agent-written knowledge, not less'; 'A wiki that depends on people remembering to write will stay thin.' harness.txt line 253 (OpenAI internal practice): background tasks open pull requests, 'Most of these can be reviewed in under a minute and automerged'; line 192: knowledge 'in Google Docs, chat threads, or people's heads' is invisible to agents. Search snippet only (docs.github.com refused): GitHub Copilot Memory creates repository-scoped memories automatically, validated against the current code before use; a third-party article says they carry citations. The proposal itself turns on Claude Meetings auto-join. Against the reviewer, opened today (learn.microsoft.com SharePoint Knowledge Base, updated 2026-11-02): 'There are no automated or scheduled updates. Updates happen only when someone asks.' and pages 'don't inherit permissions from their sources'.
- Suggested rewording: Automatic publishing into shared pages is not supported: the nearest lab product compiles only on request and warns that pages lose their sources' permissions. Automatic drafting is a different thing and has support: OpenAI runs recurring agents that open pull requests on its own knowledge base. Trial it on one path with one audience, from repositories, pull requests and tickets and not from mail or chat, into drafts a named owner accepts. No lab product was found that does this for a shared wiki; two candidates could not be opened.

**5. Critique 2, supported model: 'agent drafting triggered by a person, landing as a suggested edit for a human reviewer'**

- Strength: strong. Effect on the draft: weakened.
- Challenge: In the chosen tool this works only for edits to existing pages by people without edit rights. New pages, which is what ingestion mostly produces, cannot arrive as suggestions. The draft also recommends review while citing evidence that review is mostly hollow, without resolving the tension.
- Evidence: factcheck_wikijs.md L10: approvals cover existing pages only; a planned feedback-board item (2026-11-16) says a suggestion is always tied to an existing page id; no documented way to require review from people with edit rights; Git-origin edits are undocumented and probably bypass approvals. Ingestion note section 12: 'If owners do not read suggestions, model (c) adds delay without adding safety, and direct edits with sampling could be as good.'
- Suggested rewording: Agent-drafted changes to existing pages arrive as suggested edits for the page owner. Agent-drafted new pages go to a drafts path (or the page's Draft publishing state) that search excludes until an owner publishes. Review is sampled and owned per path, not assumed for every edit.

**6. Critique 3 verdict: 'legitimate and the best supported of the five'**

- Strength: weak. Effect on the draft: strengthened.
- Challenge: I tried to break this from both sides and could not. The only fair concession to the proposal is that nothing can 'guarantee' currency and truth; the reasonable demand is a process, and the proposal has none. The draft's clause 'Overreach only if the remedy is heavy automation' answers a remedy the reviewer did not propose and should go. One piece of support is thinner than stated: 'a measured failure (arXiv 2610.10265)' is the authors' own result, abstract depth, on keyed facts in an agent's personal memory.
- Evidence: maintenance_freshness_deletion.md: 'Critique 3 is fair, and it is the best supported of the five'; 'A page nobody has touched for three years has a perfect history'; the supersession studies 'are about agents' personal memory with keyed facts, several are authors' own, and none tests a shared prose wiki'. Proposal: 'A knowledge base is only worth building if we can trust it in five years', so the critique holds the proposal to its own standard.
- Suggested rewording: Keep the verdict. Delete 'Overreach only if the remedy is heavy automation'. Label arXiv 2610.10265 as authors' own, abstract, personal agent memory. Add: no process guarantees truth; what the proposal owes is an owner, a review rule and a removal procedure.

**7. Critique 3 sub-claim: 'The gap is in the proposal, not in the tool'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: Too generous to the tool. The features exist, but several limits bear directly on upkeep for 40 people, and the draft's remedy list (six mechanisms, no owner named) is heavy for a company this size.
- Evidence: factcheck_wikijs.md L8: lifecycle rules 'are set page by page' (a default per path is an open request of 2026-11-07); 'Only one rule may show a banner'; rules and ownership are in no version. L14: owner and lifecycle state are absent from search results, so an agent sees a last-updated date but not that a page is flagged stale. Line 116: no search analytics. guide_page-properties.txt: 'Changes coming from a remote Git repository are still accepted' on a locked page. Summary point 2: 3.0 stable is six weeks old and the Storage, Search, Groups, Users and Security pages are 'Documentation coming soon'.
- Suggested rewording: Most of the gap is in the proposal: the tool ships owners, review rules, a stale banner and suggested edits, none of which the proposal uses. Part is in the tool: rules are set one page at a time, are not in Git, are not shown to agents in search results, and edits arriving from Git are accepted on locked pages. Start with three things one named person owns: an owner per section, a review rule on decision and policy pages only, and a removal procedure.

**8. Critique 4 verdict: 'overreaches as stated; legitimate as an unmeasured risk'**

- Strength: strong. Effect on the draft: weakened.
- Challenge: The reviewer's premise is correct, and the proposal's defence does not reach most of the staff. The proposal says understanding 'belongs to the agents, which search the wiki through MCP', and also says claude.ai web and mobile cannot reach a VPN-only server. So for anyone not on Claude Desktop or Claude Code on a VPN machine, the only search is the browser box. The draft's item (a) mentions people in the browser but misses that the proposal's own architecture makes this the default for non-engineers.
- Evidence: proposal.txt: 'claude.ai can't reach a VPN-only server. Workflows exposed as MCP tools work from Claude Code and Claude Desktop on a NetBird machine, not from claude.ai web or mobile'; 'Connectors connect from Anthropic's cloud, so an internal-only server can't be one.' retrieval_search.md: hybrid is 'true of what the labs ship when they build the index for the customer and retrieve in one shot or for a person'; the staff-reach dependency is 'Not verified here'. Azure semantic ranker (learn.microsoft.com, updated 2026-08-05): 'creates up to 10 variants of the query', the product doing for a person what the proposal leaves to the agent. Copilot's semantic index 'can't be disabled'. No lab product for staff search was found that is lexical only.
- Suggested rewording: The premise is right: every lab product that builds an index for staff pairs keyword with semantic matching. The proposal's answer covers only agents on a VPN machine. For people in the browser, for Portuguese questions against English pages and for PDFs it has no answer, and these are facts, not risks. What is not established is the remedy: adding embeddings now is not supported (next item).

**9. Critique 4 support for the proposal: 'independent 2026 evidence favours a ranked keyword index driven by an agent ... the labs' own agents work this way'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: This evidence comes from a different setting and is thinner than the draft's wording. It is about BM25-ranked English indexes and coding or memory agents, read today at abstract depth, with the per-tier figures taken from an earlier review. The engine here is PostgreSQL full-text search, not BM25, and no source measures an agent over it or English-Portuguese retrieval. In fairness the same thinness cuts against the reviewer: 'plainly inadequate' is unmeasured too, and the PostgreSQL ranking details are snippets from vendors selling an alternative.
- Evidence: retrieval_search.md: arXiv 2607.26497 'abstract opened this session ... figures ... come from the earlier review's full-text read, not re-opened', reader model Qwen3.6-27B; Anthropic's 'start with agentic search' is 'advice to people building an agent, not to people building a search box for staff'; Claude Code material 'is about code. Transfer to prose in two languages is inference'; 'No source in hand measures an agent over PostgreSQL full-text search.' Against the reviewer: hybrid gains of 0.008 to 0.051 nDCG@10 and fusion worse than its better half on 13 to 48% of queries (abstracts). Opened today, support.claude.com 'Retrieval augmented generation (RAG) for projects' (undated): Claude enables retrieval only 'When your project knowledge approaches the context window limit'.
- Suggested rewording: For agents over a few hundred pages, lab guidance and two independent abstracts make 'no embeddings yet' the better-supported starting point, but all of it is about BM25 indexes or file search in English, none about this engine or two languages. Neither 'keyword search is a strength' nor 'keyword search is inadequate' has been measured here. Do not add embeddings now: the measured gain over good lexical search is small, the wiki has no vector option so it means a second system to own, and it would not fix PDFs.

**10. Critique 4 recommendation: 'measure on a fixed bilingual question set (wiki search through MCP, an agent over the cloned files, and with embeddings added); log searches that return nothing'**

- Strength: strong. Effect on the draft: weakened.
- Challenge: Two faults. The test has no arm for a person typing into the browser box, which is the case the critique is strongest on. And the wiki cannot log zero-result searches.
- Evidence: factcheck_wikijs.md line 116: 'Failed or zero-result searches are not recorded by the wiki, so success metrics for retrieval would have to be measured on the agent side.' retrieval_search.md 'Cheapest test' has four arms including the search box and asks for results per subset (same-language, cross-language, paraphrase, known-item, PDF).
- Suggested rewording: Run 60 to 100 real questions from both staff groups in both languages through four arms: the browser search box as typed, an agent through MCP, an agent on a clone, and a throwaway embedding arm to show headroom. Report per subset. Zero-result searches cannot be logged in the wiki; count them in the test and in agent logs. Write down in advance the gap that would justify a semantic sidecar.

**11. Critique 5 verdict: 'legitimate (high confidence); overreach only if it demands proof of return on investment'**

- Strength: moderate. Effect on the draft: strengthened.
- Challenge: The verdict stands. The overreach clause answers a demand the reviewer did not make. The remedy is the weak part: four metric sets with timed workflows per team is heavy for 40 people and names no owner. One input is also thinner than it reads.
- Evidence: metrics_pilot_design.md: 'The critique is fair'; 'One metric would also settle critique 4'; its own closing item asks for an 'Upkeep budget in hours per week, and who carries it'. corpus2/metr_update.txt is an empty refused fetch, so the METR 20% and 19% figures rest on the abstract of the 2025 study alone and any later update is unread. factcheck_wikijs.md: no search analytics, so retrieval metrics must come from outside the wiki; guide_page-properties.txt lists 'Allow Ratings', an unused cheap signal.
- Suggested rewording: Legitimate, with no qualification. Minimum the proposal owes: for each priority one written decision rule with a date and a named decider; for the knowledge base a fixed set of 25 to 50 real questions in both languages; for the pilot a spend cap, a task log and stop conditions. Offer timed workflows per team as optional. Cite METR as one 2025 study of experienced developers, abstract depth.

**12. Gets right, item 1: 'Order and staging'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: Too generous. Seats first is right. But the self-hosted agent pilot sits in Priority 0, ahead of the knowledge base and before any rules. The knowledge base 'MVP' is three engineering repositories, so staging postpones the hard cases (non-engineers, Portuguese, restricted topics) instead of testing them. No stage has a gate.
- Evidence: agent_deployment_security.md (as summarised in the brief): security 'is the largest unaddressed risk'; the pilot has 'no outbound control, no approval rule for sends or writes ... and no stop conditions'. proposal.txt: the test instance 'holds three existing repositories'; open question 'Who outside engineering should be able to edit the knowledge base, and which topics?'; recommendation 3 leaves 'extra value' undefined.
- Suggested rewording: Hosted seats first and automation last is the right order. The placement of the self-hosted pilot in Priority 0 is not justified, and starting the knowledge base with engineering content only defers the cases the critiques are about; include one non-engineering topic in Portuguese in the first stage.

**13. Gets right, item 2: 'Markdown in Git as the substrate'**

- Strength: strong. Effect on the draft: weakened.
- Challenge: Right as a principle, generous as a description of what the proposal would deliver. In Wiki.js 3 the database is the system of record and Git is a mirror. The two-way sync the design rests on has no prose documentation. The lab evidence for Markdown in Git comes from engineer-only repositories. Two write paths carry different controls, and a clone reads every file regardless of per-path permissions.
- Evidence: factcheck_wikijs.md: 'Is also a Git repository' overstates; ownership, lifecycle rules, approvals, glossary, comments, permissions and audit log are not page content; admin_storage.txt and dev_modules_storage.txt are 'Documentation coming soon', so 'conflict handling and what metadata is written to the files are undocumented'; 'tested' is an unverified first-hand claim on a laptop. retrieval_search.md: 'a clone bypasses the wiki's per-path permissions'. proposal.txt says both 'a topic can be open to everyone or to one team' and 'a Git repository anyone on the team can clone'.
- Suggested rewording: Versioned Markdown is the substrate the labs describe, and choosing it is right. The proposal's specific claim, one wiki that 'is also a Git repository' synced both ways, is undocumented in the chosen tool, leaves governance data outside Git, and creates a second write and read path that skips the wiki's locks, approvals and per-path permissions. Test conflict handling and decide who may push before relying on it.

**14. Gets right, item 5: 'One VM per person ... matches both projects' own security policies'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: A control is being listed as something the proposal gets right while the draft's own item F lists the same pilot as wrong. The isolation choice is correct; the pilot as specified is not ready. The draft also does not ask whether the pilot is needed, given that its own item E says hosted features narrow the case.
- Evidence: Security check in the brief: 'Right as a first layer, not sufficient', and 'VPN-only limits inbound traffic only'. Draft item F: 'both projects put prompt injection outside their security scope'. Draft item E: API and webhook triggers and self-hosted environments 'narrow the case for Option B and are not weighed'.
- Suggested rewording: Move to a mixed entry: 'Per-person isolation is the right first control and matches both projects' policies. It protects colleagues from each other, not the person whose agent reads untrusted mail; the pilot lacks outbound limits, approval rules, logging and stop conditions, and the case for it over hosted scheduled tasks is not made.'

**15. Gets right, item 7: 'A tool that already ships owners, lifecycle rules, approvals, an AI badge on agent edits and a guidelines page'**

- Strength: strong. Effect on the draft: overturned.
- Challenge: This is not something the proposal gets right. The proposal names none of these features and argues for the tool on Git history. Credit for a lucky choice belongs in a neutral finding. The same tool is a six-week-old rewrite with one maintainer and stub documentation, which the proposal does not disclose while promising trust 'in five years'.
- Evidence: structure_ontology.md point 5: 'The proposal uses none of them.' factcheck_wikijs.md summary point 2: 3.0 stable 'is six weeks old (released 2026-11-01, a complete rewrite)', about ten minor versions since, and '"Trust it in five years" rests on a product in that state'; the beta post warned 'data loss is unlikely but possible'.
- Suggested rewording: Remove from the 'gets right' list. Add as a finding: 'The chosen tool happens to ship most of what critiques 1 to 3 ask for, which the proposal neither mentions nor configures. It is also a six-week-old rewrite with one maintainer and undocumented storage, which the proposal does not disclose.'

**16. Gets right, items 6 and 8: 'Candour about limits' and 'Most product facts check out'**

- Strength: moderate. Effect on the draft: weakened.
- Challenge: Both are overstated against the draft's own 'wrong' list. Items D, E, F and H record about a dozen errors or omissions, and those in D, E and H favour the proposal's preferred options. The Notion and Drive checks are all at snippet depth, so 'check out' for those columns is not a full-text finding. The candour covers small limits and omits the largest: the tool's age, an administrator's power to purge history, and the injection exposure of the pilot.
- Evidence: factcheck_notion_drive_automation.md: 'Every Notion, Google, Activepieces, Windmill, Zapier, Make ... item below is at this depth [snippet]'. Draft item D: 'The comparison table is tilted'. factcheck_wikijs.md: 'Nothing anyone does can erase the record' is partly wrong; the tool's maturity is left out.
- Suggested rewording: Item 6: 'Candid about several limits (PDFs, link resolution, database backup, security records); silent on the tool's age and on what an administrator can erase.' Item 8: 'The Claude and Wiki.js facts mostly check out against documentation. The Notion and Drive columns were checked at snippet depth only, and the errors found there run in the proposal's favour.'

**17. Gets right, items 3 and 4: no knowledge graph or vector database at this scale; a personal token per person**

- Strength: weak. Effect on the draft: survives.
- Challenge: I tried to break both and could not, with two qualifiers. 'No vector database' is a default the proposal asserted, not a result. The per-person token is sound only while assistants hold read-only scope and nobody connects an administrator's token.
- Evidence: retrieval_search.md: 'do not add embeddings now'; graph indexes 'stay below BM25 and are costly' (draft's own citation). factcheck_wikijs.md L3/L4: tokens act with the person's rights; the dialog opens 'with read-only defaults preselected'; 'a root administrator's token would carry manage:system into an assistant'.
- Suggested rewording: Item 3: add 'as a starting point to be tested, not as a demonstrated strength'. Item 4: add 'with read-only scope by default and no administrator tokens for assistants'.

### Factual errors found in the draft

- Critique 4 recommendation 'log searches that return nothing': Wiki.js 3 records no search events. factcheck_wikijs.md: 'Failed or zero-result searches are not recorded by the wiki'. It has to be measured in the test or on the agent side.
- Critique 1 recommendation 'an owner per page ... a few checks in CI on the Git mirror': ownership and lifecycle rules are not page content and 'are recorded in no version'; whether Git sync writes any metadata into the files is undocumented. A CI job on the mirror cannot check owners or review dates unless they are duplicated in front matter.
- Critique 2 'agent drafting ... landing as a suggested edit': suggested edits exist only for existing pages and only for people without edit rights (factcheck_wikijs.md L10). New pages cannot arrive as suggestions, and edits arriving from Git are undocumented and probably bypass approvals.
- Critique 2 'two of the three remedies overreach': the reviewer raised two questions (automatic, citations). The ingestion note calls citations 'supported'. The 'claims ledger with computed labels' is the draft's own framing of the reviewer's personal system.
- Critique 2 'No lab product writes shared pages from company sources unattended': stated as a finding, but the ingestion note says the documentation for two candidates (ChatGPT shared project memory, the Gemini agent's self-built knowledge base) could not be opened. It also sits beside OpenAI's own practice of recurring agent pull requests that are 'automerged' (practice, not a product; mostly code clean-up and quality grades). It should read 'none found'.
- Critique 4 verdict calls the points 'an unmeasured risk', but two of the four it lists are facts: a Portuguese query matches an English page only on shared tokens ('a property of lexical search, not a risk estimate'), and PDF text is not indexed.
- Critique 3 'Showing a superseded value is a measured failure (arXiv 2610.10265)': per the maintenance note this is the authors' own result, read as an abstract, on keyed facts in an agent's personal memory. The draft gives it without those labels.
- Critique 1 evidence '57 of 57 facts against 41 of 57' and '87% against 73%': these are Anthropic's own measurements on its own models (24 questions for the second). The draft presents them without the 'lab's own numbers' label the evidence standard requires.
- Critique 5 'METR trial: developers believed they were 20% faster and were measured 19% slower': the only METR file with content is the abstract; corpus2/metr_update.txt is a refused fetch (STATUS 000). The figure stands for the 2025 study of experienced open-source developers and should be dated and scoped as such.
- 'Gets wrong' item D relies on Notion and Google facts ('the Business plan has SAML SSO', 'admin restore for 25 days, Vault') that the fact-check note holds at snippet depth only. They are stated in the draft as settled.
- Critique 3 'The gap is in the proposal, not in the tool' is too absolute: lifecycle rules can only be set page by page, only one rule may show a banner, and owner and lifecycle state do not appear in search results (factcheck_wikijs.md L8, L14).

### Points neither side had raised

- Who can actually use an agent to search the wiki. By the proposal's own text, claude.ai web and mobile cannot reach a VPN-only server; only Claude Desktop or Claude Code on a VPN machine can. Neither the draft nor the proposal says how non-engineering staff get agent search, so the browser box is their default. This is the strongest single point for critique 4, and the retrieval note marks it 'Not verified here'.
- The proposal already contains automatic ingestion: Claude Meetings auto-join writes summaries, action items and transcripts without a person asking each time. Neither side says where those records go, who can read them, whether any of it should reach the wiki, or how outside guests consent.
- Two write and read paths with different controls. Browser edits pass through the wiki's permissions, locks and approvals; Git pushes are accepted on locked pages and a clone reads every file. The proposal promises per-team topics and a repository 'anyone on the team can clone' in the same design.
- A language policy. Nobody says in which language pages are written, whether key pages exist in both, who translates, or how locales are set. With a single locale, Portuguese pages would be stemmed with the English dictionary (retrieval note, inference).
- The tool's maturity against the proposal's own bar. 'Trust it in five years' rests on a 3.0 release six weeks old, a complete rewrite, one maintainer and stub documentation for storage, search, groups, users and security. The reviewer did not raise this, and the draft's lists carry it only as a line under candour.
- The thin-wiki risk. The draft's preferred model (people write, agents draft on request) has a known failure the ingestion note states: 'A wiki that depends on people remembering to write will stay thin.' The draft does not weigh it against the risks of automatic drafting.
- Ownership and size of the remedy. Taken together the draft recommends well over twenty mechanisms across five critiques and names no owner or weekly hour budget. For 40 people it should rank them and say which three to five come first and who carries them.
- Cheap levers already in the tool that neither side uses: page ratings ('Allow Ratings'), 'Include in Search Results' for archived pages, the Draft publishing state for agent-drafted pages, and the glossary with aliases in both locales.
- What the reviewer's five critiques miss, conceded on the reviewer's side: security of agents and of an agent-writable shared store (the security check calls it the largest unaddressed risk), personal data and erasure, and the fact that the reviewer's single-owner system avoids permission, concurrency and accountability problems a shared wiki has.
- The settings gap in all the evidence. lab_practice_primary_sources.md: 'No primary source describes a wiki shared by about 40 people, engineers and non-engineers, in two languages.' Every verdict on either side is an inference from engineer-only repositories, agent memory experiments or enterprise suites, and the report should say so once, plainly.
- Claude's own team product behaves like the proposal at small size and unlike it at larger size: Projects load all knowledge into context and switch to a retrieval tool only near the context limit (support.claude.com, opened today, undated). That supports 'no retrieval layer needed for the pilot' and also shows the lab adds one as the corpus grows.

### Overall

On the evidence gathered, the reviewer is right more often than the draft allows on critiques 1, 2 and 4, and exactly as right as the draft says on 3 and 5.

The draft's recurring move is to grant the diagnosis and then attach "overreach" to a remedy the reviewer did not state: a formal ontology, unattended publishing, a claims ledger, embeddings now, proof of return on investment. That reads as balance, but for critiques 1, 3 and 5 the evidence points one way. The review's own notes say that no lab account of a working knowledge base stops at storage, and that each adds structure, an ingestion gate, recurring upkeep and a fixed question set.

Recommended changes to the verdicts:
- **Critique 1:** "legitimate; read ontology as information model; a formal ontology is not supported".
- **Critique 2:** "legitimate; statement-level sourcing is supported; automatic drafting with review is an open question with some lab precedent; automatic publishing and a claims ledger are not supported".
- **Critique 3:** unchanged, minus the hypothetical overreach clause, plus the tool's own limits.
- **Critique 4:** "premise correct; the proposal's defence covers only agents on a VPN machine; cross-language and PDF gaps are facts; adding embeddings now is not supported; measure, including the browser box".
- **Critique 5:** unchanged, minus the hypothetical clause, with a lighter remedy.

Where the reviewer does go too far or falls short:
- The personal-system analogy does not transfer to 40 writers and several audiences.
- "Hybrid is best practice" is not the labs' advice for an agent over a few hundred pages, and the measured gains are small.
- "Plainly inadequate" search is as unmeasured as the proposal's "strength".
- The five critiques leave out security and data protection.

The "gets right" list needs trimming:
- Item 7 is credit for features the proposal never mentions.
- Item 2 describes a two-way sync that the tool's documentation does not describe.
- Item 5 lists as right a pilot the draft elsewhere lists as wrong.
- Item 1 overlooks that the riskiest component is in Priority 0.

Four recommendations need rewriting because the chosen tool cannot do them as written: zero-result logging, owner checks on the Git mirror, suggested edits for new pages, and per-page rules as a cheap default.

Limits of this review: about 17 tool calls; three web pages opened and one refused; the GitHub Copilot Memory point is snippet depth and from a Microsoft subsidiary rather than a lab research group; nothing was run on a Wiki.js instance.
