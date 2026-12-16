# Retrieval and search (critique 4): keyword-only against hybrid

Status: finished 2026-12-16. Scope: critique 4 of the review (keyword-only search against hybrid). The proposal, the company and the reviewer are not named here on purpose.

## Short answer

- "Best practice is hybrid" is true for one kind of system and not for another. It is true of what the labs ship when they build the index for the customer and retrieve in one shot or for a person: OpenAI file search ("semantic and keyword search"), Azure AI Search (BM25 plus vectors plus a reranker), the Copilot "lexical and semantic index", Gemini File Search (vector search), OpenAI's own data agent (embeddings). An independent paper describes hybrid as "widely recommended in the software documentation surveyed in September 2026". It is not what the labs advise when a capable agent drives the search: Anthropic's stated advice is "starting with agentic search, and only adding semantic search if you need faster results or more variations", and the independent scaling study finds agents over lexical search ahead of dense retrieval at small corpus sizes.
- So the reviewer's premise is accurate and the colleague's sentence is also defensible, for agents. Neither is established for this wiki, for three reasons the proposal does not address: people will type into the browser search box with no agent in between; the engine is PostgreSQL full-text search, which is not BM25 and matches a Portuguese query against an English page only on shared tokens; and PDFs are not indexed.
- Measured gains of hybrid over a strong keyword baseline are small (0.008 to 0.051 nDCG@10 in aggregate; 0.864 to 0.872-0.879 MRR in the one bilingual study), and fusion ranks worse than its better half on 13-48% of queries. The largest expected gain from embeddings here is cross-language matching, where lexical search fails by construction.
- At pilot size the question is close to moot. Anthropic: under "200,000 tokens (about 500 pages)" no retrieval is needed. Below about 10M corpus tokens an agent reading raw files is at least as accurate as ranked search, at 39 times the query tokens.
- What to do: do not add embeddings now; do not write "keyword search is a strength" as a settled claim either. Run a 60-100 question test with real questions from both staff groups in both languages (section "Cheapest test"), apply the cheap mitigations, and adopt the written rule for when to add a semantic sidecar.

## A. What the labs recommend and ship

Three different things are in play and the sources keep them apart: (i) a one-shot retrieval pipeline that feeds chunks to a model (classic RAG), (ii) an agent that issues its own searches and reads pages, (iii) a person typing into a search box.

