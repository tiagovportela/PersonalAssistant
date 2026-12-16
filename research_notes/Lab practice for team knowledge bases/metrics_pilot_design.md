# Success metrics and pilot design (critique 5)

Date of work: 2026-12-16. Scope: critique 5 of the review ("the proposal has no success metrics") and the design of the 3-5 person pilot. Sources were opened in this session or are files saved by the earlier run; anything else is listed under "What I could not verify".

## Short answer

- **The critique is fair.** Every lab source opened here that gives guidance says to fix the goal and the pass mark before building or testing, and to take a baseline. The proposal has setup steps and one cost estimate, and no criterion for any of its three priorities.
- **It overreaches if it is read as "prove a productivity gain".** Three to five volunteers cannot show that. The labs' own public accounts of internal use rest mostly on throughput counts and self-report, and both OpenAI and DORA say some things cannot be measured. The supportable demand is smaller: a written decision rule, a baseline, a spend cap, stop conditions and a fixed question set for the knowledge base.
- **The proposal's structure is closer to lab guidance than the critique implies.** It stages the work (software team first, a small pilot, a decision afterwards) and caps API spend. What is missing is what the decision will be judged on.
- **One metric would also settle critique 4.** A fixed set of real questions in English and Portuguese, run against the wiki's keyword search, shows whether keyword-only search fails often enough to matter. Neither side has that number today.

## What the proposal says (first-hand, proposal.txt)

- Priority 0, recommendation 3: "Decide after the pilot whether the extra value justifies the API spend and the upkeep." "Extra value" is not defined; there is no baseline, duration, stop condition or named decider.
- Cost is the one quantified item: "Estimates run from $15-40 per person per month for light use to $70-200 for heavier use". The cap itself is an open question: "How much API spend per person is acceptable for the pilot?"
- "Next steps" lists seven setup actions. None is a measurement.
- No metric for the knowledge base or for n8n. The n8n section does state a risk figure ("254 advisories since 2025") and a mitigation ("We patch on a schedule"), without a target.

## Findings

Each finding gives source, date, type, depth and an exact quote.

### Google DORA

**D1. DORA names "AI-accessible internal data" as a capability and lists how to measure it.**
Source: DORA capability page, https://dora.dev/capabilities/ai-accessible-internal-data/ , last updated 2026-01-12. Type: lab_guidance (DORA is a Google Cloud programme). Depth: full_text.
- Measures listed: retrieval event frequency, data source access rate, retrieval latency, "Query success and error rates", share of context-rich prompts, and "New developer onboarding: Time to Nth change delivered to production".
- Survey items, for example: "Context-aware AI responses require less effort to verify."
- Pilot advice: "Don't boil the ocean. Pilot with a single, high-value data source (like one service's API docs) and use AI to help distill/clean it before scaling."
- Access: "Never connect AI tools to internal data using a 'super user mode' or shared service account."

**D2. DORA: a policy counts only if people understand it.**
Source: https://dora.dev/capabilities/clear-and-communicated-ai-stance/ , last updated 2026-01-12. lab_guidance, full_text.
- "You cannot simply measure the existence of a document; you must measure the comprehension of it."
- Four survey items (clarity, support, expectation, applicability) and two system metrics (policy page views, "Clarification Volume").

**D3. DORA: decide what decision a measure informs, take a baseline, and distrust both self-report and logs.**
Source: "Choosing measurement frameworks to fit your organizational goals", https://dora.dev/research/2025/measurement-frameworks/ , last updated 2025-08-26. lab_guidance, full_text.
- "The first step is to define what goals and decisions measurement will inform".
- Self-report "may be more susceptible to biases (including recall bias and social desirability bias)".
- "It is also a common misconception that logs-based metrics are objective."
- Plan-Do-Check-Adjust: "Do: get some baseline measures, do something differently".
- Limit: "you shouldn't expect to measure everything."
- Self-report has one advantage for a small company: it "doesn't typically require extensive instrumentation".

**D4. DORA warns against usage volume as a target, and concedes adoption is a precondition.**
Source: "Finding balance in the era of tokenmaxxing", https://dora.dev/insights/finding-balance-in-the-era-of-tokenmaxxing/ , 2026-06-02. lab_guidance, full_text.
- "treating token spend as a performance indicator is a dangerous trap".
- "Because raw token count is purely a measure of input, it is incredibly easy to game".
- "Activity metrics alone do not provide enough context to judge performance".
- For the other side: "Adoption does not guarantee impact, but teams cannot achieve impact without baseline adoption."

