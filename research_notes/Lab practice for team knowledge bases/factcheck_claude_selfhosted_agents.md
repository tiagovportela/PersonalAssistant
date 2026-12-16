# Fact-check: the proposal's statements about Claude products and the self-hosted agents (Hermes Agent, OpenClaw)

Status: in progress (skeleton saved 2026-12-16). Researcher note, one of four.

Scope: pages 1-3 of "AI Brain: agents, knowledge base, automation" (dated 2026-12-15). Claims C1-C9 (Claude Team) and H1-H6 (Hermes Agent, OpenClaw).

Status values: confirmed, mostly_right, partly_wrong, wrong, outdated, misleading, unverifiable.

## Short answer

(to be filled)

## First-hand observations (cloud session, read 2026-12-15 and 2026-12-16)

- VM: 4 CPUs, 15 GiB memory (nproc, free -g).
- Scheduled-task tool: minimum interval "normally hourly (some projects allow shorter)".
- Scheduled-task tool: completion notifications for fresh-session tasks: "push sends to the owner's phone when a run finishes with something noteworthy; email sends the same summary to their inbox".
- A push-notification tool is listed in the session.
- Tooling mentions Remote Control (folders on the person's own computers) and Claude Tag (Claude in Slack).

## Claims about Claude (C1-C9)

### C2. Cloud sessions: "run on Anthropic's VM (4 vCPU, 16 GB) and are there when you come back" - CONFIRMED

- Proposal: "Cloud sessions can be started from the phone or laptop, run on Anthropic's VM (4 vCPU, 16 GB) and are there when you come back."
- Source: Claude Code docs, "Configure cloud environments", https://code.claude.com/docs/en/cloud-environments.md (opened 2026-12-16; page carries no date). Type: product_docs (lab_product). Depth: full_text.
  - "Cloud sessions in Anthropic-hosted environments run with approximate resource ceilings that may change over time: 4 vCPUs, 16 GB of RAM, 30 GB of disk" (list items joined).
  - "The VM may stop tasks that need significantly more memory, such as large build jobs or memory-intensive tests."
- Source: Claude Code docs, "Claude Code on mobile", https://code.claude.com/docs/en/mobile.md (opened 2026-12-16). Depth: full_text.
  - "A cloud session you start on your laptop is ready to review from your phone, and one you start from your phone is waiting when you're back at your desk."
- Source: "Use Claude Code in the cloud", https://code.claude.com/docs/en/claude-code-on-the-web (opened 2026-12-16). "Cloud sessions are available on Pro, Max, Ultra, and Team plans, and for Enterprise users with a seat that includes Claude Code".
- First hand: this session's VM reports 4 CPUs and 15 GiB (nproc, free -g), consistent with "16 GB".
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
  - First hand (scheduled-task tool text in this session, 2026-12-16): "Minimum interval is normally hourly (some projects allow shorter)".

### C8. Internal systems: connectors come from Anthropic's cloud; works from Desktop (local MCP), Claude Code, or self-hosted cloud environments (beta) - CONFIRMED (for the parts opened)

- Source: "Self-hosted environments", https://code.claude.com/docs/en/self-hosted-environments.md (opened 2026-12-16). Type: product_docs. Depth: full_text.
  - "Self-hosted environments are in public beta on Team and Enterprise plans and are off by default."
  - "sessions run inside your network and can reach internal services, databases, and registries without exposing them to the public internet"
  - "every connection is outbound from your network, with none inbound" (architecture diagram caption); "no inbound connectivity from Anthropic is required".
  - Caveat in the doc itself: "Most teams are better served by Anthropic-hosted environments ... plan for the operational ownership it carries: you build and maintain the runner image, operate the fleet, and control its network."
- Why this matters more than the proposal says: a self-hosted environment is the hosted-seat answer to "direct reach into internal systems", one of the three things Option B is said to buy. Scheduled tasks can also run there: "Scheduled tasks execute on Anthropic-managed cloud infrastructure, or on your organization's self-hosted environment when routed there" (routines page). One runner inside the VPN, outbound-only, versus 40 VMs.

## Claims about Hermes Agent and OpenClaw (H1-H6)

## Omissions that matter for Option A versus Option B

## Evidence against the expected answer

## What I could not verify
