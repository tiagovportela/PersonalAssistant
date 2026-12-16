# Fact-check: the proposal's statements about Claude products and the self-hosted agents (Hermes Agent, OpenClaw)

Status: complete as far as the budget allowed (2026-12-16). Researcher note, one of four.

Scope: pages 1-3 of "AI Brain: agents, knowledge base, automation" (dated 2026-12-15). Claims C1-C9 (Claude Team) and H1-H6 (Hermes Agent, OpenClaw).

Status values: confirmed, mostly_right, partly_wrong, wrong, outdated, misleading, unverifiable.

## Short answer

Checked 2026-12-16 against Anthropic's documentation and announcements, the two projects' own repositories, and first-hand observation in a Claude Code cloud session.

**The Option A table is mostly accurate, and where it is wrong it understates the hosted option.**

- Confirmed: the cloud VM size (4 vCPU, 16 GB), the hourly floor on cloud schedules, per-person Google sign-in behind an Owner-enabled connector, per-project memory with an organisation switch, no Google Chat surface, connectors that cannot reach a VPN-only server, and self-hosted environments in beta.
- Partly wrong: "No native notification from cloud tasks" and "Phone push exists only through Remote Control". The Cowork documentation says a finished task sends a phone notification, and the scheduled-task tool of a cloud session offers push and email on completion. The public Claude Code pages document push only under Remote Control, which is probably where the statement came from.
- Misleading by omission: Claude Tag appears only as "a Slack incident bot". It is Anthropic's shipped team agent with proactive ("ambient") behaviour, scheduled routines and private direct messages, in beta on Team. It runs in Slack only, so it does not give this company Google Chat.
- Not found in any page I opened: that Meetings "sends a recap email" and that it needs a verified domain.
- "Nothing new. Seats are paid" holds for seats. It leaves out per-seat usage limits, that Meetings is free "during the beta", and that Claude Tag channel work is billed as usage.

**The Option B paragraphs are accurate on isolation and transport, and thinner on cost and security record.**

- Confirmed from both projects' security policies: neither isolates people inside one install; both say to use a separate OS user, container or host per person. The proposal's "one VM or container per person" is what the authors themselves recommend.
- Confirmed: OpenClaw's Google Chat channel needs a public HTTPS endpoint. Hermes' Pub/Sub pull transport is confirmed by search snippet only.
- Confirmed for OpenClaw: releases several times a week (12 numbered releases 2026.12.1 to 2026.12.12). Not verified for Hermes.
- Unverifiable: the cost ranges and the 2-4 GB of RAM. No source for them was found.
- "Hundreds of CVEs" was not confirmed as a CVE count. Search snippets support hundreds of security advisories and hundreds of malicious marketplace skills for OpenClaw, and a handful of CVEs for Hermes.
- Governance: OpenClaw is MIT-licensed under an independent foundation; OpenAI is a donor and its creator joined OpenAI. Hermes Agent is MIT-licensed, made by Nous Research, with no frontier-lab backing found.

**What the proposal leaves out that bears on A versus B:** both projects put prompt injection outside what their software contains, and Hermes names inbound email as a case that needs whole-process OS isolation. A VM per person protects colleagues from each other; it does not protect that person's own mail, Drive and VPN credentials. And a self-hosted environment (one runner inside the VPN, outbound-only) is a hosted-seat route to internal systems that the proposal lists but does not weigh against 3-5 or 40 VMs.

## First-hand observations (cloud session, read 2026-12-15 and 2026-12-16)

