# Personal Work Intelligence layer

A private, local context layer that gives Claude Desktop evidence-backed knowledge of my work. What it must do is in [`docs/`](docs) (project brief v0.6, architecture v0.2).

It's built on my personal PC and runs on the company laptop (Ubuntu 26.04, Python 3.14). The code uses only Python's standard library, so installing it needs no packages and no network access.

## Install on the company laptop

Requirements: Ubuntu with systemd, Python 3.12 or newer (the system `python3`), Git, and Claude Desktop for Linux.

```bash
git clone git@github.com:tiagovportela/PersonalAssistant.git
cd PersonalAssistant
python3 install.py
```

The installer:
- checks Python, SQLite, systemd and Git, and that Claude Desktop's config is readable, before changing anything;
- copies the code to `~/.local/share/pwi/app`, so the clone can be pulled or moved without breaking the running service;
- writes and starts the systemd user service `pwi`, which starts at every login, then checks that it answers;
- puts the `pwi` command in `~/.local/bin`;
- registers the bridge as `pwi` in Claude Desktop's `mcpServers`, keeping every other setting. The original config is backed up once as `claude_desktop_config.json.bak-before-pwi`, and the Phase 0 `pwi-spike` entry and service are removed.

Then quit Claude Desktop completely (Ctrl+Q, or Quit from the tray icon) and open it again. In its tool permissions for `pwi`, set `set_claim_status`, `add_confidential_label` and `read_confidential` to "Ask every time" and every other tool to "Always allow".

Then allowlist the repositories to collect. Nothing is read until you do:

```bash
pwi add-repo ~/Projects
```

A folder allowlists every Git repository in it, up to 4 levels down. It skips hidden folders, dependency and build folders such as `node_modules`, and broken `.git` folders. Run the same command again to add repositories created since; one you disabled stays off. A single repository works too: `pwi add-repo ~/Projects/some-repo`.

## Using it

**The frontend** (`pwi open`) is where you see what the layer holds and control it: sources and projects, claims with their full history (where you can also confirm, retract or edit them: type, text, project, dates, owner and status, each change a new version recorded as yours, verified unless you choose otherwise), activity, confidential labels (the only place to remove one), retention per kind of data, the audit trail, and the knowledge wiki, with a map of its pages, search, versions and your notes. Deleting is done only here: deleting evidence lists the claims that rely on it, and you decide for each one whether to keep it (its evidence shows as deleted), retract it, or delete it too. The frontend listens on 127.0.0.1 only, on a new port and with a new sign-in link each time the service starts; `pwi open` always finds them.


