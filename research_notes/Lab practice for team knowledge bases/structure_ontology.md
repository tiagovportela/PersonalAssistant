# Structure, schema and ontology (critique 1)

Status: finished. Date of work: 2026-12-16. Scope: critique 1 of five ("there is no ontology").

## Question

For a shared knowledge base of a company of about 40 that people and agents both read (and agents may write), what level of explicit information model does the evidence support?

- (a) none beyond folders, tags and free Markdown (the proposal);
- (b) a light schema: page types, templates, required metadata, typed links, index files, glossary;
- (c) a formal ontology or knowledge graph.

## Short answer

Level (b), kept small and checked by machine, is what the evidence supports for about 40 people and a few hundred to a few thousand pages. Level (c) is not supported. Level (a), which is what the proposal describes, is below what every lab account of a working knowledge base describes, but the gap is a handful of conventions, not an ontology.

1. No frontier lab publishes guidance that a document knowledge base for agents needs a formal ontology. Where labs describe their own practice (OpenAI's docs/ tree, Anthropic's wiki experiments and memory products) the structure is: folders by document type, an index per area, a short map file, one or two required fields, links, and mechanical checks.
2. The "ontology" and "semantic layer" products from Microsoft and Google are real, but they model structured business data (metrics, entities in BI models and warehouses), the pages offer no measurement, and I found no independent measurement that they help agents.
3. Independent 2026 research is against LLM-built graphs and agent-curated reorganisation at this scale, and is neutral to negative on whether organisation by itself improves answers. It does support keeping the original text, keeping provenance attached, and keeping dates.
4. The case for a light schema therefore rests mostly on maintenance and governance (you cannot check freshness, ownership or links on pages that have no owner, no type and no index), on lab practice, and on one lab-run measurement (Anthropic: 87% against 73% on multi-document questions; no gain where one document sufficed). It does not rest on independent proof that metadata makes agents answer better.
5. Wiki.js 3, the tool the proposal already chose, documents most of level (b) natively: owner, review rules, templates, glossary, locale pairing, tags, and a guidelines page handed to every connected agent. The proposal uses none of them. Custom fields, typed links, validity dates and supersession were not found in its docs.

Verdict in one line: "there is no ontology" overreaches as worded; "there is no information model at all, not even the light one the chosen tool supports" is fair.

## What the proposal says about structure

Source: the text of the proposal, saved as `proposal.txt` in the review's working folder (first-hand reading, pages 3-5).

- "One site, one repository: knowledge-base holds every page as a Markdown file, one folder per topic. README.md is the wiki's home page."
- Comparison table, row "Structure": "One tree: sections, breadcrumbs, tags, backlinks; a page's address is its path".
- Nothing in the proposal names page types, templates, required fields, an owner or review date per page, an index or map file for agents, a glossary, naming rules, or a check that enforces any of these. The test instance is three imported repositories.

So the proposal is level (a): a path tree, tags and backlinks. It is silent on conventions rather than opposed to them.

## Findings

### F1. OpenAI, "Harness engineering" (lab internal practice)

- Source: OpenAI, "Harness engineering: leveraging Codex in an agent-first world", https://openai.com/index/harness-engineering/ (file corpus/harness.txt). Date: the fetched copy shows only time stamps of 2026-11-18/19, which look like page furniture; the original publication date was not confirmed in this session. Type: lab_internal_practice. Depth: full_text.
- Layout: "The repository's knowledge base lives in a structured docs/ directory treated as the system of record. A short AGENTS.md (roughly 100 lines) is injected into context and serves primarily as a map, with pointers to deeper sources of truth elsewhere."
- The tree has typed folders (design-docs/ with an index.md, exec-plans/ split into active and completed, generated/, product-specs/ with an index.md, references/) plus single-purpose top-level files (ARCHITECTURE.md, PLANS.md, SECURITY.md and others).
- Required of documents: "Design documentation is catalogued and indexed, including verification status and a set of core beliefs that define agent-first operating principles."
- Enforcement: "We enforce this mechanically. Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly. A recurring "doc-gardening" agent scans for stale or obsolete documentation".
- Why one blob fails: "A single blob doesn't lend itself to mechanical checks (coverage, freshness, ownership, cross-links), so drift is inevitable."
- Limit stated by the author: "This behavior depends heavily on the specific structure and tooling of this repository and should not be assumed to generalize without similar investment".
- Reading: this is level (b), not (c). Document types by folder, an index per area, a short map file, a status field (verification status), and mechanical checks on freshness, ownership and cross-links. No entity or relation types, no graph. It is a code repository run by three engineers with agents writing everything, so it is a weaker analogue for non-engineering staff editing in a browser.

