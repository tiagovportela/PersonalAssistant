# Fact-check: the Notion and Google Drive comparison, and n8n with its alternatives

Scope: the factual statements the proposal "AI Brain: agents, knowledge base, automation" (dated 15 Dec 2026) makes about Notion, Google Drive, n8n, Google Workspace Studio, Activepieces, Windmill, Zapier and Make, plus the product capabilities that bear on the reviewer's five critiques of the knowledge-base part (no information model, ingestion undefined, maintenance undefined, keyword-only search, no success metrics). This note does not judge the critiques themselves; it establishes what is true about the named products as of mid-December 2026.

Checks were run on 2026-12-15, with a handful of confirmation searches and page re-reads just after midnight UTC on 2026-12-16.

## How to read this note

**Status labels.** `confirmed` (sources agree with the claim); `mostly_right` (right in substance, a detail is off or missing); `partly_wrong` (one part holds, another does not); `wrong`; `outdated`; `misleading` (literally defensible but leaves a false impression); `unverifiable` (no source seen in this session settles it).

**Depth labels.**

- `full_text`: I opened and read the page. In practice this is only docs.n8n.io, which was reachable and serves Markdown.
- `snippet`: I saw the page only through a search result. Every Notion, Google, Activepieces, Windmill, Zapier, Make, CISA, VulnCheck and GitHub item below is at this depth, because those hosts were refused by the network proxy (each was tried once and not retried): developers.notion.com, www.notion.com, developers.google.com, support.google.com, workspace.google.com, workspaceupdates.googleblog.com, www.activepieces.com, apps.make.com, www.windmill.dev, help.zapier.com, www.cisa.gov, community.n8n.io, blog.n8n.io. GitHub was not attempted, as instructed.
- `first_hand`: observed directly in this environment (for example, counting entries in the n8n documentation index I downloaded).

**Quotes.** Each quote is 40 words or fewer. For `full_text` items the quote is copied from the page. For `snippet` items the quote is the page wording as the search result reproduced it; I could not compare it with the live page, so small differences in punctuation are possible. Where two search results disagreed I say so instead of picking one silently.

**Source preference.** Product documentation first, then vendor blogs and release notes, then third parties. Each section says which kind was used.

**Instructions in web content.** No page or search result contained instructions aimed at an automated reader that asked for any action. The n8n documentation pages carry a standard banner pointing "agents" to the documentation index and to a documentation MCP server; it is navigation help, I did not act on it, and I used only the Markdown pages.

## Bottom line

1. **The numbers in the Notion and Drive columns are accurate.** Page history of 7, 30 and 90 days, the 30-day trash, 180 and 600 API requests per minute, and the 5,000 requests per day on Drive's MCP server all match the vendors' current documentation (snippet depth).
2. **Three statements in those columns would mislead a fair reader.**
   - Drive's "History" row quotes the rule for uploaded (binary) files. Google's API reference ties that purge rule to files with binary content; native Docs, Sheets and Slides follow a different regime (revisions may be merged; no 30-day or 100-version purge was found for them).
   - "SAML SSO, SCIM and the audit log are Enterprise only" is wrong for SAML SSO, which Notion's help centre gives to Business workspaces as well. SCIM and the audit log are Enterprise only.
   - "Only through Notion's editor or API" and "Folders of loose files that don't link to each other" leave out Notion's hosted MCP server, Markdown API, command-line tool and Markdown export, and Google Docs' nested tabs, file chips and full-text search.
3. **"After that, a fat-fingered delete is permanent" is too strong for Google Workspace and about right for Notion below Enterprise.** Workspace administrators can restore Drive items for 25 days after the trash is emptied, and Vault can retain data for export. Notion keeps deleted content for a further 30 days, but only Enterprise workspace owners can restore it.
4. **n8n.** The licence statement and the Community Edition gaps are confirmed from n8n's own documentation, with two nuances: OIDC single sign-on needs Enterprise even when paying, and the gap list is longer than the three items named. "Claude and MCP nodes both ways" is confirmed. "Widest integrations" does not hold against Zapier and Make, which are in the same table. The security claim is broadly supported: the count of 254 is plausible but not confirmed first-hand, and "two exploited in the wild" rests on one CISA entry plus one VulnCheck entry.
5. **Alternatives.** Workspace Studio does start flows from Chat messages, but it is not the only tool in the table that lists Chat triggers (Activepieces and Make do too). The Activepieces, Windmill, Zapier and Make statements hold at snippet depth.
6. **"Google can't push events into the VPN"** is right for webhook delivery. It leaves out that Gmail and Drive, like Chat, can deliver events through Pub/Sub, which a VPN-only host can pull; and that n8n documents no built-in Google Chat trigger and no Pub/Sub node, so the Pub/Sub path is custom work there.

## Verdict table

| ID | Proposal wording (shortened) | Status | Depth |
| --- | --- | --- | --- |
| N1 | Notion page history 7, 30 or 90 days; only Enterprise chooses its own | confirmed | snippet |
| N2 | Notion trash for 30 days; any editor can empty it for good | mostly_right | snippet |
| N3 | Notion API 180 requests per minute, 600 on Business and up | confirmed | snippet |
| N4 | Notion SAML SSO, SCIM and audit log are Enterprise only | partly_wrong | snippet |
| N5a | Notion reachable "only through Notion's editor or API" | misleading | snippet |
| N5b | Notion: nested pages with opaque URLs; hard to navigate and build on | mostly_right | snippet |
| N6 | "Notion is the wrong tool": short history, rate-limited API, opaque pages | mostly_right | snippet |
| D1 | Drive: versions of uploaded files may be deleted after 30 days or 100 newer versions | misleading | snippet |
| D2 | Drive: trash for 30 days; an owner can delete history forever | mostly_right | snippet |
| D3 | Drive MCP server capped at 5,000 requests per day per project (standard tier) | confirmed | snippet |
| D4a | Drive searches text inside PDFs | confirmed | snippet |
| D4b | "Notion doesn't say" whether it searches text inside PDFs | unverifiable | snippet |
| D5a | Drive: sharing per file and folder; no notion of a page tree | mostly_right | snippet |
| D5b | Drive: folders of loose files that don't link to each other | partly_wrong | snippet |
| D5c | Drive: included, but it isn't a knowledge base | unverifiable | snippet |
| A1a | n8n licence: Sustainable Use (internal use allowed) | confirmed | full_text |
| A1b | n8n Community: no SSO, no sharing, no Git; Business tier adds them | confirmed | full_text |
| A2a | n8n: widest integrations | partly_wrong | first_hand and snippet |
| A2b | n8n: Claude and MCP nodes both ways | confirmed | full_text |
| A3 | n8n: worst security record; 254 advisories since 2025; two exploited | mostly_right | snippet |
| A4a | Workspace Studio: included in Workspace Business | confirmed | snippet |
| A4b | Workspace Studio: Gemini only | unverifiable | snippet |
| A4c | Workspace Studio: flows belong to one person | confirmed | snippet |
| A4d | Workspace Studio: the only one that triggers on Chat messages | partly_wrong | snippet and first_hand |
| A5a | Activepieces: MIT core | confirmed | snippet |
| A5b | Activepieces: SSO costs $200/month | mostly_right | snippet |
| A5c | Windmill: AGPL | confirmed | snippet |
| A5d | Windmill: SSO for 10 users at most | confirmed | snippet |
| A5e | Zapier, Make: cloud only | confirmed | snippet |
| A6 | Google can't push into the VPN; Gmail, Drive, Calendar poll; Chat via Pub/Sub | mostly_right | full_text and snippet |