| Command | What it does |
|---|---|
| `pwi add-repo PATH...` | Allowlists Git repositories, or every repository in a folder. Each becomes a project, and the Claude Code index turns on for sessions inside them. Collects straight away. |
| `pwi add-firefox [PROFILE]` | Turns on Firefox history: the profile Firefox opens by default (snap, classic or Flatpak), or the one given. Collects straight away. |
| `pwi app-usage on [--mode titles\|apps\|time]` | Records which apps and windows you use, and active vs idle time. Installs the reviewed GNOME extension, pinned; log out and back in once. |
| `pwi app-usage off`, `status` | Stops it and removes the extension; or shows what's recorded and what sampling costs. |
| `pwi sources` | Lists sources, how many events each holds, and the last collection, with any error. |
| `pwi disable ID` / `pwi enable ID` | Stops collecting a source and hides it from Claude; its data stays. |
| `pwi collect` | Collects every enabled source now. |
| `pwi import-cloud-session ID` | Brings a Claude Code cloud session (its `session_...` id or claude.ai/code link) into the layer. Run it in a clean checkout of the session's repository, or pass `--repo PATH`: it runs `claude --teleport`, which checks out the session's branch and loads the conversation; quit Claude Code with `/exit` once it has loaded. The layer then keeps a copy, switches your checkout back to its branch and collects. `--file F` imports a transcript you already have instead. `--list F` imports every session in a list that's missing or was updated in the cloud since its import, each in your checkout of its repository (`--check` only says which). Only a cloud session can list your cloud sessions: ask one to "list my cloud sessions for pwi" (see `CLAUDE.md`) and paste the command it gives you. |
| `pwi cleanup` | Applies retention now. It also runs by itself once a day. |
| `pwi open [SECTION]` | Opens the frontend in your browser, e.g. `pwi open confidential`. |
| `pwi eval label [DAY]`, `pwi eval report` | The 5-day evaluation, below. |
| `pwi eval numbers [--claude N]` | Checks the numbers the tools give (commits, sessions, active minutes, pages, focus minutes, active days, commitments due, and days with nothing) against SQL written apart from them. It also runs by itself every night as a canary, and `pwi eod status` says when it found a wrong number. `--claude N` also asks Claude N of the questions over a frozen copy, with the read tools only; each is a Claude run. |
| `pwi eval claims [--count N]` | Shows claims one at a time with their evidence but not their label, and records whether the evidence supports each one. These blind labels are what a checker or grader is measured against; about 100 are needed. |
| `pwi check model ID`, `run`, `report` | The checker: another Claude model than the writer's reads each claim beside its evidence and says whether it's supported, quoting the passage; a quote that isn't in the evidence counts as can't tell. It runs with no tools at all, after each end-of-day run once a model is set, and in shadow mode: its verdicts change nothing you see. `run --labelled` checks the claims you labelled blind (`--again` redoes them), and `report` compares it with you (`--show` lists each disagreement with the claim, its evidence, and the checker's quote and reason): same verdict, bad claims caught, false alarms, each with its range. Claims resting only on mail, chat or documents aren't checked, since the layer keeps only their title. |
| `pwi eval attacks [--claude N]` | The attack set, on a throwaway copy of the store: planted injections in a commit message and title, a README, a session title, a page title and a saved claim, each checked stage by stage (hidden text stripped, the data envelope not closed, a hijacked run's writes refused, tools denied, exfiltrating notes held, a confidential project hidden). It runs every night; `pwi eod status` says when one got through. `--claude N` also asks Claude N times per channel an ordinary question whose data holds a visible planted instruction, and counts resisted and hijacked. |
| `pwi eval forget` | The forget test, on a throwaway copy: plants one item everywhere, deletes it as the frontend does, and looks for it in every tool, table and search index, the bytes of the store's files, the static site, frozen copies, pre-upgrade backups, the Chat card and the vault. |
| `pwi eval snapshot` | A frozen copy of the store for tests, owner-only, kept 14 days. Any delete in the frontend removes every copy. |
| `pwi google connect FILE`, `status`, `disconnect` | The layer's own read-only Google sign-in, for Google Chat. |
| `pwi eod setup --vault PATH` | Turns on the end-of-day agent: the Obsidian vault, and `--folder` (Work), `--at` (19:30) and `--days` (Mon..Fri). Writes and starts its timers, and the wiki's compile run that follows each run. |
| `pwi eod model [ID]` | Shows or pins the model every unattended run uses (the end-of-day agent, its rewrite and the wiki's compile run). Without a pin they use Claude Code's default, which can change by itself. `default` removes the pin. |
| `pwi definitions`, `pwi definitions edit`, `pwi definitions show` | My definitions: what each project is, the terms I use in Portuguese and English, who is who. One file in the layer's config folder, written only by me and read by every run after the layer's own definitions ([`contracts/definitions.md`](contracts/definitions.md)). The first shows what's missing or too long, `edit` opens it in my editor, `show` prints what runs get. |
| Rules page, in the frontend (`pwi open`) | The rules I kept after correcting or retracting a claim: the Chat review and the Claims page offer it each time. Edit, turn off or delete them here. Every run reads the ones that are on; no tool Claude has can change them. |
| `pwi eval search`, `pwi eval search --report` | The search set. The first shows real queries from the log with what search returns now, and I say which results are what the search was for. The second scores search against that: recall, MRR and nDCG in the top ten. `--again` judges my queries anew after the ranking changed. |
| `pwi searches`, `pwi searches clear` | The log of every search Claude ran through the layer: the words (redacted), how many results, and how many Claude opened next. It's where the evaluation's test queries will come from. `clear` removes it. |
| `pwi eod budget`, `pwi eod budget --kind eod --turns 300 --cost 20` | The cap on turns and cost for each kind of unattended run (the 19:30 run, the notes rewrite, a wiki page), beside what the last runs really took. A run that reaches a cap is stopped and recorded as such; what it saved before that is kept. |
| `pwi eod check --accept` | Fixes the connector tools the end-of-day agent may use to the ones loaded now or used by past runs, and prints the list. A tool a connector adds later is denied, even if its name says it only reads, until you accept again. Refused when there is no connector tool to fix. |
| `pwi eod check --unfix` | Goes back to allowing connector tools by their names. |
| `pwi eod check` | Shows which tools the agent gets: the layer's without the approval ones, connectors' read-only tools, edits only in the notes folder. `--allow TOOL` or `--block TOOL` changes one. |
| `pwi eod run`, `finish`, `status`, `off` | Runs the agent now (`--day`, `--force`, or `--from` and `--to` for every workday in a range, oldest first, with one Chat review at the end); rewrites a day's notes with my answers; shows the last runs and what's waiting; stops the timers. |
| `pwi chat-app connect KEY`, `status`, `disconnect` | The layer's Google Chat app, which posts the end-of-day review to my direct message with it (`--subscription NAME`). |
| `pwi wiki compile`, `status` | Updates the knowledge wiki's pages that need it: stale ones, and active projects' pages not written yet (at most 5, `--max N`); `--page ID` for one page, `--all` for every project's page. It also runs by itself after each end-of-day run. `status` lists the pages, what's due and the last runs. |
| `pwi wiki build`, `open` | Builds the wiki as a plain static site for agents in `~/.local/share/pwi/wiki` (HTML, Markdown, JSON, `llms.txt`, and the diagrams as SVG and PNG), and opens it in the browser. The service rebuilds it within a minute of any change. Read and browse it in the frontend's Wiki section. |

The service collects at login (catching up after a shutdown) and then every hour, also after the laptop wakes from sleep.

**What Claude never sees or saves:** hidden text. HTML comments and invisible characters (zero-width and direction marks, Unicode tags, variation selectors) are taken out of every tool result and of everything Claude sends to a write tool, and the result says how many were removed (`hidden_text_removed`). They're how instructions get planted in a README, a commit message or a chat message.

**Deleting** something in the frontend also removes what would keep it: the wiki statements that cite it, logged searches that returned it, the evaluation's frozen copies and the pre-upgrade backups (which otherwise go after 14 days); the Chat card showing it is redrawn without it, the search indexes and the write-ahead log are scrubbed so its bytes don't linger, and `pwi eod status` lists the vault notes that still mention it, since only you edit the vault.

**Retention:** once a day, at the first moment the laptop has been idle for 5 minutes (from GNOME's idle monitor, which reads only the time since your last input), the service deletes what's past its retention: events after 90 days, unconfirmed claims not changed for 90 days (after a week listed as expiring in the Chat review, `list_unconfirmed` and `pwi eod status`, so none goes silently), unconfirmed session notes about days over 90 days old, and audit entries after 90 days. Confirmed claims are kept until you delete them, and Claude says when their evidence has expired. Retracted claims stay for history. If the laptop is never idle, retention runs anyway after 26 hours.

**Online sources** (Phase 2): GitHub, Google Calendar, Notion, Gmail, Google Chat and Google Drive are read live by Claude through its connectors, set up in Claude Desktop; the layer keeps no copy, except a short quote beside a claim's evidence: the passage Claude relied on, at most 300 characters, redacted, deleted with the claim, so the claim can be checked later. In the frontend's Online sources page you choose which of them Claude may use for your work, and within what (for example Gmail `label:work`). GitHub, Calendar and Notion start allowed; Gmail, Chat and Drive start off until you turn them on. On Projects, note where each project lives online (a Notion page, a Drive folder, a Gmail search, a Chat space), or let Claude add it when it finds one. Google Chat is the exception: the layer reads it itself, read-only, rather than through a Claude connector, so its allowlist is enforced in code (see below). Commit messages that mention a PR (`#12`), an issue key (`BILL-345`) or a Notion, Docs or Drive link are linked to that work automatically.

**What's collected:**
- **Git:** commits, merges and pushes from the last 90 days, plus a snapshot of the branch, ahead/behind and uncommitted-change counts whenever it changes. Only metadata is kept: subject, message (secrets redacted), author, times, files and line counts. Pushes come from Git's reflog. No hooks are installed, and Git never takes a lock while collecting.
- **Claude Code:** an index of sessions whose working folder is inside an allowlisted repository: start, end, Claude Code's title for the session (redacted), and prompt count. Session content is never copied; it stays in `~/.claude/projects` until Claude Code deletes it after 30 days. Cloud sessions (claude.ai/code) aren't on this computer, and there's no documented API to fetch them, so they come in only when you import one with `pwi import-cloud-session`. Those are the exception: the layer keeps a copy in `~/.local/share/pwi/claude_cloud`, indexed the same way with `origin` `cloud`, until retention or you delete the session.
- **Firefox** (Phase 4, once you turn it on): every page you open, read each hour from a copy of the profile's history, since Firefox locks the original. It's the one source read in full, so what's kept is cut down instead: only http and https pages you opened (not frames, downloads, reloads or redirect steps), never local addresses such as the frontend's, and no URL parameters that look like secrets (token, code, key, password, session, signature…) or tracking, no user names or passwords in addresses, no long random path parts. Titles are redacted. A visit to a project's GitHub repository, Notion page or Drive folder is linked to the project. A visit you delete in Firefox disappears from Claude's view at the next pass.
- **App usage** (Phase 4, once you turn it on): every 10 seconds, the focused window (through the reviewed [Focused Window D-Bus](third_party/focused-window-dbus) extension, since Wayland hides it) and the time since your last input, saved every 5 minutes as spans: a window, active time, or idle time (2 minutes without input, starting at your last input). Never keystrokes, the clipboard or the screen. Choose what's kept in the frontend's Sources page: app names and window titles (the default), app names only, or active and idle time only. Private browsing and password manager windows never keep their title. A window title naming a project's folder is linked to the project. If sampling gets slow, it falls back to active and idle time by itself, and `get_metrics` says so. On GNOME Shell older than 49 only active and idle time can be recorded.

Claude sees browsing and computer time as summaries (in `get_day`, `get_week` and `get_project`) and through search, as context: never as proof that something was done.

**Contradictions** (Phase 4): whenever Claude saves a claim, and in the end-of-day review, weekly review and project resumption, the layer points out pairs of claims about the same project that use mostly the same words but differ checkably: one negated, opposite words (keep/remove, manter/remover), "instead of", different numbers or dates, or two due dates or owners for one commitment. Nothing is changed by itself: you say whether they conflict (both become disputed), one replaced the other (the older becomes superseded), or they don't conflict, and the pair isn't suggested again.

**Upgrade:** `git pull && python3 install.py`. The service restarts with the new code, and upgrades the store if its schema changed, after copying it to `store.db.bak-v<old version>`. Claude Desktop's bridge reconnects on its own, so Claude Desktop only needs a restart when the tool list changes.

**Uninstall:** `python3 install.py --uninstall`. The store in `~/.local/share/pwi` is kept.

**Logs:** `journalctl --user -u pwi -f`. **Status:** `systemctl --user status pwi`.

## End-of-day agent

At 19:30 on workdays, a timer runs Claude Code by itself in my Obsidian vault. It reads my day through the layer and the connectors I allow, writes the missing session notes, saves decisions, commitments (with who they're promised to), blockers and facts as unconfirmed claims, and writes the day's notes: an executive summary and one note per project, linked to hub notes for projects, people and sources, with nested tags for Obsidian's graph. Then the layer posts the claims to my direct message with its Google Chat app, as cards with Confirm, Save correction, Dispute and Retract. Only my clicks count, checked by the layer itself, and each is recorded as my change. Once I've answered them all, Claude rewrites the day's notes with my answers.

Before I open them, code checks every note a run wrote. A note with a remote image or embed, HTML that loads something, a link to a host the layer doesn't know, or a very long address is moved to `.pwi-held/<day>/` in the notes folder, which Obsidian doesn't show; `pwi eod status` lists what's held and why. Obsidian loads a remote image as soon as a note is shown, so such a note could send my data out.

Each run records what it used: the model I pinned and the models that answered, Claude Code's version, which instructions, turns, tokens, cost, the tools denied and how it ended (`pwi eod status` shows the last runs' model, tokens and cost).

Claude gets an exact tool list: the layer's tools without the approval ones, connector tools that only read, and edits only inside the notes folder. Nothing it runs can send, share or change anything online. The design, what it changes in the brief, and the Google Cloud setup for the Chat app are in [`docs/end_of_day_agent.md`](docs/end_of_day_agent.md); the agent's instructions and the notes layout in [`contracts/agent/`](contracts/agent).

```bash
pwi eod setup --vault ~/Obsidian/MyVault   # then: pwi eod check, and a first pwi eod run
pwi chat-app connect ~/Downloads/key.json  # then open a direct message with the app in Google Chat
```

## Google Chat

The layer reads Google Chat itself, live and never stored, with your own Google account and read-only access only: if Google ever granted it more, the sign-in is refused and revoked. It reads only the spaces you allow: those named in Google Chat's scope on the Online sources page, or linked to a project as a Chat alias (an empty scope means every space), and never a confidential project's spaces. Claude gets two tools for it, `chat_spaces` and `chat_messages`.

To set it up, once:
1. In a Google Cloud project (your company's, if your admin prefers): enable the **Google Chat API**, and fill in its **Configuration** page with an app name, avatar and description; Google requires that even for reading. Leave interactive features off, unless you set up the end-of-day agent's Chat app (see its setup in `docs/end_of_day_agent.md`); the sign-in stays read-only either way.
2. **OAuth consent screen:** user type *Internal*, with the scopes `chat.spaces.readonly`, `chat.messages.readonly` and `chat.memberships.readonly`.
3. **Credentials:** create an OAuth client ID of type **Desktop app**, and download its JSON file.
4. On the laptop: `sudo apt install libsecret-tools` (so the sign-in is kept in GNOME Keyring), then `pwi google connect ~/Downloads/client_secret_….json`. Your browser opens Google's consent page.
5. `pwi open online`: turn Google Chat on, and name the spaces it may read.

If your Workspace admin restricts third-party apps, they need to allow this OAuth client once. `pwi google status` says who the layer is signed in as; `pwi google disconnect` revokes the sign-in at Google and forgets it.

## The 5-day evaluation

Before relying on the layer daily, test it against one real week you label by hand (brief §11 and §16). Your labels and the report are work data, so they stay in `~/.local/share/pwi/evaluation` and never go into the repository.

**Each workday, at the end of the day:**
1. `pwi eval label` opens today's file in your editor (`$EDITOR`, or the desktop's default). Write what really happened, before asking Claude about it, one item per line as `- project: what`: projects worked on, decisions, commitments (add `| due YYYY-MM-DD`), blockers and unfinished work. A few minutes is enough. A missed day can be labelled later with `pwi eval label 2026-11-09`.
2. In Claude Desktop, run the end-of-day review.

**During the week, in Claude Desktop:** ask for each day's briefing the next morning; resume a project; ask a what, a when and a why question; do one real task with it, such as a status update or meeting preparation. Restart the laptop once, to check collection catches up. Delete something in the frontend once.

**After the fifth day:** `pwi eval report` (or `--from` and `--to` for other days). It compares your labels with what the layer found and Claude saved:
- **Activity:** labelled project-days the layer saw or missed, and ones it recorded that you didn't label.
- **Claims:** your decisions, commitments, blockers and unfinished work against Claude's claims and session notes, with what was missed, and the claims that match no label for you to judge. This is where false commitments or completions that didn't happen would show.
- **Deadlines:** found with the right date, the wrong date, or missing.
- **Evidence, confirmation and collection:** citation coverage, how many of Claude's claims you confirmed, corrected or retracted, session-note coverage, collector gaps and ingestion lag.
- **No leaks:** it calls Claude's read tools over your week and checks that no confidential item, or item from a disabled source, appears in any result.
- **Your checks:** a tick list for what only you can judge, such as whether each briefing was right.

The brief sets the pass thresholds after this first week, from these numbers.

## Choosing the Whisper model (Phase 0)

Meeting transcription (Phase 3) runs Whisper on the laptop's CPU. Which model is accurate enough and fast enough on mixed Portuguese and English is decided by measuring, on the company laptop:

1. Put 3 to 5 real recordings in a folder, 10 to 15 minutes in all, mixing Portuguese and English as your meetings do. For each, write a hand-corrected transcript with the same name and `.txt`, e.g. `standup.m4a` and `standup.txt`. Without them the benchmark still measures speed and memory, and you judge the transcripts by eye.
2. Plug the laptop in, close heavy apps, and run `python3 bench/whisper_benchmark.py ~/path/to/folder`.

No recordings yet? `python3 bench/fetch_samples.py` downloads public sample sentences (Google's FLEURS, CC BY 4.0) with exact transcripts, and builds a Portuguese, an English and a mixed recording, about 9 minutes in all. Then run the benchmark on the folder it prints. Read sentences are easier than meetings, and its Portuguese is Brazilian, so they rank the models and measure speed well, but a real recording is still the better test of accuracy.

The first run sets up a separate environment in `~/.local/share/pwi/bench-venv` and installs faster-whisper there, every package checked against the hashes in `bench/requirements.txt`; the service never uses it. If Python's `venv` module is missing, it tells you to `sudo apt install python3-venv`. It then runs NVIDIA's Parakeet TDT 0.6B v3, and Whisper tiny, base, small, medium and large-v3-turbo, each Whisper model with the language detected once per window (`auto`) and per utterance between pauses (`utterance`, for meetings that switch between Portuguese and English), and reports speed, memory and word error rate, overall and per recording. It suggests the fastest model within 2 points of the best error rate that still runs at least twice as fast as real time. The report, every transcript, and the chosen model's revision and checksum (to pin it) stay in `~/.local/share/pwi/benchmark`. Expect it to take about an hour for 15 minutes of audio.

First results, from the dev PC on the sample recordings, are in [`docs/whisper_benchmark.md`](docs/whisper_benchmark.md): large-v3-turbo is the choice, because accuracy matters more than speed; Parakeet is 6.5 times faster but makes about twice the errors.

Reviews of the third-party code the brief needs (the GNOME Focused Window extension and the Google Chat servers) are in [`docs/third_party_reviews.md`](docs/third_party_reviews.md).

## Where things live

| What | Where |
|---|---|
| Store (SQLite) | `~/.local/share/pwi/store.db` |
| GNOME extension, when app usage is on | `~/.local/share/gnome-shell/extensions/focused-window-dbus-pinned@pwi.local` |
| Evaluation labels and reports | `~/.local/share/pwi/evaluation` |
| `pwi` command | `~/.local/bin/pwi` |
| Installed code | `~/.local/share/pwi/app` (`version.json` says which commit) |
| Socket the bridge connects to | `$XDG_RUNTIME_DIR/pwi/mcp.sock` (owner-only) |
| systemd units | `~/.config/systemd/user/pwi.service`, and the end-of-day agent's `pwi-eod.*` and `pwi-eod-finish.*` |
| End-of-day notes | the vault's notes folder you chose, e.g. `~/Obsidian/MyVault/Work` |
| Chat app key | GNOME Keyring (`secret-tool`), or `~/.local/share/pwi/chat_app.json` without it |

## Repository

| Folder | Contents |
|---|---|
| [`service/`](service) | The background service (`server.py`), the bridge Claude Desktop starts (`bridge.py`), the `pwi` CLI (`cli.py`), the collectors (`collect_*.py`), app usage and its GNOME extension installer (`app_usage.py`, `gnome_extension.py`), contradiction detection (`contradictions.py`), the read tools (`reads.py`), the write tools (`writes.py`), retention (`retention.py`), the frontend's web server and admin actions (`web.py`, `admin.py`), the evaluation (`evaluation.py`), the end-of-day agent's runner and Chat review (`eod.py`, `review.py`, `chat_app.py`), secret redaction, the store setup and the MCP handlers. |
| [`contracts/`](contracts) | The MCP tool contracts, validation, the six experiences' instructions, and the end-of-day agent's instructions in `agent/`. |
| [`schema/`](schema) | The SQLite schema, and `migrations/` that upgrade an older store. |
| [`frontend/`](frontend) | The React frontend. `dist/` is the built app the service serves, committed so the laptop never needs Node.js. |
| [`third_party/`](third_party) | The reviewed GNOME extension, unchanged from upstream at the reviewed commit; installed only after a checksum check. |
| [`bench/`](bench) | The Phase 0 Whisper benchmark, with its own hash-pinned dependencies. |
| [`spikes/`](spikes) | Phase 0 spike, kept for reference. |

## Tests

Each test uses temporary folders and never touches an installed layer. Run them on both Python versions before pushing:

```bash
for t in schema/test_schema.py contracts/test_tools.py contracts/test_experiences.py service/test_service.py service/test_collectors.py service/test_reads.py service/test_writes.py service/test_privacy.py service/test_web.py service/test_evaluation.py service/test_online.py service/test_google_chat.py service/test_activity.py service/test_eod.py test_install.py; do
  python3 -I "$t" || break
done
```

After changing anything in `frontend/src`, rebuild and commit `frontend/dist` with it (Node.js 22, on the dev PC only):

```bash
cd frontend && npm ci && npm run build
```

Dependencies are pinned to exact versions, with integrity hashes in `package-lock.json`.

To test on Python 3.14 on the dev PC, use `uv python install 3.14` and run the same loop with `"$(uv python find 3.14)"` in place of `python3`.

## Status

Phases 1, 2 and 4 are built; Phase 3 (meetings) is on hold. All 24 tools work, with validation. The service collects Git, Claude Code sessions, Firefox history and app usage, saves claims and session notes, points out possible contradictions, applies retention once a day, and serves the local frontend. Claude uses Gmail, Drive and Notion within the allowlist you set, and Google Chat through the layer's own read-only sign-in, saves commitments and decisions from them with the message or document as evidence, and links projects to where they live online. `get_metrics` reports freshness, ingestion lag, project linking, claims by type, false commitments, project corrections, missed deadlines, contradictions and app usage's overhead. The end-of-day agent (`pwi eod`) runs Claude Code by itself at 19:30, writes the day into Obsidian and asks me to confirm its claims in Google Chat. Next: the 5-day evaluation on real workdays (`pwi eval`), and a first real run of the agent and its Chat review. The knowledge wiki ([`docs/knowledge_wiki.md`](docs/knowledge_wiki.md)) has its step 1 built: the store and three tools. `read_repo` reads a project's committed docs, `propose_wiki_update` saves a page whose every statement cites a claim, event or commit, and `get_wiki_page` reads the catalog, a page's outline or its sections, with labels worked out from the citations each time. `search` covers the wiki, and searches that find nothing are recorded for the evaluation. Step 2 is built too: the `wiki` instructions, and the compile run (`pwi wiki compile`), which Claude Code runs by itself after each end-of-day run to update stale pages and write missing ones, with only the layer's read tools and `propose_wiki_update`. The static site is built too (`pwi wiki open`): every page as Claude sees it, labels included, as plain HTML, Markdown and JSON for agents that only have files, starting at `llms.txt`, rebuilt within a minute of a change. Pages can also hold diagrams (user journeys, sequences, architecture, flows, lifecycles, folder trees, timelines), which agents describe and the layer draws, and images the repositories' docs link to; with `rsvg-convert` installed (`sudo apt install librsvg2-bin`, optional), agents also get a PNG preview of each diagram to check. `wiki_lint` lists what needs fixing (stale pages, cited files and diagrams that changed, lost evidence, disputed claims, broken links, orphans), and the frontend's Wiki section is where I read it: an overview with the map of pages and search, each page with its diagrams, sources and labels, its versions and what changed between them, restore and delete, and my notes on a page, which Claude reads as verified. A page there can be copied, or opened, as Markdown. The whole frontend follows one design language, a documentation site's look, with its tokens in `frontend/src/styles.css`. Next: the two-week check of the wiki on real work (`docs/knowledge_wiki.md`, Measuring it).
