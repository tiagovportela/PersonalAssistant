# What the labs themselves describe: primary sources on shared knowledge for agents

Topic note for the evidence review of the "AI Brain" proposal, knowledge-base part. Sources were opened on 2026-12-15. Every quote from an opened page was re-checked against a saved copy of that page on 2026-12-16 (UTC). One researcher, no delegation.

## Short answer

The primary sources do not settle this review for either side. They back the proposal's storage choice, and its search choice at pilot scale, more than the critiques allow. They back the critiques on process (how knowledge gets in, how it stays true, how success is measured) more than the proposal allows.

What the sources agree on:

1. **Curated knowledge for agents is kept as versioned text files, mostly Markdown, with a short index or map at the top.** OpenAI's Codex team, Anthropic's memory stores and cookbook, the Claude Code documentation and Karpathy's pattern all do this. "Markdown files in Git" is the most lab-consistent choice in the proposal.
2. **No source that describes a working system stops at storage.** Each one adds four things the proposal does not have: a light structure that is checked mechanically (an index, a few required fields, links); a defined way for knowledge to get in, with some gate on what agents write; a recurring process that finds stale and contradictory content; and a fixed set of questions or facts against which quality is measured.
3. **On search, the labs do two different things in two settings.** Their enterprise products combine keyword and meaning-based matching, with permission checks and citations, over large corpora that stay where they are. Their guidance for agents working over a small, organised set of files is an index file plus keyword or grep search, with the agent rephrasing as it goes. A few repositories of Markdown are in the second setting.

| Critique | Verdict from these sources | Confidence |
|---|---|---|
| 1. No ontology (no information model) | Legitimate as "no information model". Overreaches if it means a formal ontology: no source prescribes one for a document knowledge base of this size, and two lab sources report that over-prescribing structure hurt. | Medium |
| 2. Ingestion undefined | Legitimate. The remedies the critique floats are only partly supported: unattended automatic writing has documented failure modes, and statements with a source and a date are lab practice for agent-written content only. | Medium |
| 3. Maintenance undefined | Legitimate, and the best supported of the five. The proposal treats a permanent history as if it were a guarantee that content is current. | High |
| 4. Search is keyword-only | Overreaches as a statement of best practice for this setting. Legitimate as an unmeasured risk for people searching in a browser, for two languages and for growth. The proposal's "keyword search is a strength" is equally unmeasured. | Medium |
| 5. No success metrics | Legitimate. Every lab source that describes its own practice measures against a fixed set of questions or facts. | High |

Three limits on all of this:

- **No primary source describes a wiki shared by about 40 people, engineers and non-engineers, in two languages.** The closest settings are a code repository written entirely by agents for a team of three to seven engineers (OpenAI), agent-only memory experiments scored on 24 and 25 questions (Anthropic), a personal pattern (Karpathy), and cloud enterprise suites (all four labs). Each inference to the company's case is marked below.
- **Very little internal practice is public.** What is public is mostly throughput and adoption figures. No lab publishes a measurement of the accuracy of its own internal knowledge base.
- **The one independent study in this note cuts against "more written context is better".** Researchers who did not build the agents found that repository context files did not generally improve coding agents' task success and raised cost by over 20% (R1).

## How to read this note