---

## Notion

### N1. Page history by plan

- **Proposal:** "Page history kept 7, 30 or 90 days depending on plan; only Enterprise chooses its own"
- **Status:** confirmed
- **Depth, source, date:** snippet. Vendor help centre and pricing page, seen through search. Living pages; search results seen 2026-12-15.
- **What the sources say.** Notion's help article "Delete & restore content in Notion" lists the page-history window per plan, and the pricing table has a matching row. Custom retention settings are Enterprise only.
- **Quotes (as reproduced in the search result).**
  - Help article: "7 days if you're on a Free Plan", "30 days if you're on a Plus Plan", "90 days if you're on a Business Plan", "Any number of days if you're on an Enterprise Plan".
  - Pricing page row: "Page history 7 days 30 days 90 days Custom".
- **Conflict to note.** One search rendering of the pricing table, and Notion's Trust Center, say "unlimited" page history for Enterprise, where the help article says "any number of days" and another rendering of the pricing row says "Custom". Either way the proposal's wording ("only Enterprise chooses its own") fits.
- **URLs.** https://www.notion.com/help/duplicate-delete-and-restore-content ; https://www.notion.com/pricing ; https://www.notion.com/help/custom-data-retention-settings ; https://trust.notion.com/controls
- **Why it matters.** This row carries the proposal's main argument against Notion ("History is the deciding row"), and its numbers are right.

### N2. Trash and permanent deletion

- **Proposal:** "Trash for 30 days, and any editor can empty it for good"
- **Status:** mostly_right
- **Depth, source, date:** snippet. Vendor help centre through search. Living pages; search results seen 2026-12-15.
- **What the sources say.** Trash retention is fixed at 30 days on Free, Plus and Business and is configurable on Enterprise. People with "Can edit" or "Full access" on a page can move it to Trash, restore it, or permanently delete it from Trash.
- **What the proposal leaves out.** Deletion has a second stage. After a page leaves Trash it sits in a "deleted content" retention period (30 days, fixed below Enterprise). In that window only Enterprise workspace owners can find and restore it, through Content search. So below Enterprise the proposal's "for good" is effectively right; on Enterprise there is a further recovery window.
- **Precision.** "Any editor" means anyone with edit or full access to that page, not any member of the workspace. I found no statement that an editor can empty the whole workspace's Trash in one action.
- **Quotes (as reproduced in the search result).**
  - "Free, Plus, Business plan: 30 days, can't be changed; Enterprise plan: Custom, 1 day to 10 years"
  - "Once pages are permanently deleted from Trash, they are retained for 30 days before they become inaccessible to all users, even workspace owners."
  - "users can delete any pages that they have edit or full access to"
- **Unresolved.** Notion's help pages are not consistent on whether Notion support can restore a page after permanent deletion: one says Notion "may be able to restore content within 30 days of deletion", another says nobody can restore it. See "What I could not verify".
- **URLs.** https://www.notion.com/help/custom-data-retention-settings ; https://www.notion.com/help/duplicate-delete-and-restore-content ; https://www.notion.com/help/guides/notions-data-retention-settings ; https://www.notion.com/help/back-up-your-data
- **Why it matters.** It supports the proposal's "a wrong delete" row for the plans a 40-person company would normally buy.

### N3. API request limits

- **Proposal:** "API at 180 requests per minute (600 on Business and up), from Notion's cloud"
- **Status:** confirmed
- **Depth, source, date:** snippet. Vendor developer documentation through search (page "Request limits"). Living page; search results seen 2026-12-15. A third-party write-up dates the change to this model to September 2026.
- **What the sources say.** Each connection has a per-minute budget set by the workspace's plan: 600 requests per minute on Business and Enterprise, 180 on all other plans. The wait after hitting the limit is capped at 60 seconds. Queries on a data source have a separate cap of about 3 requests per second per connection, and a shared per-workspace limit applies across connections. Notion's MCP server uses the same limits, and every tool call counts.
- **Quote (as reproduced in the search result).** "Each connection has a fixed budget of requests per 60-second window, based on the workspace's plan"
- **Context.** 180 per minute is 3 per second on average, the same level as Notion's older "average of three requests per second". "From Notion's cloud" is simply true: Notion has no self-hosted edition, and both the API and the MCP server are hosted by Notion.
- **URLs.** https://developers.notion.com/reference/request-limits ; https://developers.notion.com/guides/mcp/rate-limits ; https://matthiasfrank.de/en/notion-updates/notion-api-rate-limits-now-follow-your-plan-and-a-429-waits-at-most-60-seconds/ (third party)
- **Why it matters.** The number is right. Whether 180 requests per minute per connection is a practical constraint for 40 people and their agents is a judgement the proposal does not argue.

### N4. SSO, SCIM and audit log

- **Proposal:** "SAML SSO, SCIM and the audit log are Enterprise only"
- **Status:** partly_wrong
- **Depth, source, date:** snippet. Vendor help centre through search, cross-checked against third-party pricing comparisons. Living pages; search results seen 2026-12-15 and 2026-12-16.
- **What the sources say.**
  - **SAML SSO: Business and Enterprise.** Notion's help article "SAML SSO configuration in Notion" describes the feature for Business or Enterprise workspaces. A Business workspace gets one SAML configuration. Enterprise adds organisation-level management, several identity providers, and the option to require SAML for workspace access.
  - **SCIM: Enterprise only.** The SCIM help page requires the Enterprise plan, and the plan-downgrade page says SCIM stops working on lower tiers.
  - **Audit log: Enterprise only.** The audit-log help page gives access to organisation owners on the Enterprise plan.
