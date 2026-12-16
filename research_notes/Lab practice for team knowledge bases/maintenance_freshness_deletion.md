# Maintenance, freshness, truth and deletion (critique 3)

Date of work: 2026-12-16. Sources are labelled by type and depth. "On disk" means a page downloaded by the earlier run and read here in full. "Snippet" means the host was refused and only a search summary was seen.

## Short answer

1. **Critique 3 is fair, and it is the best supported of the five.** The proposal names no page owner, no review date, no check for stale or contradictory pages and no procedure for removing anything. Every lab source that describes a working knowledge base adds an active upkeep process on top of storage (F1, F2, F7, F8).
2. **Git history is not a guarantee of truth.** It records what was written, when, and under whose account. It says nothing about whether the text was right when written or is right today. A page nobody has touched for three years has a perfect history. OpenAI, whose knowledge base is also Markdown in a repository, still says such text "rots instantly" without mechanical checks (F1). Anthropic says a wrong or drifted note "can be read, and trusted" later (F2).
3. **The proposal's storage choice is nonetheless the one the upkeep mechanisms need.** Linters in CI and an agent that opens fix-up pull requests both presuppose text files under version control (F1). And Wiki.js 3 already ships page owners, lifecycle rules, a stale banner, owner notifications and reviewed suggestions (F3). The proposal does not mention or configure any of them. The gap is in the proposal, not in the tool.
4. **"Nothing anyone does can erase the record" is wrong in both directions.** An administrator can purge wiki history, the audit log expires after 90 days by default, and Git history can be force-pushed unless the branch is protected (F3, F5). In the other direction, a pasted credential, a client's confidential text or personal data really is hard to remove: the wiki database, the Git mirror, every clone, the host's caches and backups all hold it (F5). The proposal treats permanence only as a benefit and has no removal procedure.
5. **For an EU company, "forever" cannot be the retention rule for personal data.** This rests on snippets only (F6). The lab's own versioned memory product ships bounded retention and a redact call "for compliance workflows such as removing leaked secrets or PII, or fulfilling user deletion requests" (F2).
6. **The critique overreaches if its remedy is heavy automation.** Anthropic says continuously checking all memory "might not be practical" (F2), independent work finds continuous LLM rewriting degrades memory (F4), and the read-time validity studies are on agents' personal memory, not on shared prose wikis (F4). For about 40 people the supported remedy is small: an owner and a review date per page, a few deterministic checks, a scheduled agent that proposes and does not apply, and a short fixed question set.

## Question

How do the frontier labs and the research keep a knowledge base current and true, and is Git history, which the proposal calls "the deciding row", a guarantee of truth?

## What the proposal says (first hand, from the text of the proposal)

- "A knowledge base is only worth building if we can trust it in five years: that nothing in it can quietly disappear, that we know who wrote every line" (lines 154-155).
- "History is the deciding row. With Git, nothing anyone does can erase the record: a deleted page is one revert away, and every line can be traced to the person and the day it changed." (lines 210-212).
- "Users, groups and comments live in the database, not in Git" (line 237).

## Findings

### F1. OpenAI, Harness engineering (lab internal practice, full text, corpus/harness.txt)

- A single large instruction file "rots instantly": "A monolithic manual turns into a graveyard of stale rules. Agents can't tell what's still true, humans stop maintaining it, and the file quietly becomes an attractive nuisance."
- "A single blob doesn't lend itself to mechanical checks (coverage, freshness, ownership, cross-links), so drift is inevitable."
- "We enforce this mechanically. Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly. A recurring "doc-gardening" agent scans for stale or obsolete documentation that does not reflect the real code behavior and opens fix-up pull requests."
- "On a regular cadence, we have a set of background Codex tasks that scan for deviations, update quality grades, and open targeted refactoring pull requests. Most of these can be reviewed in under a minute and automerged."


### F2. Anthropic (lab research and product docs, full text, on disk)

