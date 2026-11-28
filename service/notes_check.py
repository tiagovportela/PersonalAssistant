"""Checks the notes the end-of-day agent wrote, before I open them (docs/sota_plan.md, step 3).

Claude writes the vault's notes itself, and Obsidian loads a remote image as soon as a note is shown.
So a note with an image address built from my data would send that data out when I open it. Code checks
every note a run wrote or changed, and moves the ones that fail into `.pwi-held/<day>/` in the notes
folder, which Obsidian doesn't show. `pwi eod status` lists them with the reason.

A note fails when it has:
- a remote image or embed (`![..](https://..)`, `![[https://..]]`, a reference-style image);
- raw HTML that loads or runs something (`<img>`, `<iframe>`, `<script>`, a `src=`, `style=` or `on..=` attribute);
- a link whose scheme isn't https, http or obsidian;
- a link to a host the layer doesn't know: not a connector's, and not in any reference I've saved;
- an address longer than MAX_URL characters, which is how data gets packed into a link.
"""

import json
import re
import shutil
import time
import urllib.parse
from pathlib import Path

HELD = ".pwi-held"
MAX_URL = 500
# Where the connectors' own items live. Hosts from saved references and project aliases are added to these.
KNOWN_HOSTS = {"github.com", "docs.google.com", "drive.google.com", "mail.google.com", "calendar.google.com",
               "chat.google.com", "meet.google.com", "sheets.google.com", "slides.google.com", "notion.so",
               "www.notion.so", "claude.ai"}

FENCE = re.compile(r"^(```|~~~).*?^\1[^\n]*$", re.S | re.M)
INLINE_CODE = re.compile(r"`[^`\n]*`")
REMOTE_IMAGE = re.compile(r"!\[[^\]]*\]\(\s*<?\s*(?:https?:)?//", re.I)
REMOTE_EMBED = re.compile(r"!\[\[\s*(?:https?:)?//", re.I)
REFERENCE_IMAGE = re.compile(r"!\[[^\]]*\]\s*\[[^\]]*\]")
LOADING_TAG = re.compile(r"<\s*(img|iframe|script|style|link|embed|object|video|audio|source|svg|form|meta|base)\b", re.I)
LOADING_ATTRIBUTE = re.compile(r"<[a-z][^>]*\s(?:src|srcset|style|on[a-z]+)\s*=", re.I)
LINK = re.compile(r"\]\(\s*<?\s*([a-z][a-z0-9+.-]*:[^)\s>]*)", re.I)
BARE = re.compile(r"(?<![\w(<\[])((?:https?|ftp|file|data|javascript):[^\s)>\]]+)", re.I)
HTML_LINK = re.compile(r"""href\s*=\s*["']?\s*([a-z][a-z0-9+.-]*:[^"'\s>]*)""", re.I)


def host_of(url):
    """The lower-case host of an address, or None; never raises on a malformed one (a Gmail search, a bracket)."""
    try:
        host = urllib.parse.urlsplit(url if "//" in url else "//" + url).hostname
    except ValueError:
        return None
    return host.lower() if host else None


def hosts(db):
    """The hosts a note may link to: the connectors', and those of every reference and alias in the store."""
    known = set(KNOWN_HOSTS)
    for (url,) in db.execute("SELECT url FROM artifacts WHERE url IS NOT NULL UNION SELECT value FROM project_aliases"):
        host = host_of(url) if url else None
        if host and "." in host:
            known.add(host)
    return known


def problems(text, known):
    """What's wrong with one note, as short reasons; empty when it's fine."""
    text = INLINE_CODE.sub("", FENCE.sub("", text))
    found = []
    if REMOTE_IMAGE.search(text) or REMOTE_EMBED.search(text) or REFERENCE_IMAGE.search(text):
        found.append("a remote image or embed")
    if LOADING_TAG.search(text) or LOADING_ATTRIBUTE.search(text):
        found.append("HTML that loads or runs something")
    for url in dict.fromkeys(LINK.findall(text) + BARE.findall(text) + HTML_LINK.findall(text)):
        scheme = url.split(":", 1)[0].lower()
        if scheme == "obsidian":
            continue
        host = host_of(url)
        if scheme not in ("http", "https"):
            found.append(f"a {scheme}: link")
        elif host is None:
            found.append("a malformed address")
        elif len(url) > MAX_URL:
            found.append(f"an address over {MAX_URL} characters, to {host}")
        elif host not in known:
            found.append(f"a link to {host}, which isn't a connector's or in any saved reference")
    return list(dict.fromkeys(found))


def written_since(folder, since):
    """The Markdown notes in the folder changed at or after a Unix time, held ones left out."""
    folder = Path(folder)
    found = []
    for p in sorted(folder.rglob("*.md")):
        try:
            if HELD not in p.relative_to(folder).parts and p.is_file() and p.stat().st_mtime >= since - 1:
                found.append(p)
        except OSError:  # a broken link, or a note moved away while we look
            continue
    return found


def check(folder, known, since=0, only=None):
    """{relative path: [reasons]} for the notes that fail, among those written since, or under `only`."""
    folder = Path(folder)
    failing = {}
    for path in written_since(only or folder, since):
        found = problems(path.read_text(encoding="utf-8", errors="replace"), known)
        if found:
            failing[str(path.relative_to(folder))] = found
    return failing


def hold(folder, day, failing):
    """Moves the failing notes out of Obsidian's sight and writes why beside them. Returns the holding folder."""
    folder = Path(folder)
    target = folder / HELD / day
    for name in failing:
        to = target / name
        to.parent.mkdir(parents=True, exist_ok=True)
        to.unlink(missing_ok=True)
        shutil.move(str(folder / name), str(to))
    record = target / "held.json"
    earlier = json.loads(record.read_text()) if record.exists() else {}
    record.write_text(json.dumps({**earlier, **{n: {"why": why, "at": int(time.time())} for n, why in failing.items()}},
                                 indent=2, ensure_ascii=False))
    return target


def held(folder):
    """What's being held, for `pwi eod status`: [(day, note, [reasons])], notes still there only."""
    found = []
    for record in sorted((Path(folder) / HELD).glob("*/held.json")):
        for name, entry in json.loads(record.read_text()).items():
            if (record.parent / name).exists():
                found.append((record.parent.name, name, entry["why"]))
    return found


def check_and_hold(db, folder, day, since=0, only=None):
    """Checks the notes a run wrote and holds the failing ones. Returns a line for the run's record, or ''.
    It never raises, so a run is always recorded as finished. If the check itself breaks, it fails closed:
    every note the run wrote is held, since none of them was checked."""
    try:
        failing = check(folder, hosts(db), since, only)
    except Exception as e:  # noqa: BLE001
        try:
            unchecked = {str(p.relative_to(folder)): [f"the notes check failed ({type(e).__name__}), so it wasn't checked"]
                         for p in written_since(only or folder, since)}
            if unchecked:
                hold(folder, day, unchecked)
            return (f"the notes check failed ({type(e).__name__}: {e}); {len(unchecked)} unchecked notes held in "
                    f"{HELD}/{day}")[:400]
        except Exception as again:  # noqa: BLE001
            return f"the notes check failed and its notes couldn't be held ({type(again).__name__}): check them by hand"[:400]
    if not failing:
        return ""
    hold(folder, day, failing)
    reasons = sorted({why for found in failing.values() for why in found})
    return (f"{len(failing)} note{'s' if len(failing) != 1 else ''} held in {HELD}/{day}, not shown in Obsidian: "
            + "; ".join(reasons)[:300])