- **Source type** keeps three things apart: `lab_guidance` (a lab recommending a practice to others), `lab_product` (how a lab's product behaves, from its documentation or announcement), `lab_internal_practice` (a lab describing what it does itself). `authors_own` marks a lab or vendor reporting numbers about its own method or product: those are claims, not independent results. `independent_research` is authors measuring systems they did not build. `community` is an individual's writing. `first_hand` is something observed in this environment.
- **Depth** is `full_text` (the page was opened and read; "selective" means the whole page was fetched and the cited passages were read, not every line), `abstract`, or `snippet` (the host was refused by the network proxy, so only the search tool's result text was seen; wording is as relayed by the search tool and could not be checked against the page).
- **Dates** are publication dates taken from the page itself. "Living page" means documentation without a publication date, read on 2026-12-15.
- **Quotes** are exact and at most 40 words. Curly and straight quotation marks are treated as the same character.
- Finding IDs (A1, B2, ...) are reused in the structured result.
- "The proposal" is the nine-page document under review. "The reviewer" is the person who made the five critiques.

## Source register

Opened in this session:

| ID | Source | Date | Type | Depth |
|---|---|---|---|---|
| S1 | OpenAI, "Harness engineering: leveraging Codex in an agent-first world", https://openai.com/index/harness-engineering/ | 2026-02-11 | lab_internal_practice | full_text |
| S2 | OpenAI, "Inside OpenAI's in-house data agent", https://openai.com/index/inside-our-in-house-data-agent/ | 2026-01-29 (the page shows "January 29, 2026") | lab_internal_practice | full_text |
| S3 | Anthropic, "The components of agent memory", https://www.anthropic.com/research/components-of-agent-memory | 2026-11-06 | authors_own (a lab's experiments on its own models, with guidance) | full_text |
| S4 | Anthropic, "Effective context engineering for AI agents", https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | 2025-09-29 | lab_guidance | full_text |
| S5 | Anthropic, "Equipping agents for the real world with Agent Skills", https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills | 2025-10-16, updated 2025-12-18 | lab_guidance | full_text |
| S6 | Anthropic documentation, "Skill authoring best practices", https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices | living page, read 2026-12-15 | lab_guidance | full_text (selective) |
| S7 | Andrej Karpathy, "LLM Wiki" (gist), https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f | created 2026-04-04, one revision | community | full_text |
| S8 | Anthropic documentation, Managed Agents, "Using agent memory" (memory stores, beta), https://platform.claude.com/docs/en/managed-agents/memory | living page, read 2026-12-15 | lab_product | full_text |
| S9 | Anthropic documentation, Managed Agents, "Dreams" (research preview), https://platform.claude.com/docs/en/managed-agents/dreams | living page, read 2026-12-15 | lab_product | full_text |
| S10 | Anthropic cookbook, "Dreaming with a dynamic workflow", https://platform.claude.com/cookbook/managed-agents-cma-dreaming-with-a-dynamic-workflow | 2026-11-02 | lab_guidance | full_text |
| S11 | Claude Code documentation, "How Claude remembers your project", https://code.claude.com/docs/en/memory | living page, read 2026-12-15 | lab_product | full_text |
| S12 | OpenAI, "Work smarter with your company knowledge in ChatGPT", https://openai.com/index/introducing-company-knowledge/ | 2025-10-23 | lab_product | full_text |
| S13 | OpenAI, "Introducing OpenAI Frontier", https://openai.com/index/introducing-openai-frontier/ | 2026-02-05 | lab_product (announcement) | full_text |
| S14 | OpenAI developer documentation, "File search", https://developers.openai.com/api/docs/guides/tools-file-search , and "Retrieval", https://developers.openai.com/api/docs/guides/retrieval | living pages, read 2026-12-15 | lab_product | full_text |
| S15 | Anthropic, "Claude and your productivity platforms" (enterprise search), https://www.anthropic.com/news/productivity-platforms | 2025-10-16 | lab_product | full_text |
| S16 | Anthropic, "Introducing Claude Tag", https://www.anthropic.com/news/introducing-claude-tag | 2026-06-23 | lab_product, with one internal-practice claim | full_text |
| S17 | Anthropic, "Contextual retrieval", https://www.anthropic.com/news/contextual-retrieval | 2024-09-19 | authors_own | full_text (selective) |
| S18 | Microsoft Learn, "Semantic indexing for Microsoft Copilot", https://learn.microsoft.com/en-us/microsoftsearch/semantic-index-for-copilot | living page, read 2026-12-15 | lab_product | full_text |
| S19 | Microsoft, "Microsoft IQ" product page, https://www.microsoft.com/en-us/ai/microsoft-iq | living page, read 2026-12-15 | lab_product (marketing) | full_text |
| S20 | Microsoft Research: GraphRAG project page, https://www.microsoft.com/en-us/research/project/graphrag/ (modified 2026-11-11); "LazyGraphRAG", https://www.microsoft.com/en-us/research/blog/lazygraphrag-setting-a-new-standard-for-quality-and-cost/ (2024-11-25); "VeriTrail", https://www.microsoft.com/en-us/research/blog/veritrail-detecting-hallucination-and-tracing-provenance-in-multi-step-ai-workflows/ (2025-08-05) | as shown | authors_own | full_text (selective) |
| S21 | Google Cloud, "Introducing the Google Cloud Knowledge Catalog", https://cloud.google.com/blog/products/data-analytics/introducing-the-google-cloud-knowledge-catalog | 2026-04-22 | lab_product (announcement) | full_text |
| S22 | Google Cloud, "Introducing Gemini Enterprise", https://cloud.google.com/blog/products/ai-machine-learning/introducing-gemini-enterprise | 2025-10-09 | lab_product (announcement) | full_text (selective) |
| S23 | OpenAI, "Improving support with every interaction at OpenAI", https://openai.com/index/openai-support-model/ | 2025-09-29 | lab_internal_practice | full_text |
| S24 | OpenAI, "AI use is accelerating. So is the gap between companies.", https://openai.com/index/enterprise-ai-in-2027/ | 2026-12-15 | authors_own (vendor telemetry) with guidance | full_text |
| S25 | OpenAI, "Dreaming: Better memory for a more helpful ChatGPT", https://openai.com/index/chatgpt-memory-dreaming/ | 2026-06-04 | authors_own | full_text (read in part) |
| S26 | Anthropic, "How Anthropic teams use Claude Code", https://www.anthropic.com/news/how-anthropic-teams-use-claude-code | 2025-07-24 | lab_internal_practice (anecdotes) | full_text |
| S27 | Anthropic, "Building a C compiler with a team of parallel Claudes", https://www.anthropic.com/engineering/building-c-compiler | 2026-02-05 | lab_internal_practice (one researcher's experiment) | full_text (selective) |
| S28 | Gloaguen, Mündler-Sasahara, Müller, Raychev, Vechev, "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?", https://arxiv.org/abs/2602.11988 | arXiv v1 2026-02-12 (v3 2026-09-29 read) | independent_research | abstract |
| S29 | Anthropic documentation, "MCP connector", https://platform.claude.com/docs/en/agents-and-tools/mcp-connector | living page, read 2026-12-15 | lab_product | full_text (selective) |
| S30 | The reviewer's own design document, `docs/knowledge_wiki.md` in this repository | read 2026-12-15 | first_hand | first_hand |

Seen only as search-result text, because the host was refused (depth `snippet`):

| ID | Source | Date | Type |
|---|---|---|---|
| N1 | Google, "Software Engineering at Google", chapter 10 "Documentation", https://abseil.io/resources/swe-book/html/ch10.html | book published 2020 | lab_internal_practice |
| N2 | Meta Engineering, "How Meta used AI to map tribal knowledge in large-scale data pipelines", https://engineering.fb.com/2026/04/06/developer-tools/how-meta-used-ai-to-map-tribal-knowledge-in-large-scale-data-pipelines/ | 2026-04-06 | lab_internal_practice |
| N3 | Microsoft SharePoint blog, "Introducing a team knowledge base, curated by Copilot and agents" (techcommunity.microsoft.com) | 2026-10-14 according to the search result | lab_product |
| N4 | Anthropic, knowledge-wiki quickstart, https://github.com/anthropics/claude-quickstarts/tree/main/managed-agents/knowledge-wiki (linked from S3) | not established | lab_guidance |
| N5 | Anthropic help centre, enterprise search article (support.claude.com, article 12489464) | not established | lab_product |
| N6 | Google Cloud documentation for Gemini Enterprise connectors (docs.cloud.google.com) | not established | lab_product |
| N7 | Anthropic enterprise guide describing "Ask Claude", an internal knowledge assistant (claude.com) | not established | lab_internal_practice |
| N8 | Anthropic, "Our PRs doubled every 45 days. Here's how code review kept up." (claude.dev blog; the title and teaser were seen on an opened Anthropic page, the body only through secondary coverage) | 2026-12-08 | lab_internal_practice |
| N9 | "Interoperable Context" open letter by OpenAI, Microsoft, NVIDIA and Notion (secondary coverage only) | 2026-12-07 | community |