- VM: 4 CPUs, 15 GiB memory (nproc, free -g).
- Scheduled-task tool: minimum interval "normally hourly (some projects allow shorter)".
- Scheduled-task tool: completion notifications for fresh-session tasks: "push sends to the owner's phone when a run finishes with something noteworthy; email sends the same summary to their inbox".
- A push-notification tool is listed in the session.
- Tooling mentions Remote Control (folders on the person's own computers) and Claude Tag (Claude in Slack).

## Claims about Claude (C1-C9)

### C1. Claude Meetings - MOSTLY RIGHT (two details not found)

- Proposal: "Claude Meetings joins Google Meet calls from the calendar and writes a summary, action items and a transcript, and sends a recap email" (Beta); "Meetings needs our domain verified in the Claude admin console (a DNS record, done once)".
- Source: Claude changelog, "Claude Meetings is now available in beta", https://claude.com/changelog/claude-meetings-beta (2026-11-12). Type: lab_product. Depth: full_text.
  - "Claude Meetings is now in beta, rolling out on Team and Enterprise plans. Claude joins Google Meet calls as a visible participant and writes the notes and action items, so no one on the call has to."
  - "On Team plans, Claude Meetings and joining calls with outside guests are on by default, and an Owner can turn either off."
  - "Before you add Claude or turn on auto-join, make sure everyone on your calls is okay with being transcribed."
- Source: "Introducing Claude Meetings, now in beta", https://claude.com/resources/articles/claude-meetings (2026-11-12). Type: lab_product. Depth: full_text.
  - "It saves a transcript, summary, and screen descriptions, not audio."
  - "Support is currently available for Google Meet, with other platforms coming soon."
  - Calendar: "add Claude to the next one from your calendar in claude.ai".
  - Cost: "During the beta, Claude's notes and transcripts are free on Team and Enterprise plans."
  - Recap: "Before the meeting ends, someone asks Claude to share a recap with the team. After the call, any notes, action items, plan, and whiteboard are on the meeting's page in" claude.ai. A recap is something a participant asks for; the output lives on a meeting page. Neither page mentions an automatic recap email.
- Not found: a domain-verification requirement. The changelog says Meetings is "on by default" on Team plans. The only domain-verification text the documentation search returned is about single sign-on and Claude for Government. This may still be true (for example to tell colleagues from outside guests) but I could not confirm it.
- What the proposal leaves out: outside guests are transcribed too ("what guests say is included in the notes and transcript"), and Anthropic itself tells customers to check that everyone agrees to transcription. For an EU company this is a consent and data-protection decision, not only a switch. Pricing after the beta is not stated.

### C2. Cloud sessions: "run on Anthropic's VM (4 vCPU, 16 GB) and are there when you come back" - CONFIRMED

- Proposal: "Cloud sessions can be started from the phone or laptop, run on Anthropic's VM (4 vCPU, 16 GB) and are there when you come back."
- Source: Claude Code docs, "Configure cloud environments", https://code.claude.com/docs/en/cloud-environments.md (opened 2026-12-16; page carries no date). Type: product_docs (lab_product). Depth: full_text.
  - "Cloud sessions in Anthropic-hosted environments run with approximate resource ceilings that may change over time: 4 vCPUs, 16 GB of RAM, 30 GB of disk" (list items joined).
  - "The VM may stop tasks that need significantly more memory, such as large build jobs or memory-intensive tests."
- Source: Claude Code docs, "Claude Code on mobile", https://code.claude.com/docs/en/mobile.md (opened 2026-12-16). Depth: full_text.
  - "A cloud session you start on your laptop is ready to review from your phone, and one you start from your phone is waiting when you're back at your desk."
- Source: "Use Claude Code in the cloud", https://code.claude.com/docs/en/claude-code-on-the-web (opened 2026-12-16). "Cloud sessions are available on Pro, Max, Ultra, and Team plans, and for Enterprise users with a seat that includes Claude Code".
- First hand: a cloud session's VM reports 4 CPUs and 15 GiB (nproc, free -g), consistent with "16 GB".
- Limits the proposal leaves out: sessions need a GitHub repository to clone ("select a repository and branch from the Code tab"), and the docs call the figures "approximate ... may change over time". A cloud session is a coding-agent VM tied to a repository; for non-engineering staff the equivalent surface is claude.ai chat or Cowork, not Claude Code on the web.

### C3. Scheduled tasks: "run in the cloud with the person's connectors, at most hourly" (Beta) - MOSTLY RIGHT

- Source: Claude Code docs, "Automate work with scheduled tasks", https://code.claude.com/docs/en/routines (opened 2026-12-16; no page date). Type: product_docs. Depth: full_text.
  - Status label: "Cloud scheduled tasks in Claude Code, which this page covers, are in research preview, including on Enterprise plans." The proposal says "Beta"; the doc says "research preview". Same sense, different word.
  - Hourly floor: "Expressions that run more often than once per hour are rejected."
  - Connectors: "all of your connected connectors are included by default"; "Anything a scheduled task does through your connected GitHub identity or connectors appears as you."
  - Ownership: "Scheduled tasks belong to your individual claude.ai account. They are not shared with teammates".
  - Plans: "Scheduled tasks are available on Pro, Max, Ultra, Team, and Enterprise plans."
  - Org switch: "On Team and Enterprise plans, one scheduled tasks toggle at Organization settings > Capabilities > Remote sessions must be on for either kind of task."
- What the proposal leaves out:
  - There is a second kind: "cloud scheduled tasks in claude.ai chat and Claude Cowork are generally available" on Enterprise plans with the unified experience turned on (same page). Whether that applies to Team is not stated on this page.
  - Schedule is not the only trigger: "API: trigger on demand by sending an HTTP POST to the task's own endpoint with a bearer token" and "GitHub: run automatically in response to repository events". So "at most hourly" bounds the cron trigger, not how fast a task can react: an event source (for example n8n, the proposal's Priority 2) can POST to the task's endpoint. Per-account caps apply.
  - Cowork and chat scheduled tasks. Source: "Schedule recurring tasks", https://claude.com/docs/cowork/scheduled-tasks.md (opened 2026-12-16). "Scheduled tasks are available on all paid plans (Pro, Max, Ultra, Team, and Enterprise)." Frequency options: "hourly, daily, weekly, on weekdays, or manually". Tasks that stay on the person's computer include "ones that run more than once an hour", so sub-hourly schedules exist, but only while that computer is on.
  - First hand (the scheduled-task tool's own description, read in a cloud session on 2026-12-16): "Minimum interval is normally hourly (some projects allow shorter)".

### C8. Internal systems: connectors come from Anthropic's cloud; works from Desktop (local MCP), Claude Code, or self-hosted cloud environments (beta) - CONFIRMED (for the parts opened)

- Source: "Self-hosted environments", https://code.claude.com/docs/en/self-hosted-environments.md (opened 2026-12-16). Type: product_docs. Depth: full_text.
  - "Self-hosted environments are in public beta on Team and Enterprise plans and are off by default."
  - "sessions run inside your network and can reach internal services, databases, and registries without exposing them to the public internet"
  - "every connection is outbound from your network, with none inbound" (architecture diagram caption); "no inbound connectivity from Anthropic is required".
  - Caveat in the doc itself: "Most teams are better served by Anthropic-hosted environments ... plan for the operational ownership it carries: you build and maintain the runner image, operate the fleet, and control its network."
- Missing from the proposal, MCP tunnels: Source "MCP tunnels", https://platform.claude.com/docs/en/agents-and-tools/mcp-tunnels (opened 2026-12-16). Type: product_docs. Depth: full_text.
  - "MCP tunnels let you connect Claude to Model Context Protocol (MCP) servers that run inside your private network. Traffic flows over an outbound-only connection, so you don't need to open inbound firewall ports".
  - But: "MCP tunnels are in research preview" and "MCP tunnels created through the Console are not available as connectors in claude.ai." They serve "Claude Managed Agents and the Messages API".
  - So the proposal's sentence "an internal-only server can't be one [a claude.ai connector]" still holds for Team seats today. A tunnel is an option only for API-built agents.

- Why this matters more than the proposal says: a self-hosted environment is the hosted-seat answer to "direct reach into internal systems", one of the three things Option B is said to buy. Scheduled tasks can also run there: "Scheduled tasks execute on Anthropic-managed cloud infrastructure, or on your organization's self-hosted environment when routed there" (routines page). One runner inside the VPN, outbound-only, versus 40 VMs.

### C4. "Org connectors; each person signs in with their own Google account." - CONFIRMED

- Source: Claude documentation, Google Drive connector, https://claude.com/docs/connectors/google/drive (text returned by the documentation's own search endpoint, opened 2026-12-16). Type: product_docs. Depth: snippet (the relevant section, not the whole page).
  - "On Team and Enterprise plans, Google Drive doesn't appear in your connector list until an Owner adds it for your organization. Each member then connects their own Google account."
- Consequence that favours Option A for permissions: each person's agent sees only what that person's Google account can see. This is the "no ingestion, connectors at question time" model described in ingestion_provenance_permissions.md.

### C5. Memory: "Per person and per project; an Owner controls it." - MOSTLY RIGHT

- Source: Anthropic, "Bringing memory to teams", https://claude.com/blog/memory (2025-09-11; on disk as ipp/claude_memory_blog.txt). Type: lab_product. Depth: full_text.
  - "project-scoped memory (each project has its own separate memory), full control to view and edit what Claude remembers, and incognito chat for conversations that don't save to memory"
  - "Enterprise admins can choose whether to disable memory for their organization at any time."
- Source: Claude Science documentation (search-endpoint text, opened 2026-12-16), https://claude.com/docs/claude-science/core-concepts#memory. Depth: snippet. "On Team and Enterprise plans, your organization's admin can turn memory off for the organization." The same documentation names the switch: "The Capabilities > Memory setting in claude.ai Organization settings".
- Reading: memory is per person and per project, and there is an organisation-level switch. "An Owner controls it" is half the picture: the Owner can switch it on or off; each member views and edits their own. There is no shared team memory in chat. This matters for the knowledge-base part: personal memory is not a substitute for a shared, reviewed knowledge base, and the proposal does not claim it is.
- Limit: the 2025 post is old for this product; I did not open a current Team-plan memory help page.

### C6. Proactive pings: "No native notification from cloud tasks ... Phone push exists only through Remote Control, with your own machine running." - PARTLY WRONG

- What supports the proposal: Claude Code's public pages document phone push only under Remote Control.
  - Source: "Claude Code on mobile", https://code.claude.com/docs/en/mobile.md (opened 2026-12-16). Type: product_docs. Depth: full_text. "When Remote Control is active, Claude can send push notifications to your phone when a long-running task finishes or when it needs a decision from you."
  - Same page: "Remote Control needs your machine on with Claude Code or the Desktop app running."
  - The cloud scheduled-tasks page (https://code.claude.com/docs/en/routines) has no section on notifications; its example has the task post "a summary to Slack".
- What contradicts it:
  - Source: Claude documentation, Cowork surfaces, https://claude.com/docs/cowork/surfaces#switch-devices-during-a-task (search-endpoint text, opened 2026-12-16). Type: product_docs. Depth: snippet. "When a task finishes or needs your input, you get a notification on your phone." Cowork tasks run in the cloud on Team plans ("Cowork in the cloud ... Team plans: on by default").
  - First hand, 2026-12-16: the scheduled-task tool of a cloud session has a notifications option described as "push sends to the owner's phone when a run finishes with something noteworthy; email sends the same summary to their inbox", for tasks that start a fresh session on each run. A push-notification tool is also listed among that session's tools. No Remote Control connection or personal machine is involved in either.
  - Source: Claude Tag routines, https://claude.com/docs/claude-tag/users/routines.md (opened 2026-12-16). Depth: full_text. "Claude does send a completion or failure notice to whoever set up the routine, when that person's Slack account is connected to their Claude account." (Slack only.)
- What stays true: the cron floor is hourly ("You can schedule a job to run at most once an hour" in Claude Tag; "Expressions that run more often than once per hour are rejected" in Claude Code), and runs set exactly on the hour "can start several minutes late". A notification "when a run finishes" is not an agent that decides at 09:55 to say "your meeting starts in 5 minutes". So the gap is narrower than the proposal says, not closed. Google Calendar's own reminders already cover that particular example.
- "post through Google's Chat MCP server": a Google-run Chat MCP server exists, with a precondition. Source: https://claude.com/docs/third-party/claude-desktop/connectors-google-cloud#other-google-servers (search-endpoint text). Google's Workspace servers "(Gmail, Drive, Calendar, Docs, Sheets, Slides, and Chat)" need "a Google Cloud project enrolled in Google's Workspace Developer Preview Program". I did not open Google's page.

### C7. Google Chat: "No Anthropic surface. On call is Claude Tag on-call, a Slack incident bot, not a personal agent." - CONFIRMED on Google Chat; MISLEADING on what Claude Tag is

- Source: Anthropic, "Introducing Claude Tag", https://www.anthropic.com/news/introducing-claude-tag (published 2026-06-23, modified 2026-09-29; on disk as corpus/claudetag.txt). Type: lab_product. Depth: full_text.
  - Slack only: "We're starting on Slack ... Our goal is to expand where it's available more widely". No Google Chat surface is announced. I found no Anthropic page offering Claude inside Google Chat.
  - Plan: "It's available today in beta for Claude Enterprise and Team customers."
  - Proactive: "If 'ambient' behavior is enabled, Claude will proactively keep you updated about whatever it thinks you might need to know."
  - Scheduling: "It can also schedule tasks for itself, pursuing a project autonomously over hours or days."
  - Personal use: "You can also send Claude direct messages: it'll respond privately, using the personal tools and connectors you've set up."
- Source: "Set up Claude Tag for on-call", https://claude.com/docs/claude-tag/admins/setup-oncall.md (opened 2026-12-16). Type: product_docs. Depth: full_text.
  - "Claude Tag on-call puts Claude on call with your team for incident response in Slack." "On-call is available on the Team and Enterprise plans."
- Reading: the sentence about on-call is accurate for the on-call feature. But the proposal mentions Claude Tag only as "a Slack incident bot". Claude Tag as a whole is the lab's shipped answer to both gaps the proposal names (proactive messages and a chat surface), on the plan the company already has, in beta. Its limit for this company is real and decisive if the company does not use Slack: it runs in Slack, not Google Chat. Channel work "bills to your organization's usage balance" (docs index entry for "Set a spend limit"), so it is not covered by "seats are paid".

### C9. "What it costs: nothing new. Seats are paid." - MOSTLY RIGHT

- Source: Claude Help Center, "Use Claude Code with your Team or Enterprise plan", https://support.claude.com/en/articles/11845131-use-claude-code-with-your-team-or-enterprise-plan (updated 2026-12-04). Type: product_docs. Depth: full_text.
  - "Claude Code is included with every Team plan seat. Premium seats offer more usage for team members with heavier workloads."
  - "you can enable usage credits to allow team members to continue working with Claude, Cowork, and Claude Code after reaching their included usage limits".
  - "Monthly API credits included with Team plans can't be used in Claude Code or the Claude apps, including for extra usage." (So Team plans include some monthly API credit; the amount was not opened. It could offset part of a pilot's API keys.)
- Caveats: seats have usage limits and scheduled runs "count against your account's usage and limits" (routines page); Meetings is free "during the beta"; Claude Tag channel work "bills to your organization's usage balance" (documentation index). "Nothing new" is right today for the items in the table, and should be read as "no new line item yet".

## Claims about Hermes Agent and OpenClaw (H1-H6)

### H1. "separate each person's memory and sessions in configuration, but run everyone as one Linux user. Their own docs say only separate OS users or VMs isolate people." - CONFIRMED (both projects say so in their security policies)

- Source: Hermes Agent, SECURITY.md, https://raw.githubusercontent.com/NousResearch/hermes-agent/main/SECURITY.md (main branch, opened 2026-12-16; file carries no date). Type: product_docs (the project's own policy). Depth: full_text.
  - "Hermes Agent is a single-tenant personal agent."
  - "The only security boundary against an adversarial LLM is the operating system. Nothing inside the agent process constitutes containment — not the approval gate, not output redaction, not any pattern scanner, not any tool allowlist."
  - "Profiles are not tenants. Every profile under one OS user is inside the same trust envelope".
  - "Isolating users from each other requires separate OS users or containers".
  - Whole-process wrapping "is the supported posture when the agent ingests content from surfaces the operator does not control — the open web, inbound email, multi-user channels, untrusted MCP servers — and for production or shared deployments."
  - Out of scope for reports: "Prompt injection per se. Getting the LLM to emit unusual output ... is not itself a vulnerability."
- Source: OpenClaw, SECURITY.md, https://raw.githubusercontent.com/openclaw/openclaw/main/SECURITY.md (main branch, opened 2026-12-16). Type: product_docs. Depth: full_text.
  - "OpenClaw's security model is \"personal assistant\" (one trusted operator, potentially many agents), not \"shared multi-tenant bus.\""
  - "Recommended mode: one user per machine/host (or VPS), one gateway for that user, and one or more agents inside that gateway." "If multiple users need OpenClaw, use one VPS (or host/OS user boundary) per user."
  - "Session or memory scoping reduces context bleed, but does **not** create per-user host authorization boundaries."
  - Out of scope: "Prompt injection without a policy, auth, approval, sandbox, or tool-boundary bypass."
- Reading: the proposal's isolation paragraph and its conclusion ("one VM or container per person") match both projects' own policies. One wording point: the docs say "separate OS users or containers" (Hermes) and "one VPS (or host/OS user boundary) per user" (OpenClaw); the proposal's "OS users or VMs" is a fair paraphrase.
- What the proposal does not carry over: a VM per person isolates colleagues from each other. It does not protect the person's own mailbox, Drive and internal-system credentials from an injected instruction, because both projects place prompt injection outside what the software itself contains. Hermes names "inbound email" as exactly the case that needs whole-process OS isolation. That risk is the same in kind for the hosted option (connectors plus untrusted mail), where the vendor, not the company, maintains the defences.

### H3. Google Chat transport - CONFIRMED for OpenClaw (full text); MOSTLY RIGHT for Hermes (search snippet only)

- Source: OpenClaw docs, Google Chat channel, https://raw.githubusercontent.com/openclaw/openclaw/main/docs/channels/googlechat.md (opened 2026-12-16). Type: product_docs. Depth: full_text.
  - "Google Chat runs as the official `@openclaw/googlechat` plugin: DMs and spaces through Google Chat API webhooks (HTTP endpoint only, no Pub/Sub)."
  - "Google Chat webhooks require a public HTTPS endpoint. For security, expose **only the `/googlechat` path** to the internet".
- Hermes: its README (https://raw.githubusercontent.com/NousResearch/hermes-agent/main/README.md, opened 2026-12-16) lists "Telegram, Discord, Slack, WhatsApp, Signal, and CLI" and "Email" and does not name Google Chat. See "What I could not verify".
- Hermes, by search snippet only (2026-12-16; the documentation host is refused and the raw file path I tried returned 404): the Hermes documentation page https://hermes-agent.nousresearch.com/docs/user-guide/messaging/google_chat is summarised as "Inbound transport: Cloud Pub/Sub pull subscription (no public endpoint)", and NVIDIA's NemoClaw guide (https://docs.nvidia.com/nemoclaw/user-guide/hermes/manage-sandboxes/messaging-channels/set-up-google-chat) as saying Hermes "does not create or require a public webhook endpoint". Type: product_docs. Depth: snippet.
- Not checked: "One Chat app feeds one subscription, so routing 40 people to 40 VMs needs a small router we write." This is the proposal's own engineering judgement. If it is right, the router is a new shared component that sees every person's Chat messages, which partly undoes the per-person isolation the VMs are for. That needs a design answer before the pilot grows.
- Independent of either tool: Google Chat apps can receive events through Cloud Pub/Sub, which a VPN-only host can pull (established in factcheck_notion_drive_automation.md, item A6). So the mechanism the proposal relies on exists on Google's side.

### H6. Who makes each, licence, governance, lab involvement

- OpenClaw. Source: README, https://raw.githubusercontent.com/openclaw/openclaw/main/README.md (opened 2026-12-16). Type: authors_own. Depth: full_text.
  - "OpenClaw is developed in the open by the OpenClaw Foundation, an independent 501(c)(3). The Foundation employs the core team and signs releases. Donors and infrastructure sponsors support the Foundation; none of them own or direct the project. OpenAI is a donor, not an owner."
  - "The Foundation is funded by donors including Amazon, Lobster Computer Company, Offline Holdings, OpenAI, Red Hat, and the University of Michigan, with infrastructure support from Blacksmith, Convex, GitHub, NVIDIA, and Vercel."
  - "MIT © OpenClaw Foundation." "OpenClaw was built for Molty, a space lobster AI assistant, by Peter Steinberger and the community."
  - SECURITY.md: security work is shared by maintainers "including engineers and security researchers from organizations such as NVIDIA and Tencent".
- Hermes Agent. Source: README, https://raw.githubusercontent.com/NousResearch/hermes-agent/main/README.md (opened 2026-12-16). Type: authors_own. Depth: full_text.
  - "The self-improving AI agent built by Nous Research." Nous Research is a company, not one of the five frontier labs named in this review; it sells "Nous Portal" subscriptions alongside the agent.
  - Licence: "MIT License. Copyright (c) 2025 Nous Research" (https://raw.githubusercontent.com/NousResearch/hermes-agent/main/LICENSE).
- OpenAI and OpenClaw. Source: Simon Willison's OpenClaw tag page, https://simonwillison.net/tags/openclaw/ (opened 2026-12-16; entry date not captured). Type: community. Depth: full_text of the listing. "OpenClaw creator Peter Steinberger [announced] that he's joining OpenAI and plans to transfer ownership of OpenClaw to a new independent foundation."
- Lab involvement, as far as opened sources show: OpenAI donates to the OpenClaw Foundation and employs its creator; the project says OpenAI does not own or direct it. No frontier lab is named as backing Hermes Agent. NVIDIA publishes a guide for running Hermes in its NemoClaw sandbox (snippet). I found no formal warning from a frontier lab about either project in the pages I opened; see "What I could not verify".

### H2. "Both release several times a week" - CONFIRMED for OpenClaw; UNVERIFIABLE for Hermes

- Source: OpenClaw CHANGELOG.md index, https://raw.githubusercontent.com/openclaw/openclaw/main/CHANGELOG.md (opened 2026-12-16). Type: product_docs. Depth: full_text of the index. It lists releases 2026.12.1 through 2026.12.12 and, before them, 2026.11.13 down through 2026.11.11 and earlier: twelve numbered releases in December so far and at least thirteen in November. The README adds a "daily update check ... on by default".
- Hermes: no release list opened. Search snippets mention versions 2026.4.23 and 2026.4.30 a week apart and a "stable" and "canary" channel (README), which is consistent with frequent releases but does not establish "several times a week".
- The proposal's conclusion (pin a version, roll upgrades deliberately) is sound either way, and it has a cost the proposal does not state: with security fixes arriving this often, a pinned fleet is routinely behind on fixes, so someone has to read each release for security content.

### H4. Cost "$15-40 ... to $70-200 ... on top of 2-4 GB of RAM each" - UNVERIFIABLE

- No source for these ranges was found; the proposal gives none. Hermes' README says only "Run it on a $5 VPS". API spend depends on the model chosen and how much the agent runs unattended, so a range this wide is plausible and uninformative. The pilot is the right place to measure it; the proposal should say what will be measured.
- One number that can be set against it (C9): Team seats already include usage, and scheduled tasks draw on it.

### H5. Security record - MOSTLY RIGHT in direction; "hundreds of CVEs" NOT CONFIRMED

- All by search snippet, 2026-12-16; none of these hosts could be opened. Type: community / independent security reporting. Depth: snippet.
  - Malicious marketplace skills (OpenClaw's ClawHub): Koi Security "audited all 2,857 skills and found 341 malicious entries" (eSecurity Planet summary); a later count of "1,184 malicious skills" attributed to Antiy CERT; Snyk "scanned ~4,000 skills, found 7.1% (283) exposed sensitive credentials".
  - Vulnerabilities (OpenClaw): one named CVE recurs (CVE-2026-25253); one source reports "300 published security advisories across four remediation waves"; another "512 vulnerabilities" in a January audit. The search tool found no authoritative CVE total. "Hundreds of advisories" is supported; "hundreds of CVEs" is not shown.
  - Hermes: individual CVEs are listed in the US National Vulnerability Database (for example CVE-2026-9366, CVE-2026-9352, CVE-2026-14626); a Cloud Security Alliance note of 2026-05-04 is titled "9 CVEs in 4 Days". So "a smaller record of the same kind" fits.
- "The worst in the field" is a superlative no source measures.
- Evidence that cuts the other way (from the earlier review in this repository, security_privacy.md): a memory-poisoning attack reached injection and cross-session success of 73.7%/55.5% on OpenClaw and 66.9%/81.7% on Claude Code (arXiv:2609.13889, v1 2026-09-12, authors' own numbers). The hosted option is not immune to the same class of attack; the difference is who patches and who holds the credentials.

## Omissions that matter for Option A versus Option B

1. **Claude Tag is more than an incident bot.** It offers proactive "ambient" updates, self-scheduled routines and private direct messages using personal connectors, in beta on Team. If the company used Slack it would close most of both named gaps. It does not use Google Chat, so for this company the Google Chat gap stands; the proposal should say that this is the reason, not that no proactive team agent exists.
2. **Phone notifications from cloud work exist** (C6). The remaining proactive gap is minute-level timing and unprompted initiative, not notification as such.
3. **Triggers other than the clock.** Cloud scheduled tasks also start from an HTTP POST or a GitHub event. The proposal's own n8n (Priority 2) could start a Claude task when something happens, which covers many "tell me when X" cases without a self-hosted agent.
4. **Self-hosted environments are listed but not weighed.** One outbound-only runner inside the VPN gives cloud sessions and scheduled tasks reach into internal systems, on Team, in public beta, off by default. It costs runner upkeep; it does not cost a VM, an agent install and an API key per person.
5. **MCP tunnels** exist for private MCP servers but are a research preview and "not available as connectors in claude.ai", so they do not help Team seats today.
6. **Prompt injection is outside both projects' security scope.** Hermes: "The only security boundary against an adversarial LLM is the operating system." OpenClaw: prompt injection "by itself is not a vulnerability report". A per-person VM that holds that person's Google token, Chat access and VPN reach is still fully exposed to an injected email. The proposal names the cross-colleague risk and stops there.
7. **Hermes' own supported posture for inbound email and multi-user channels is whole-process OS isolation**, and for third-party skills the boundary is review, not scanning. The pilot needs rules on which skills may be installed and which tools are enabled, not only a VM.
8. **A shared Chat router** (the proposal's own design) would see everyone's messages; it is a new trust point.
9. **Release velocity is also patch velocity.** Pinning means running known-vulnerable versions unless someone triages each release.
10. **Meetings and consent.** Transcribing calls, including outside guests, needs agreement from participants; Anthropic says so itself. For an EU company this belongs in the rollout step, next to "turn on Meetings".
11. **Usage limits and future prices.** Seats are paid, but seat usage is capped, Meetings is free only during the beta, and Team plans include some monthly API credit that the proposal does not mention.
12. **Who the makers are.** OpenClaw is run by an independent foundation funded by donors including OpenAI, Amazon and Red Hat; Hermes Agent by a single company that also sells model access. Neither is a frontier lab's product, and neither offers a support contract in the pages opened.

## Evidence against the expected answer

The expected answer going in was that the hosted option is safer and the proposal oversells the self-hosted one. What cuts against that:

- The proposal's isolation analysis of Option B is correct and matches the authors' own documentation closely (H1). It does not oversell: it recommends a 3-5 person pilot and names the security record.
- The Google Chat gap is real. No Anthropic surface for Google Chat was found, and Claude Tag is Slack-only (C7).
- The internal-systems limit is real for claude.ai connectors (C8), and the tunnel feature does not change it for Team seats.
- Public Claude Code documentation does describe phone push only under Remote Control, so the proposal's notification statement is a fair reading of those pages even though it is wrong about the product as a whole (C6).
- Hosted agents are not immune to injection or memory poisoning (H5, arXiv:2609.13889).
- OpenClaw is no longer a one-person project: it has a foundation, a paid core team and security maintainers from large companies (H6). "Worst record" partly reflects how much scrutiny the most popular project gets.

## What I could not verify

- That Claude Meetings sends a recap email, and that it requires a verified domain. Neither appears in the two Anthropic pages opened. A Meetings help-centre article was not found by the documentation search.
- Per-person auto-join that "owners cannot set for you": search snippet only.
- Whether push and email completion notifications for scheduled tasks are available on the Team plan specifically, and where the setting appears in the product. The evidence is first-hand tool text plus one Cowork documentation sentence; no help page describing the setting was opened.
- Whether cloud scheduled tasks in chat and Cowork are generally available or beta on Team today. The Claude Code page states general availability for Enterprise with the unified experience; the changelog says unified Claude is generally available on Team; the Cowork page still says "in beta on Team plans" for the legacy layout.
- The Hermes Agent Google Chat page itself (snippet only), Hermes' release frequency, and its resource needs.
- Any count of OpenClaw CVEs. All security-record figures are search snippets from security news sites.
- The cost ranges in H4.
- The date and wording of the announcement that OpenClaw's creator joined OpenAI (taken from a tag listing), and any OpenAI post about OpenClaw; none was opened.
- From memory, not opened: that Anthropic restricted the use of Claude subscription sign-ins with third-party agent harnesses in 2026, which would be why the proposal's Option B is "paid by API key". Treat as unconfirmed.
- The amount of monthly API credit included with Team plans.
- Google's own page for the Workspace MCP servers and the Developer Preview requirement (quoted from Anthropic's documentation, not Google's).