### F2. OpenAI in-house data agent (lab internal practice)

- Source: OpenAI, "Inside OpenAI's in-house data agent", https://openai.com/index/inside-our-in-house-data-agent/ (file corpus/dataagent.txt). Date: same caveat as F1 (fetched copy shows 2026-11-18/19 time stamps only). Type: lab_internal_practice. Depth: full_text.
- Six layers of context: table usage, human annotations, Codex enrichment, institutional knowledge, memory, runtime context.
- "The agent relies on schema metadata (column names and data types) to inform SQL writing and uses table lineage (e.g., upstream and downstream table relationships) to provide context on how different tables relate."
- Human annotations: "Curated descriptions of tables and columns provided by domain experts, capturing intent, semantics, business meaning, and known caveats that are not easily inferred from schemas or past queries."
- "Metadata alone isn't enough. To really tell tables apart, you need to understand how they were created and where they originate."
- Institutional knowledge (Slack, Docs, Notion): "These documents are ingested, embedded, and stored with metadata and permissions."
- Reading: for structured data (tens of thousands of tables) OpenAI layers schema, lineage and curated human descriptions. For documents, the model is only "metadata and permissions" on embedded text. No ontology of the business is described. This supports origin (lineage) and human-written descriptions as fields; it does not support a formal ontology for a document wiki.

### F3. Anthropic, "The components of agent memory" (lab guidance with its own measurements)

- Source: Anthropic, https://www.anthropic.com/research/components-of-agent-memory (file corpus/memory.txt). Published 2026-11-06. Type: lab_guidance (the numbers are the lab's own, on its own models). Depth: full_text.
- Organisation helped on multi-document questions: "Claude scored 87% when it consulted the wiki, compared with 73% when it used search alone." (24 merger questions, "more than half of which needed Claude to find information across several documents").
- It did not help where one document sufficed: figure caption, "a LAB task where the wiki showed no clear gain. Most criteria could be met from a single document."
- A shared summary page lost facts: "several agents writing to one shared page; 41 of 57 facts survived. Right: one agent per contract, each writing its own page and quoting terms word for word; 57 of 57 facts survived."
- Index and small top layer: "It loads only the first 200 lines or 25 KB of MEMORY.md. This header serves as an index, which shows Claude what it knows and where to find it."
- Less is more: an older model "wrote 413 memory files"; the newer one "wrote nine files in two folders, plus a single top-level file" and got further.
- Open question the lab admits: "Another question is how to keep memory reliably up to date."
- Reading: what bought accuracy was (i) one page per source object with one writer, (ii) verbatim quotes rather than summaries, (iii) an index, (iv) instructions that say what matters. None of that is an ontology. The gain from organisation is conditional on question type.

### F4. Anthropic, "Effective context engineering for AI agents" (lab guidance)

- Source: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (file corpus/ctxeng.txt). Published 2025-09-29, modified 2026-10-18. Type: lab_guidance. Depth: full_text.
- "Folder hierarchies, naming conventions, and timestamps all provide important signals that help both humans and agents understand how and when to utilize information."
- "file sizes suggest complexity; naming conventions hint at purpose; timestamps can be a proxy for relevance."
- Counterweight in the same post: "\"do the simplest thing that works\" will likely remain our best advice for teams building agents on top of Claude."
- Reading: this favours the proposal's path tree more than the critique. Paths, names and dates are named as useful signals; no schema is asked for.

### F5. Anthropic Agent Skills and Claude Code memory docs (lab product)