- **Quotes (as reproduced in the search result).**
  - Setup guide: "In Notion, go to Settings → General if you're on the Business Plan, or the General tab of your organization settings if you're on the Enterprise Plan."
  - Enterprise-only enforcement: "allows enterprises to require SAML SSO for workspace access, regardless of a user's email domain"
- **Conflict to note.** Two search renderings report that an opening banner on the SAML help page, and an old snapshot of the pricing page, still label SAML SSO "Enterprise". The body of the help page, its "who can use" section and the separate setup guide put SAML SSO on Business, and the third-party 2026 pricing comparisons returned by a further search agree. A few of those third-party tables also list the audit log under Business; the help centre does not.
- **URLs.** https://www.notion.com/help/saml-sso-configuration ; https://www.notion.com/help/set-up-identity-provider-for-saml-sso ; https://www.notion.com/help/provision-users-and-groups-with-scim ; https://www.notion.com/help/audit-log ; https://www.notion.com/help/plan-downgrade
- **Why it matters.** The proposal's cost row ("history, SSO and audit behind higher tiers") still holds, but the sign-in row overstates the gate: single sign-on with Google as identity provider is available one tier below Enterprise.

### N5a. How engineers and coding agents reach Notion

- **Proposal:** "Only through Notion's editor or API" (row "Engineers and Claude Code")
- **Status:** misleading
- **Depth, source, date:** snippet for Notion's own pages; one corroborating detail at full_text from n8n's documentation. Living pages; search results seen 2026-12-15.
- **Why "misleading" and not "wrong".** Read literally the sentence is defensible: everything below sits on Notion's API, and there is no clone-and-grep workflow and no pull-request review. But the row is about what engineers and a coding agent can do, and it omits four surfaces built for exactly that.
- **What the sources say.**
  1. **An official hosted MCP server.** Endpoint `https://mcp.notion.com/mcp`, Streamable HTTP, browser OAuth, no local setup. The older SSE endpoint is to be retired on 23 February 2027. Tools include search, fetch, create pages, update page, comments and change history. Third parties count about 18 tools; I could not confirm the official count. n8n's documentation, which I read in full, uses the same endpoint as its example of an external MCP server.
  2. **Markdown over the API.** `GET /v1/pages/:page_id/markdown`, titled "Retrieve a page as markdown", plus a matching update endpoint. A third party dates the launch to February 2026. From API version 2026-12-01 Notion-flavoured Markdown is the default format.
  3. **An official command-line tool.** `ntn`, in public beta since May 2026, described by Notion as for developers and coding agents; also "Workers" (hosted custom code, public beta) and an External Agent API (private beta).
  4. **Export.** A page, a database or the whole workspace can be exported as Markdown, CSV or HTML. Whole-workspace PDF export needs Business or Enterprise. Notion says there is no scheduled automatic backup.
- **What I did not find.** Any official two-way sync between Notion and a Git repository. The search that covered export returned nothing on Git sync.
- **Quotes (as reproduced in the search result, except the last).**
  - "You can still export workspace content as an HTML, Markdown, or CSV file, and export individual pages as a PDF."
  - "Is there a way to schedule automatic backups? Not at the moment"
  - n8n documentation (full_text): "MCP Endpoint URL: The URL of the external MCP Server. For example, `https://mcp.notion.com/mcp`."
- **URLs.** https://developers.notion.com/docs/get-started-with-mcp ; https://developers.notion.com/guides/mcp/tools-faqs ; https://developers.notion.com/reference/retrieve-page-markdown ; https://developers.notion.com/guides/data-apis/working-with-markdown-content ; https://developers.notion.com/cli/reference/commands ; https://www.notion.com/releases/2026-05-13 ; https://www.notion.com/help/export-your-content ; https://www.notion.com/help/back-up-your-data ; https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcpclient.md
- **Why it matters.** The comparison's "Engineers and Claude Code" and "Agent access" rows read as if agents had only a raw REST API on the Notion side. That was not the state of the product in December 2026.

### N5b. Structure and URLs

- **Proposal:** "Nested pages with opaque URLs; hard to navigate and hard to build on"
- **Status:** mostly_right (the URL fact holds; the rest is opinion)
- **Depth, source, date:** snippet. Vendor developer documentation through search. Living page; search results seen 2026-12-15.
- **What the sources say.** A Notion page URL is a title slug followed by a 32-character identifier. Notion's API reference gives the example `https://www.notion.so/Bug-bash-be633bf1dfa0436db259571129a590e5`. The address carries no path that shows where the page sits in the tree, so "a page's address is its path" is a real difference from Wiki.js. It is not fully opaque either: the title is in the URL.
- **Opinion, not fact.** "Hard to navigate" and "hard to build on" are judgements. The developer surface in N5a (API, MCP server, command-line tool, Workers) cuts against "hard to build on". I did not check Notion's navigation features (sidebar, breadcrumbs, teamspaces, backlinks); the one search that asked returned nothing on them.
- **URL.** https://developers.notion.com/reference/page
- **Why it matters.** The factual core is right; the adjectives should be read as the author's view.

### N6. "Notion is the wrong tool for this"

- **Proposal:** "Notion is the wrong tool for this, not a tool we lack rights to. Giving the software team admin rights in Notion would not change its short history, its rate-limited API or its tree of opaque pages."
- **Status:** mostly_right (the three facts hold on the plans below Enterprise; the conclusion is opinion)
- **Depth, source, date:** snippet; rests on N1, N3 and N5b.
- **What the sources say.**
  - "Short history": true below Enterprise (7, 30 or 90 days). Enterprise can keep history for any number of days (N1).
  - "Rate-limited API": true on every plan (N3).
  - "Tree of opaque pages": URLs are identifier-based, not path-based (N5b).
  - "Admin rights ... would not change" these: correct. All three are properties of the plan or the product, not of a person's role. A plan change would alter two of them: Business triples the API budget and extends history to 90 days, and Enterprise removes the history window.
- **Why it matters.** The sentence is fair as far as it goes. It does not weigh what Notion offers that the proposal's design lacks (N5a and the capabilities section), which is where the reviewer's critiques point.

### Related Notion rows that were not on the list

- **"Notion's cloud, out through an export"** (row "Who owns the data"): consistent with the export and backup pages in N5a. Snippet.
- **"Per seat, with history, SSO and audit behind higher tiers"** (row "Cost"): consistent with N1 and N4, with the correction that SAML SSO starts at Business. Snippet.

---

## Google Drive

### D1. Version history

