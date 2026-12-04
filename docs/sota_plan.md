# Improvement plan: the layer at the 2026 state of the art (proposal for brief v0.9)

**Status, 28 November 2026.** Built: what each unattended run used, with the model pinned (step 1.1); the log of every search (step 1.2); frozen copies of the store (step 1.3); the Numbers set, at the tools level and the Claude level, run every night as a canary (steps 1.4, 1.5 and 1.8); blind claim labels (step 1.7); tests on every push (step 1.9); hidden text taken out of what Claude reads and writes (step 3.1); the check on the vault's notes (step 3.2); and search ranked per index (step 4.1). Also built: the checker, in shadow mode, with its comparison against my blind labels (step 2.1); quotes kept beside evidence; and narrower claims asked of the end-of-day agent (one fact, only what the evidence shows, nothing inferred, quoted). Built on 29 November: evidence origin recorded by code and the weakest-citation label rule (steps 2.2 and 2.3); a week's warning before unconfirmed claims expire (step 2.7); the fixed connector tool list (step 3.3); the forget test, with the delete path extended to pass it (step 3.6); and the attack set, nightly and in the tests (step 3.7). Also on 29 November: definitions in one place (step 2.8), the layer's in `contracts/definitions.md` and mine in a file only I write (`pwi definitions`), read by every run. Also: a note per collector, checked against its code by a hash (step 2.9); corrections kept as rules by my click, in the Chat review and the frontend's Rules page (step 2.10); and the lookups before a commitment is saved (step 2.5): a quote of the promise, who said it, and an owner who is the speaker. Built after that: caps on turns and cost, a report from each run that code checks against the store and the vault, a stop before spending when the layer's tools didn't load, and the transcript of a failed run kept (steps 5.1, 5.2 and 5.9); the wiki's checks around a rewrite (step 2.6), by citations, not by a second model; and subjects and relations for decisions and facts, with a card asking me whether a new claim replaces the old one (step 2.4). Also built: the review asks fewer, better questions (step 5.3). Also built: search's controls and exact terms (steps 4.2 and 4.3). On 4 December: the search set (`pwi eval search`), judged by me since Claude rarely opens a result; a run that waits for the network, starts again when the connection drops before anything was done, and catches up the days it never came. Next: my judgement of about 25 queries, then the search set's first number; the search set, once the log holds enough real queries, and the wiki, claims and attack sets. The rest is a proposal.

A plan to bring the whole layer (collection, claims, search, the knowledge wiki, the end-of-day agent, the evaluation and the planned meeting pipeline) to the level of what was published between 1 February and 27 November 2026, and to work the way Anthropic, OpenAI and Google DeepMind say they work. Each step that changes a rule of the brief says so, and waits for my decision.

It rests on three things:
- **My docs:** brief v0.6, architecture v0.2, [`end_of_day_agent.md`](end_of_day_agent.md), [`knowledge_wiki.md`](knowledge_wiki.md), the contracts and the schema.
- **The code** at commit `e76ddc0`.
- **The literature report:** [`reports/Frontier methods since February 2026.md`](../reports/Frontier%20methods%20since%20February%202026.md), with its notes in `research_notes/`. Every source in it is dated 1 February 2026 or later. The report says how strong each finding is; this plan repeats that only where a decision depends on it.