- Sources: "Equipping agents with Agent Skills", https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills (corpus/skills.txt), published 2025-10-16; Claude Code memory docs, https://code.claude.com/docs/en/memory (corpus/ccmemory.txt), fetched by the earlier run, undated page. Type: lab_product. Depth: full_text.
- "A SKILL.md file must begin with YAML Frontmatter that contains a file name and description, which is loaded into its system prompt at startup."
- "Progressive disclosure is the core design principle that makes Agent Skills flexible and scalable. Like a well-organized manual that starts with a table of contents, then specific chapters, and finally a detailed appendix".
- Claude Code: "target under 200 lines per CLAUDE.md file. Longer files consume more context and reduce adherence."
- Claude Code rules: "`paths` is the only field Claude Code reads from a rule; any other field is ignored without an error."
- Reading: the lab's own products require exactly two metadata fields (name, description) and one optional scope field. The mandatory schema is minimal and each field is one the system actually uses.

### F6. Karpathy, "LLM Wiki" gist (community; authors' own pattern)

- Source: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f (file corpus/gist.txt). Created 2026-04-04 (the file shows "Created April 4, 2026"). Type: community. Depth: full_text (body only).
- "The schema — a document (e.g. CLAUDE.md for Claude Code or AGENTS.md for Codex) that tells the LLM how the wiki is structured, what the conventions are, and what workflows to follow when ingesting sources, answering questions, or maintaining the wiki."
- "index.md is content-oriented. It's a catalog of everything in the wiki — each page listed with a link, a one-line summary, and optionally metadata like date or source count. Organized by category (entities, concepts, sources, etc.)."
- "This works surprisingly well at moderate scale (~100 sources, ~hundreds of pages) and avoids the need for embedding-based RAG infrastructure."
- Reading: "schema" here means a prose conventions file plus an index and a log, for one person with an LLM as sole writer. Page categories exist (entities, concepts, sources) but are conventions, not a formal ontology. No measurement.

### F7. Microsoft IQ and Fabric IQ ontology; Google Knowledge Catalog; Gemini Enterprise (vendor claims)

- Microsoft IQ product page, https://www.microsoft.com/en-us/microsoft-iq (corpus/msiq.txt; URL as recorded in the file), undated product page fetched by the earlier run. Type: lab_product. Depth: full_text. "Define business entities, relationships, metrics, and rules once through a shared semantic foundation so agents and applications reason from same business meaning". Also: "Power BI today accounts for 90%+ of semantic models in production. Users can bootstrap an ontology directly from these models in just a few clicks". No benchmark, no numbers on agent accuracy on the page. The ontology is bootstrapped from business-intelligence data models, i.e. it is about structured business data (metrics, entities), not wiki prose.
- Google Cloud, "Introducing the Google Cloud Knowledge Catalog", https://cloud.google.com/blog/products/data-analytics/introducing-the-google-cloud-knowledge-catalog (corpus/knowledgecatalog.txt), 2026 (exact day not read). Type: lab_product. Depth: full_text. "When agents lack business semantics and data relationships, this triggers hallucinations, high latency, and stale insights." and "automatically build pipelines that extract entities and map complex business relationships directly from unstructured content." Evidence offered: a customer quotation; no measured comparison. It does say evaluation is needed: "This transforms context construction from a guessing game into a measurable engineering discipline."
- Google Cloud, "Gemini at Work 2026" keynote post, https://cloud.google.com/blog/products/ai-machine-learning/welcome-to-gemini-at-work-2026 (ipp/google_gemini_at_work.txt), 2026 (exact day not read). Type: lab_product. Depth: full_text. "semantic memory, a structured knowledge base it builds as it reads documents, talks to people, and works with other agents". No measurement.
- Reading: all three large vendors now sell a "semantic" or "ontology" layer. All of it is assertion on these pages. The products are aimed at data estates (warehouses, BI models, SAP) far larger than a 40-person wiki. I found no independent measurement that these products help agents (see "could not verify").

### F8. GraphRAG and LazyGraphRAG (lab research; Microsoft's own numbers)

- Sources: Microsoft Research, "Project GraphRAG", https://www.microsoft.com/en-us/research/project/graphrag/ (corpus/dl_graphrag.txt), page modified 2026-11-11; "LazyGraphRAG: Setting a new standard for quality and cost", https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/ (corpus/dl_lazy.txt), published 2024-11-25, modified 2025-06-06. Type: authors_own (a lab measuring its own methods). Depth: full_text.
- The lab's own retreat from up-front graph building: LazyGraphRAG "requires no prior summarization of the source data, avoiding the up-front indexing costs that may be prohibitive for some users and use cases."
- "LazyGraphRAG data indexing costs are identical to vector RAG and 0.1% of the costs of full GraphRAG."
- Reading: the lab that introduced LLM-built knowledge graphs for retrieval itself says the full build costs about a thousand times a vector index and can be prohibitive, and moved to deferring the structure to query time. GraphRAG's stated strength is "global" questions over a whole corpus, which is not the main use of a company wiki.

