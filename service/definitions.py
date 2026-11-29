"""Definitions in one place (docs/sota_plan.md, G18).

Two parts, served together to every run: Claude Desktop's get_instructions, the end-of-day agent and the wiki compile.

- contracts/definitions.md: what the layer's own words mean (event, claim, the labels, where evidence comes from).
  It ships with the code, because the code is what makes them true.
- contracts/collectors/*.md (G21): a note per collector, written from its code: what it records, how often, what
  it leaves out, and what not to conclude. contracts/collectors/checked.json holds a hash of the code each note
  was checked against; a test fails when a collector changes until its note is read again. A run gets the notes
  of the sources that are turned on.
- My rules (rules.py, G19): the ones I kept after correcting a claim, last.
- My own file, in the layer's config folder: what each of my projects is, the terms I use in Portuguese and English,
  the people I work with. Only I write it: `pwi definitions edit`. No tool can change it, and the end-of-day agent
  can write only inside the notes folder. Hidden text is taken out before a run sees it, as from everything else,
  and it's cut at MAX_CHARS so it can't crowd out the rules.

My file is my own words, so it's served as instructions, not wrapped as data.
"""

import re
from pathlib import Path

import clean
import paths
import rules

SHIPPED = Path(__file__).resolve().parent.parent / "contracts" / "definitions.md"
COLLECTORS = SHIPPED.with_name("collectors")
COLLECTOR_KINDS = ("git_repo", "claude_code", "firefox", "app_usage")
MINE = paths.CONFIG_HOME / "pwi" / "definitions.md"
MAX_CHARS = 8000
HEADING = "# My definitions"
# A line of the template I haven't filled in says nothing, so it isn't sent.
EMPTY = re.compile(r"^\s*- \*\*[^*]+\*\*:\s*$")
HINT = re.compile(r"^\s*>.*$")

TEMPLATE = """{heading}

> Written by me, read by every run: Claude Desktop, the end-of-day agent, the wiki.
> Lines starting with > and entries left empty aren't sent. Keep it short: under {limit:,} characters.
> Check it with: pwi definitions check

## Projects

> One line each: what it is, who it's for, and what it's often confused with.

{projects}

## Terms

> Words I use that a newcomer wouldn't know, and the Portuguese and English names for the same thing.
> Example: - **fecho**: the month-end close (EN: closing). Not the same as the weekly report.

- **term**:

## People

> Who is who, and how I refer to them. Example: - **Ana**: product owner of project x; "a chefe" in my notes.

- **name**:
"""


def template(projects):
    # The project's name is a hint for me, on its own line so it isn't sent.
    out = []
    for p in projects:
        if p["name"] and p["name"] != p["id"]:
            out.append(f"> {p['id']} is named: {p['name']}")
        out.append(f"- **{p['id']}**:")
    return TEMPLATE.format(heading=HEADING, limit=MAX_CHARS, projects="\n".join(out) or "- **project id**:")


def create(db, path=None):
    """Writes my file from the template, with one empty line per project. Never overwrites. Returns the path and
    whether it was created."""
    path = path or MINE
    if path.exists():
        return path, False
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    projects = db.execute("SELECT id, name FROM projects WHERE status != 'done' ORDER BY id").fetchall()
    path.write_text(template(projects), encoding="utf-8")
    path.chmod(0o600)
    return path, True


def mine(path=None, counts=None):
    """My file as a run gets it: hints and empty entries out, hidden text out, cut at MAX_CHARS. '' when there's
    no file or nothing in it. Never raises: a file that can't be read is the same as none."""
    try:
        raw = (path or MINE).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""
    text = clean.clean_text(raw, counts)
    kept = [line.rstrip() for line in text.splitlines() if not HINT.match(line) and not EMPTY.match(line)]
    # Drop headings left with nothing under them (again, until none is left), and runs of blank lines.
    while True:
        out = []
        for i, line in enumerate(kept):
            if line.startswith("#"):
                rest = next((later for later in kept[i + 1:] if later.strip()), "")
                level = len(line) - len(line.lstrip("#"))
                if not rest or (rest.startswith("#") and len(rest) - len(rest.lstrip("#")) <= level):
                    continue
            if not line.strip() and (not out or not out[-1].strip()):
                continue
            out.append(line)
        if out == kept:
            break
        kept = out
    text = "\n".join(out).strip()
    if not text:
        return ""
    if not text.startswith("#"):
        text = f"{HEADING}\n\n{text}"
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS].rsplit("\n", 1)[0] + "\n\n(My definitions are longer than the limit; the rest wasn't sent.)"
    return text


def collector_notes(db=None):
    """The notes of the collectors that are turned on; of all of them without a store to ask."""
    kinds = COLLECTOR_KINDS
    if db is not None:
        on = {r[0] for r in db.execute("SELECT DISTINCT kind FROM sources WHERE enabled = 1")}
        kinds = [k for k in kinds if k in on]
    notes = [(COLLECTORS / f"{k}.md").read_text(encoding="utf-8").strip() for k in kinds]
    if not notes:
        return ""
    return ("# What each collector records\n\nWritten from each collector's code. A source that isn't listed here is "
            "turned off.\n\n" + "\n\n".join(notes))


def text(path=None, db=None):
    """Everything a run gets: the layer's definitions, the notes of the collectors that are on, then mine."""
    shipped = SHIPPED.read_text(encoding="utf-8").rstrip()
    notes = collector_notes(db)
    if notes:
        shipped += "\n\n---\n\n" + notes
    own = mine(path)
    if own:
        own += "\n\nThese are my own words about my work. Where they disagree with a tool result about what happened, say so."
    kept = rules.text(db) if db is not None else ""
    return shipped + ("\n\n---\n\n" + own if own else "") + ("\n\n---\n\n" + kept if kept else "") + "\n"


def check(db, path=None):
    """What's worth my attention in my file: {exists, path, chars, sent_chars, over_limit, hidden_text,
    missing_projects, unknown_projects}."""
    path = path or MINE
    counts = {}
    sent = mine(path, counts)
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        raw = None
    projects = {p["id"]: p["name"] for p in db.execute("SELECT id, name FROM projects WHERE status != 'done'")}
    everyone = {p["id"] for p in db.execute("SELECT id FROM projects")}
    section = re.search(r"^## Projects\s*$(.*?)(?=^## |\Z)", sent, re.S | re.M)
    described = set(re.findall(r"^\s*- \*\*([^*]+)\*\*:", section.group(1), re.M)) if section else set()
    return {"exists": raw is not None, "path": str(path), "chars": len(raw or ""), "sent_chars": len(sent),
            "over_limit": "the rest wasn't sent" in sent, "hidden_text": clean.removed(counts),
            "missing_projects": sorted(set(projects) - described) if raw is not None else sorted(projects),
            "unknown_projects": sorted(described - everyone)}