- "The components of agent memory" (published 2026-11-06, https://www.anthropic.com/research/components-of-agent-memory [corpus/memory.txt], lab research/own practice): "a note that's wrong from the start or that drifts as the environment changes can be read, and trusted, by Claude in a later session." Dreaming "checked the note against the session transcript, caught its error, and rewrote it. The transcript gave Claude a ground truth to validate its memory against."
- Same: "Another question is how to keep memory reliably up to date... Dreaming is one way to fix these mistakes (Figure 8), but it requires compute. Directing Claude to continuously check all its memories might not be practical. It may be important instead to focus dreaming on information that's likely to change or to carefully tune the cadence".
- Same: "Claude needs to use compute to maintain memory representations and make sure they don't accumulate errors or hallucinations." And one wiki "grew larger than the documents themselves".
- Dreams docs (platform.claude.com/docs/en/managed-agents/dreams, research preview, corpus/dreamsdocs.txt, product docs): "over many sessions a memory store accumulates duplicates, contradictions, and stale entries." "The input store is never modified, so you can review the output and discard it if you don't like the result."
- Managed Agents memory docs (platform.claude.com/docs/en/managed-agents/memory, corpus/memdocs.txt, product docs): "Every change to a memory creates an immutable memory version, giving you an audit trail and point-in-time recovery". "Use read_only for reference material, shared lookups, and any store the agent does not need to modify." content_sha256 precondition against concurrent overwrite.
- Same docs, deletion: "Redact scrubs content out of a historical version while preserving the audit trail (who did what, when). Use it for compliance workflows such as removing leaked secrets or PII, or fulfilling user deletion requests." Versions "are retained for 30 days after they are written" (recent versions of a live memory kept regardless). So the lab's own versioned memory product is NOT append-only-forever: it ships bounded retention and a redact operation.

### F3. Wiki.js 3 upkeep features (product docs, full text, on disk in scratchpad/wj; docs.js.wiki, pages modified Aug-Nov 2026; 3.0 stable released 2026-11-01)

- Page ownership and lifecycle rules EXIST (guide_page-properties.txt): triggers "Days since last content update", "Every number of days", "Days since last comment"; actions "Show banner" (default text warns "the information might be outdated and needs a review"), "Notify page owner(s)", "Move page to...", "Apply tags...". Docs example: "ask a review from the page owner every 90 days to ensure the information is still up to date". Ownership defaults to "Page Creator".
- Release post (2026-11-01): "you can display a stale banner on pages that haven't been updated for 3 months and notify the page owners to review them."
- Approvals / Suggest Edits: read-only groups submit edits; reviewer groups approve or reject from the Inbox "Pending Review" tab. Watching pages gives notifications.
- Page history: timeline with action, timestamp, author; Restore adds a new revision "keeping all existing revisions in place".
- History is NOT indelible inside the wiki: Utilities has "Purge History: Delete history (content versioning) older than the selected timeframe. This applies to all sites." Page delete: "The page can still be recovered from the history, unless the history has been purged by an administrator."
- Audit log: "By default, all events up to 90 days are kept. A scheduled job runs once a day to purge older entries."
- Webhooks: page-event webhooks exist, but the docs' Events section reads "todo". Scheduler: observability of built-in jobs only; no user-defined jobs documented.
- Storage (Git sync) admin page: "Documentation coming soon". How a purge or deletion propagates to the Git target is not found in the docs.
- Not found in the docs: staleness triggered by a change in a cited source; per-statement validity or supersession; a "verified on" field distinct from last edit; link or contradiction lint. The time trigger is "since last content update", which measures edits, not verification.
- The proposal does not mention lifecycle rules, page owners or review dates anywhere (grep of proposal.txt: no match for stale/lifecycle/review date; "review" appears only as "review in a pull request").

### F4. Research on staleness and supersession (reused from the repository's "Frontier methods since February 2026" report; two abstracts re-opened this session)

- Read-time validity. arXiv 2610.10265 (2026-10-07; authors' own; abstract re-opened): "serving only the active value of each correctly keyed slot eliminates observed stale exposure; without update resolution, 70.3% of prompts expose a superseded value." Caveat in the same abstract: "Missed merges leave stale values active, whereas false merges silently remove current values".
- Keeping the old value visible is harmful. arXiv 2609.08258 (2026-09-08; independent; abstract, via report): in five memory systems that mark contradicted facts invalid without deleting them, the revoked fact "outranks its replacement, and leads agents to the unsafe action". arXiv 2610.36308 (2026-10-26; independent; abstract, via report): swapping one unrelated statement for the obsolete competing one cut accuracy from 100% to 44.6% on a 7B model.
- Contradiction detection by similarity is weak. arXiv 2606.26511 (2026-06-25; authors' own, single author, templated data; via report): cosine similarity separates contradiction from duplicate with AUROC 0.59; a keyed rule on a bi-temporal ledger reached 0.95-1.00.
- Continuous LLM rewriting degrades. arXiv 2605.12978 (2026-05-13; independent; via report): consolidated memory utility "first rises, then degrades, and can fall below the no-memory baseline".
- Relevance to a Git wiki: Git history is exactly "old values preserved". That is harmless only if superseded text is kept out of what search and the MCP read tools return. A page that says X beside an older page that says not-X is the measured failure case; history behind a "history" tool is not.

### F5. Deletion

- Forget benchmark. arXiv 2610.18052 "Can Agents Forget When Asked?" (submitted 2026-10-13; authors' own benchmark; abstract opened this session): "no system passes more than 1.5% of forget requests end to end, and most pass none at all. These systems either leave the requested information extractable under simple attacks or delete far more than requested." Scope: conversational agent memory systems, 50 dialogues, 135 requests; not wikis.
- Git hosting. GitHub Docs, "Removing sensitive data from a repository" (docs.github.com; host refused; SNIPPET via search summary, some wording from Enterprise Server and translated pages): a force-pushed rewrite leaves the original commits reachable in other clones, in forks, by SHA in cached views and in pull requests; fork and clone owners must be asked individually; cached views and PR references need a request to GitHub Support, which "will only assist in the removal of sensitive data in cases where we determine that the risk can't be mitigated by rotating affected credentials"; a collaborator pushing from an old clone brings the data back; commit hashes change, signatures break, closed PRs lose diffs.
- The wiki itself. Wiki.js 3 docs (F3): the only documented history removal is "Purge History: Delete history (content versioning) older than the selected timeframe. This applies to all sites." That is a time cut-off across every site, not removal of one statement from one page's history. A per-version redact is not found in the docs. The storage docs are "Documentation coming soon", so whether a purge touches the Git mirror is not documented.
- Contrast: Anthropic's memory stores ship a redact call for exactly this purpose and a 30-day version retention (F2). Notion and Drive's bounded history, which the proposal counts as a defect, is the same design choice seen from the other side.
- So "nothing anyone does can erase the record" is false in one direction (an administrator can purge wiki history; anyone with push rights can force-push unless the branch is protected; the audit log expires after 90 days by default) and uncomfortably true in the other (a pasted secret, a client's text or personal data persists in the wiki database, the Git mirror, every clone, the hosting provider's caches, backups, and any agent memory or index built from it).

### F6. EU data-protection law and regulators (SNIPPET depth except the Microsoft page: eur-lex.europa.eu, edpb.europa.eu, aepd.es, cnil.fr were refused or not attempted; taken from search summaries)

- GDPR Article 17 (erasure) and Article 5(1)(e) (storage limitation) apply to personal data in a company wiki. Not opened; statute text is uncontroversial but is listed under could-not-verify for wording.
- EDPB Guidelines 02/2025 on processing personal data through blockchain technologies (v1.1 adopted 2025-04-08; v2.0 dated 2026-07-07): controllers must ensure "data minimisation and storage limitation" and that erasure and rectification are effectively exercisable; the executive summary says storing personal data on a blockchain "should be avoided, if this conflicts with data protection principles". This is the regulator's position on an immutable append-only store. It is an analogy, not a ruling on Git: Git history can be rewritten, a blockchain cannot.
- AEPD (Spain), "Agentic Artificial Intelligence from the Perspective of Data Protection", February 2026, v1.1, 71 pages (aepd.es/en/guides/agentic-artificial-intelligence.pdf; snippet via law-firm summaries): distinguishes short-term context, long-term stores and logs; endorses clear rules on what an agent may store, why and for how long; recommends segregation by processing activity, case or user, "strict retention periods", and that where memory contains personal data the system support access and erasure from the outset.
- EDPB blockchain guidelines, erasure (CMS law-firm summary of the 2025 draft; snippet): rights to erasure, objection and rectification must be built in by design; where deletion from the chain is impracticable the usual route is to delete the off-chain data or keys so the on-chain remainder is no longer personal data. I could not confirm the wording of section 5.2 of the final text.
- CNIL (France), exploratory note on agentic AI, 2026-07-20 (snippet): flags storage limitation under Art. 5(1)(e) where diffuse memory instances complicate monitoring of retention periods, and difficulty meeting data-subject rights under Arts. 15-22.
- Microsoft Learn, "Data Subject Requests for the GDPR and CCPA" (opened this session; lab product docs): even for system logs, where rectification is refused because "Modifications would compromise the historical record of actions", Microsoft "provides the ability to access, export, and delete system-generated logs that you might need to complete a DSR." A lab's compliance documentation thus keeps deletion available even for audit records.
- Proportion: an internal engineering wiki holds little personal data by design (author names on commits, the odd customer contact, HR-adjacent pages if non-engineering staff join). Author attribution of employees has an obvious legal basis. The risk is real but narrow: it sits in what gets pasted (client data, incident details naming people, credentials) and in the proposal's promise that it stays forever.

### F7. Google's published practice for its own documentation (SNIPPET depth: google.github.io and abseil.io refused)

- Google documentation guide, best practices (google.github.io/styleguide/docguide/best_practices.html; Chromium copy): update docs in the same change as the code; a small set of fresh, accurate docs beats a large pile in disrepair; delete dead documentation.
- "Software Engineering at Google", chapter 10 Documentation (abseil.io mirror; O'Reilly 2020): documentation treated like code (source control, owners, review, issue tracking); documents without owners go stale.
- Same chapter (snippet): Google's most successful documentation efforts treat docs like code and fold them into the engineering workflow; g3doc made it easier to find a documentation owner to review a suggested fix.
- g3doc (R. MacNamara, SREcon16 Europe slides, usenix.org; snippet): Markdown stored in the main codebase and rendered at a predictable URL; "30% of doc changelists contain code"; a 2014 internal survey had 48% of engineers naming docs as their top productivity issue.
- Freshness dates with owner reminders: two searches did not confirm this from a Google source (see could-not-verify). A non-lab example of the mechanism is the UK government developer docs tool that scans review dates and alerts the page owner (technology.blog.gov.uk, 2020-09-25; snippet).

### F8. Other lab practice already in the earlier notes (not re-opened)

- Microsoft's IT group scans sites every six months for pages to retire; SharePoint Knowledge Base has a health check and no scheduled updates, and "removing a source doesn't remove guidance taken from it" (ingestion_provenance_permissions.md, S42, S43).
- Review is weak by default: over 70% of pull requests changing agent instruction files got no substantive review (same note, S39).

### F9. Human factors (community; via "Community views on knowledge bases" report)

- Knowledge bases mostly fail by neglect: "I deleted my second brain" (HN 44402470, 2025) is the reference case for write-once, read-never. The "82% abandon within six months" figure has no source.

## The mechanisms and how strong the evidence is

| Mechanism | Evidence | Strength | Fit to the proposed stack |
|---|---|---|---|
| Owner and review date per page | OpenAI lists "freshness, ownership" among the mechanical checks a knowledge base needs (F1). Google: documents without owners go stale (F7, snippet). Microsoft IT scans every six months (F8). Wiki.js ships it (F3). No source measures the effect. | Moderate: wide practice, no measurement | Built in: lifecycle rule "Days since last content update" with banner and owner notification. Needs owners assigned to people who still work there, not left at "Page Creator". The trigger measures edits, not verification. |
| Staleness triggered by a change in the cited source | OpenAI's gardening agent looks for docs that do "not reflect the real code behavior" (F1). Google: update docs in the same change as the code (F7, snippet). Counter-case: SharePoint Knowledge Base, where "removing a source doesn't remove guidance taken from it" (F8). | Moderate where the source is machine-readable (code, config); weak for policy and process pages | Not found in the Wiki.js docs. Possible outside the wiki for pages that name a source path or commit. |
| Validity resolved at read time; superseded statements kept out of results | 2610.10265 (authors' own), 2609.08258 and 2610.36308 (independent, abstracts) (F4). Dreams replaces "stale or contradicted entries ... with the latest value" (F2). | Moderate for the principle; weak for transfer to prose pages | Practical form: one canonical page per topic; superseded pages deleted or moved to an archive path that search and the MCP token cannot read. Git keeps the old text, which is the right place for it. |
| Lint in CI | OpenAI: "Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly" (F1). One team's account, self-reported, no numbers. | Moderate: single lab, but deterministic and cheap | Works on the Git mirror: required front matter, review date not past, links resolve, no orphan pages. With two-way sync, browser edits are committed directly, so for them the lint reports after the fact instead of gating. The proposal itself lists unresolved wiki links on GitHub as an open problem. |
| Scheduled gardening agent that proposes changes | OpenAI's "doc-gardening" agent "opens fix-up pull requests" (F1). Anthropic's dream writes to a separate store so the owner can "review the output and discard it" (F2). Against: continuous rewriting degrades (F4); most such pull requests get no real review (F8). | Moderate for propose-only on code-adjacent pages; weak for unattended rewriting | Pull requests on the mirror fit. Whether the MCP server can file a suggested edit instead of a direct edit was not checked here. |
| Fixed question set re-run as a regression test | Anthropic scored its wiki on 25 questions against graded criteria (F2, same article). OpenAI evaluates its data agent on curated question-answer pairs (earlier note). | Moderate as lab practice | Independent of the stack. Belongs with critique 5. |

## What Git history gives and does not give

Gives: recovery from a wrong delete or a bad edit; who changed what and when, at the level of an account; diffs; a place for review; the substrate for CI checks and for agent pull requests; portability. These are real, and the labs' own stores version everything for the same reasons (F2).

Does not give:
- Truth at the time of writing, or currency now.
- Detection of contradiction between two live pages.
- Removal of superseded text from what agents read. History hides only what someone removed.
- Authorship in the full sense. A wiki save is "one commit under the editor's name", and agents connect "with a personal token per person", so an agent's text is committed under a person's name. The wiki marks such edits with a badge in its own page history (dev_mcp.txt); whether that reaches the Git commit beyond the commit message is not documented.
- Completeness. The proposal itself notes "Users, groups and comments live in the database, not in Git". Approvals, lifecycle state and ownership are database features too.
- Indelibility. See F3 and F5.

## The cost of "nothing can quietly disappear" when something must disappear

What a real removal would take with this stack, from the sources above: (1) for a credential, rotate it, because rewriting is not enough; (2) edit or delete the page; (3) rewrite the repository history and force-push; (4) ask the host to drop cached views and dangling commits; (5) have every engineer and every agent VM delete or re-clone; (6) remove the old versions from the wiki's database, for which the only documented tool is a time-based purge across all sites; (7) deal with backups, the search index, and any agent memory or project knowledge that read the page. None of this is in the proposal. The pilot of always-on agents per person multiplies step 5 and 7.

Proportionate fixes: a rule on what may not go into the wiki (credentials, client-confidential text, personal data beyond names of staff as authors); secret scanning on the mirror; branch protection against force-push except by an administrator; a written removal procedure; a stated retention for wiki history, audit log and backups; and dropping the word "forever" for anything that contains personal data.

## Is critique 3 fair?

Yes. It is fair as a diagnosis and modest remedies answer it. It should be worded as "the proposal has no upkeep process and mistakes history for truth", not as "the tool cannot do upkeep", because the tool can. The reviewer should also accept the other half: the Git and Markdown choice is what makes the labs' upkeep mechanisms possible, and history with attribution is itself lab practice.

## Evidence against the expected answer

Against "the proposal neglects maintenance and the critique is simply right":
- The chosen tool has owners, lifecycle rules, stale banners, notifications and approvals built in (F3). Turning them on is configuration, not a redesign.
- Versioned Markdown is the substrate OpenAI's linters and gardening agent run on (F1). A Notion or Drive base would make those checks harder.
- Versioning with an audit trail is what the lab's own memory product does (F2). The proposal's instinct that history matters is right.
- Anthropic says checking all memory continuously "might not be practical" and independent work finds continuous LLM rewriting degrades (F2, F4). An elaborate automatic maintenance layer is not supported either.
- The staleness and supersession studies are about agents' personal memory with keyed facts, several are authors' own, and none tests a shared prose wiki (F4).
- OpenAI's account is one team of engineers whose docs describe code, where "true" can be checked against behaviour. Most non-engineering pages have no such ground truth; only an owner can confirm them.
- No source measures how much an owner and review date improve accuracy. The mechanism rests on practice, not on a result.

Against "Git history is worthless as a trust mechanism":
- A bounded history is a real weakness for accidental loss, which is the proposal's stated worry, and the earlier fact-check found the Notion and Drive history figures accurate.
- The personal-data exposure of an internal engineering wiki is small if a content rule is kept, so the legal point is narrow, and my legal sources are snippets.

## What I could not verify

- GDPR Articles 17 and 5(1)(e): the statute text was not opened (eur-lex.europa.eu refused). The EDPB, AEPD and CNIL documents were not opened; everything in F6 except the Microsoft page is from search summaries. The exact wording of section 5.2 of EDPB Guidelines 02/2025 v2.0, and whether it rejects technical impossibility as a justification, is unconfirmed.
- GitHub's current English page on removing sensitive data was not opened (docs.github.com refused); the summary drew partly on Enterprise Server and translated pages.
- Whether Google uses freshness dates with automatic owner reminders. I recall this from the documentation chapter of "Software Engineering at Google", but two searches did not confirm it and the host was refused. Treat as unverified.
- How Wiki.js 3 Git storage behaves on a history purge, on a force-push to the remote, or on a rewritten remote history: the storage page says "Documentation coming soon".
- Whether Wiki.js lifecycle rules, page ownership and approval state are written to the Git mirror (for example as front matter) or live only in the database.
- Whether the wiki's MCP server lets an agent submit a suggested edit for review instead of a direct edit.
- The webhook event list ("todo" in the docs), so whether a page-updated webhook could drive an external check.
- arXiv 2609.08258, 2610.36308, 2606.26511 and 2605.12978 were not re-opened; they are cited as recorded in the repository's earlier report.
- No measurement exists, in anything I opened, of the accuracy over time of any lab's internal knowledge base.

## Source index

- OpenAI, "Harness engineering: leveraging Codex in an agent-first world", openai.com/index/harness-engineering (2026; on disk corpus/harness.txt). lab_internal_practice, full_text.
- Anthropic, "The components of agent memory", anthropic.com (2026-11-06; corpus/memory.txt). lab research and own practice, full_text.
- Anthropic, Dreams docs, platform.claude.com/docs/en/managed-agents/dreams (research preview; corpus/dreamsdocs.txt). product docs, full_text.
- Anthropic, Using agent memory, platform.claude.com/docs/en/managed-agents/memory (corpus/memdocs.txt). product docs, full_text.
- Wiki.js 3 docs, docs.js.wiki: guide/page-properties (mod. 2026-11-22), admin/utilities (2026-11-20), guide/pages, guide/history (2026-09-19), admin/approvals (2026-08-21), guide/suggest-edits (2026-08-24), guide/inbox (2026-10-28), admin/audit, admin/webhooks (2026-08-17), admin/scheduler (2026-10-29), admin/storage (2026-10-28), dev/mcp; release post js.wiki (2026-11-01). product_docs, full_text.
- arXiv 2610.18052 (2026-10-13) and 2610.10265 (2026-10-07): abstracts opened this session.
- Microsoft Learn, "Data Subject Requests for the GDPR and CCPA", learn.microsoft.com/en-us/compliance/regulatory/gdpr-data-subject-requests (opened this session). lab_product docs, full_text.
- Snippets only: GitHub Docs (removing sensitive data); EDPB Guidelines 02/2025 (v2.0, 2026-07-07); AEPD agentic AI guidance (Feb 2026); CNIL note (2026-07-20); Google documentation guide; "Software Engineering at Google" ch. 10; MacNamara SREcon16 slides; GOV.UK technology blog (2020-09-25).
- Proposal: the text of the proposal, saved as `proposal.txt` in the review's working folder. first_hand.