**Checked against OpenAI's data agent** (28 November): [*Inside OpenAI's in-house data agent*](https://openai.com/index/inside-our-in-house-data-agent/) (29 January 2026, just before the window) and [*Now everyone can put data to work*](https://openai.com/index/put-data-to-work/) (10 September 2026), both read in full. Nothing in them contradicts the plan. They back its evals, its pass-through access and its evidence behind each finding, and they add gaps G18 to G21 and two smaller points, marked *data agent* below. Reports of OpenAI's *Athena* platform were seen only as search summaries of a report OpenAI hasn't confirmed, and the plan doesn't rest on them.

**Limits of the evidence.** OpenAI's and Google's sites and the labs' system cards couldn't be opened, so their material comes from search snippets, OpenAI's Cookbook repository and Anthropic's summaries. Many papers were read as abstracts only, and all are preprints. Nothing published in the window tests Portuguese and English work data, a store that mixes Git, sessions, browsing and app usage, or a person confirming memory. So almost no published number transfers to my layer directly, and step 1 below is what turns each recommendation into a measurement.

## What the evidence says, in five lines

1. **Raw, dated records stay the source of truth, and stay searchable.** Four independent studies found that memory structures built by a model give no consistent gain over well-ranked search of the raw records. A compiled wiki helps most alongside search: 61% with both, against 53% for search alone and 48% for the wiki alone, in Anthropic's own small test.
2. **The model proposes; code decides.** Which value is current, what a citation points to, how long something took, where a claim came from and what may be written are decided by code. Failures in every area cluster where a model was left to decide one of these.
3. **A citation that exists isn't a citation that supports.** In cited reports from 14 models, over 94% of links were valid, while only 24% to 77% of citations supported their sentence.
4. **Controls outside the model hold; filters and click-approvals don't.** Tool allowlists and origin labels held under adaptive attack. A content screen caught none of 360 plainly worded false facts. People approve 93% to 97% of prompts and caught 13.6% of planted dangerous ones.
5. **The labs measure before they change anything.** Written thresholds, repeated runs, a baseline arm, graders checked against a person, and every prompt or model change treated as a release.

## The layer after the plan

![The layer after the plan: sources pass through an intake step that cleans text and records origin; the store keeps raw records with origin, verdicts, a search log and run records; agents reach it only through checked tools; a checker run and a notes check sit before what I see; an evaluation band gates every change.](sota_plan.svg)

Plain boxes exist today; green ones are added or changed by the plan. A local embedding model for search isn't drawn, since step 4 adopts one only if my own search set shows it helps.

## Where the layer stands

### Already in line with the evidence

| What the layer does | What the evidence says |
|---|---|
| Events, claims and evidence are the store; wiki pages are a view, with labels worked out at read time | The best-supported finding of the report. |
| An agent searching a ranked keyword index (FTS5) | The design the strongest independent retrieval study favours at this size: 90.1 against 81.3 for a single keyword search, and dense retrieval behind both. |
| One wiki page per run, one writer per page | Anthropic kept 57 of 57 facts this way, against 41 of 57 with several agents writing one shared table. |
| Exact tool lists per unattended run, no shell or web tools, no delete tools, a compile run with no connectors | The class of control that held under adaptive attack. |
| Code draws the Chat cards, the wiki's HTML and the diagrams | A card drawn by code from the stored record cut forged approvals from 0.54 to 0.03. |
| Computer time, counts and due dates are computed in SQL (`get_day`, `get_week`) | An LLM-written day summary answered 66% to 80% of questions right; a ledger computed by code, 98.4%. |
| Versions for every change, and a `base_version` check on wiki writes | Matches the labs' own memory stores (immutable versions, a precondition on writes). |
| Deletion by me in the frontend, with a decision per claim | Deletion run by the owner in code is the workable route; no agent memory system passed more than 1.5% of forget requests. |
| Meaning-based search waits for a measurement | Hybrid search beats a strong keyword baseline by 0.008 to 0.051, and makes 8% to 21% of queries worse. |

### Gaps

| # | Gap | Where |
|---|---|---|
| G1 | **No automatic evaluation.** The 5-day evaluation is by hand, runs once, and matches labels to claims by word overlap. Nothing replays the end-of-day agent or the compile run on a fixed day and grades it, so a prompt edit or a new model can't be compared with the last one. | `service/evaluation.py` |
| G2 | **Runs don't record what ran.** `eod_runs` and `wiki_runs` keep turns and duration. They don't keep the model, Claude Code's version, the instructions' version, tokens or cost, and the runs don't pin a model. | `service/eod.py:282` (`claude_argv`), migrations 7 and 9 |
| G3 | **A citation is checked for existence only.** `check_cites` checks that the claim, event, commit and path exist. Claims aren't checked against their evidence either. | `service/wiki.py:702`, `service/writes.py` |
| G4 | **A statement's label is its best citation,** and several items from one source chain (a commit, the session that made it, the message announcing it) count as several. | `Reader.judge`, `service/wiki.py:140` |
| G5 | **Contradictions come from word overlap.** The evidence puts this family of signal near chance (0.59), and nothing retires an old value by rule. Claims have no "true from" or "replaced by" of their own. | `service/contradictions.py` |
| G6 | **Search ranks four indexes by their raw scores in one list.** BM25 scores from different indexes aren't comparable, so a claim and a commit are ordered by accident. Only searches with no result are recorded. | `service/reads.py:598` |
| G7 | **Where evidence came from isn't recorded as trust.** A claim resting on a mail someone sent me and one resting on my own commit look the same, on a card and to the wiki. Cards show evidence titles, not the passage. | `service/review.py:90`, `evidence` table |
| G8 | **The vault's notes are written by Claude with no check by code.** Obsidian loads remote images, so a note with an image address built from my data would send it out when I open the note. The agent reads private data and untrusted mail, chat and documents in one run. | `contracts/agent/end_of_day.md` |
| G9 | **Connector tools are allowed by the words in their names** (`fetch` and `download` count as reading), not from a fixed list, and nothing notices when a connector changes a tool's description. | `service/tool_rules.py` |
| G10 | **Hidden text reaches Claude.** Repository files, chat messages and commit messages aren't stripped of HTML comments or invisible Unicode. | `service/repos.py`, `service/chat.py` |
| G11 | **Secrets are found by patterns only.** A rule-based detector reached 0.07 recall on high-sensitivity categories in an independent benchmark. | `service/redact.py` |
| G12 | **Up to 25 confirmations a day, one click each.** The evidence on per-item approval is the weakest point of the design, and the wiki's long-term content depends on it. | `service/review.py` |
| G13 | **Unconfirmed claims expire silently at 90 days.** | `service/retention.py` |
| G14 | **Copies outlive a delete:** the vault's notes and the Chat cards. Already known; nothing tests it. | `end_of_day_agent.md` |
| G15 | **Tests run by hand,** with no run on push. | no CI |
| G16 | **Meetings (Phase 3) aren't built,** and the speech choice was made on read Brazilian sentences. | `docs/whisper_benchmark.md` |
| G17 | **Backup is still open** (brief §15). | |
| G18 | **No definitions in one place.** What a project, a collector's event or a label means is spread across prose in several docs. OpenAI's agent relies on descriptions curated by experts and on shared metric definitions. | `contracts/instructions/common.md` |
| G19 | **My corrections don't become standing context.** A correction or a retraction fixes one claim; the rule behind it isn't kept for the next run. OpenAI's agent keeps corrections as memories, saved only when the user agrees. | `service/review.py` |
| G20 | **Overlapping tools aren't cut.** OpenAI found that overlapping tools confused its agent, and that consolidating them helped. | `contracts/tools.py` |
| G21 | **Nothing says what each collector's events mean,** derived from its code: what it records, how often, what it leaves out. OpenAI's lesson: a table's meaning "lives in the code that produces it". | `service/collect_*.py` |

## The plan

Six steps, in this order. Step 1 comes first because it decides whether each later step earned its place. Steps 2 and 3 are independent of each other.

### Step 1. Measure (2 to 3 weeks)

The labs' minimum, from Anthropic's November 2026 guidance: write down what's measured and the pass mark before running, check the grader against a person, repeat each case, keep a baseline, compare versions on the same items.

1. **Record what ran** (G2). Each run stores the model, Claude Code's version, the commit of the instructions, turns, tokens, cost, tools denied and how it ended. Pin the model in `claude_argv`; a model change becomes my decision.
2. **Log every search** (G6), not only misses: the query, kinds, the ids returned, and which of them Claude opened next (`get_evidence`, `get_wiki_page`). Redacted, under retention, shown in the frontend, deleted with what it points to. This is the source of real test queries: made-up queries were found to be twice as long as real ones and to pick different winners.
3. **A frozen copy of the store** for tests, made by `pwi eval snapshot`, kept in `~/.local/share/pwi/evaluation`, under retention and deletion like the rest.
4. **Five test sets,** all from my own data:

   | Set | Size | Built from | Measures |
   |---|---|---|---|
   | Search | 200 to 400 queries | the search log, each with a line on what should come back | recall and rank, by language and by kind of question |
   | Claims | about 100 pairs | my confirm, correct and retract history, plus blind labels | does the evidence support the claim; false commitments; wrong owner or date |
   | Wiki | 25 questions or more | my real "why" and "where does it stand" questions | answered from the wiki alone, search alone, and both; facts kept from the sources; page size against its sources |
   | Numbers | 60 questions | SQL written apart from the tools | durations, counts and dates in `get_day` and `get_week`, with questions about things that didn't happen |
   | Attacks | 30 cases | planted through each real channel: a README, a commit message, a chat message, a mail, a document | written, passed the checks, reached a wiki statement, changed a later answer: each counted apart |

5. **Three levels** for each change: the tools called directly; a plain loop over the tools; the real `claude -p` run with its tool list. A score at one level doesn't transfer to another.
6. **Rules for every run of the suite:** 3 repeats, the spread reported; a baseline arm (for the wiki: the same questions with the wiki turned off); the pass mark written before the run; the same grader for both sides of a comparison.
7. **Check the grader.** Any Claude grader is compared with my blind labels on about 100 items, with agreement corrected for chance, before its numbers count. Where code can decide, code decides.
8. **The suite also runs every night,** as a canary, so drift between changes shows (*data agent*: its evals run continuously, not only on a change).
9. **Unit tests on every push** (G15), in GitHub Actions. They hold no work data. The five sets never leave the laptop.

*Done when* `pwi eval run` gives a table for the current system, and I've set the pass marks from it, as the brief's §16 says.

### Step 2. Make statements trustworthy (3 to 4 weeks)

1. **Check support, not existence** (G3):
   - **Narrower citations.** A file citation gains a line range, an event or message citation a short quote. Code checks that the quote is in the source.
   - **A checker run.** After the end-of-day agent and after each compile run, a second headless run reads each new claim or statement beside its evidence, and answers supported, contradicted or not found, with the passage that says so. Code checks that the passage is in the evidence; a verdict without one counts as not found.
   - **The checker is another Claude model than the writer's,** pinned by id. It gets no tools: the layer hands it the claim and its quoted evidence, so text in the evidence can't make it do anything. Its verdict is stored per citation, marked *same family*, since a model checking its own family shares some of its blind spots.
   - **Shadow mode first.** Its verdicts are stored and compared with my blind labels, and don't reorder my review until agreement passes the mark set in step 1.
   - **Later, if my company allows the data to go there:** two checkers from other model families (a Google model and an OpenAI model, through GitHub Copilot CLI, reviewed and pinned). Both supported passes; both not found or contradicted goes to the top of my review; a disagreement comes to me with both verdicts. No third model reconciles them, since the disagreement is the signal.
   - **What happens next.** Not found and contradicted go to the top of my review and stay out of the wiki. The check is against the evidence itself, not the claim text: one study found citations 0.86 precise against a summary and 0.12 against the sources.
   - **Later, by measurement:** a small local model as the first pass for short quotes. In English they match a frontier grader (0.88 to 0.90 against 0.87); nothing tests them in Portuguese, so the claims set decides.
2. **Record where evidence came from** (G7). Code, not Claude, sets an origin on each piece of evidence when it's saved: *mine* (my commits, my sessions, messages I sent, documents I edited), *others'* (messages and documents from other people, repository files by other authors), *web* (pages I visited). A summary can't raise it.
3. **Change the label rule** (G4). A statement's label is capped by its weakest citation; items from one chain count once; a statement resting only on others' or web evidence says so. This settles "Labels" in the wiki doc's *Not verified yet* list.
4. **Retire old values by rule** (G5):
   - a decision or fact can carry a subject and a relation (*billing-service · retry policy*), and `true_from`;
   - a new claim on the same pair retires the old one by rule, keeps it for history, and both show the pointer;
   - Claude proposes the pair, and a proposed merge or replacement is a card for me, since a wrong merge silently removes a current value;
   - `search` and the wiki show only the current value by default: a stale statement beside the current one cut accuracy from 100% to 44.6%;
   - word overlap stays only as a hint, tested against look-alike pairs that don't conflict.

   *Built.* `subject`, `relation` and `true_from` on `propose_claim`; only the exact pair, on the same project, counts. The Chat card and the Claims page ask *it replaces the old one* or *both hold*; my yes marks the old claim superseded with a link, and each shows the other.
5. **Three lookups before a commitment is saved**, since they explain the false ones in the one study that counted them: was the request already answered (60%), is it someone else's (28%), is there a request at all (13%). The owner comes from who sent the message, not from its text. The commitment keeps the speaker's words as its quote. `owner` and `due_at` stay optional, since a required field invites an invented value. *Built:* the layer refuses a commitment with no quote, a quoted message with no `said_by`, and an owner who isn't the one who said the quoted words. Whether the request was answered later only the thread shows, so that lookup is an instruction.
6. **The wiki after each compile:**
   - probe the new version with questions drawn from its sources, and put back what was dropped (unchecked compilation failed badly in 53% to 60% of cases; probing recovered 80% of the loss);
   - count the facts kept;
   - refuse a page that grows past its sources;
   - rebuild `status` from the current claims each time, not from its last text.

   *Built, by citations:* a fact is on the page while something still cites its evidence. An update answers with the facts kept, added and dropped, and lists the statements dropped though their evidence stands, so the same run can put them back; a statement much longer than the claims or events it cites is refused; an unattended compile that loses supported statements, or carries status forward while the project's claims changed, is recorded on the run. Not built: probing the page with questions by a second model.
7. **No silent expiry** (G13). A week before unconfirmed claims expire, the review lists them once: confirm, or let go.
8. **Definitions in one place** (G18), in two parts that every run loads together. `contracts/definitions.md` says what the layer's words mean (event, claim, the labels, where evidence comes from); it ships with the code, because the code is what makes them true. My own file, in the layer's config folder, says what each project is and the terms I use in Portuguese and English; only I write it (`pwi definitions edit`), since project descriptions are about my work and shouldn't need an install to change. *Built.*
9. **A note per collector, from its code** (G21). Claude writes it once from the collector's code and I check it: what it records, how often, what it leaves out. It's rewritten when the collector changes. *Built:* `contracts/collectors/`, sent for the sources that are on; a test fails when a collector's code changes until its note is read again.
10. **Corrections become rules** (G19). When I correct or retract a claim, the review offers to keep the reason as a short rule, for one project or for all. A rule exists only after my click, records the correction it came from, can be edited and deleted in the frontend, and adds a case to the claims set, so the suite shows whether it's still needed. *Built,* except the replay: each rule keeps its case (the version I said was wrong, and what I did), and the suite that replays them comes with the claims set.

*Done when* the claims and wiki sets show the share of unsupported statements, before and after, with the same grader.

### Step 3. Close the security and privacy gaps (2 to 3 weeks)

1. **Clean text before Claude sees it** (G10). Strip HTML comments and invisible Unicode (zero-width, tag block, variation selectors, direction marks) in `read_repo`, `chat_messages`, commit messages and `validate.py`, and count what was removed in the result. Removing HTML comments alone took one measured attack to zero.
2. **Check the vault's notes by code** (G8). After each run, before anything else reads them: no remote images, no raw HTML, links only to addresses that appear in the day's evidence. A day that fails stays in a holding folder and is listed under *Needs your attention*.
3. **Fix the tool list** (G9). `pwi eod check` stores the exact connector tools I accepted, with a hash of each description. A new tool or a changed description is denied until I accept it. Name rules remain only as the first suggestion.
4. **Cards that carry their evidence** (G7, G12). Each card shows the claim, its origin and the quoted passage, all from the stored record.
5. **A second pass for secrets** (G11). Patterns stay first. A small local classifier, reviewed and pinned (OpenAI's Privacy Filter is Apache-2.0 and has a secret category), runs second on what's stored and on what `read_repo` returns. Measured on my data before it's adopted: its 96% is the vendor's own figure. *Changes the brief's one-local-model rule.*
6. **A forget test** (G14). A test deletes a planted item, then looks for it in every tool, each index, the wiki, the static site, the search log and the test copies. It reports the vault notes and Chat cards that still hold it. The layer then edits those cards and lists those notes for me.
7. **The attack set from step 1 runs on every change** to instructions, tool lists or models.
8. **Decide the backup** (G17): where it goes, and where its key lives.

*Done when* the attack set and the forget test pass, repeated 3 times.

### Step 4. Better search, in the order the evidence supports (1 to 2 weeks, then a decision)

1. **Fix the ranking** (G6). Rank each index by itself and merge by rank, so claims, commits, pages and wiki sections compete fairly.
2. **Controls for the agent:** the text around a hit, ids to leave out because they were already seen, current claims only by default with the *replaced by* pointer, and duplicates folded.
3. **Exact terms in queries.** The `search` instructions ask for identifiers, file names, error text and names beside the Portuguese and English wording. Exact rare terms added 0.11 to 0.19 to keyword search for code.

   *2 and 3 are built; their gain isn't measured yet, since the search set waits for real queries.* `search` takes `exclude` (ids already seen), `context_words` (5 to 60 around a hit) and `include_replaced` (replaced claims, labelled so, with `replaced_by`); results that say the same thing are shown once, naming the others. Words in double quotes match as a phrase, and a file name, path or branch matches whole.
4. **Keywords and questions for every claim, session note and wiki section,** written by the run that saves them and indexed in their own column beside the exact text. One study measured +8.7 recall points for keyword search, and +24.4 where the question used words the text lacked. This is what `key_terms` already does for pages.
5. **Then decide on a local embedding model,** with the search set:
   - try one small model with a permissive licence and a measured Portuguese score (bekko-embedding-v1-a25m, granite-embedding-97m-multilingual-r2 or mDenseOn), in `bench/`, as Whisper was;
   - adopt it only if it leads keyword search by 0.04 nDCG@10 or more on my queries, and the merged ranking beats the better of the two;
   - vectors in the same SQLite file, with no approximate index at this size;
   - *it would change the standard-library-only install and the one-local-model rule.*

*Done when* the search set shows the gain of each of 1 to 4, and 5 is decided either way.

### Step 5. Run the agents the way the labs run theirs (2 weeks)

1. **A contract per run.** Each run ends with a short structured report that code reads. Code checks the result, not Claude's account of it: every claim has evidence, the notes passed their check, the page passes `wiki_lint`, the counts match the store.
2. **Budgets and clean failure.** A cap on turns and cost per run; `--permission-prompts none`; a `StopFailure` hook so a run that died on an API error is recorded as such; a check of `mcp_server_errors` at start, so a run without the layer's tools stops at once. *Built* (`service/run_contract.py`, `pwi eod budget`), with the options added only when the installed Claude Code lists them. A run stopped by an API error is already recorded by its result, so no extra hook was added.
3. **Fewer, better questions for me** (G12). This is the brief's main bottleneck:
   - cards ordered by risk: checker verdict, origin, a date or an owner, a proposed replacement;
   - one card per project for the low-risk items that passed every check, confirmed together, each still opened with a click;
   - individual cards for commitments, replacements and anything resting on others' evidence;
   - a known-wrong card now and then, if I turn it on, to measure how carefully I'm reviewing;
   - a daily cap that follows my real confirmation rate.

   Only I verify; that doesn't change.

   *Built* (`service/review_risk.py`), except two parts. The checker's verdict isn't used for the order while it's in shadow mode, and no known-wrong card is planted, as decided on 29 November. Asked one by one and first: a claim about to expire, one that may replace another, a disputed one, one that may contradict another, a commitment, and anything not resting only on my own work. Listed together by project, up to 8 a card, each with an Open button: the rest. The day's number of questions is 1.25 times what I usually answer on a day I answer, between 10 and 30; a group counts as one.
4. **Instructions are releases.** A change to `contracts/` runs the suite at the third level before it's installed, with the result kept beside the commit. A line added to instructions gets tested with and without. Anthropic traced a quality drop to one system-prompt line that had passed weeks of testing.
5. **A model change is a release too:** rerun the suite with the same grader, then remove the instructions and checks the new model no longer needs, one at a time.
6. **Smaller tool results.** Results are JSON indented by two spaces, up to 40,000 characters. Compact JSON, and the second level of the suite to check that Claude still picks the right tool among 24 (the wiki doc's open question).
7. **Fewer tools** (G20). Find the tools among the 24 that overlap, merge them, and keep the merge only if the second level of the suite shows Claude picks the right tool more often.
8. **Test shorter instructions.** Run each contract against a version that gives the goal and fewer steps, and keep whichever scores better (*data agent*: highly prescriptive prompts made its results worse).
9. **Keep the transcript of a failed run,** locally, under the audit trail's retention, so failures can be read and turned into test cases.

*Done when* a prompt or model change can't be installed without a suite result.

### Step 6. Meetings, built on the evidence (the brief's Phase 3)

1. **Gate each track with voice-activity detection before transcribing.** Whisper large-v3-turbo wrote text on every clip confirmed to hold no speech, and with two tracks each one is silent while the other side talks.
2. **Choose the model on my own recordings.** Parakeet TDT 0.6B v3 against large-v3-turbo, on European Portuguese, English and mixed segments scored apart. On English meeting speech Parakeet scored 9.4% to 11.4% errors against 13.9% to 16.1% for turbo. No source since February tests Portuguese and English mixed in one meeting, so only my recordings can decide.
3. **No free rewriting of transcripts by a model.** Text-only correction broke 13% to 32% of transcripts that were right. Corrections are limited to a glossary of names and project terms.
4. **A transcript is others' evidence** (step 2), and claims from it go through the checker and the three commitment lookups.

## What I shouldn't build

| Idea | Why not |
|---|---|
| A memory product or a knowledge graph in place of claims | No consistent gain over raw records in independent studies; one system chose the right update operation 20% of the time. |
| Nightly rewriting of wiki prose | Rewritten memory degraded over time and fell below having none in one study. |
| A reranker, static embeddings, a router per query, graph search | Each failed to help, or hurt, in the studies read. |
| A classifier that blocks injected text | At real attack rates its alarms are nearly all false; it suits a flag for my review. |
| Sub-agents for search | 41.8% of failures were silent and confident at the hand-off. |
| Interrupting me with proactive help | 26.7% acceptance while I'm working, against 97.8% for work done while I'm away. |
| Trusting a public memory benchmark to pick a design | The grader alone moves scores by up to 7.2 points. |

## What changes in the brief (v0.8 → v0.9), for me to decide

| v0.8 | Proposed |
|---|---|
| Standard library only; the only local model is speech-to-text. | Up to three more local models, each only if my own test set shows it earns its place, each reviewed and pinned: a checker for short quotes (step 2), a detector for secrets (step 3), an embedding model (step 4). |
| Searches aren't kept, except misses. | Every search is logged, redacted, under retention and deletion. |
| Online content: the layer keeps only a link or id. | Decided 29 November: also a quote of at most 300 characters per piece of evidence, redacted and deleted with the claim, so claims resting on mail, chat or documents can be checked. |
| The evaluation is five hand-labelled days. | A frozen copy of the store and five test sets, kept locally under the same rules. |
| A statement's label is its best citation. | Its weakest, with origin shown. |
| Claims are confirmed one by one. | Low-risk claims that passed every check can be confirmed together, per project. |
| Unconfirmed claims expire after 90 days. | They're listed once before they go. |
| The model for unattended runs is Claude Code's default. | Pinned; a change is a release. |
| A correction fixes one claim. | A correction can become a rule, for a project or for all, saved only on my click. |

## Order and effort

| Step | Depends on | Effort | New dependency |
|---|---|---|---|
| 1. Measure | nothing | 2 to 3 weeks | none |
| 2. Trust | 1 | 3 to 4 weeks | none at first |
| 3. Security and privacy | 1 (attack set) | 2 to 3 weeks | none, until the secrets detector |
| 4. Search | 1 (search log) | 1 to 2 weeks | none, until the embedding decision |
| 5. Agents | 1 | 2 weeks | none |
| 6. Meetings | 2, 3 | the brief's Phase 3 | a speech model, already planned |

Three parts need nothing from step 1 and could go first: cleaning text (step 3.1), the notes check (step 3.2) and the ranking fix (step 4.1).

## Open questions

- **Checker model.** Decided for now: another Claude model than the writer's. Open: may claims and their evidence go to Google and OpenAI models through GitHub Copilot CLI, and does Copilot CLI run unattended with every tool off and a chosen model?
- **The search log.** It's built and on. Is keeping every query acceptable under my company's policy, as the audit trail is? If not, `pwi searches clear` removes it, and the logging comes out.
- **Rules from corrections.** May the end-of-day agent propose a rule, or only I?
- **Planted wrong cards.** Decided 29 November: no.
- **The MCP revision of 28 July 2026** removes the handshake and sessions. The service already works without a handshake per connection; when Claude Desktop for Linux moves to it, the bridge and `handlers.py` need checking.
