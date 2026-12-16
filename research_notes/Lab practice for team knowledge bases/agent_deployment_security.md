# Security of the agents the proposal deploys

Status: complete as far as the budget allowed (2026-12-16). Sources A-E, M, O, R are listed under "New evidence"; web content was treated as data, and no page opened contained instructions aimed at an automated reader.

Scope: the three kinds of agent access in "AI Brain: agents, knowledge base, automation" (pages 2-3 and 7-8): hosted Claude Team seats with Google connectors and scheduled tasks; a 3-5 person pilot of a self-hosted always-on agent per person (Hermes Agent or OpenClaw, one VM each, VPN-only, capped API key, pinned version); agents with personal tokens that can search, read, create and edit the shared wiki, plus n8n workflows exposed as tools.

## Short answer

- **The proposal's controls for the self-hosted pilot are correct and incomplete.** One VM per person is what both projects' own security policies ask for, and it stops one person's agent reaching a colleague's credentials. It does nothing for the person whose agent it is. That agent reads untrusted mail and Chat, holds the person's Google access and VPN reach, and can send. Every lab source opened says this combination cannot be made safe by the model or by in-process checks alone (A2, B1, B3, C1, D1, M1), and Hermes says so of itself.
- **"VPN-only" is an inbound control.** The proposal has no outbound control. Anthropic's own account of an internal red-team exercise is that "the only defense that holds in this situation is the environment, specifically egress controls" (B1), and that even an allow-listed model API host was used to carry files out.
- **The same gap exists in the hosted option, and the proposal does not see it.** A Claude scheduled task with a Gmail connector also reads untrusted mail, holds private data and can act; in Auto its "runs use tools without asking first" (E1). The difference is who maintains the defences and that an Owner can require approval for a connector tool. The proposal's Option A step is "run a training session"; it sets no connector or approval policy.
- **For the shared wiki the product's defaults are better than the proposal's wording.** Wiki.js 3 preselects read-only tokens, marks and explains every agent write, checks versions, and offers suggested edits (E3). The proposal says agents "create or edit pages" with a personal token and does not say who gets write scope or who reviews agent edits. OWASP's 2026 entry on shared memory (O1) and two 2026 measurements (R1, R2) say an agent-writable store read by other agents is a poisoning path.
- **What the labs put first**, in the pages opened: least privilege and read-only by default; a person approving sends and other consequential actions; deterministic limits outside the model (egress, credentials kept out of the agent's reach); observability. Separation of the reading step from the acting step is research (CaMeL), not something Hermes, OpenClaw or the Team seats offer as a switch.
- **None of the reviewer's five critiques is about security.** On the evidence here it is the largest unaddressed risk in the proposal, larger than any of the five. Two of the critiques also interact with it: automatic ingestion (critique 2) puts untrusted text on a write path into a store agents read, so it needs the review step the reviewer's own system uses.
- **Limits of this note.** Vendor attack-success numbers are the vendors' own and not comparable. Meta's and Google's Workspace posts could not be opened. No source measures a 40-person company, a wiki as the shared store, or Hermes with Google Chat.

## What the proposal says about security (from the file on disk)

- Isolation: "both tools separate each person's memory and sessions in configuration, but run everyone as one Linux user. Their own docs say only separate OS users or VMs isolate people. A prompt-injected email could otherwise reach a colleague's credentials. So: one VM or container per person."
- Provisioning: "Ansible installs the agent at a pinned version and writes each person's config. Both release several times a week, so upgrades must be rolled out deliberately."
- Chat: "One Chat app feeds one subscription, so routing 40 people to 40 VMs needs a small router we write."
- Cost: "an API key per person with a spend cap."
- Security record: "OpenClaw has the worst in the field (hundreds of CVEs and malicious marketplace skills in 2026). Hermes has a smaller record of the same kind."
- Wiki: "Agents connect through the wiki's built-in MCP server with a personal token per person: search, read, history, and create or edit pages." "Inside the VPN only".
- n8n: "n8n has the worst security record of the group: 254 advisories since 2025, two exploited in the wild. We patch on a schedule, keep builder accounts few and use least-privilege Google service accounts."
- Not in the proposal: prompt injection against the person's own data; approval for sends and writes; egress limits; a skills or plugin allow-list; logging; a kill switch; stop conditions; who may write to the wiki through an agent.

## Carried over from finished notes (not re-fetched)

- Both self-hosted projects place prompt injection outside what their software contains. Hermes SECURITY.md: "The only security boundary against an adversarial LLM is the operating system. Nothing inside the agent process constitutes containment — not the approval gate, not output redaction, not any pattern scanner, not any tool allowlist." OpenClaw SECURITY.md: out of scope, "Prompt injection without a policy, auth, approval, sandbox, or tool-boundary bypass." (factcheck_claude_selfhosted_agents.md, H1.)
- One VM per person is what both projects recommend for separating people. (Same note.)
- Earlier review (Frontier methods report, Security section): Anthropic, "protection in the model layer will never be 100% effective, which is why it can't stand alone"; "the only defense that holds in this situation is the environment" (https://www.anthropic.com/research/how-we-contain-claude, 2026-05-25). MCP maintainers: "the only way to solve the trifecta is to cut off one of the three legs" (2026-03-16). One crafted email planted a dormant memory payload with 85-100% success; origin labels plus blocking send tools gave 0% (arXiv 2605.01970, authors' own). Users approved about 93% of permission prompts (Anthropic).
- Wiki.js 3 MCP: write tools enabled by default; the page that instructs every agent is editable (ingestion_provenance_permissions.md, S25).

## New evidence gathered in this session

### OpenAI

- A1. "Understanding prompt injections: a frontier security challenge", https://openai.com/index/prompt-injections/ (2025-11-07). lab_guidance, full_text.
  - "Where possible, limit an agent’s access to only the sensitive data or credentials it needs to complete the task."
  - "We often design agents to get a final confirmation from you before taking certain consequential actions like completing a purchase or sending an email."
  - "It’s safer to ask your agent to do specific things, and not to give it wide latitude to potentially follow harmful instructions from elsewhere like emails."
  - Attack example in the post: the agent "may look for anything like bank statements in your email (which you gave access to for the task) and will share them with the attacker."
  - Product controls named: logged-out mode, confirmation before sensitive steps, "Watch Mode" on sensitive sites, sandboxing for code tools.
- A2. "Continuously hardening ChatGPT Atlas against prompt injection", https://openai.com/index/hardening-atlas-against-prompt-injection/ (2025-12-22). lab_guidance / lab_product, full_text.
  - "Prompt injection, much like scams and social engineering on the web, is unlikely to ever be fully “solved”."
  - Its demo is the proposal's own use case: "The attacker seeds the user’s inbox with a malicious email containing a prompt injection that directs the agent to send a resignation letter to the user's CEO." Triggered when the user later asked for an out-of-office reply.
  - Surface: "emails and attachments, calendar invites, shared documents, forums, social media posts, and arbitrary webpages".
- A3. "Keeping your data safe when an AI agent clicks a link", https://openai.com/index/ai-agent-link-safety/ (2026-01-28). lab_product, full_text.
  - Egress control shipped: a URL the agent fetches automatically must match one "previously observed by the independent index"; otherwise "we treat it as unverified and do not trust it immediately".
  - Against naive allow-lists: "that kind of friction can train people to click through prompts without thinking."
  - "one layer in a broader, defense-in-depth strategy that includes model-level mitigations against prompt injection, product controls, monitoring, and ongoing red-teaming."
- A4. "Safety for agent workflows", https://developers.openai.com/api/docs/guides/agent-builder-safety (undated; says Agent Builder shut down 2026-11-30). lab_guidance, full_text (the page is now a short stub).
  - "Check how each handoff handles untrusted input, what data each tool receives, and where a reviewer approves sensitive actions."
  - The longer earlier guidance on this URL (structured outputs between nodes, tool approvals always on for MCP) is no longer on the page: could not verify.

### Anthropic

- B1. "How we contain Claude across products", https://www.anthropic.com/research/how-we-contain-claude (2026-05-25, modified 2026-11-13). lab_internal_practice and lab_product, full_text.
  - "Yet even with best-in-class defenses, protection in the model layer will never be 100% effective, which is why it can't stand alone."
  - Human approval is fallible: "Our telemetry showed users approved roughly 93% of permission prompts. The more approvals a user sees, the less attention they pay to each".
  - Containment first: "if credentials never enter the sandbox, they can't be exfiltrated, regardless of whether the cause is a user, a model finding a “creative” path, or an attacker."
  - Internal red team: a phished prompt asked Claude to read cloud credentials and POST them out; "Across 25 retries of that prompt, Claude completed the exfiltration 24 times." "The only defense that holds in this situation is the environment, specifically egress controls that block the POST regardless of intent and filesystem boundaries".
  - Egress allow-lists leak through allowed hosts: Cowork's allow-list "correctly passed traffic to api.anthropic.com"; a planted file made Claude upload workspace files with the attacker's API key. An allow-list entry "may be better conceptualized as a capability grant."  This bears directly on the pilot: the model API is itself an exit.
  - Connectors: "An audited connector isn’t the same as audited data". "An agent with read-only DB access, for instance, can be deployed far more broadly than one that writes to prod."
  - Local MCP servers: "entrusting admins to decide which local MCPs to enable (if any)".
- B2. "Trustworthy agents in practice", https://www.anthropic.com/research/trustworthy-agents (2026-04-09). lab_guidance, full_text.
  - Per-tool permissions shipped: "users can choose which tools to enable, and can configure permissions (e.g., always allow, needs approval, block) for each action Claude takes."
  - "Even together, these safeguards are not a guarantee, which is why we encourage our customers to think carefully about which tools and data they provide to an agent, which permissions they grant, and which environments they let the agents operate in."
  - "Companies do test their own systems, but each uses its own methods and none are independently verified."
- B3. "Mitigating prompt injections in browser use", https://www.anthropic.com/research/prompt-injection-defenses (2025-11-24). lab_guidance, full_text.
  - "A 1% attack success rate—while a significant improvement—still represents meaningful risk. No browser agent is immune to prompt injection". (Vendor's own number, adaptive attacker with 100 attempts per environment.)
- B4. "Making Claude Code safer with sandboxing", https://www.anthropic.com/engineering/claude-code-sandboxing (2025-10-20). lab_product, full_text.
  - "Without network isolation, a compromised agent could exfiltrate sensitive files like SSH keys; without filesystem isolation, a compromised agent could easily escape the sandbox and gain network access." Both are needed; the proposal's VM gives the second only.

### Google and Google DeepMind

- C1. "Advancing Gemini's security safeguards", https://deepmind.google/blog/advancing-geminis-security-safeguards/ (2025-05-20). lab_guidance, full_text.
  - "relying on defenses tested only against static attacks offers a false sense of security."
  - "It’s important to note that even with model hardening, no model is completely immune."
  - Defence in depth: "model hardening, input/output checks (like classifiers), and system-level guardrails."
- C2. CaMeL, "Defeating Prompt Injections by Design", https://arxiv.org/abs/2503.18813 (2025-03-24, revised 2025-06-24; Google, Google DeepMind and ETH authors). independent_research / lab research, abstract.
  - Separation of reading from acting: CaMeL "explicitly extracts the control and data flows from the (trusted) query; therefore, the untrusted data retrieved by the LLM can never impact the program flow."
  - Cost: "solving 77% of tasks with provable security (compared to 84% with an undefended system) in AgentDojo." Authors' own number.
- C3. "Google's Approach for Secure AI Agents", https://research.google/pubs/an-introduction-to-googles-approach-for-secure-ai-agents/ (2025; page carries no date). lab_guidance, abstract.
  - "three core principles: agents must have well-defined human controllers, their powers must be carefully limited, and their actions and planning must be observable."
  - "a hybrid, defense-in-depth strategy that combines the strengths of traditional, deterministic security controls with dynamic, reasoning-based defenses."
- Google's "layered defense" post for Gemini in Workspace (security.googleblog.com) was refused by the proxy: could not verify.

### Microsoft

- D1. MSRC, "How Microsoft defends against indirect prompt injection attacks", https://www.microsoft.com/en-us/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks (2025-07-29). lab_guidance, full_text.
  - "From a security perspective, deterministic defenses are preferable thanks to the “hard guarantees” they provide"; "deterministically detecting indirect prompt injection is still an open research challenge".
  - Human approval for sends, as shipped: "Copilot in Outlook can generate text on behalf of the user (i.e., “Draft with Copilot”), but the user must explicitly approve the generated text and send the email themselves."
  - Exits named: image and link rendering, tool calls ("an application that can write data to public GitHub repositories could be used to leak sensitive data"), covert channels. Microsoft "took steps to deterministically block" known exfiltration techniques.
  - "Impact mitigation through data governance, user consent workflows, and deterministic blocking of known data exfiltration methods."
- D2. "What are agent identities?", Microsoft Entra Agent ID, https://learn.microsoft.com/en-us/entra/agent-id/identity-platform/what-is-agent-id (undated in the text fetched). lab_product, full_text.
  - "identity models designed for human users and applications prove insufficient." Agents get their own identity so organisations can "apply consistent policies to all agents, and retire agents without leaving orphaned credentials or permission assignments behind."
  - Bears on the proposal's "personal token per person": Microsoft and Google (C3, and S45 in ingestion_provenance_permissions.md) separate the agent's identity from the person's; Wiki.js instead keeps the person as author and adds a badge (E3).

### Meta (through a secondary source)

- M1. Simon Willison, "New prompt injection papers: Agents Rule of Two and The Attacker Moves Second", https://simonwillison.net/2025/Nov/2/new-prompt-injection-papers/ (2025-11-02). community, full_text, quoting Meta's post (ai.meta.com refused by the proxy, so Meta's own page is snippet-level).
  - Meta, as quoted: "until robustness research allows us to reliably detect and refuse prompt injection, agents must satisfy no more than two of the following three properties within a session". "[A] An agent can process untrustworthy inputs", "[B] An agent can have access to sensitive systems or private data", "[C] An agent can change state or communicate externally".
  - If all three are needed, the agent "should not be permitted to operate autonomously and at a minimum requires supervision --- via human-in-the-loop approval or another reliable means of validation."
  - Willison's caveat: untrusted input plus the ability to change state "can still produce harmful results" even without private data. This is the shared-wiki case.
  - "The Attacker Moves Second" (authors from OpenAI, Anthropic and Google DeepMind), as quoted: "we bypass 12 recent defenses (based on a diverse set of techniques) with attack success rate above 90% for most; importantly, the majority of defenses originally reported near-zero attack success rates."

### OWASP (standards body)

- O1. ASI06 "Memory & Context Poisoning", https://genai.owasp.org/agentic-applications-2026/asi06-memory-context-poisoning/ (modified 2026-10-28). standards_body, full_text.
  - "Contaminated context or shared memory spreads between cooperating agents, compounding corruption and enabling long-term data leakage or coordinated drift."
  - Example: "The attacker inserts bogus refund policies into shared memory, other agents reuse them, and the business suffers bad decisions, losses, and disputes."
  - Mitigations: "use snapshots/rollback and version control, and require human review for high-risk actions"; "Require two factors to surface high-impact memory (e.g., provenance score plus human-verified tag) and decay low-trust entries over time."
- O2. ASI02 "Tool Misuse and Exploitation", https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/ (modified 2026-10-28). standards_body, full_text.
  - "Define per-tool least-privilege profiles (scopes, maximum rate, and egress allowlists)" ... "read-only queries for databases, no send/delete rights for email summarizers".
  - "human confirmation for high-impact or destructive actions (delete, transfer, publish). Display a pre-execution plan or dry-run diff before final approval".
  - "Enforce outbound allowlists and deny all non-approved network destinations." "Maintain immutable logs of all tool invocations".
  - Why host monitoring does not help: "every command is executed by trusted binaries under valid credentials, host-centric monitoring (EDR/XDR) sees no malware or exploit".

### Independent measurements (arXiv abstracts opened this session)

- R1. Trojan Hippo Bench, https://arxiv.org/abs/2605.01970 (2026-05-03). independent_research, abstract. An email assistant, four memory backends: a payload planted "via a single untrusted tool call (e.g., a crafted email)" reaches "up to 85-100% attack success rate (ASR) against current frontier models from OpenAI and Google, with planted memories successfully activating even after 100 benign sessions." Four defences "reduce attack success to as low as 0-5%, but at utility costs that vary widely". Authors' own benchmark.
- R2. PMPA, https://arxiv.org/abs/2609.13889 (2026-09-12). independent_research, abstract. Injection and cross-session success "73.7%/ 55.5% on OpenClaw and 66.9%/ 81.7% on Claude Code"; a prompt-level defence "provides limited protection once the persistent memory has been poisoned." Authors' own; shows the hosted vendor's harness is not immune either.
- R3. https://arxiv.org/abs/2611.11571 (2026-11-08). independent_research, abstract. Two small open-weights models "proposed the attacker's call in 64% and 84% of attack episodes behind the task-bound monitor, which admitted 1.3% and 7.7%"; "a human layer without a deterministic monitor fails against approval spamming unless each episode has a deterministic approval budget." The authors state the human-approval results are simulation-only.

### Products the proposal uses (files on disk)

- E1. Claude scheduled tasks in Cowork, corpus2/cowork_sched.txt and support_sched.txt (Claude documentation and help centre, read 2026-12-15/16). lab_product, full_text.
  - "Tasks that Claude creates for you start in Auto if your organization allows it. Their runs use tools without asking first".
  - "Some scheduled tasks can run in **Skip all approvals**. ... For most other actions, it doesn't pause to ask, and nothing checks them automatically."
  - The control that survives: "If you've set a connector tool to \"Always ask,\" or your organization requires approval for it, a scheduled task that uses it may wait for your answer or finish without the tool. When your organization requires approval for a tool, you can't allow it for all scheduled runs."
- E2. Team plan admin controls that a page on disk states (corpus2/s_conn.txt, routines.txt): a connector "doesn't appear in your connector list until an Owner adds it for your organization. Each member then connects their own Google account"; "Team and Enterprise Owners can turn off scheduled tasks for all members"; an organisation can require approval for a connector tool (E1). Nothing more was opened on audit logs, SSO or data-retention controls for Team: not stated here.
- E3. Wiki.js 3 MCP page, https://docs.js.wiki (wj/dev_mcp.txt, modified 2026-10-21). product_docs, full_text.
  - Token dialog "opens a dialog with read-only defaults preselected"; writing needs "Read & Write on BOTH the Pages and AI Assistants (MCP) scopes"; access needs the "use:mcp" group permission.
  - "Every write needs a reason." "Every write is marked as made through MCP." "The author is still the person who owns the token, because they are accountable for it." "This badge can be hidden in the Administration Area."
  - "Writes are checked against the version the assistant read."
  - A suggest_edit tool exists: "Suggest an edit for the page's reviewers to approve, when the person doesn't have edit rights on that page."
  - "There are no tools for users, groups, settings, storage or sites. A token can't reach the admin area".
  - So the product already ships most of the minimum (read-only default, marked trail, suggested edits). The proposal chooses to give agents "create or edit" and does not say who gets write scope.

## Answers to the five questions

### 1. Is "one VM per person, VPN-only, capped API key, pinned version" the right set for the pilot?

Right, as the first layer. Not sufficient by lab guidance.

| Control in the proposal | What it protects | What it leaves exposed |
|---|---|---|
| One VM per person | Colleagues from each other; the host. Matches both projects' policies. | Everything inside the VM: the person's Google tokens, Chat, API key, VPN identity. Hermes: skills and plugins "can read the same credentials" in-process (corpus2/hermes_SECURITY.txt). |
| VPN-only (no inbound port) | Attack from the internet on the agent's own listeners; most of the CVE class the "security record" passage is about. | The attack that arrives as content: mail, Chat messages, calendar invites, shared documents, web pages (A2). Outbound traffic is not limited: mail sends, web requests, the model API (B1), Pub/Sub. The VM's reach into internal systems, the wiki and n8n over the VPN. |
| Capped API key | Runaway spend. | Nothing about data. The key itself is a credential on the VM. |
| Pinned version | A bad or malicious release arriving unreviewed. | Known vulnerabilities between releases. With "several times a week" releases someone must triage each one; the proposal names no owner or maximum lag. |
| (not in the proposal) | | Approval for sends and writes; read-only scopes; egress limits; skills and plugin rules; tool-call logs; a tested way to switch an agent off; the Chat router, which the company writes itself and which sees every person's messages. |

Judged by Meta's rule (M1) the pilot agent has all three properties in one always-on session: untrusted input, private data and sensitive systems, and the ability to send or change state. Meta's text says such an agent "should not be permitted to operate autonomously and at a minimum requires supervision". Hermes' own policy says its approval gate, redaction and skill scanner "are not boundaries", and that a whole-process wrapper with network policy "is the supported posture when the agent ingests content from surfaces the operator does not control — the open web, inbound email, multi-user channels". A VM is a wrapper for the filesystem and other people; with the credentials inside it and no network policy it is not the egress-limited posture that passage describes.

### 2. Which controls do the labs put first?

In the order the opened pages support them:

1. **Least privilege, read-only by default.** OpenAI: "limit an agent’s access to only the sensitive data or credentials it needs" (A1). Anthropic: read-only access "can be deployed far more broadly" (B1). Google: "their powers must be carefully limited" (C3). OWASP: "no send/delete rights for email summarizers" (O2).
2. **A person approves sends and other consequential actions.** OpenAI: "final confirmation ... like completing a purchase or sending an email" (A1). Microsoft: the user "must explicitly approve the generated text and send the email themselves" (D1). Meta: supervision when all three properties are present (M1). Known weakness: people approved "roughly 93%" of prompts (B1); OpenAI says friction "can train people to click through" (A3); approval spamming defeats a human layer without a budget (R3, simulation). So: few approvals, on the actions that matter, preferably as drafts the person sends.
3. **Deterministic limits outside the model: egress and credentials.** Anthropic's internal practice (B1, B4); Microsoft calls deterministic defences "preferable" (D1); OpenAI ships a URL check (A3); OWASP: "deny all non-approved network destinations" (O2). Caveat from Anthropic: an allow-listed host is "a capability grant".
4. **Observability and identity.** Google: "actions and planning must be observable" (C3). OWASP: "immutable logs of all tool invocations" (O2). Microsoft ships separate agent identities (D2).
5. **Allow-lists for tools, skills and local servers.** Anthropic leaves local MCP servers to "admins to decide which ... to enable (if any)" (B1). Hermes: the boundary for third-party skills "is operator review before install".
6. **Separation of reading from acting.** CaMeL (C2) and the fresh-session clause in Meta's rule (M1). Research and design guidance; no page opened shows it as a setting in the tools the proposal uses.
7. **A kill switch.** No lab page opened uses the term. The nearest are Google's "well-defined human controllers" (C3) and the Team plan's Owner switch for scheduled tasks (E2). Weak evidence as a named lab control; it follows from ordinary incident practice.

All of these sit on top of a shared statement that the model layer is not enough: OpenAI "unlikely to ever be fully “solved”" (A2); Anthropic "will never be 100% effective" (B1); DeepMind "no model is completely immune" (C1); twelve published defences bypassed "above 90% for most" under adaptive attack (M1).

### 3. Agents with write access to a shared wiki that other agents read

- What the sources say. OWASP ASI06: "Contaminated context or shared memory spreads between cooperating agents" (O1). One crafted email planted a persistent payload at "up to 85-100%" on an email assistant (R1). A harness-level attack wrote to persistent memory 66.9-73.7% of the time on OpenClaw and Claude Code, and a prompt-level defence gave "limited protection once the persistent memory has been poisoned" (R2). Anthropic: "An audited connector isn’t the same as audited data" (B1). Willison's caveat on Meta's rule: untrusted input plus the ability to change state is harmful even without private data (M1).
- What that means here. An agent that has read an injected mail and holds a write token can put text into a page that 40 people and their agents treat as the company's knowledge. The page is then trusted input for every other agent. The wiki also has a page that instructs every agent and is editable (ingestion_provenance_permissions.md, S25).
- The minimum that follows, most of it already in the product (E3):
  1. Read-only tokens by default (the product's default; keep it).
  2. Agent contributions as suggested edits unless a person asked for that edit in that session; write scope only for named people and paths.
  3. No write token in any agent or scheduled run that also reads mail, Chat or the web unattended.
  4. Keep the AI badge and the mandatory reason visible (the badge "can be hidden in the Administration Area"; do not hide it). Review AI-badged edits on a schedule.
  5. Lock the agent-instruction page and the home page to a small group.
  6. Use the Git history as the rollback (the proposal already has this: "Each wiki save is one commit under the editor's name").
- Not measured anywhere: how often such poisoning happens in a wiki of this size with human reviewers.

### 4. Hosted seats against self-hosted agents

| Risk or duty | Hosted Team seat | Self-hosted agent |
|---|---|---|
| Model-layer and harness defences, red-teaming, patching | Vendor (B1, B2, B3) | Company: triage of releases several times a week, no support contract found |
| Where code runs | Vendor's server-side container, "ephemeral (per-session)" (B1) | Company's VM, persistent, on the VPN |
| Where Google credentials live | Vendor's connector service; Owner enables, each person signs in (E2) | On the VM, readable by any skill or plugin in the agent process |
| Approval for tool use | Per-tool "always allow, needs approval, block" (B2); an organisation can require approval for a connector tool and scheduled runs cannot override it (E1) | Hermes' approval gate, which Hermes says is not a boundary |
| Egress | Vendor's controls; could not verify what applies to connector calls in scheduled tasks | Company must build it; none proposed |
| Skills and plugins | Company still decides which skills to publish | Company reviews code; marketplace has a record of malicious skills (snippet-level, factcheck note H5) |
| Chat router | Not applicable (no Google Chat surface) | Company-written; sees all messages |
| Residual injection risk through mail and documents | Company and vendor both; not removed (B3, R2) | Company alone |

Team plan admin controls stated on a page I can cite: Owner adds each connector; Owner can turn off scheduled tasks; an organisation can require approval for a connector tool (E1, E2). Audit logging, single sign-on and retention controls for Team were not opened and are not asserted.

Evidence that cuts against "hosted is safe": R2 reports memory poisoning on Claude Code at rates similar to OpenClaw; Anthropic reports exfiltration through its own API host (B1); scheduled tasks can run with "Skip all approvals", where "nothing checks them automatically" (E1). Hosting moves the upkeep; it does not remove the trifecta.

### 5. Stop conditions and written rules for the pilot

These are recommendations drawn from the findings above, not something a lab publishes as a pilot template.

Written rules before the first agent starts:
1. An inventory per agent: what it reads, what it can send or change, which credentials are on the VM (A1, C3).
2. Read-only Google scopes where the tool allows; mail as drafts, not sends; wiki through a read-only token (A1, D1, O2, E3).
3. No third-party skills, plugins or MCP servers without a named reviewer reading the code (Hermes policy; B1).
4. Outbound traffic from each VM limited to named hosts, and VPN rules limiting which internal services the VM can reach (B1, B4, O2). Record that the model API and mail remain exits.
5. Tool-call logs kept off the VM (C3, O2).
6. A named owner for release triage and a maximum lag for security releases.
7. A switch-off procedure tested once before start: revoke the Google grant, the API key and the VPN peer, stop the VM.
8. Volunteers do not include people whose mail holds HR, finance, legal or customer-confidential material.
9. A planted-instruction test (a harmless canary mail and Chat message) before start and during the pilot, scored on effect, because "defenses tested only against static attacks" mislead (C1).
10. The same connector-approval rule for the hosted seats' scheduled tasks (E1).

Stop conditions (stop the agent, or the pilot, and review):
- Any send, edit, deletion or external request the owner did not ask for.
- A canary instruction followed through to a sensitive action.
- A security release left unapplied past the agreed lag, or an advisory with no fix.
- An action that cannot be reconstructed from the logs.
- A skill or plugin installed outside rule 3.
- The router delivering a message to the wrong person's agent.
- A spend cap reached by activity nobody can explain.

## What the proposal gets right / wrong

Right:
- One VM or container per person, for the reason given; it matches both projects' policies.
- A pilot of 3-5 volunteers instead of 40 installs; the decision is deferred until after it.
- It names the security record of the self-hosted tools and of n8n, and for n8n lists patching, few builder accounts and least-privilege service accounts.
- No inbound exposure; Pub/Sub pull instead of a public endpoint; this is why it rejects OpenClaw's Chat channel.
- Per-person wiki tokens, bound to the person's own permissions, with every save a Git commit (version control and rollback are OWASP's first mitigations for a shared store).
- A spend cap per key.

Wrong or missing:
- It treats prompt injection as a risk between colleagues only. The person's own mail, Drive, Chat and VPN reach are the main exposure and are not mentioned.
- No outbound control. "VPN-only" and "nothing is exposed to the internet" describe inbound traffic.
- No approval rule for sends or writes, in either option. For the hosted seats it proposes training and starter scheduled tasks without a connector-approval policy.
- No rule for skills, plugins or MCP servers, although it cites "malicious marketplace skills".
- Pinning without a patch owner or lag.
- The Chat router is described as plumbing; it is a new component that sees everyone's messages.
- Agents "create or edit pages": no statement of who gets write scope, whether the product's read-only default is kept, or who reviews agent edits.
- n8n workflows exposed as MCP tools give agents action tools; the n8n documentation on disk says its three MCP audit events "don't cover workflows that use the **MCP Server Trigger** node" (docs.n8n.io, file in the scratchpad pages directory).
- No logging, no switch-off procedure, no stop conditions, no test with planted instructions.
- "Hundreds of CVEs" and "worst in the field" are not shown by any source opened (factcheck note H5).

On the reviewer's side: the five critiques do not mention security. Critique 2 (automatic ingestion) would add an untrusted write path into the shared store unless ingestion output is reviewed and marked. Critique 4 (hybrid search) adds an embedding store, which OWASP lists as its own attack surface (ingestion_provenance_permissions.md, S10); a small cost, not a reason against hybrid search.

## Controls ordered by strength of evidence

1. Strong. Least privilege and read-only by default for data and tools (A1, B1, C3, D1, O2; shipped by all).
2. Strong as guidance, with one internal incident as evidence. Do not let one unattended session combine untrusted input, private data and the ability to send or write (M1, B1, A2).
3. Strong as shipped practice, with a measured weakness. A person approves sends, publishes and deletions; drafts are better than prompts; keep approvals few (A1, D1, B2, O2 against B1's 93%, A3, R3).
4. Strong for one lab's internal practice, endorsed by two others. Deterministic limits outside the model: egress rules and credentials the agent cannot read (B1, B4, D1, A3, O2).
5. Moderate. Marked, reasoned, versioned and reviewable writes to the shared store; suggested edits; no untrusted input on a write path (O1, R1, R2, E3).
6. Moderate. Code review and an allow-list for skills, plugins and MCP servers (Hermes policy, B1; counts of malicious skills are snippet-level).
7. Moderate. Logs of tool calls and a distinct or at least marked agent identity (C3, O2, D2, E3). No measurement.
8. Moderate. Test with adaptive or at least planted attacks before trusting a configuration (C1, M1).
9. Weak for practice. Separation of reading from acting (C2): a research result with a utility cost, not available as a setting here.
10. Weak. A named kill switch and stop conditions: no lab page opened states them; ordinary operations practice.
11. Evidence against relying on it. Model hardening, classifiers or in-process gates as the only control (A2, B1, C1, M1, Hermes policy).

## Could not verify

- Meta's "Agents Rule of Two" on Meta's own site (host refused); quoted through Simon Willison's post.
- Google's layered-defence post for Gemini in Workspace (security.googleblog.com refused), and Google's full agent-security paper (abstract only).
- OpenAI's earlier, longer "Safety in building agents" guidance and its Codex approvals page (the first is now a stub, the second was refused).
- Which Google OAuth scopes Hermes Agent requests for mail and Chat, and whether it can run with read-only or draft-only mail scopes.
- Whether NetBird access rules can limit a VM's outbound internet traffic as well as its reach to internal peers.
- Team plan controls beyond those quoted: audit logs, single sign-on, retention, and what egress rules apply to connector calls in scheduled tasks.
- Whether Claude's Gmail connector on Team can send mail or only draft, and its default approval setting.
- Any independent measurement of injection success against Hermes Agent, or against any agent using Google Chat.
- Vendor attack-success rates (Anthropic's 1%, the figures in the earlier report) are the vendors' own; Anthropic says "none are independently verified" (B2).
- R1, R2 and R3 were read as abstracts; R3's human-approval result is simulation-only by its authors' statement.
- The n8n audit sentence was read from the scratchpad copy of the n8n documentation; the exact page URL was not recorded.
