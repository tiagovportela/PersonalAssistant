**Claude Code sessions**
- Records: an index entry per session whose working folder is inside an allowlisted repository: its id, project, start and end, Claude Code's own title (redacted) and how many prompts I typed. Cloud sessions appear only after I import them.
- How often: every hour, when the service starts, and before a read when the data is older than 5 minutes.
- Leaves out: the conversation itself, which is read from the session's file only when asked, and never copied. Sessions started outside an allowlisted repository, sessions on other computers, and chats in Claude Desktop or claude.ai.
- So: Claude Code deletes a local session's file after 30 days; the entry is then gone and its content can't be read any more, though claims saved from it remain. A session's start and end are its first and last message, not time I spent working: a session left open spans hours. The title is Claude Code's guess and can be wrong about what the session did.