- **Proposal:** "Versions of uploaded files may be deleted after 30 days or 100 newer versions" (row "History"), and in the summary: "Notion and Drive keep a window of history and a 30-day trash; after that, a fat-fingered delete is permanent."
- **Status:** misleading. The sentence itself is accurate for uploaded files. As Drive's entry in a "History" row for a knowledge base, it describes the wrong kind of file.
- **Depth, source, date:** snippet. Google's Drive help, Docs help and Drive API documentation through search. Living pages; search results seen 2026-12-15 and 2026-12-16.
- **What the sources say about uploaded files.** Drive's help page uses almost the proposal's words. A version can be pinned with "Keep forever", up to 200 per file. The Drive API's Revision reference says the keep-forever flag applies only to files with binary content, and that an unpinned revision is purged automatically 30 days after newer content is uploaded.
- **What the sources say about native Docs, Sheets and Slides.** I found no 30-day or 100-version rule for them. Google's Docs help says older revisions may be merged over time and that naming a version stops it being merged. A reply in Google's Docs Editors Community says the history is kept indefinitely, with occasional merging and no set point at which that happens; that is a forum reply, not a policy page. One search summary also mentions older Drive help text saying only the most recent versions are saved unless "Keep forever" is chosen, which I could not place.
- **So:** the proposal's wording says "uploaded files", which is correct. But a knowledge base kept in Drive would be made of Google Docs, and for those the proposal's "window of history" is not what Google documents. The row should either say so or compare like with like.
- **Quotes (as reproduced in the search result).**
  - Drive help: "might be permanently deleted after 30 days or if there are 100 newer versions"
  - Drive API, Revision reference: "only applicable to files with binary content in Drive"
  - Drive API, changes and revisions overview: "purgeable revisions are typically preserved for 30 days, but can be purged earlier if a file has 100 revisions that are not designated as "Keep Forever" and a new revision is uploaded"
  - Docs help (knowledge-base copy): "Revisions for your file may occasionally be merged to save storage space"
- **URLs.** https://support.google.com/drive/answer/2409045 ; https://developers.google.com/workspace/drive/api/guides/change-overview ; https://developers.google.com/workspace/drive/api/guides/manage-revisions ; https://support.google.com/docs/answer/190843 ; https://knowledge.workspace.google.com/kb/how-to-recover-versions-of-a-google-drive-document-000007648 ; https://support.google.com/docs/thread/31874635/how-long-is-previous-version-history-kept-on-files-on-google-drive (community reply)
- **Why it matters.** The proposal calls history "the deciding row". For Drive that row is built on the rule for PDFs and Office files, not on the rule for the documents people would actually write.

### D2. Trash and deleting history

- **Proposal:** "Trash for 30 days; an owner can delete history forever"
- **Status:** mostly_right
- **Depth, source, date:** snippet. Google's Drive help, Workspace admin help and Vault help through search. Living pages; search results seen 2026-12-15 and 2026-12-16.
- **What the sources say.**
  - **Trash.** Files in the trash are deleted automatically after 30 days, in My Drive and in shared drives. Emptying the trash deletes them at once.
  - **Deleting history.** Google's Docs help describes an owner deleting version history ("Delete this and older versions", "Delete history"), keeping named versions, and says it cannot be undone. The search result adds that the help page limits this to personal Google Accounts. I could not confirm how it applies to Workspace accounts, which is the company's case.
- **What the proposal leaves out.**
  - **Administrator restore.** A Workspace administrator can recover a user's deleted Drive items for 25 days after the user empties the trash. The restore covers a date range, not individual files.
  - **Vault.** Data under a Vault retention rule or hold can still be searched and exported after those 25 days, but not restored into Drive. Vault is included in Business Plus and the Enterprise editions; I could not confirm Business Starter or Standard.
  - **Shared drives.** Only Managers can delete files permanently before the 30 days are up. Content managers can move files to the trash. Contributors can edit and upload but not delete.
- **Quotes (as reproduced in the search result).**
  - "As an administrator, you can recover deleted items from Google Drive within 25 days after a user empties their trash."
  - "The restoration recovers all files removed during the selected date range. You can't restore individual files or folders."
  - "You might be able to retrieve data older than 25 days if it was subject to retention rules or holds."
- **URLs.** https://support.google.com/drive/answer/14933051 ; https://workspaceupdates.googleblog.com/2020/09/drive-trash-auto-delete-30-days.html ; https://support.google.com/docs/answer/190843 ; https://support.google.com/a/answer/6052340 ; https://support.google.com/vault/answer/7657465 ; https://support.google.com/a/users/answer/12380484 ; https://developers.google.com/workspace/drive/api/guides/ref-roles ; https://support.google.com/vault/answer/6051467
- **Why it matters.** The summary's "after that, a fat-fingered delete is permanent" understates Google Workspace's safety net: 30 days of trash, then 25 days of administrator restore, with role limits on who can delete at all in a shared drive.

### D3. Drive's MCP server quota

- **Proposal:** "Drive's MCP server is capped at 5,000 requests per day per project on the standard tier"
- **Status:** confirmed
- **Depth, source, date:** snippet. Google developer documentation ("Drive API and MCP server quotas", "Usage tiers and quotas for Google Workspace APIs and MCP servers") and Google's Workspace Updates post of November 2026, through search. Living pages; search results seen 2026-12-15.
- **What the sources say.** The Standard tier is free and needs no billing account. For the Workspace MCP servers it allows 5,000 requests per day per Cloud project, counted separately for each product. Failed calls count. The quota resets at midnight Pacific Time, and it cannot be raised on the Standard tier. Per-minute limits also apply: per project 10,000 point reads, 10,000 list reads, 4,000 writes and 4,000 downloads; per user 3,000, 3,000, 1,000 and 1,000.
- **Context the proposal leaves out.**
  - Google's Workspace MCP servers became generally available on 24 November 2026. Google's tool list gives the Drive server 18 tools on its main endpoint: search, read, download, metadata, permissions and revisions, each marked read-only or write.
  - The paid "Scaled" tier needs a linked billing account. MCP requests on it are billed from the first request from 1 April 2027.
  - From 1 February 2027 Google requires external AI agents that reach Workspace data to use the Workspace MCP servers or Google's command-line tool. Internal agentic uses are exempt from that requirement, but the internal-use exception does not raise MCP quotas.
- **Arithmetic, mine.** If 40 people shared one Cloud project, 5,000 requests a day is 125 Drive MCP requests per person per day. Whether the company's use would run through its own project at all is open; see "What I could not verify".
- **Quotes (as reproduced in the search result).**
  - "If you reach the Standard Tier daily limit of 5,000 requests per day, per project, wait until the quota resets at midnight Pacific Time"
  - "MCP server quotas aren't eligible for increases under this exception."
  - "External AI agents that access Workspace data must use Workspace MCP servers or the Workspace command-line interface, while internal agentic use cases aren't required to use MCP" (the search result's summary of Google's page, not a verbatim line)