**Anthropic, "Contextual retrieval"** (lab_guidance; published 2024-09-19, page modified 2026-10-18; on disk corpus/dl_ctxret.txt; https://www.anthropic.com/news/contextual-retrieval). Full text.
- It is about one-shot chunk retrieval for RAG. Recommendation: embeddings plus BM25, with chunk context prepended, plus a reranker. "Embeddings+BM25 is better than embeddings on their own".
- The baseline of every number is embeddings alone, not keyword search alone. "Contextual Embeddings reduced the top-20-chunk retrieval failure rate by 35%"; with contextual BM25 added, 49%; with reranking 67% (5.7% to 1.9%). The post never measures BM25 alone, so it does not show that hybrid beats keyword-only. What it shows is that adding keyword search to embeddings helps.
- Why BM25 is kept: "While embedding models excel at capturing semantic relationships, they can miss crucial exact matches." Example "Error code TS-999".
- Small corpora: "If your knowledge base is smaller than 200,000 tokens (about 500 pages of material), you can just include the entire knowledge base in the prompt ... with no need for RAG or similar methods."

**Anthropic, "Effective context engineering for AI agents"** (lab_guidance; 2025-09-29, modified 2026-10-18; corpus/ctxeng.txt). Full text.
- "many AI-native applications employ some form of embedding-based pre-inference time retrieval ... we increasingly see teams augmenting these retrieval systems with 'just in time' context strategies."
- Claude Code: "primitives like glob and grep allow it to navigate its environment and retrieve files just-in-time, effectively bypassing the issues of stale indexing and complex syntax trees."
- Note the word "hybrid" here means up-front loading plus agent exploration, not keyword plus vector. "do the simplest thing that works" is the stated advice.

**Anthropic, "The components of agent memory"** (lab_internal_practice / research; 2026-11-06; corpus/memory.txt). Full text.
- About 350,000 files, roughly 420M tokens, 25 questions; Claude given "a search tool" and a wiki it built. "the wiki helped Claude the most when we also gave it access to a search tool". Search plus wiki rose from 54% to 61%. The post does not say whether the search tool is lexical or semantic. So it supports "agent + search tool + curated wiki", and is silent on keyword against hybrid.

**OpenAI file search and Retrieval guide** (lab_product docs; corpus/filesearch.txt, corpus/retrieval.txt; developers.openai.com). Full text.
- "It enables models to retrieve information in a knowledge base of previously uploaded files through semantic and keyword search."
- Hybrid is a tunable: "set `hybrid_search` under `ranking_options`. Increase `embedding_weight` to favor similar meanings or `text_weight` to favor matching keywords."
- Reranking is on by default: "The `ranker` field defaults to `auto`." Query rewriting is offered (`rewrite_query=true`).
- The guide's own pitch for semantic search: "this includes results with few or no shared keywords, which classical search techniques might miss."

**OpenAI in-house data agent** (lab_internal_practice; page time 2026-11-18/19; corpus/dataagent.txt). Full text.
- Internal documents "are ingested, embedded, and stored with metadata and permissions. A retrieval service handles access control and caching at runtime". Table context is "converted into embeddings ... At query time, the agent pulls only the most relevant embedded context via retrieval-augmented generation (RAG) instead of scanning raw metadata or logs." Scale: "tens of thousands of tables". This is embedding retrieval, at a scale far above the proposal's.

**ChatGPT company knowledge** (lab_product; corpus/companyknowledge.txt, page time 2026-12-11/14). Full text.
- Describes behaviour, not the index: it "can run multiple searches to resolve conflicting details" and "can think while it searches and use date filters". It searches through connectors to each app. This is agent-driven multi-query search over whatever search each source exposes. No statement on embeddings.

**Microsoft, Azure AI Search (now "Foundry IQ") hybrid search overview** (lab_product docs / lab_guidance; last updated 2026-11-17; https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview; saved corpus3/az_hybrid.txt). Full text.
- "Hybrid search combines the strengths of vector search and keyword search." Full-text and vector run in parallel and are merged with Reciprocal Rank Fusion; the text side is BM25.
- "Some scenarios, such as querying over product codes, highly specialized jargon, dates, and people's names, perform better with keyword search because it can identify exact matches."
- "Benchmark testing on real-world and benchmark datasets indicates that hybrid retrieval with semantic ranker offers significant benefits in search relevance." This is the vendor's own claim about its own product.

**Microsoft, semantic index for Copilot** (lab_product docs; corpus/semanticindex.txt). Full text.
- "Microsoft Copilot maps your organization's data into an advanced lexical and semantic index". The semantic index exists "to complement the lexical understanding we also have". PDF is a supported file type. "can't be disabled".

**Anthropic, "Building agents with the Claude Agent SDK"** (lab_guidance; published 2025-09-29; https://www.anthropic.com/engineering/building-agents-with-the-claude-agent-sdk; opened this session, corpus3/agentsdk.txt). Full text.
- The most direct lab statement on the question: "Semantic search is usually faster than agentic search, but less accurate, more difficult to maintain, and less transparent."
- "we suggest starting with agentic search, and only adding semantic search if you need faster results or more variations."
- Agentic search here means the agent using "bash scripts like grep and tail" over files. It is advice to people building an agent, not to people building a search box for staff.

**Anthropic, "How Claude Code works in large codebases"** (lab_guidance / lab_product; published 2026-05-14; claude.com/resources/articles/...; opened, corpus3/largecb.txt). Full text.
- "It operates locally on the developer's machine and doesn't require a codebase index to be built, maintained, or uploaded to a server."
- Argument against embedding indexes is staleness: "embedding pipelines can't keep up with active engineering teams."
- Its own stated limit of lexical search: "Grep for a common function name in a large codebase returns thousands of matches and Claude burns context opening files to figure out which matters." Remedy offered is a symbol index (LSP), not embeddings.
- This is about code. Transfer to prose in two languages is inference.
- The "Seeing like an agent" post (claude.com/blog), which a search summary says describes an early internal Claude Code that used a vector database before grep replaced it, could not be opened (proxy refused a redirect host). Snippet only.

**Google, "Introducing the File Search Tool in Gemini API"** (lab_product; published 2025-11-06; https://blog.google/technology/developers/file-search-gemini-api/; opened, corpus3/gem_blog.txt). Full text.
- "a fully managed RAG system". "File Search uses vector search to understand the meaning and context of a user's query. It can find relevant information from your documents, even if the exact words aren't used."
- Handles "file storage, optimal chunking strategies, embeddings"; supports "PDF, DOCX, TXT, JSON"; "Built-in citations".
- The post describes vector search only; it does not mention a keyword or hybrid component. The API documentation page was refused by the proxy (snippet: files are "broken down into chunks, embedded, indexed").

**Microsoft, Azure AI Search semantic ranking overview** (lab_product docs; last updated 2026-08-05; https://learn.microsoft.com/en-us/azure/search/semantic-search-overview; opened, corpus3/az_sem.txt). Full text.
- Semantic ranker "always adds secondary ranking over an initial result set that was scored using BM25 or Reciprocal Rank Fusion (RRF)", using "multilingual, deep learning models adapted from Microsoft Bing".
- Query rewriting: "semantic ranker creates up to 10 variants of the query, perhaps correcting typos or spelling errors, or rephrasing a query using generated synonyms." This is the product doing for a human searcher what the proposal expects the agent to do for itself.

**Google, Gemini Enterprise**: the launch post (corpus/dl_gement.txt) says only that it searches "all your enterprise documents, applications, email and chat systems"; nothing on method.

Reading of A: every lab product that builds an index for the customer (OpenAI file search, Azure AI Search, Copilot, the OpenAI data agent) uses embeddings, and three of the four pair them with keyword matching. Where the lab lets an agent drive (Claude Code, company knowledge through connectors, the Anthropic memory experiments) the search primitive is whatever is at hand, often lexical, and the lab's argument is that agent iteration substitutes for index sophistication. No lab source on disk ships or recommends a keyword-only index as the retrieval layer of a knowledge product for people.

## B. Independent measurements 2025-2026

**arXiv 2607.26497, "BM25 Wins at Scale"** (independent_research; 2026-07-29; abstract opened this session, corpus3/a26497.txt; figures 90.1/81.3/58.1 come from the earlier review's full-text read, not re-opened).
- 28 nested corpus tiers spanning about 450-fold, one reader model, one judging protocol.
- "File-System Agent leads at the smallest shared tiers, but its sequential exploration costs 39 times more query tokens at the bedrock and becomes less effective as the search space grows. Around 10 million corpus tokens, BM25 overtakes it".
- "Dense retrieval remains efficient but less accurate".
- "lexical retrieval is the strongest scalable default, while agentic reasoning works best after ranked discovery rather than in place of it."
- "Agent" here means an LLM exploring raw files with file tools (File-System Agent), and separately an agent calling ranked BM25. The readers are LLMs; no humans.
- What it means here: a wiki of a few hundred to a few thousand pages is well under 10M tokens (2,000 pages at 1,000 tokens is 2M). At that size the file-system agent is the most accurate in this study and the most expensive; ranked lexical is the cheap default; dense alone is worst. Hybrid as such is not a tested arm in the abstract.

Figures from the earlier review's full-text read of 2607.26497 (not re-opened today): reader model Qwen3.6-27B; at 1,144 documents file-system agent 77.4, BM25 74.7 (overlapping intervals), dense 58.1; at 511,959 documents BM25 50.5, file-system agent 30.7, dense 29.9; query cost at the smallest tier BM25 5.8K tokens per question, file-system agent 226K (the 39x). On a 150-question control, an agent given ranked BM25 scored 90.1 at 1,144 documents against 81.3 for one-shot BM25 and 87.1 for the file-system agent.

**arXiv 2609.14579, synthetic against authentic queries** (independent_research; 2026-09-13; abstract opened, corpus3/a14579.txt). University faculty information system; 1,851 synthetic questions against 322 authentic ones from a student survey.
- "authentic queries average 6.8 words versus 15.7 for the synthetic ones".
- "optimizing on synthetic queries selected a higher-latency hybrid retriever. In our setting the sparse retrieval component benefited long synthetic questions but not short authentic ones".
- Two lessons: test on real queries; and on short human queries in this one setting it was the keyword component, not the dense one, that stopped paying. That cuts against "keyword is enough for people".

**arXiv 2611.26514, English and Marathi government-scheme search** (authors_own; 2026-11-19; abstract opened, corpus3/a26514.txt). Aligned English-Marathi descriptions, manually curated bilingual queries.
- "BM25 provides a strong baseline with a mean reciprocal rank (MRR) of 0.864. Hybrid retrieval increases MRR to 0.872 with IndicSBERT and 0.879 with MahaSBERT, whereas the corresponding dense-only systems achieve 0.663 and 0.655."
- "improvements over a strong lexical baseline are modest and metric-dependent."
- Important condition: the collection is aligned, each scheme exists in both languages. BM25 is strong because a Marathi query has a Marathi document to hit. A wiki where a page exists in one language only does not have that property.

**arXiv 2605.27220, "The Coverage Illusion"** (authors_own; 2026-05-26; abstract opened, corpus3/a27220.txt). Danish National Encyclopedia, production traffic, 20,000 query-workflow pairs.
- "only 27.8% of real user queries need LLM augmentation"; a "post-retrieval cascade that runs workflows in cheapest-first order and escalates to LLM augmentation only when a step returns no documents" beat always-augmenting and "serves 72.2% of real user queries without LLM augmentation."
- Read for this case: for real human queries on a curated reference corpus, plain retrieval was enough about seven times in ten, and the other three were only detectable after the search came back thin. That is a pattern for the browser box: keyword first, escalate to the agent on zero or poor results.

**arXiv 2610.30612, "The Fusion Tax"** (independent_research; 2026-10-22; abstract opened, corpus3/a30612.txt).
- Anserini BM25, five dense encoders, SPLADE, cross-encoder, seven BEIR datasets, three fusion functions. English benchmark corpora, one-shot retrieval, no agent, no human.
- "Hybrid retrieval ... is widely recommended in the software documentation surveyed in September 2026, usually with reciprocal rank fusion (RRF), on the strength of aggregate gains."
- Best fusion "ranks relevant documents below the better of its two components on 13-48% of queries and below the deployable dense-only retriever on 8-21%", "while beating dense-only in aggregate on every corpus with the primary encoder".
- "RRF carries the higher tax wherever the dense retriever is clearly stronger and only beats dense-only where the two components are balanced."
- Guidance "keys the fusion decision to the measured sparse-dense balance of the target corpus."
- What it means here: two facts cut in opposite directions. Hybrid is the documented industry default (supports the reviewer's "best practice" as a description of vendor documentation). Hybrid's aggregate gain is small and not uniform, and the decision should follow a measurement on the target corpus (supports "measure first").

## C. The engine actually proposed (Wiki.js 3)

All from the documentation saved on disk (product_docs, full text; docs pages modified 2026-11-07; OpenAPI dump for API version 3.10.0).

- Admin "Search Engine" page: "It relies on PostgreSQL's pg_trgm extension for trigram text matching." Two settings only: term highlighting and "PostgreSQL Dictionary Mapping Overrides" (locale code to PostgreSQL text-search configuration). "Built-in PostgreSQL languages do not need to be defined here and are already automatically mapped." Portuguese and English are both built-in PostgreSQL configurations (this last point is from memory of PostgreSQL, not from an opened page; see could-not-verify).
- API: "Postgres full-text search over the pages of a site, ranked by relevance." Query "Understands quoted phrases, `or` and `-exclusions`" (this matches PostgreSQL's websearch-style query syntax, in which unquoted terms are ANDed by default; the AND default is inference, the docs do not state it).
- Filters: path prefix, locales ("Every locale when absent"), tags (all/any), editor, publish state, creator, last author. Order by relevancy (default), id, path, title, createdAt, updatedAt. Limit 1-100, default 25.
- Each result: id, path, locale, title, description, tags, createdAt, updatedAt, a numeric `relevancy`, and `highlight` ("Excerpt with matched terms in `<b>`"), plus `totalHits`.
- Index: a rebuild "recomputes the search vector of every page from its stored content, using the dictionary mapping in force." One search vector per page, built with the dictionary of the page's locale; "a locale with neither, or whose dictionary is not installed, is indexed with `fallbackDictionary`."
- Ranking function: not documented. "ranked by relevance" over a PostgreSQL search vector means ts_rank or ts_rank_cd unless an extension is used; neither is BM25 (see below). Requirements list only `ltree` and `pg_trgm` as needed extensions; no BM25 extension and no pgvector is mentioned anywhere in the docs.
- Semantic or vector search: none. A grep of the whole documentation set for "semantic", "vector", "embedding", "bm25" finds only the "search vector" (tsvector) wording and an unrelated ideas-board entry about "semantic data capabilities".
- Attachments and PDFs: the search endpoint searches "the pages of a site". PDFs appear only as a viewer block ("Displays a PDF document in a viewer, page by page"). No statement that uploaded files or PDF text are indexed. The proposal's own "Text inside PDFs isn't searchable yet" is consistent with the docs.
- MCP: "Search with the wiki's own full-text search. It can filter by path, tags and locale, and each result comes with a snippet showing why it matched. If you don't name a locale, the search covers every locale of the site." So the agent gets the same engine as the browser, with no extra retrieval layer.
- User guide "Search" page: "Documentation coming soon". The browser search behaviour (typo tolerance, suggestions, how trigram matching is combined with full-text) is therefore undocumented.

Consequence for cross-language: a page is stemmed with its own locale's dictionary. A Portuguese query can only match an English page on tokens that are identical after stemming (product names, codes, cognates that stem alike). PostgreSQL full-text search has no synonym or translation step unless a thesaurus dictionary is configured by hand.

**How PostgreSQL ranking differs from BM25** (www.postgresql.org was refused by the proxy; everything here is search-result snippet level, 2026-12-16).
- PostgreSQL documentation, "Controlling Text Search" (standards-grade product docs; snippet): the ranking functions use no global information, so a fair normalisation to a percentage is not possible; ts_rank_cd adds cover density (proximity of matching lexemes); document length normalisation exists only as optional flags. https://www.postgresql.org/docs/current/textsearch-controls.html
- Vendor pages for BM25 extensions (TigerData pg_textsearch, ParadeDB; snippets; they sell the alternative): ts_rank does not compute inverse document frequency, so a rare term and a common term weigh the same. https://www.tigerdata.com/blog/introducing-pg_textsearch-true-bm25-ranking-hybrid-retrieval-postgres , https://www.paradedb.com/learn/search-in-postgresql/bm25
- pg_trgm: nothing was opened. From general knowledge (unverified): it scores string similarity by shared three-character sequences and serves fuzzy matching and typo tolerance, not relevance ranking. How Wiki.js combines it with full-text search is undocumented.

**Is evidence about BM25-ranked indexes transferable to this engine?** Partly.
- Not transferable: single-shot ranking numbers (nDCG, MRR, "BM25 74.7"). The engine has no IDF and no term-frequency saturation, and its default query form appears to require all terms. A long natural-language query that BM25 would rank loosely is likely to return nothing here.
- Plausibly transferable, untested: the finding that an agent loop over a lexical index does well at small scale. With a few hundred pages, an agent that sees 25 results with snippets and a total-hits count, and retries on zero hits, depends less on ranking quality than on whether any query form matches. No source in hand measures an agent over PostgreSQL full-text search. Label: inference.
- The study's file-system agent used no ranking at all and still led at the smallest tier, which is the best single reason to expect a weaker ranker to be tolerable at this size.

## D. Two languages

- Mechanism (from the Wiki.js docs, section C): each page gets one search vector built with its locale's dictionary. A Portuguese query matches an English page only where tokens coincide after stemming: product names, codes, numbers, some cognates. There is no translation or synonym step. This is a property of lexical search, not a risk estimate.
- A configuration trap that follows from the same docs (inference): if the site runs a single locale and people write pages in either language under it, Portuguese pages are stemmed with the English dictionary (or the reverse). The proposal does not say how locales will be set up.
- **arXiv 2504.16264, CLIRudit** (independent_research; 2025-04-22; abstract opened). English queries against French documents (a Romance-language pair, the nearest opened evidence to English-Portuguese). "dense embeddings without translation perform nearly as well as systems using machine translation, that translating documents is generally more effective than translating queries, and that sparse retrievers with document translation remain competitive while offering greater efficiency."
- **arXiv 2511.19324** (independent_research; 2025-11-24; abstract opened). "dense retrieval models trained specifically for CLIR consistently outperform lexical matching methods and derive little benefit from document translation"; gains "are most pronounced for low-resource and cross-script pairs". English-Portuguese is neither low-resource nor cross-script, so the gain there should be at the smaller end (inference).
- **arXiv 2611.26514** (section B): on an aligned English-Marathi collection BM25 was strong (MRR 0.864) and hybrid added 0.008-0.015. Alignment is the condition. A wiki with one-language pages lacks it.
- Does an agent that queries in both languages close the gap? No source measures it. The earlier review looked for exactly this and recorded: "No controlled study since Feb 2026 was found on cross-lingual query expansion by an LLM ... against a multilingual embedding baseline." Indirect support only: LLM query expansion "consistently improves" BM25 (arXiv 2604.27421, from the earlier review, not re-opened), and "sparse retrievers with document translation remain competitive" (CLIRudit), which is the index-side equivalent. Expect a frontier model to translate a query correctly for ordinary vocabulary; the residual risk is internal jargon that has no dictionary translation. Label: inference.
- Portuguese model choice, if embeddings are ever added (earlier review, not re-opened): a model's multilingual leaderboard rank predicts its Portuguese rank only moderately (Spearman 0.754), and no English-Portuguese cross-language benchmark was found.

## E. People searching against agents searching

- No lab source on disk or opened today measures human search in a wiki. What the labs ship for people is an assistant in front of search: ChatGPT company knowledge "can run multiple searches"; Copilot's semantic index "includes nearby words (for example, elated, excited, amazed) into the search"; Azure's semantic ranker "creates up to 10 variants of the query, perhaps correcting typos or spelling errors, or rephrasing a query using generated synonyms". The products assume a raw human query needs rewriting.
- Query length: authentic queries averaged 6.8 words against 15.7 for synthetic ones (arXiv 2609.14579, questions put to a RAG system, abstract). Search-box queries are shorter: 1.89 words in one enterprise case study (CMSWire column, snippet, not opened) and 1.6 words with 19.6% zero-result queries in a site-search vendor's log of 10M queries (vendor, snippet, public websites, not opened). An intranet vendor reports 12% zero-result searches across its customers (vendor, snippet).
- Real queries are less demanding than synthetic ones in one production system: 72.2% of real queries were served without LLM augmentation (arXiv 2605.27220, abstract).
- Consequence: the proposal's defence ("the understanding of a question belongs to the agents") covers only searches that go through an agent. For someone typing two words into the wiki's search box there is no rephrasing, no synonym handling, no cross-language step and, as far as the docs show, no documented typo tolerance. Whether that matters depends on how many searches are of that kind, which nobody has measured. Known-item lookup by title or code is what keyword search does well (Azure: "product codes, highly specialized jargon, dates, and people's names").
- One dependency to check in the other notes: non-engineering staff can only use "ask Claude" as their search if their Claude client can reach an MCP server that is inside the VPN. Not verified here.

## F. The file route (Git clone and grep)

- Anthropic advises it for agents: "we suggest starting with agentic search"; Claude Code "doesn't require a codebase index to be built, maintained, or uploaded to a server."
- Independent measurement (arXiv 2607.26497): the file-system agent "leads at the smallest shared tiers" and is overtaken "Around 10 million corpus tokens". A few hundred to a few thousand Markdown pages is roughly 0.2M to 3M tokens (assuming about 1,000 tokens a page; assumption), so the route sits on the favourable side of the crossover, with margin.
- Cost: "39 times more query tokens" at the smallest tier (226K against 5.8K per question in the earlier full-text read). On a flat-rate seat this shows up as time and usage limits rather than money; with API billing it is real money. An agent given a ranked search tool was both more accurate than either (90.1 on the 150-question control) and far cheaper than raw files, which argues for MCP search first and files second.
- Limits: (i) the stated grep failure is a common term returning "thousands of matches"; in prose that is any frequent word; (ii) cross-language mismatch is identical to the wiki's; (iii) a clone bypasses the wiki's per-path permissions, since anyone with repository access reads every file (inference from the design; relevant if any section is restricted); (iv) it serves engineers, not staff without Git.
- Code-search caveat from the earlier review (not re-opened): when search is delegated to a sub-agent, a prebuilt semantic index beat grep exploration (65.2% against 46.2%, arXiv 2608.01507). The file route's advantage holds when the answering agent does its own searching.

## Verdict on critique 4

**Is "best practice is hybrid" true?** Yes for index-building retrieval products and for one-shot RAG; that is what four of the five labs ship and what vendor documentation recommends. No for agent-driven search over a small corpus; there the lab guidance (Anthropic) is to start without embeddings, and independent results put dense retrieval behind lexical and agentic search. The reviewer's sentence is a fair description of industry documentation and an over-general prescription.

**Does it apply here?** Not as a requirement to add embeddings now. The corpus is small, the main consumers are agents, and the measured gain of hybrid over good lexical search is small and uneven. It does apply as a pointed question the proposal fails to answer on three counts: human search in the browser, cross-language matching, and the quality of this particular engine.

**Is "keyword search is a strength" supported?** Half. Supported: exact matching of codes, names and jargon; transparency; no embedding pipeline to go stale; nothing leaves the server. Not supported: "strength" as against hybrid, since every hybrid system keeps the keyword half and so keeps those properties; and the sentence leans on evidence for BM25 while the engine is not BM25. "The understanding of a question belongs to the agents" is supported for agent use by lab guidance and independent measurement, untested on this engine, and silent about people.

**Who is right?** The colleague's design choice (no embeddings at the start) is the better-supported starting point. The reviewer is right that the proposal asserts it without evidence, and right to ask. The proposal is wrong to present a limitation of the chosen product (Wiki.js has no semantic option at all) as a deliberate strength, and it omits the two-language problem entirely.

## Cheapest test

One person, about two days, no new infrastructure.

1. Collect 60-100 real questions: ask ten people (half non-engineers) for the last few things they had to ask a colleague or look up, in the words and language they would use. Mark for each the page that answers it. Make sure the set contains: questions in Portuguese whose answer page is in English and the reverse (at least 15 each way), known-item lookups (a code, a name), paraphrase questions that share no key term with the page, and questions whose answer sits only in a PDF. Do not generate the questions with a model; synthetic questions are longer and picked a different winner in the one study that compared (arXiv 2609.14579).
2. Run four arms on the same set:
   - a. Box: the question's two or three key words, as a person would type them, sent once to the wiki search API. Measure answer page in top 5, in top 10, and zero-result rate.
   - b. Agent through MCP: Claude with the wiki connector answers the question. Measure correct answer with the right page cited, number of searches, tokens, wall time.
   - c. Agent on files: Claude Code in a clone of the repository. Same measures.
   - d. Headroom: a throwaway script embedding the same Markdown with one multilingual model, top 10 by cosine, and the same fused with arm a. Measure answer page in top 5 and top 10. This arm is not a proposal to deploy; it shows what embeddings would add.
3. Report per subset (same-language, cross-language, paraphrase, known-item, PDF), not only the total. With 60-100 questions the test can show a gap of 15-20 points and cannot show one of 3-5; the fusion study's own protocol asks for 200-400 queries. That is acceptable: a difference too small to see at this size is too small to justify a second system.
4. After launch, keep the measure alive with almost no cost: log searches with zero results (if the wiki or the reverse proxy can; not verified) and review the list monthly.

## Mitigations short of embeddings, and a rule for adding semantic search

Mitigations, cheapest first:
- Set the locales deliberately: each page in the locale of its language, with the Portuguese and English dictionaries mapped, so stemming is right. Decide whether key pages exist in both languages or carry a summary in the other.
- Bilingual descriptions, tags and an "also called" line on each page, written at save time by the agent. Evidence: index-time enrichment added 8.7 recall points under BM25 and 24.4 on vocabulary-mismatch questions, and nothing under a strong embedder (arXiv 2603.23533, earlier review, English only, not re-opened). The wiki has a glossary feature; use it for internal jargon in both languages.
- A short search instruction for agents (a skill or project instruction): search in both languages, prefer exact rare terms, use `or` between variants, drop terms on zero hits, browse the tree when search is thin, then read the page. Evidence: LLM query expansion "consistently improves" BM25 (arXiv 2604.27421, earlier review).
- Make "ask Claude" the default way to ask a question and keep the box for known-item lookup, which is how the labs' own workplace products are built. Check first that every staff member's client can reach the MCP server.
- Extract PDF text into a page beside each PDF, as the proposal already plans. Embeddings would not fix this; the text has to be extracted either way.
- While the wiki is under roughly 500 pages, keep a maintained index page per section that an agent can load whole (Anthropic's small-corpus advice).
- Engineers keep the clone-and-grep route for hard questions.

Rule for adding semantic search (the thresholds are this note's judgement, not taken from a source):
- Add a semantic sidecar when, on the company's own question set after the mitigations above, either (i) the agent arm fails on more than about one question in ten for retrieval reasons and the embedding arm finds most of those pages, or (ii) the cross-language subset scores 15 points or more below the same-language subset for the agent arm, or (iii) browser-box searches are a large share of use and more than about 15% of them return nothing useful.
- Also revisit when the corpus passes a few thousand pages or agent search cost per question becomes a complaint.
- If added: build it over the Markdown in the Git repository as a separate small service or MCP tool, because Wiki.js has no vector option; keep the keyword search; pick the multilingual model on Portuguese results of the company's own questions, not on a leaderboard; weight the fusion by measurement and check that the fused result beats its better half (arXiv 2610.30612).

## What is wrong or overstated in the lead analyst's draft verdict

The draft ("overreaches as stated; legitimate as an unmeasured risk") gets the direction right. Five corrections:

1. "Overreaches" is too strong for the premise. The reviewer's factual claim is correct for built-index products and vendor documentation. The overreach is only in the unstated step from "labs ship hybrid indexes" to "this wiki needs one". Better wording: premise true, application unproven.
2. Two of the four "unmeasured risks" are not risks but facts. Cross-language lexical mismatch is how the engine works, and the proposal itself states that PDFs are not searchable. Only their size is unmeasured.
3. The draft's support for the colleague rests on evidence about BM25-ranked indexes and grep. None of it was measured on PostgreSQL full-text ranking with all-terms-required queries. "The agent over keyword search is the favoured design" should be stated as established for BM25 and raw files, and as a reasonable expectation here.
4. The human-search point deserves more weight than "risk". The proposal's only defence of keyword search is about agents. For browser search by non-engineers the proposal has no argument at all, and the labs' products treat raw human queries as needing rewriting. That part of the critique is legitimate today. The remedy, though, need not be embeddings; an agent in front of the search is the lab pattern.
5. The draft should not imply hybrid would settle these points. Measured gains over a strong lexical baseline are small, fusion hurts 13-48% of individual queries, and in the one study with real short queries the hybrid configuration chosen on synthetic questions did not pay. Embeddings would help mainly on cross-language and paraphrase questions, would not help PDFs, and would add a pipeline that Anthropic calls "more difficult to maintain".

One thing the draft omits in the colleague's favour: at pilot size (well under 200,000 tokens) Anthropic's own advice is that no retrieval layer is needed, so the search engine's quality cannot affect the pilot's result much either way.

## What carries over from the earlier single-user review, and what does not

Carries over: an agent over a ranked lexical index beats dense retrieval at small scale; hybrid gains are small and uneven; query expansion and index-time enrichment help lexical search; measure on real queries before adding a model.

Does not carry over: (i) that store was searched only by an agent, this one also by people; (ii) that engine was SQLite FTS5 with BM25 ranking, this one is PostgreSQL full-text search without it; (iii) there one bilingual owner wrote the key terms in both languages by hand, here forty authors will not unless the process makes them; (iv) there one reader had access to everything, here search must respect per-path permissions, which the wiki's search does and a repository clone does not.

## Could not verify

- www.postgresql.org, ai.google.dev (redirects to a refused host), docs.cloud.google.com and one claude.com blog page were refused by the proxy. PostgreSQL ranking details, the Gemini File Search API page and the "Seeing like an agent" account of Claude Code's early vector index are snippet level.
- Which ranking function Wiki.js 3 calls (ts_rank, ts_rank_cd or its own), whether unquoted terms are ANDed, what the trigram index is used for, and whether the browser box tolerates typos. The source code was not read and the user-guide search page says "Documentation coming soon".
- Whether Wiki.js records search queries or zero-result searches.
- Whether PostgreSQL's built-in configurations include Portuguese and English by default (general knowledge says yes; no page opened).
- Whether non-engineering staff can reach a VPN-only MCP server from their Claude client.
- No measurement exists, in any source found, of an LLM agent issuing queries in both languages against a multilingual embedding baseline, or of English-Portuguese cross-language retrieval.
- Human query length and zero-result figures for intranet search are practitioner or vendor snippets, not opened and not peer reviewed.
- Figures quoted from the earlier review (arXiv 2603.23533, 2604.27421, 2608.01507, and the per-tier numbers of 2607.26497) were not re-opened today.
