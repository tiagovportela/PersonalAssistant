# Definitions

What the layer's words mean. They mean the same in every tool result and every note.

**Things the layer holds**
- *Event*: something a collector recorded happening on my laptop: a commit, a push, a Claude Code session, a page I visited, time in an app. Events are never written or changed by Claude, and are kept for 90 days.
- *Project*: a named piece of my work, with a short id. An event belongs to a project when its repository, folder or page matches one of the project's aliases; otherwise it has no project. A project is active, paused or done.
- *Claim*: one statement about my work that Claude proposed with evidence. Its type is one of four. *Decision*: a choice that was made. *Commitment*: something one person promised another, with an owner. *Blocker*: something that stops work until it's resolved. *Fact*: anything else that is true about the work and worth keeping.
- *Evidence*: what a claim rests on. Either an event, or an online item (a message, a document, a task) read through a connector, of which the layer keeps only the title, the link and a quote.
- *Session note*: my summary of one Claude Code session, saved in the layer.
- *Wiki page*: a page about a project or a topic, compiled from claims and repositories. Every statement on it cites what it rests on.

**Labels**
- *verified*: I confirmed it myself. Nothing else makes a claim verified.
- *unconfirmed*: proposed, and I haven't answered yet. It expires after 90 days unless I confirm it, and the review warns me a week before.
- *disputed*: I questioned it, or it conflicts with another claim.
- *retracted*: I said it was wrong. It no longer appears in results.
- *repo*, in the wiki only: the statement was read from a file in a repository at a named commit.
- A wiki statement carries the weakest label among the things it cites.

**Where evidence comes from**, worked out by code and shown as what a claim rests on
- *mine*: my own commits, pushes and sessions.
- *others*: a colleague's commit.
- *web*: a page I visited. It shows what I read, not what was done.
- *online*: mail, chat, a document or a task read through a connector. The layer can't tell who wrote it, so it never counts as mine.

**Time**
- A day is a local day on my laptop's clock. A week runs from Monday to Sunday.
- *Computer time*: active and idle minutes from app usage. Active means I was using the keyboard or mouse; it isn't a measure of work done.
- *Active days* of a project: the days with work of my own on it. A colleague's commit doesn't make a day active.

**Other words**
- *Confidential*: an item I labelled so. It appears in no normal result.
- *not found*: the layer and the allowed connectors were searched and have nothing. It doesn't mean it didn't happen.
- *source changed*, *source unavailable*: the online item a claim cites is different now, or can't be read.