- **URLs.** https://developers.google.com/workspace/drive/api/guides/quotas ; https://developers.google.com/workspace/guides/quota-usage-tiers ; https://developers.google.com/workspace/guides/quota-pricing ; https://developers.google.com/workspace/guides/mcp-server-tools ; https://workspaceupdates.googleblog.com/2026/11/mcp-servers-cli-standardized-usage-tiers-now-available.html ; https://developers.google.com/workspace/drive/release-notes
- **Why it matters.** The figure is right and very recent. The same November 2026 change also affects the proposal's own plans: any agent or automation that reads Gmail, Drive or Calendar falls under the new tiers.

### D4. Searching text inside PDFs

- **Proposal:** "Text inside PDFs isn't searchable yet (Drive does this; Notion doesn't say)."
- **Status:** D4a, Drive: confirmed. D4b, Notion "doesn't say": unverifiable.
- **Depth, source, date:** snippet. Google Workspace Learning Center through search; for Notion, an official 2020 post and 2026 third-party guides. Search results seen 2026-12-15.
- **Drive.** Google's help says Drive searches text in PDFs and images. I found no page limit in Google's documentation. Optical character recognition for image-only PDFs in Cloud Search is a separate feature, announced in 2021 for Enterprise Plus and Cloud Search customers.
- **Notion.** I found no current Notion help article on the point, so "doesn't say" is a fair description of what can be found. The weight of what exists says Notion's built-in search does not index text inside attached PDFs: a 2020 post from Notion's official account, and three guides dated 2026. One third-party guide claims the opposite. Notion AI can read and answer questions about a PDF, which is different from search.
- **Quotes (as reproduced in the search result).**
  - Google: "Search for text in PDFs and images you've stored in Google Drive."
  - Notion's official account, 2020: "Notion doesn't have a way to search inside any embedded content"
- **URLs.** https://support.google.com/a/users/answer/9308649 ; https://workspaceupdates.googleblog.com/2021/05/optical-character-recognition-support-for-pdfs-cloud-search.html ; https://x.com/NotionHQ/status/1245847941308243968 ; https://www.notion.com/product/ai/use-cases/analyze-pdfs-images
- **Why it matters.** The proposal is candid about this gap in its own design, and its statement about Drive is right. With 680 MB of vendor PDFs kept outside the wiki, it is the one place where the proposal itself says a compared product does better.

### D5. Sharing, structure and "isn't a knowledge base"

- **Proposal:** "Sharing per file and folder; no notion of a page tree"; "Folders of loose files that don't link to each other"; "Included, but it isn't a knowledge base"
- **Status:** D5a mostly_right; D5b partly_wrong; D5c unverifiable (a judgement, not a checkable fact).
- **Depth, source, date:** snippet. Google's Docs and Drive help through search. Living pages; search results seen 2026-12-15.
- **D5a, sharing and page tree.** Sharing per file and per folder is right, and shared drives add membership roles (Manager, Content manager, Contributor, Commenter, Viewer). "No notion of a page tree" holds across documents: Drive has a folder tree, not a wiki tree with one address per page. Inside a document there is a tree: Docs has tabs that nest up to three levels, with a maximum of 100 tabs.
- **D5b, loose files that don't link.** Partly wrong. Google Docs links to other Docs, Sheets and Slides with file smart chips (type "@" and the file name) and ordinary links. What I did not find is automatic backlinks, which Wiki.js has and the proposal lists.
- **D5c, "isn't a knowledge base".** "Included" is not in dispute: the proposal says the company already pays for Workspace, and I did not check edition tables. "Isn't a knowledge base" is the author's judgement. Facts on both sides: Drive has full-text search including PDFs and images, natural-language search with Gemini on eligible plans, version history, shared-drive roles, and a hosted MCP server; it has no page tree, no automatic backlinks and no built-in review cycle that I found.
- **Quotes (as reproduced in the search result).**
  - Docs help, tabs: "Optional: To add a subtab, click Tab options and then Add subtab"
  - Docs help, chips: "Tip: To add a file smart chip, enter the file name or related keywords."
