# Success metrics and pilot design (critique 5)

Status: in progress (skeleton saved first; filled as sources are read). Date of work: 2026-12-16.

## Question

What success metrics and evaluation design do the frontier labs recommend or use for (a) rolling AI agents out to a workforce, (b) a knowledge base that agents and people use, (c) a 3-5 volunteer pilot of self-hosted personal agents, (d) workflow automation? Is "the proposal has no success metrics" a fair critique?

## What the proposal says (first-hand, proposal.txt)

- Recommendation 3 for Priority 0: "Decide after the pilot whether the extra value justifies the API spend and the upkeep." No definition of "extra value", no baseline, no duration, no stop condition.
- Cost is the one quantified item: "an API key per person with a spend cap. Estimates run from $15-40 per person per month for light use to $70-200 for heavier use".
- "Next steps" are seven setup actions; none is a measurement. "Open questions" include "How much API spend per person is acceptable for the pilot?" (so the cap is not yet set).
- No metric for the knowledge base or for n8n.

## Findings already on disk (from the earlier run)

- F-HARNESS (OpenAI, Harness engineering, corpus/harness.txt, page date shown 2026-11-19, lab_internal_practice, full_text): reports throughput only: "roughly 1,500 pull requests have been opened and merged with a small team of just three engineers ... an average throughput of 3.5 PRs per engineer per day". Knowledge base is checked mechanically: "Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly." A "quality document grades each product domain and architectural layer, tracking gaps over time."
- F-DATAAGENT (OpenAI, in-house data agent, corpus/dataagent.txt, lab_internal_practice, full_text): "Its Evals are built on curated sets of question-answer pairs ... paired with a manually authored 'golden' SQL query"; "Without a tight feedback loop, regressions are inevitable and invisible."
- F-WIKI3 (Anthropic, components of agent memory, 2026-11-06, via the Frontier methods report): three direct wiki metrics: a question set answered wiki-only, search-only and both; a fact-survival count; wiki size relative to sources.
- F-EVALGUIDE (Anthropic, building strong evaluations, 2026-11-13, via the Frontier methods report): "write down the construct you want to measure before collecting data, validate your grader against human judgment before trusting any number it produces, and report uncertainty".

## New evidence (to fill)

### DORA
### OpenAI enterprise adoption and evals
### Anthropic adoption and productivity measurement
### Perceived versus measured productivity (METR)
### Pilot design
### Metrics the sources warn against

## Metric set per priority (to fill)

## What to decide before the pilot starts (to fill)

## Evidence against the expected answer (to fill)

## What I could not verify (to fill)

## INTERIM SAVE 1 (raw findings, to be integrated above)

- D1 DORA capability page "AI-accessible internal data" (https://dora.dev/capabilities/ai-accessible-internal-data/, last updated 2026-01-12, lab_guidance (Google Cloud DORA), full_text). Pitfall: "Don't boil the ocean. Pilot with a single, high-value data source (like one service's API docs) and use AI to help distill/clean it before scaling." Access: "Never connect AI tools to internal data using a 'super user mode' or shared service account." Measures listed: retrieval event frequency; data source access rate; retrieval latency; "Query success and error rates"; proportion of context-rich prompts; "New developer onboarding: Time to Nth change delivered to production"; plus four survey items, e.g. "Context-aware AI responses require less effort to verify."
- D2 DORA capability page "Clear and communicated AI stance" (https://dora.dev/capabilities/clear-and-communicated-ai-stance/, 2026-01-12, lab_guidance, full_text): "You cannot simply measure the existence of a document; you must measure the comprehension of it." Survey items on clarity, support, expectation, applicability; system metrics: policy page views, "Clarification Volume".
- D3 DORA "Choosing measurement frameworks to fit your organizational goals" (https://dora.dev/research/2025/measurement-frameworks/, last updated 2025-08-26, lab_guidance, full_text): "The first step is to define what goals and decisions measurement will inform". Self-report "may be more susceptible to biases (including recall bias and social desirability bias)". "It is also a common misconception that logs-based metrics are objective." PDCA: "Do: get some baseline measures, do something differently / Check: measure again". Note: this page itself suggests adding "acceptance rates of AI suggestions" as a metric, so DORA does not warn against accept rates here.
- D4 DORA "Finding balance in the era of tokenmaxxing" (https://dora.dev/insights/finding-balance-in-the-era-of-tokenmaxxing/, 2026-06-02, lab_guidance, full_text): "treating token spend as a performance indicator is a dangerous trap"; "Because raw token count is purely a measure of input, it is incredibly easy to game"; "Activity metrics alone do not provide enough context to judge performance". Concession for the other side: "Adoption does not guarantee impact, but teams cannot achieve impact without baseline adoption."
- D5 DORA 2025 report landing page (https://dora.dev/research/2025/dora-report/, lab_guidance, landing page only; PDF host refused): "AI's primary role is as an amplifier, magnifying an organization's existing strengths and weaknesses. The greatest returns on AI investment come not from the tools themselves, but from a strategic focus on the underlying organizational system." AI Capabilities Model: seven capabilities, with "methods for monitoring progress" (page last updated 2025-11-25). Capability catalogue tags as AI capabilities: AI-accessible internal data, clear and communicated AI stance, healthy data ecosystems, quality internal platforms, user-centric focus, strong version control practices, working in small batches.
- D6 Google Cloud blog on the DORA ROI report (https://cloud.google.com/blog/products/ai-machine-learning/how-to-measure-the-business-value-of-generative-ai, 2026-06-09, lab_guidance, full_text of the blog; the report PDF was refused): "J-curve: a temporary productivity dip and period of instability associated with early adoption."
- M1 METR RCT (arXiv 2507.09089, https://arxiv.org/abs/2507.09089, 2025-07-12, independent_research, abstract): 16 developers, 246 tasks; forecast -24% time, post-hoc self-estimate -20%, measured +19% ("AI tooling slowed developers down").
- M2 METR 2026-02-24 update (metr.org refused; search snippet only): follow-up could not reliably measure because of selection effects; METR believes developers are more sped up in early 2026 than in early 2025. SNIPPET ONLY.