**D5. DORA 2025: AI amplifies what is already there; seven capabilities.**
Source: report landing page, https://dora.dev/research/2025/dora-report/ (report 2025; the PDF host was refused, so the report body was not read), and the capability catalogue https://dora.dev/capabilities/ . lab_guidance, landing page and catalogue in full.
- "AI's primary role is as an amplifier, magnifying an organization's existing strengths and weaknesses."
- Catalogue entries tagged as AI capabilities: AI-accessible internal data, clear and communicated AI stance, healthy data ecosystems, quality internal platforms, user-centric focus, strong version control practices, working in small batches.
- The AI Capabilities Model page (last updated 2025-11-25) says the report covers "methods for monitoring progress" for each capability.

**D6. DORA 2026 ROI report: expect an early dip.**
Source: Google Cloud blog on the report, https://cloud.google.com/blog/products/ai-machine-learning/how-to-measure-the-business-value-of-generative-ai , 2026-06-09. lab_guidance, blog in full; the report PDF was refused.
- "J-curve: a temporary productivity dip and period of instability associated with early adoption."

**D7. DORA qualitative work: time saved writing is re-spent checking.**
Source: "Balancing AI tensions", https://dora.dev/insights/balancing-ai-tensions/ , 2026-03-10. lab_guidance, full_text.
- "The verification tax: Time saved writing is often re-spent auditing."

### OpenAI

**O1. OpenAI: value is useful work per unit of cost, with the bar set before testing.**
Source: "How to manage AI investments in the agentic era", https://openai.com/index/managing-ai-investments-in-agentic-era/ , dated 2026-07-14 on the page (the other dates the fetch recorded, 2026-12-09 and 2026-11-19, belong to related posts listed under "Keep reading"; corrected after the final check). lab_guidance, full_text.
- "define 'good enough' before testing. Then measure the full cost of reaching that standard: model and tool usage, attempts, completion rate, latency, and human review."
- "For priority workflows, track cost per accepted outcome."
- "token price alone does not show whether AI is creating value."
- Good candidates "repeat at meaningful scale, have clear ownership, and can be measured for quality, risk, and business value."
- Spend controls it ships: "workspace defaults, group limits, individual overrides".

**O2. OpenAI: success is defined per workflow step by domain experts, not by engineers alone.**
Source: "How evals drive the next chapter in AI for businesses", https://openai.com/index/evals-drive-next-chapter-of-ai/ , page times 2026-12-10 and 2026-12-15. lab_guidance, full_text.
- "For every step in that workflow, the team should define what success looks like and what to avoid."
- "Technical teams should not be asked in isolation to judge what best serves customers or the needs of other teams".
- Limit, in the other direction: "some qualities are difficult or impossible to measure."

**O3. OpenAI: pilots pass gates on goals set in advance.**
Source: "From experiments to deployments" whitepaper, https://cdn.openai.com/business-guides-and-resources/from-experiments-to-deployments_whitepaper_11-25.pdf , 2025-11. lab_guidance, full_text (PDF).
- "They use gated checkpoints (typically MVP, Pilot, and Phased Production rollouts) to confirm that builds are useful, performant, and cost-effective before expanding scope."
- "These checkpoints function on pre-defined OKRs, usually on tool adoption and performance."
- "Evals are run at every stage and before each gate."
- "Early metrics can track time saved or pilots launched; later ones should measure reuse, ROI, and speed to deployment."

**O4. OpenAI: "start with evals" is lesson one of its enterprise guide.**
Source: "AI in the Enterprise", https://cdn.openai.com/business-guides-and-resources/ai-in-the-enterprise.pdf , 2025. lab_guidance, full_text (PDF).
- "Start with evals: Use a systematic evaluation process to measure how models perform against your use cases."

**O5. OpenAI developer docs name "it seems to work" as an anti-pattern.**
Source: "Evaluation best practices", https://developers.openai.com/api/docs/guides/evaluation-best-practices , undated living page. lab_guidance, full_text.
- "Vibe-based evals: Using 'it seems like it's working' as an evaluation strategy, or waiting until you ship before implementing any evals."