### F9. Independent 2026 studies of structure against raw retrieval (from the two earlier reviews in this repository; two abstract pages re-opened)

Cited from "/home/user/PersonalAssistant/reports/Frontier methods since February 2026.md" (Memory section and Retrieval lines) and "/home/user/PersonalAssistant/reports/Community views on knowledge bases.md", with the labels those reports gave.

- arXiv 2607.26637, 2026-07-29, "Filesystem-Based Memory for LLM Agents: Organization, Evolution, and Sustainability" (independent, full text in the earlier review; abstract page re-opened here: ipp/abs_2607.26637.txt). Organisation roughly halved retrieval cost on large material but "no agent we measure converts organization itself into better answers"; the agent-curated store was weakest on one tier (37.5% against 78.1% for a verbatim dump). Columns rest on 32 to 158 questions.
- arXiv 2610.30755, 2026-10-22, "Is Complex Agentic Memory Always Needed? Naive RAG Is Stronger Than We Thought" (independent, full text in the earlier review; abstract page re-opened here). A naive dense-retrieval-plus-rerank baseline over raw history ranked first in 6 of 7 settings; "even complete access to transformed memory stores leaves an accuracy gap relative to raw evidence".
- arXiv 2610.24671, 2026-10-17 (independent, full text in the earlier review): six explicit memory systems showed "no consistent overall advantage over raw-history RAG".
- arXiv 2606.24775, 2026-06-23 (independent, full text in the earlier review): "retaining the original conversational content is more important than increasing abstraction or hierarchy".
- arXiv 2607.21962, 2026-07-24 (independent benchmark whose authors also release one tested system): a curated-map memory fell from 94.2% to 72.2% recall of early content by nine weeks, while a provenance-typed graph rose to 90.4% and blocked all 14 planted injection probes; "the operative boundary is provenance surviving representation".
- arXiv 2607.26497, 2026-07-29 (independent, full text in the earlier review): at 1,144 documents an agent calling ranked BM25 scored 90.1; "Graph-based RAG hit construction walls and stayed below BM25" (the earlier report's summary).
- GraphRAG-Bench, arXiv 2506.05690 (independent; as cited in the Community views report): reranked vector RAG beat Microsoft GraphRAG on simple fact retrieval (60.92 vs 49.29), at roughly 879 versus 38,707 to 331,375 prompt tokens per query.
- Caveat that applies to all of these: they test agent memory over conversations or benchmark corpora, with an agent or a pipeline doing the structuring. None tests a human-maintained company wiki with page types and metadata. They bear directly on level (c) and on agent-curated organisation; they bear only indirectly on level (b).

### F10. "Interoperable Context" open letter (December 2026)

- Source: search-result summaries only. Reported by SiliconANGLE, https://siliconangle.com/2026/12/07/nvidia-microsoft-openai-and-notion-form-ai-data-interoperability-consortium/ (2026-12-07), The Next Web, CIO and others; the letter itself is said to be at interoperable-context.org. All of these hosts were refused by the network proxy. Type: community (trade press about a lab statement). Depth: snippet. No exact quotation is possible.
- What it proposes, in three lines (as reported, not read first-hand):
  1. OpenAI, Microsoft, NVIDIA and Notion commit to shared formats so that knowledge bases, skills, instructions and documents made for one agent can be picked up by another.
  2. Where standards exist they will adopt and extend them (four are named: MCP, AGENTS.md, Agent Skills, Agent Plugins); where none exist they will write them together. No specification, timeline or enforcement is attached.
  3. Conversation histories and memories may stay private; Anthropic is reported as not being a signatory.
- Bearing on critique 1: the named standards are plain files with a small amount of required front matter, a conventions file, and a tool protocol. Nothing reported asks for an ontology. It mildly favours the proposal's choice of Markdown in Git reached through MCP as the portable form, and mildly favours adding a conventions file.

### F11. Independent studies on context files, compiled wikis and LLM-rewritten memory (abstract pages on disk)

- arXiv 2602.11988, 2026-02-12, "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?" https://arxiv.org/abs/2602.11988 (ipp/abs_2602.11988.txt). Type: independent_research. Depth: abstract. "we find that providing context files does not generally improve task success rates, while increasing inference cost by over 20% on average." And: "repository overviews, although popular and recommended by model providers, are not helpful." And: "context files are useful for specifying non-standard coding practices". This is the main independent result against a blanket claim that a map or schema file helps agents. It concerns coding tasks.
- arXiv 2605.12978, 2026-05-13, "Useful Memories Become Faulty When Continuously Updated by LLMs" https://arxiv.org/abs/2605.12978. Type: independent_research. Depth: abstract. "As consolidation proceeds, memory utility first rises, then degrades, and can fall below the no-memory baseline." And: "robust agent memory should treat raw episodes as first-class evidence and gate consolidation explicitly".
- arXiv 2605.07068, 2026-05-08, "WiCER" https://arxiv.org/abs/2605.07068. Type: authors_own (they propose the fix). Depth: abstract. "blind compilation fails entirely (2.14 to 2.32 vs. 3.46, 53 to 60% catastrophic failure rate)". An LLM compiling sources into a wiki drops facts unless it is checked against probes.
- arXiv 2607.24759, 2026-05-29 (date on the abstract page), "Beyond Memory: A Templated Substrate for Heterogeneous Collaborative Knowledge Work with LLM Agents" https://arxiv.org/abs/2607.24759. Type: authors_own. Depth: abstract. A templated LLM-wiki for several people and agents, reported as case studies, one of which is "an in-progress multi-agent deployment reported as a design". No controlled comparison of template against no template.

## What Wiki.js 3 offers as a light schema

Source: Wiki.js 3 documentation on docs.js.wiki, saved copies in the review's working folder `wj/` (guide_page-properties.txt modified 2026-11-22; guide_glossary.txt modified 2026-10-11; guide_tags.txt modified 2026-10-11; dev_mcp.txt modified 2026-10-21; guide_pages.txt; blog_release.txt). Type: product_docs. Depth: full_text. These are the product's own claims; nothing here was tested first-hand by me.

Fields and features that exist per page (Page Properties):

- Title, Short Description, Icon, Color, Alias (a permanent short link: "The page can be renamed or moved elsewhere later on and that link will still work").
- Ownership: "Page Creator (default)", or "User(s)", or "Group(s)".
- Lifecycle Rules: triggers "Days since last content update", "Every number of days", "Days since last comment"; actions "Show banner", "Notify page owner(s)", "Move page to...", "Apply tags...". The docs' own example: "ask a review from the page owner every 90 days to ensure the information is still up to date."
- Publishing State: Draft or Published, plus a "Date Range" ("The page will only be accessible to users with read access within the selected date range"). This is a visibility window, not a validity date an agent can read as "true from, true until".
- Relations: "Page Relations: Add links to other related pages in the footer" (untyped) and "Set Locale Relations" (links the English and Portuguese versions of the same page into one set).
- Backlinks ("Show Links Tab") and glossary auto-linking ("Link Glossary Terms").
- Lock.
- Tags exist, but the Tags guide says only: "Documentation coming soon".
- Glossary: per locale and per site, with fields Term, Expansion, Definition, Aliases, related terms, reference links.
- Templates: a page can be created from a template ("The template to use as a starting point. Must be the UUID or path of the template", example path "templates/abc"). The docs show the URL parameter; a guide on how templates are defined or whether they can enforce sections was not found in the docs.

What was not found in the docs:

- Custom fields or user-defined page properties: not found in the docs (a grep for "custom field", "custom propert" and "front matter" over the whole documentation set returned nothing relevant).
- Page types in the sense of document types (runbook, decision, policy): not found. "Page types" in the release post means editor kinds: "Drawing", "Feedback Boards", "Blog", "Live Notes".
- Typed links (supersedes, depends on): not found. Relations are untyped.
- A validity-date or "superseded by" field: not found.
- What the Git mirror writes at the top of each Markdown file (whether title, description, tags, owner survive in front matter): not found in the storage docs on disk.

What agents see through MCP (dev_mcp.txt):

- "Search with the wiki's own full-text search. It can filter by path, tags and locale".
- "Browse the tree", "Follow links in both directions", "Look up glossary terms", read history.
- "Each page in a result carries its URL, title, locale, last-updated date and version".
- Owner, lifecycle state (review due), and relations are not listed among what a result carries: not found in the docs.
- A "Guidelines Page ... whose text is given to every assistant that connects. Use it for the site's own conventions: where new pages go, how they are named, which sections are reference and which are history, and the house style." This is the product's equivalent of the AGENTS.md map or the LLM Wiki schema file.

Consequence: level (b) is mostly achievable inside the proposed tool without new software: owner, review cycle, tags as document type and status, templates, glossary, locale pairing, a guidelines page and an index page per section. Supersession and validity dates have no native field and would have to be a tag plus a line in the page body, or front matter in the Git files checked by a script in CI. The proposal uses none of this; it mentions only the tree, tags and backlinks.

## Which metadata fields have evidence behind them

| Field | Evidence found | Kind of evidence | Verdict |
|---|---|---|---|
| Last-updated date | Anthropic: "timestamps can be a proxy for relevance" (F4). OpenAI checks "freshness" mechanically (F1). Wiki.js MCP: "Because the last updated date is always included, the assistant can tell you when the information it relies on is old." | Lab guidance, lab practice, product docs. No measurement of effect. | Keep; it is automatic (Git and the wiki supply it). Not a field people fill in. |
| Origin or provenance (where a statement or page came from) | OpenAI data agent: "you need to understand how they were created and where they originate" (F2). Anthropic: quoting word for word kept 57 of 57 facts against 41 of 57 (F3). arXiv 2607.21962: "the operative boundary is provenance surviving representation". arXiv 2610.30755: raw evidence beats transformed stores (F9). | Lab practice, one lab measurement, independent research on agent memory. | Best-supported field. A "source" line or link on pages that are derived from something else. |
| Validity dates and supersession | arXiv 2607.21962 (benchmark whose authors release one tested system): the provenance-typed store held early content at nine weeks where a curated map fell to 72.2% (F9). The Community views report records that memory products fail on changed facts, with mostly self-reported fixes. Karpathy's lint looks for "stale claims that newer sources have superseded" (F6). | Independent-leaning research on agent memory, not on wikis; community pattern. | Supported in principle for decisions and policies; evidence is indirect. No native Wiki.js field: use a status tag plus a "superseded by" link in the body. |
| Owner | OpenAI lists "ownership" among the mechanical checks a single blob cannot support (F1). Wiki.js has Ownership and "Notify page owner(s)". | Lab practice and product docs. No measurement. | Supported as a precondition for maintenance (critique 3), not as something that improves answers. |
| Status (draft, verified, deprecated) | OpenAI: design docs are "catalogued and indexed, including verification status" (F1). Anthropic: a stronger model "began marking which facts it had checked and which were still unconfirmed" (F3). | Lab practice. No measurement. | Reasonable; keep to three or four values. |
| One-line description | Skills: front matter "contains a file name and description, which is loaded into its system prompt at startup" (F5). Karpathy index: "each page listed with a link, a one-line summary" (F6). Wiki.js Short Description is shown in search results. | Lab product design; community pattern. No measurement on wikis. | Supported by design logic: it is what an agent reads to decide whether to open the page. |
| Document type | OpenAI's typed folders (design-docs, exec-plans, product-specs, references) (F1). Karpathy's categories (F6). Anthropic: a file's folder "implies a different purpose" (F4). | Lab practice, guidance. No measurement that a type label improves answers. | Mostly carried by the path. A separate type field is habit unless a check or a template depends on it. |
| Review date | Wiki.js lifecycle rules ("ask a review from the page owner every 90 days"). OpenAI uses a recurring agent rather than a per-page date (F1). | Product docs; lab practice points to a process instead of a field. | Habit as a hand-filled field; better as a rule on last content update. |
| Free tags | None found. The Wiki.js tags guide reads "Documentation coming soon". | None. | Habit. Useful only as the carrier for type and status, since the MCP search filters by tag. |
| Typed links (depends on, supersedes) | None for wikis. Untyped links and backlinks are in every lab account. | None beyond supersession above. | Not supported beyond a "superseded by" link. |
| Glossary | OpenAI data agent's human annotations capture "business meaning, and known caveats" (F2). Wiki.js glossary is per locale and exposed through MCP. | Lab practice for data; product docs. No measurement. | Plausible and cheap for a bilingual company; unmeasured. |

## What the evidence warns against

1. LLM-built knowledge graphs. Microsoft's own follow-up calls full GraphRAG's up-front indexing costs possibly "prohibitive" and reports the lazy variant at "0.1% of the costs of full GraphRAG" (F8). Independent results: reranked vector retrieval beat GraphRAG on simple facts (60.92 against 49.29) at a small fraction of the tokens, and graph RAG "hit construction walls and stayed below BM25" at about a thousand documents (F9, as summarised in the earlier reports).
2. Agent-curated organisation as a quality lever. "no agent we measure converts organization itself into better answers"; the agent-curated store scored 37.5% against 78.1% for a verbatim dump on one tier (arXiv 2607.26637, small question counts). LLM-rewritten memory "first rises, then degrades, and can fall below the no-memory baseline" (arXiv 2605.12978). Blind LLM compilation of sources into a wiki had a "53 to 60% catastrophic failure rate" (arXiv 2605.07068). Anthropic's own shared summary page lost 16 of 57 facts (F3).
3. Summaries replacing sources. Every result above points the same way: keep the original text reachable and let structure be an index over it, not a substitute for it.
4. Large map or overview files. "repository overviews, although popular and recommended by model providers, are not helpful" and cost over 20% more (arXiv 2602.11988). OpenAI keeps its map at "roughly 100 lines"; Claude Code says "target under 200 lines". A conventions page should state non-obvious rules, not describe the wiki.
5. Structure without enforcement. OpenAI's account is explicit that the value comes from checks: "Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly." Fields nobody checks are the "graveyard of stale rules" the same post describes.
6. Mandatory fields that invite invention. I found no study that measures this directly. It is an inference from two things that were found: agents follow instructions in context files faithfully (arXiv 2602.11988: "instructions in the context files are well followed"), so a rule "every page must have an owner, a source and a review date" will be satisfied by an agent whether or not the true value is known; and Anthropic's products require only fields the system itself reads ("`paths` is the only field Claude Code reads from a rule; any other field is ignored without an error"). Treat as a design caution, not as an evidence-backed finding: allow "unknown", and let agents fill only what they can derive.

## Evidence against the expected answer

The expected answer was "the critique is right: a knowledge base for agents needs an explicit information model". Evidence that cuts against it, or for the proposal:

- Anthropic's guidance names exactly what the proposal has as the useful signals: "Folder hierarchies, naming conventions, and timestamps all provide important signals", and its standing advice is "do the simplest thing that works" (F4). The same post expects "progressively less human curation" as models improve.
- The strongest independent study of file-based memory found that organisation cut retrieval cost but did not improve answers (arXiv 2607.26637). A path tree searched with ranked keyword search may already capture most of the benefit at this size.
- Context files and repository overviews did not raise task success for coding agents (arXiv 2602.11988). A schema file is not automatically a gain.
- Anthropic's own wiki experiment showed "no clear gain" where one document answered the question (F3). Much of a small company's wiki use (how do I do X, what is the policy on Y) is single-page lookup.
- A newer model did better with nine files in two folders than an older one with 413 files (F3). More structure is not monotonic.
- The proposal's "a page's address is its path" and Git history do give two of the fields with the best evidence for free: a stable location signal and dates with authorship.
- No lab source reviewed uses the word ontology for a document knowledge base. The labs that sell an "ontology" sell it for structured data.
- At 40 people, a mandatory schema has a human cost that none of these sources measure: non-engineering staff editing in a browser may simply stop writing. OpenAI's example is three engineers and agents in a code repository, and its author warns it "should not be assumed to generalize without similar investment".

Evidence that still supports the narrower critique:

- Both lab accounts of a working agent-readable knowledge base (OpenAI F1, Anthropic F3) have an index, a small top layer, one writer per page or clear ownership, and checks. The proposal has none of these written down.
- The proposal plans for agents to create and edit pages through MCP. With agent writers, the absence of rules on where pages go, what a page is, and what may be overwritten is exactly the condition in which Anthropic lost 16 of 57 facts.

## Verdict on critique 1

**As worded ("there is no ontology"): overreach.** Confidence: medium to high.

- No frontier lab recommends a formal ontology or knowledge graph for a document knowledge base of this size; their own practice is lighter (F1, F3, F5).
- The lab products that carry the word are for structured business data, are unmeasured on the pages read, and no independent measurement was found (F7).
- Independent research warns against the nearest thing a small team could actually build, an LLM-extracted graph (F8, F9).
- If the colleague replies "we do not need an ontology", the evidence is on the colleague's side.

**In a narrower form: legitimate.** Confidence: medium (it rests on lab practice, product design and one lab measurement, not on independent proof of better answers).

The fair wording is: "the proposal defines no information model: no page types or templates, no owner or status on pages, no index or conventions page for agents, no rule for how agents may write, no check that any of it holds, and no way to mark a page as superseded." Every lab account of a working system has these. The proposal's chosen tool documents most of them and the proposal does not use them.

**What the company should do (level b, minimal):**

1. Write one conventions page and register it as the Wiki.js Guidelines Page so every connected agent receives it. Keep it short (the lab figures are about 100 to 200 lines). It should hold only non-obvious rules: where each kind of page goes, naming, what agents may create or edit, and "do not summarise a source into a shared page; link or quote it".
2. Use the path for document type (for example how-to, reference, decision, policy, meeting or log) and give each top-level section an index page with one line per page.
3. Four or five templates, one per type, each with a short header: source or origin, status, and for decisions and policies a date and "superseded by".
4. Set an owner on every page (person or group) and a lifecycle rule on last content update for the page types that go stale. Do not ask people to type review dates.
5. Start the glossary with the terms that differ between Portuguese and English and the internal code names; pair locale versions of the same page with Locale Relations.
6. Add a small check in CI on the Git side (links resolve, each page sits under a known type folder, index pages list their children) rather than more required fields. If the Git mirror does not carry the page properties, do the check through the wiki API instead; this must be tested, it is not in the docs.
7. Do not build a knowledge graph, do not buy a semantic-layer product, and do not let an agent reorganise the tree unattended. Revisit only if a measured question set shows multi-page questions failing.
8. Measure it (this joins critique 5): a fixed set of real questions answered through the wiki before and after the conventions are applied, split into single-page and multi-page questions, since that is where Anthropic saw the difference.

## What I could not verify

- The "Interoperable Context" letter itself (interoperable-context.org) and the trade-press articles about it: every host was refused by the proxy. What is recorded in F10 comes from search-result summaries only. That the four named standards are MCP, AGENTS.md, Agent Skills and Agent Plugins, and that Anthropic did not sign, are both second-hand.
- Any independent measurement that Microsoft Fabric IQ ontology, Google Knowledge Catalog or Gemini Enterprise's knowledge graph improves agent accuracy. None was found in the files on disk; I did not run a dedicated search for one, so absence here is weak evidence.
- The original publication dates of OpenAI's "Harness engineering" and "in-house data agent" posts. The fetched copies show only 2026-11-18/19 time stamps. From memory (not opened) both are from early 2026.
- Whether Wiki.js 3 templates can enforce sections or required properties, how tags behave (the guide is a stub), whether custom page properties exist, and what metadata the Git mirror writes into each Markdown file. "Not found in the docs" for each; none of it was tested on a running instance.
- Whether owner, lifecycle state and page relations are returned to agents through the Wiki.js MCP server. The docs list URL, title, locale, last-updated date and version only.
- Any controlled study of page types, templates or front matter on a human-maintained company wiki read by agents. I found none. The studies cited are about agent memory, coding-agent context files, or LLM-compiled wikis; their transfer to a 40-person wiki is by analogy.
- Any direct measurement that mandatory metadata fields cause agents to invent values. The warning in this note is an inference.
- The full text of the independent papers was read in the earlier reviews, not in this session; here I re-opened only abstract pages (2607.26637, 2610.30755) and read four further abstracts (2602.11988, 2605.12978, 2605.07068, 2607.24759). Quotations from the others are carried over from the two reports in this repository with their labels.
- The Microsoft IQ page URL is recorded from the earlier run's file name, not re-checked.