- **URLs.** https://support.google.com/docs/answer/15499791 ; https://support.google.com/docs/answer/10710316 ; https://workspaceupdates.googleblog.com/2024/10/tabs-in-google-docs.html ; https://support.google.com/a/users/answer/12380484 ; https://support.google.com/drive/answer/16685111
- **Why it matters.** The structure row is the weakest part of the Drive column: it is partly opinion and partly out of step with how Docs works now (Google announced document tabs in October 2024, going by the announcement's URL).

---

## n8n

All n8n documentation pages below were read in full on docs.n8n.io (Markdown versions), on 2026-12-15 and again on 2026-12-16. n8n's documentation says its pricing page is "the source of truth" for plan contents; I could not open that page, so plan gating below is as the documentation states it.

### A1a. Licence

- **Proposal:** "Sustainable Use (internal use allowed)"
- **Status:** confirmed
- **Depth, source, date:** full_text. Vendor documentation. Living pages, read 2026-12-15.
- **What the sources say.** n8n is under its own Sustainable Use License, a "fair-code" licence that n8n itself does not call open source. Internal business use is allowed. What is not allowed is offering n8n to outsiders so that they build or configure their own workflows, including through an API, MCP or an agent acting for them. Files with `.ee.` in the name are under a separate n8n Enterprise License.
- **Quotes.**
  - "You may use or modify the software only for your own internal business purposes or for non-commercial or personal use."
  - "If workflows are only created or modified by you or people in your organization, you can use n8n under the Community license for free."
- **URLs.** https://docs.n8n.io/n8n-community-license/community-license.md ; https://docs.n8n.io/n8n-community-license/community-license/license-faq.md
- **Why it matters.** The proposed use (the software team builds automations for colleagues) sits inside the licence.

### A1b. Community Edition gaps

- **Proposal:** "No SSO, no sharing, no Git; Business tier adds them"
- **Status:** confirmed, with two nuances
- **Depth, source, date:** full_text. Vendor documentation. Living pages, read 2026-12-15 and 2026-12-16.
- **What the sources say.** n8n's "Compare editions" page lists what the Community edition lacks: custom variables, environments, external secrets, external storage for binary data, log streaming, multi-main mode, team projects, SSO (SAML, OIDC, LDAP), sharing of workflows and credentials, and version control using Git. It says these are available on the self-hosted Business and Enterprise plans.
- **Nuance 1: not all of them arrive at Business.** The feature-availability notes on the individual pages give, for self-hosted n8n: SAML on Business and Enterprise; LDAP on Business and Enterprise; **OIDC on Enterprise only**; workflow and credential sharing on Business and Enterprise; Git-based source control ("Environments (Classic)") on Business and Enterprise; team projects on Business (6 projects) and Enterprise; log streaming and external secrets on Enterprise only.
- **Nuance 2: the list is longer than three items.** See the capabilities section for the ones that matter when agents call the automations (no audit stream, no Admin role, no enforced two-factor, 24 hours of workflow history).
- **Quotes.**
  - "Sharing (workflows, credentials) (Only the instance owner and the user who creates them can access workflows and credentials)"
  - "These features are available on self-hosted Business and Enterprise plans."
- **URLs.** https://docs.n8n.io/deploy/host-n8n/community-edition-features.md ; https://docs.n8n.io/deploy/host-n8n/configure-n8n/security/configure-sso.md ; https://docs.n8n.io/administer/manage-users-and-access/verify-user-identity/use-oidc.md ; https://docs.n8n.io/administer/manage-users-and-access/verify-user-identity/connect-ldap.md ; https://docs.n8n.io/administer/manage-credentials/share-credentials-securely.md ; https://docs.n8n.io/build/manage-workflows/share-with-others.md ; https://docs.n8n.io/administer/use-source-control-and-environments.md ; https://docs.n8n.io/administer/manage-users-and-access/organize-work-in-projects.md
- **Why it matters.** The proposal states the gaps honestly. "No sharing" has a practical consequence it does not spell out: on the Community edition a workflow or credential is visible only to its creator and the instance owner, so a "software team" of several builders cannot co-own automations without sharing one account or paying for Business.

### A2a. "Widest integrations"

- **Proposal:** "Best: widest integrations, Claude and MCP nodes both ways"
- **Status:** partly_wrong. It holds among the self-hostable options on n8n's own count; it does not hold against Zapier and Make, which are in the same table.
- **Depth, source, date:** first_hand for the count of n8n's documented built-in nodes; snippet for every vendor's headline number. Search results seen 2026-12-15 and 2026-12-16.
- **What the sources say.**
  - **n8n, built in (first_hand).** n8n's documentation index lists 276 app-node pages, 91 trigger-node pages, 69 core-node pages and 324 credential pages.
  - **n8n, headline (snippet).** n8n's integration category pages say "2,000+ integrations"; its partner-built listing shows 1,266 community and partner nodes; its enterprise page says 500+ integrations. These count different things.
  - **Zapier (snippet).** Zapier's own comparison page lists 9,000+ apps.
  - **Make (snippet).** 3,000+ apps on Zapier's comparison page; a third-party guide says 1,800+.
  - **Activepieces (snippet).** Its own catalogue post gives 772 pieces as of 30 October 2026.
  - Windmill and Workspace Studio: no comparable count found.
- **Caveat.** Vendors count differently (apps, nodes, pieces, community contributions), so the figures are not like for like. On any of them Zapier's catalogue is several times n8n's.
- **URLs.** https://docs.n8n.io/llms.txt ; https://n8n.io/integrations/ ; https://n8n.io/enterprise/ ; https://zapier.com/compare/ ; https://www.activepieces.com/blog/activepieces-integrations-list-for-2026-by-category
- **Why it matters.** "Widest" is offered as the reason n8n is "Best". The accurate version is "widest among the tools we can host ourselves".

### A2b. "Claude and MCP nodes both ways"

- **Proposal:** "Claude and MCP nodes both ways"
- **Status:** confirmed
- **Depth, source, date:** full_text. Vendor documentation. Living pages, read 2026-12-15 and 2026-12-16.
- **What the sources say.**
  - **Claude.** An "Anthropic" node (message a model, analyse documents and images, manage files, generate and improve prompts) and an "Anthropic Chat Model" sub-node for agents.
  - **n8n as MCP server, per workflow.** The MCP Server Trigger node. It supports SSE and streamable HTTP, not stdio. Authentication options: none, bearer, header, or n8n user sign-in over OAuth2.
  - **n8n as MCP server, instance-wide.** A built-in "instance-level MCP" server: switched on per instance by an owner or admin, then per workflow; clients connect with OAuth or a personal API key; connected clients can be listed and revoked. Its tools include `search_workflows`, `execute_workflow`, `publish_workflow` and `list_credentials`.
  - **n8n as MCP client.** The MCP Client node (use an external server's tools as workflow steps) and the MCP Client Tool node (give them to an agent).
  - None of these pages carries a plan restriction. n8n's documentation states its convention: a feature with no availability note is on every plan and edition.
- **Quotes.**
  - "Use the MCP Server Trigger node to allow n8n to act as a Model Context Protocol (MCP) server, making n8n tools and workflows available to MCP clients."
  - "The MCP Client node is a Model Context Protocol (MCP) client that allows you to use the tools that are exposed by an external MCP server."
  - "Use the Anthropic Chat Model node to use Anthropic's Claude family of chat models with conversational agents"
- **Bearing on the proposal's second "limit".** n8n's own troubleshooting list supports "claude.ai can't reach a VPN-only server": "Ensure that your n8n instance is publicly accessible if you are using cloud-based MCP clients."
- **URLs.** https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-langchain.anthropic.md ; https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.lmchatanthropic.md ; https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcptrigger.md ; https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.mcpclient.md ; https://docs.n8n.io/integrations/builtin/cluster-nodes/sub-nodes/n8n-nodes-langchain.toolmcp.md ; https://docs.n8n.io/connect/connect-to-n8n-mcp-server.md ; https://docs.n8n.io/connect/connect-to-n8n-mcp-server/mcp-server-tools-reference.md ; https://docs.n8n.io/administer/understand-feature-availability.md
- **Why it matters.** This is the technical basis for "the agents call the automations", and it checks out.

### A3. Security record

- **Proposal:** "n8n has the worst security record of the group: 254 advisories since 2025, two exploited in the wild."
- **Status:** mostly_right. The direction is well supported. The exact count could not be confirmed first-hand, "two" depends on whose list is used, and "worst of the group" rests on one comparator.
- **Depth, source, date:** snippet. GitHub (through search only), CISA's alert, security vendors and third-party trackers. Search results seen 2026-12-15 and 2026-12-16.
- **The count.**
  - One search rendering of n8n's GitHub security page shows the tab counter "Security and quality 254 (254)". A second search could not reproduce a total.
  - Third-party counts, all taken from GitHub, fit that figure to within a few. One analysis gives 14 advisories in 2025 and 196 from 1 January to 5 October 2026, 210 in all, which also shows the repository's advisories begin in 2025. Another counted 225 in late October. A third counted 228 in 2026 alone by late November (19 critical, 99 high, 108 medium, 2 low). After that came one high-severity advisory on 26 November and a batch of eight on 10 December.
  - My arithmetic from those figures: 14 + 228 + 1 + 8 = 251. So 254 is plausible, not confirmed.
- **"Two exploited in the wild".**
  - **CISA lists one.** CVE-2025-68613, a remote code execution flaw in workflow expression evaluation, was added to CISA's Known Exploited Vulnerabilities catalogue on 11 March 2026, reported as the first n8n entry.
  - **VulnCheck lists another.** CVE-2026-21858 was added to VulnCheck's own exploited list on 9 January 2026 on the evidence of its honeypots. VulnCheck, CIRCL, OpenCVE and a check of the CISA catalogue version dated 4 December 2026 say it is not in CISA's list. Two sources (Wiz and one blog) say it is; I could not open CISA's catalogue to settle it.
  - **Some sources count more.** A Cloud Security Alliance research note of March 2026 names CVE-2025-68613, CVE-2026-27577 and CVE-2026-27493 as under active exploitation.
- **"Worst of the group".** The only comparator count I found is for Activepieces: 8 advisories between 5 May and 5 November 2026 (1 critical, 3 high, 4 moderate), from a third-party hosting blog. No count was found for Windmill. Zapier, Make and Workspace Studio are closed cloud services with no comparable public advisory list, so the comparison cannot be made for them.
- **Two cautions for the reader.** Advisory counts also reflect how much scrutiny a project gets and how it discloses; n8n publishes an advisory for each fix. And several of the 2026 advisories need only an ordinary signed-in member account (for example the 10 December advisory titled "Prototype Pollution via Item Data Paths Allows Members to Execute Code on the Host"), which is why the proposal's "keep builder accounts few" is a relevant control.
- **Quotes (as reproduced in the search result).**
  - VulnCheck: "is not included in CISA KEV, despite strong evidence it is being exploited in the wild"
  - Third-party count: "so far in 2026 n8n has published 228 security advisories on GitHub: 19 critical, 99 high, 108 medium and 2 low"
  - Third-party count: "The repository now carries 210 in total"
- **URLs.** https://github.com/n8n-io/n8n/security (through search only) ; https://www.cisa.gov/news-events/alerts/2026/03/11/cisa-adds-one-known-exploited-vulnerability-catalog ; https://thehackernews.com/2026/03/cisa-flags-actively-exploited-n8n-rce.html ; https://www.vulncheck.com/blog/n8n-needs-more-kev ; https://cve.circl.lu/vuln/CVE-2026-21858 ; https://brandefense.io/knowledge-hub/vulnerabilities/cve-2026-21858/ ; https://www.wiz.io/vulnerability-database/cve/cve-2026-21858 (conflicting) ; https://labs.cloudsecurityalliance.org/wp-content/uploads/2026/03/CSA_research_note_n8n_rce_ai_pipeline_attack_surface_20260312-csa-styled.pdf ; https://www.ajayk.sh/blog/workflow-automation-n8n-zapier-agents-no-code-2026/ ; https://community.n8n.io/t/security-update-10-december-2026/335101 ; https://wz-it.com/en/blog/n8n-alternative-activepieces-node-red-comparison/ . The "228" count comes from one of two third-party pages the search returned together (https://retailbox-automation.com/blog/n8n-security or https://n8n-hosting.best-choice.dk/en/n8n-updates-security-fixes/); the result did not say which.
- **Why it matters.** The proposal is candid about its own recommendation's weak point, and the substance stands. The figure should be quoted as "about 250" unless someone opens the GitHub page.

---

## Alternatives to n8n

### A4. Google Workspace Studio

- **Proposal:** "Included in Workspace Business"; "Gemini only; flows belong to one person"; "Good for personal Google-only flows; the only one that triggers on Chat messages"
- **Depth, source, date:** snippet. Google's Workspace Studio help centre and Workspace Updates posts through search. Living pages; launch post dated 3 December 2025; integrations post dated September 2026. Search results seen 2026-12-15.

**A4a. "Included in Workspace Business": confirmed.** Google's access page lists Business Starter, Standard and Plus, Enterprise Standard and Plus, and the Education editions. The December 2025 launch post also listed Enterprise Starter; the help page does not. Creating flows needs Gemini to be enabled by an administrator and a desktop browser.

**A4b. "Gemini only": unverifiable.** The AI steps in Google's help are all Gemini steps: Ask Gemini, Decide, Extract, Summarize, and Recap unread emails. "Ask a Gem" is being retired; flows that use it stop working from 1 March 2027 for business accounts. I found no Google page that says whether another model can be used, so the claim is consistent with what is documented but not settled.

**A4c. "Flows belong to one person": confirmed.** Sharing a flow gives the recipient a copy, not access to the original.

- Quote (as reproduced in the search result): "When you share a flow, it allows others to make a copy of the flow. They can't edit your original flow or find its run history."

**A4d. "The only one that triggers on Chat messages": partly_wrong.**

- **True part.** Workspace Studio has Chat starters: "When I get a chat message", "When I'm mentioned", "When someone joins a space" and "When an emoji reaction is added".
- **Not the only one.** Activepieces' Google Chat piece lists "New Message" and "New Mention" triggers. Make's Google Chat app has an instant "Watch Events" module.
- **True for two others.** Zapier's help article says there are no triggers for Google Chat, only a "Create Message" action. n8n documents a Google Chat node with actions only (member, message, space) and no Google Chat trigger (first_hand, from n8n's documentation index).
- **Open question.** How the Activepieces and Make triggers receive events is not documented in what I could see (a pull-request description calls the Activepieces ones "webhook triggers"). If they need an inbound HTTPS endpoint they would not work on a VPN-only install, in which case the proposal's point would hold in practice for a self-hosted setup. That is an inference, not a finding.
- Quote (as reproduced in the search result), Make: "The Watch Events module is an instant module that allows you to set up a webhook to instantly trigger your scenario in Make whenever a particular new event happens in Google Chat."

**Not a claim, but worth knowing: Studio is no longer limited to Google.** A September 2026 update added custom starters and steps, a "send a webhook" step (an outbound HTTP request to a fixed URL, off until an administrator allows it) and beta third-party integrations: "Asana, Confluence, Hubspot, Jira, Mailchimp, Quickbooks, Salesforce, and Slack".

- **URLs.** https://support.google.com/workspace-studio/answer/16782648 ; https://workspaceupdates.googleblog.com/2025/12/workspace-studio.html ; https://support.google.com/workspace-studio/answer/16431105 ; https://support.google.com/workspace-studio/answer/17176254 ; https://support.google.com/workspace-studio/answer/18336943 ; https://support.google.com/workspace-studio/answer/16766368 ; https://support.google.com/workspace-studio/table/17176961 ; https://workspaceupdates.googleblog.com/2026/09/automate-workflows-with-custom-starters-and-steps-third-party-integrations-and-webhooks-in-Workspace-Studio.html ; https://support.google.com/workspace-studio/answer/16521900 ; https://www.activepieces.com/pieces/googlechat ; https://apps.make.com/google-chat ; https://help.zapier.com/hc/en-us/articles/27757653667597-How-to-get-started-with-Google-Chat-on-Zapier ; https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.googlechat.md
- **Why it matters.** The proposal's division of labour (n8n for the software team, Studio for staff) rests partly on Studio being the only route to Chat-triggered flows. For a VPN-only setup that may still be true in practice, but the table states it as a fact about the products.

### A5. Activepieces, Windmill, Zapier and Make

- **Depth, source, date:** snippet throughout. For Activepieces the sources are mostly its own 2026 blog posts; for Windmill they are third-party reviews; for Make its help centre; for Zapier third parties. Search results seen 2026-12-15.

**A5a. Activepieces "MIT core": confirmed.** The Community Edition is MIT-licensed; enterprise directories are licensed separately. I did not confirm the enterprise licence text.

**A5b. Activepieces "SSO costs $200/month": mostly_right.** That is the price of the cloud "Team" plan (50,000 credits, 25 users, SSO); Free and Plus have no SSO. For a self-hosted install, which is what the proposal's VPN-only rule implies, the free Community edition has no SSO, and self-hosted enterprise licences are quoted by sales with no public price. So $200 a month is the cheapest published route to SSO, but not on your own server.

- Quote (as reproduced in the search result): "Self-hosted enterprise licences and SSO beyond the Team plan go through activepieces.com/sales."

**A5c. Windmill "AGPL": confirmed.** The core is AGPLv3; the distributed images and some enterprise features include proprietary code.

**A5d. Windmill "SSO for 10 users at most": confirmed** by several third-party sources, which say the Community Edition allows single sign-on for up to 10 users. Some add a 50-user cap overall, and one says SAML is Enterprise only. Windmill's own pricing page was not opened.

**A5e. Zapier, Make "Cloud only": confirmed.** Make's "on-premise agent" is a connector that lets a hosted scenario reach an application on a private network; it is not a self-hosted Make. Third parties say Zapier publishes no self-hosted edition; I did not see Zapier say so itself.

- Quote (as reproduced in the search result), Make help: "Currently, Make supports only HTTP Agent application for the On-prem agent usage."
- **URLs.** https://www.activepieces.com/blog/activepieces-open-source-license-what-is-free-2026 ; https://www.activepieces.com/blog/activepieces-sso-cost-plans-and-pricing-for-2026 ; https://www.activepieces.com/blog/activepieces-self-hosted-pricing-plans-and-costs-2026 ; https://dailyaifixs.com/blog/windmill-pricing-2026-the-free-self-host (third party) ; https://softpello.com/software/windmill/ (third party) ; https://help.make.com/on-premise-agent ; https://www.activepieces.com/blog/zapier-self-hosted-options-and-alternatives-2026 (competitor) ; https://alternativeto.net/software/zapier/
- **Why it matters.** The alternatives table is accurate at the level of detail it gives. The one figure a reader could misapply is the $200, which is a cloud price in a proposal that rules cloud out.

### A6. Google events and the VPN

- **Proposal:** "Three limits apply whatever we pick: Google can't push events into the VPN. Gmail, Drive and Calendar triggers poll on a schedule, and Google Chat events are pulled through Pub/Sub."
- **Status:** mostly_right. The first sentence is right for webhooks. The second describes n8n's built-in triggers, not a limit that applies "whatever we pick", and the Pub/Sub route it reserves for Chat also exists for Gmail and Drive.
- **Depth, source, date:** full_text for n8n's documentation (read 2026-12-15 and 2026-12-16); snippet for Google's developer documentation. Drive events through the Workspace Events API became generally available on 18 May 2026.
- **What the sources say.**
  - **Webhook push needs a public endpoint.** Google's Calendar push documentation requires an HTTPS callback with a valid certificate; self-signed certificates are rejected. Drive's older watch methods also use a webhook callback URL. A VPN-only host cannot receive these.
  - **n8n's Gmail and Drive triggers poll.** n8n's documentation says so. The Google Calendar Trigger page lists its events but does not say how it gets them.
  - **Chat through Pub/Sub.** Google documents this exact pattern for Chat apps behind a firewall: Chat publishes to a Pub/Sub topic and the app pulls from a subscription, so no inbound connection is needed. Such apps can only send and receive asynchronous messages (no dialogs).
  - **The same route exists for Gmail and Drive.** Gmail's `users.watch` publishes mailbox changes to a Pub/Sub topic, which can have a pull subscription; the watch must be renewed at least every 7 days. Drive events can be subscribed to through the Workspace Events API, which also delivers to Pub/Sub. I found no equivalent for Calendar.
  - **n8n has no built-in piece for the Pub/Sub route.** Its documentation index has no Google Chat trigger and no Pub/Sub node (first_hand: a search of the node indexes returned nothing). So "Google Chat events are pulled through Pub/Sub" is something the team would have to build or source for n8n, not something n8n provides.
- **Quotes.**
  - n8n, Gmail Trigger (full_text): "Message Received: The node triggers for new messages at the selected Poll Time."
  - n8n, Google Drive Trigger common issues (full_text): "The Google Drive Trigger node polls Google Drive for changes at a set interval (once every minute by default)."
  - Google, Chat with Pub/Sub (as reproduced in the search result): "This architecture is useful if your organization has a firewall, which can prevent Chat from sending messages to your Chat app."
  - Google, Calendar push (as reproduced in the search result): "the Google Calendar API is able to send notifications to this HTTPS address only if there's a valid SSL certificate installed on your web server"
- **URLs.** https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.gmailtrigger.md ; https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.googledrivetrigger/common-issues.md ; https://docs.n8n.io/integrations/builtin/trigger-nodes/n8n-nodes-base.googlecalendartrigger.md ; https://docs.n8n.io/integrations/builtin/app-nodes/n8n-nodes-base.googlechat.md ; https://developers.google.com/workspace/chat/quickstart/pub-sub ; https://developers.google.com/workspace/gmail/api/guides/push ; https://developers.google.com/workspace/drive/api/guides/events-overview ; https://developers.google.com/workspace/drive/release-notes ; https://developers.google.com/workspace/calendar/api/guides/push
- **Why it matters.** It bears on the reviewer's ingestion critique: event-driven ingestion from Gmail and Drive into a VPN-only system is possible without opening a port, through Pub/Sub, but the proposal presents polling as the only option and n8n does not ship the pieces for the alternative.