**O6. OpenAI's internal data agent is guarded by a fixed question set.**
Source: "Inside OpenAI's in-house data agent", corpus/dataagent.txt (openai.com; dated 2026-01-29 on the page; the 2026-11-19 time the fetch recorded belongs to a related post). lab_internal_practice, full_text.
- "Its Evals are built on curated sets of question-answer pairs."
- "Without a tight feedback loop, regressions are inevitable and invisible."

**O7. OpenAI's Codex team reports throughput and checks its knowledge base mechanically.**
Source: "Harness engineering", corpus/harness.txt (openai.com; dated 2026-02-11 on the page; the 2026-11-19 time the fetch recorded belongs to a related post). lab_internal_practice, full_text.
- Only outcome figure: "an average throughput of 3.5 PRs per engineer per day". No quality or accuracy figure is given.
- "Dedicated linters and CI jobs validate that the knowledge base is up to date, cross-linked, and structured correctly."

**O8. OpenAI's own headline adoption metric is usage volume.**
Source: "AI use is accelerating. So is the gap between companies.", corpus/dl_ent2027.txt (openai.com), 2026-12-14. Vendor report, full_text.
- "frontier firms generated 8.1x as many output tokens per active user as typical firms".
- This sits badly with D4 and with OpenAI's own O1. Lab practice is not uniform on this point.

### Anthropic

**A1. Anthropic studied its own engineers by self-report, and says the method overstates.**
Source: "How AI is transforming work at Anthropic", https://www.anthropic.com/research/how-ai-is-transforming-work-at-anthropic , 2025-12-02. lab_internal_practice, full_text.
- Method: survey of 132 engineers and researchers, 53 interviews, internal usage data.
- "Employees self-report using Claude in 60% of their work and achieving a 50% productivity boost".
- Its caveat: "productivity is difficult to precisely measure", citing the METR trial as "showing that experienced developers working with AI on highly familiar codebases overestimated their productivity boost".
- Cross-check it used: a "67% increase in merged pull requests ... per engineer per day".

**A2. Anthropic's economy-wide estimate leaves out checking time.**
Source: "Estimating AI productivity gains", https://www.anthropic.com/research/estimating-productivity-gains , 2025-11-25. Lab research, full_text.
- "we can't account for additional time humans spend on tasks outside of their conversations with Claude, including validating the quality or accuracy of Claude's work."

**A3. Anthropic's wiki experiments used three direct measures.**
Source: "The components of agent memory", corpus/memory.txt (https://www.anthropic.com/research/components-of-agent-memory), 2026-11-06. Lab research, full_text.
- A fixed question set: "We created an evaluation set of 25 questions about this corpus".
- Wiki against search: on one task "the wiki showed no clear gain in performance relative to search".
- Fact survival: "41 of 57 facts survived" before the instructions changed, 57 of 57 after.
- Size: on one task "the wiki grew larger than the documents themselves".

**A4. Anthropic's team case studies give anecdotes, not measurements.**
Source: "How Anthropic teams use Claude Code", corpus/teamsuse.txt, 2025-07-24. lab_internal_practice, full_text.
- Example: "What normally requires an hour of Google searching now takes 10-20 minutes". No method is given.
- A linked post dated 2026-12-08 pairs volume with a quality guard: "reverts fell by about two thirds while we landed more than seven times as many changes" (teaser text only; the post was not opened).

**A5. Claude Code's Team-plan analytics exist, include a leaderboard, and are described as an underestimate.**
Source: https://code.claude.com/docs/en/analytics , undated living page. product_docs, full_text.
- Team and Enterprise: "Usage metrics, contribution metrics with GitHub integration, leaderboard, data export".
- "These metrics are deliberately conservative and represent an underestimate of Claude Code's actual impact."
- "The Leaderboard shows the top 10 users ranked by contribution volume." This is the kind of ranking D4 warns against using as a target.

**A6. Anthropic's evaluation guidance (from the earlier Frontier methods report, not re-opened).**
Source: https://www.anthropic.com/research/building-strong-safety-evaluations , 2026-11-13, as quoted in "/home/user/PersonalAssistant/reports/Frontier methods since February 2026.md". lab_guidance.
- "write down the construct you want to measure before collecting data, validate your grader against human judgment before trusting any number it produces, and report uncertainty".

### Independent and Microsoft research

**M1. Measured and perceived speed can have opposite signs.**
Source: METR randomised trial, arXiv 2507.09089, https://arxiv.org/abs/2507.09089 , 2025-07-12. independent_research, abstract.
- 16 developers, 246 tasks, each task randomly allowed or denied AI.
- "After completing the study, developers estimate that allowing AI reduced completion time by 20%. Surprisingly, we find that allowing AI actually increases completion time by 19%".
- Tools were early-2025 ones (Cursor Pro, Claude 3.5/3.7 Sonnet). It is not evidence about late-2026 agents.

**M2. Pooled evidence is positive and context-dependent.**
Source: meta-analysis, arXiv 2605.04779, https://arxiv.org/abs/2605.04779 , 2026-05-06. independent_research, abstract.
- 23 studies: "a statistically significant, but moderate positive effect of GenAI assistance on developer productivity (g = 0.33, 95% CI: [0.09, 0.58])" (formula marks removed from the quote).
- "productivity gains tend to be larger in controlled experimental settings, while effects are smaller in open-source and enterprise contexts."

**M3. A large randomised field experiment found measured time savings in office work.**
Source: Microsoft Research, "Early Impacts of M365 Copilot", https://www.microsoft.com/en-us/research/publication/early-impacts-of-m365-copilot/ , 2025-04 (MSR-TR-2025-18). Lab research on its own product, abstract.
- "a large, real-world randomized experiment of over 6,000 workers at 56 firms".
- "workers who make use of this technology spent half an hour less reading email each week and completed documents 12% faster."
- It took thousands of workers to detect effects of this size. The author is the vendor.

### Product documentation relevant to cheap collection

**P1. Self-hosted n8n reports a small set of metrics in every edition.**
Source: n8n docs "Track usage with Insights", pages/insights2.md (docs.n8n.io), undated. product_docs, full_text.
- Summary banner (last 7 days), "Self-hosted: All editions": "Total production executions", "Total failed production executions", "Production execution failure rate", "Time saved (when set on at least one or more active workflows)", "Run time average".
- The per-workflow dashboard is "Self-hosted: Business, Enterprise" only.
- "Time saved" is a figure a person types in per workflow. It is an estimate, not a measurement.

**P2. Wiki.js 3 documents an audit log; its metrics page is empty.**
Source: wj/admin_audit.txt and wj/admin_metrics.txt (docs.js.wiki), undated. product_docs, full_text.
- Audit log: "The audit log records all events initiated by a user."
- Metrics page: "Manage the Prometheus metrics endpoint", then "Documentation coming soon".
- I found no documented search log or "searches with no result" report.

## Metrics the sources warn against

| Metric | What the source says | Source |
|---|---|---|
| Token or usage counts as a target | "a dangerous trap"; "incredibly easy to game" | D4 |
| Self-reported speed on its own | Opposite sign to the measured result in one trial; recall and social-desirability bias | M1, D3, A1 |
| "It seems to work" | Named anti-pattern | O5 |
| Lines of code, commit counts | Called "vanity metrics" in D4 | D4 |
| Time-saved estimates that skip checking time | Checking time is not counted | A2, D7 |
| Token price | "does not show whether AI is creating value" | O1 |
| Logs treated as objective | "a common misconception" | D3 |

Two items in the brief did not hold up as stated:
- **Accept rates.** I found no lab source warning against them. D3 suggests adding "acceptance rates of AI suggestions" to an existing metric set.
- **Leaderboards.** DORA warns against them (D4); Anthropic's product ships one (A5); OpenAI ranks firms by tokens per user (O8). The warning is DORA's, not a consensus.

## What three to five volunteers can and cannot show

Can show:
- Whether the setup works at all on the company's network (VPN-only, Google Chat routing).
- Upkeep hours per VM per week, and how many upgrades broke something.
- API cost per person at real use, against the proposal's $15-200 range.
- Whether named jobs get done that the Claude Team seat cannot do. This is the only meaning of "extra value" the pilot can test: Option B against Option A, not against no AI.
- Security events, and time from advisory to patch.

Cannot show:
- A productivity effect. The METR trial used 16 developers and 246 randomised tasks (M1); Microsoft used over 6,000 workers (M3). Five self-selected people reporting how they feel is the design M1 shows to be unreliable.
- Whether the other 35 people would benefit. Volunteers "who want a proactive or Google Chat agent" (proposal) are not typical.
- Long-run upkeep. D6 describes an early dip; a short pilot may sit inside it.

Design options that raise what a small pilot shows, by inference from M1's within-person design (not a lab recommendation for this case): have each volunteer list tasks in advance, alternate weeks or tasks between the Team seat and the self-hosted agent, and log each task's outcome when it happens instead of recalling it at the end.

## Metric set per priority

All thresholds below are for the company to set. Where a number appears it is my suggestion, marked as such, not a figure from a source.

### Priority 0a: Claude Team seats for everyone

| Metric | Why (source) | Cheap collection |
|---|---|---|
| Share of seats active each week, by team | Precondition, not a goal (D4) | Claude admin and analytics pages (A5 confirms Team-plan usage metrics and export for Claude Code; the non-code admin view was not verified) |
| Two or three named workflows per team with a before-and-after measure (time per item or items per week) and an accepted-or-not mark | "cost per accepted outcome" (O1); baseline (D3) | Time five to ten instances by hand before rollout; repeat after eight weeks (my suggestion) |
| For engineering: reverts or failed changes, and review time, next to pull-request volume | Volume needs a quality guard (A4, D5, D6) | GitHub data the team already has |
| Short survey each quarter: is the AI policy clear; does AI reduce time spent seeking information; how much effort to verify | D1, D2 items | A five-question form; report it as perception |
| Starter skills and scheduled tasks reused by more than their author | "later ones should measure reuse" (O3) | Count from the shared skills list |

Do not rank people by usage (D4). In a 40-person company a per-person leaderboard is also a personnel matter; see "What I could not verify".

### Priority 0b: self-hosted agent pilot

| Metric | Why (source) | Cheap collection |
|---|---|---|
| Named tasks completed that the Team seat cannot do, accepted by the volunteer | Defines "extra value"; "define 'good enough' before testing" (O1) | A shared log, one line per task, written at the time |
| Cost per accepted task and total spend per person against the cap | O1; proposal's own open question | Provider billing per API key |
| Admin hours per VM per week; upgrades applied and upgrades that broke | The proposal's "upkeep"; "useful, performant, and cost-effective" (O3) | Timesheet line for whoever runs it |
| Security advisories affecting the pinned version; days to patch; any incident | Proposal's own risk statement | Advisory feed plus the change log |
| Proactive messages acted on against ignored | Inference; no lab source opened for this | Volunteers mark messages for two sample weeks |

### Priority 1: knowledge base

| Metric | Why (source) | Cheap collection |
|---|---|---|
| Fixed question set, 25 to 50 real questions with reference answer and source page, in English and Portuguese, written with non-engineers; include questions whose answer is absent. Score: correct answer with the right page cited | O6, A3, O2; A3 used 24 and 25 questions | A few hours to write; an agent runs it through the wiki's MCP server; repeat each run three times (Frontier methods report) |
| The same set with and without the wiki, and on keyword search alone | A3 compared wiki against search and sometimes found "no clear gain"; this also tests critique 4 | Same script, two more runs |
| Fact survival on migration: sample 50 facts from the repositories being moved and check they are findable afterwards | A3 (41 of 57) | One afternoon per migration |
| Mechanical health: broken links, pages with no owner or review date, pages unchanged beyond a set age | O7 | A CI job on the Git repository |
| Edits per month by people outside engineering; time for a new joiner to make a first edit | The proposal's stated aim is a wiki "readable without GitHub"; "Time to Nth change" (D1) | `git log` on the synced repository; Wiki.js audit log (P2) |
| MCP query success and error rates | D1 | Agent-side logs; Wiki.js-side reporting not verified (P2) |

### Priority 2: n8n automation

| Metric | Why (source) | Cheap collection |
|---|---|---|
| Per workflow before it is built: owner, runs per month, manual minutes per run timed on real instances | "clear ownership, and can be measured" (O1); baseline (D3) | A one-page intake form |
| Production executions and failure rate | P1 | Built-in banner, all self-hosted editions |
| Time from failure to someone noticing | Inference from P1; silent failure is the risk in unattended automation | An error workflow that posts to chat; note the timestamps |
| Maintenance hours per workflow against time saved; retire a workflow when maintenance exceeds saving | O3 "cost-effective"; O1 | Timesheet line; n8n's "time saved" only as the typed-in estimate it is (P1) |
| Days from n8n security advisory to patch | Proposal's own "254 advisories" statement | Change log |

## What to decide before the pilot starts

1. **The decision the pilot informs, and who makes it** (D3: "define what goals and decisions measurement will inform").
2. **What "extra value" means**: a written list, per volunteer, of jobs the Team seat cannot do and the self-hosted agent should (O1, O2).
3. **The pass mark** for continuing, widening or stopping, written before the first VM is built (O1, O3, A6).
4. **The baseline**: two weeks of the same volunteers doing the same jobs with the Team seat only (D3; the two weeks are my suggestion).
5. **Duration and end date.** No source gives a length. D6's early dip argues against a pilot of only a week or two; my suggestion is six to eight weeks.
6. **Spend cap per person and in total**, and what happens when it is hit (O1; the proposal leaves the figure open).
7. **Upkeep budget** in hours per week, and who carries it.
8. **Stop conditions**: a security incident, a cap breach, an unpatched advisory past a set number of days, or upkeep above budget.
9. **How evidence is recorded**: a task log written at the time, not a survey at the end (M1, D3).
10. **What the pilot will not be taken to show**: productivity, or demand among non-volunteers.

## Is "no success metrics" a fair critique?

Yes, with high confidence, in this form: the proposal names no goal, baseline, pass mark or stop condition for any priority, and D3, O1, O2, O3, O4, O5 and A6 all put those first.

It overreaches in two forms:
- "Show the ROI." No source opened here supports demanding a return figure from a 40-person rollout. OpenAI says "some qualities are difficult or impossible to measure" (O2) and DORA says "you shouldn't expect to measure everything" (D3).
- "The labs measure this rigorously themselves." Their public accounts of internal use are mostly throughput and self-report (O7, O8, A1, A4). Only the knowledge and data systems are described as guarded by fixed question sets (O6, A3).

## Evidence against the expected answer

- **The proposal already has the shape guidance asks for.** A small pilot, a decision afterwards, a capped spend and "the software team as the MVP" match O3's gated rollout and D1's "Pilot with a single, high-value data source".
- **For the Team seats, measurement has little decision value.** The seats are already paid for. D3 says to start from the decision a measure informs; no decision hangs on proving the seats' worth, so a light metric set there is defensible.
- **Measured gains in office work exist.** M3 (randomised, over 6,000 workers) and M2 (pooled positive effect) cut against reading M1 as "AI tools slow people down". M1 used early-2025 tools.
- **Labs lead with the metrics DORA warns against.** OpenAI's enterprise report ranks firms by tokens per user (O8); Claude Code analytics has a contribution leaderboard (A5).
- **Self-report is not worthless.** D3 lists it as the right tool for satisfaction and perceived effectiveness, and as the cheapest to run. Anthropic used it on its own staff (A1), with a caveat.
- **Measurement has a cost.** D4 says it is "too early" to spend much energy on "hyper-efficiency and over-optimization". A 40-person company that builds a metrics programme larger than the tools it measures has misread the guidance.

## What I could not verify

- **The DORA 2025 report body, the AI Capabilities Model report and the 2026 ROI report.** The PDF hosts were refused. I read only the dora.dev landing and capability pages and the Google Cloud blog. Specific 2025 report figures are not cited for that reason.
- **METR's 2026-02-24 update.** metr.org was refused. A search summary says the follow-up could not measure reliably because developers avoided or dropped tasks assigned to the no-AI arm, and that METR believes developers are faster with AI in early 2026 than in early 2025. Snippet only; not used as a finding.
- **The METR confidence interval (+2% to +39%).** From a search snippet, not from the abstract.
- **Anthropic Economic Index reports.** Not opened in this session.
- **OpenAI Academy "Measuring impact and ROI"** (baseline before rollout, survey after 60 to 90 days). Search snippet only; host not tried.
- **What the Claude Team admin console reports for non-code use** (active seats, connector use). Only the Claude Code analytics page was opened.
- **Whether Wiki.js 3 logs searches or failed searches.** Its metrics page says "Documentation coming soon".
- **The publication dates of the two OpenAI engineering posts** (O6, O7). Resolved after the final check: the pages print 2026-01-29 and 2026-02-11; the 2026-11-19 time the fetch recorded belongs to a related post.
- **The Anthropic post on code review dated 2026-12-08.** Only the teaser line was read.
- **Any lab guidance on a pilot's length, on sample size for a team of this size, or on evaluating proactive personal agents.** None found.
- **EU employee-monitoring and data-protection rules for per-person usage tracking.** Not researched. Flagged because several cheap metrics above are per person.
