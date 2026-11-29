"""Checks what the layer does around a rewrite of a wiki page (docs/sota_plan.md, step 2.6): it counts the facts
kept by following citations, lists the ones dropped though their evidence stands, refuses a statement much longer
than what it cites, and says when a project's status was carried forward while its claims changed.

Run: python3 -I service/test_wiki_after.py
"""

import json
import os
import sys
import tempfile
import time
from pathlib import Path

TMP = Path(tempfile.mkdtemp(prefix="pwi-wiki-after-"))
os.environ.update({"HOME": str(TMP), "XDG_DATA_HOME": str(TMP / "data"), "XDG_CONFIG_HOME": str(TMP / "config"),
                   "XDG_RUNTIME_DIR": str(TMP / "run"), "PWI_NO_CANARY": "1"})
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import handlers  # noqa: E402
import paths  # noqa: E402
import store  # noqa: E402
import wiki  # noqa: E402


def check(label, condition):
    print(("ok   " if condition else "FAIL ") + label)
    if not condition:
        raise SystemExit(1)


def main():
    paths.DATA_DIR.mkdir(parents=True)
    store.create_or_check(paths.STORE_PATH)
    db = store.connect(paths.STORE_PATH)
    now = store.now()
    db.execute("INSERT INTO sources (id, kind, locator, name, added_at) VALUES (1, 'git_repo', '/r', 'r', ?)", (now,))
    db.execute("INSERT INTO projects (id, name, created_at) VALUES ('alpha', 'Alpha', ?)", (now,))
    for n, title in enumerate(("Add the tile cache", "Switch the cache to SQLite", "Add offline routing", "Fix cache eviction")):
        db.execute(store.UPSERT_EVENT, {
            "id": f"git:commit:c{n}", "source_id": 1, "type": "git.commit", "actor": "me", "project_id": "alpha",
            "occurred_at": now, "utc_offset_min": 0, "ended_at": None, "observed_at": now, "title": title,
            "payload": json.dumps({"body": "", "files": []}), "payload_ref": None, "content_hash": f"c{n}"})
    layer = handlers.Layer(paths.STORE_PATH)
    layer.collect = False

    def call(name, args):
        text = layer.call_tool(name, args)["content"][0]["text"]
        return json.loads(text[text.index("\n") + 1:text.rindex("\n")]) if text.startswith("<data") else {"error": text}

    def claim(text, event, kind="decision"):
        return call("propose_claim", {"type": kind, "text": text, "project": "alpha", "evidence": [{"event_id": event}]})["claim_id"]

    cache = claim("The tile cache is stored in SQLite.", "git:commit:c1")
    routing = claim("Routing works offline from downloaded tiles.", "git:commit:c2")
    blocker = claim("Cache eviction drops tiles still in view.", "git:commit:c3", "blocker")

    def update(base, sections, **extra):
        return call("propose_wiki_update", {"page": "alpha", "base_version": base, "reason": "test",
                                            "sections": [{"id": sid, "blocks": blocks} for sid, blocks in sections.items()], **extra})

    def said(text, *claims):
        return {"text": text, "cites": [{"claim_id": c} for c in claims]}

    first = update(0, {"overview": [said("Alpha keeps map tiles in SQLite.", cache), said("It routes offline.", routing)],
                       "status": [said("Eviction drops tiles in view.", blocker)]})
    check("a first version counts every statement as added", first.get("version") == 1
          and first["facts"] == {"kept": 0, "added": 3, "dropped": 0} and "dropped_but_supported" not in first)

    # A rewrite that loses a fact
    trial = update(1, {"overview": [said("Alpha stores its tiles in a SQLite cache.", cache)]}, dry_run=True)
    check("a rewrite that drops a statement whose evidence stands is told so before it's saved",
          trial["dry_run"] and trial["facts"] == {"kept": 2, "added": 0, "dropped": 1}
          and [d["text"] for d in trial["dropped_but_supported"]] == ["It routes offline."]
          and trial["dropped_but_supported"][0]["section"] == "overview" and "put them back" in trial["hint"])
    reworded = update(1, {"overview": [said("Alpha stores its tiles in a SQLite cache, and routes offline from them.", cache, routing)]},
                      dry_run=True)
    check("a fact merged into another statement that still cites its evidence counts as kept",
          reworded["facts"] == {"kept": 3, "added": 0, "dropped": 0} and "dropped_but_supported" not in reworded)
    moved = update(1, {"overview": [said("Alpha stores its tiles in a SQLite cache.", cache)],
                       "how-it-works": [said("Routes are computed offline.", routing)]}, dry_run=True)
    check("so does one moved to another section", moved["facts"]["dropped"] == 0)

    # A fact dropped because it stopped being true isn't a loss
    layer.call_tool("set_claim_status", {"claim_id": routing, "status": "retracted"})
    gone = update(1, {"overview": [said("Alpha stores its tiles in a SQLite cache.", cache)]})
    check("a statement whose claim I retracted is dropped without being listed as lost",
          gone.get("version") == 2 and gone["facts"]["dropped"] == 1 and "dropped_but_supported" not in gone)
    check("between stored versions the same count holds, for the run's record",
          wiki.facts_of_versions(db, "alpha", 1, 2) == {"kept": 2, "added": 0, "dropped": 1, "lost": 0}
          and wiki.facts_of_versions(db, "alpha", 0, 2)["added"] == 2)

    # A statement that grows past what it cites
    long = ("Alpha stores its tiles in a SQLite cache, which was chosen after a long comparison with three other "
            "engines because it needs no server, survives a crash in the middle of a write, is fast enough for ten "
            "thousand tiles a second, compresses well, and is what the whole team already knows from earlier projects "
            "and from the mobile client too.")
    grown = update(2, {"overview": [said(long, cache)]})
    check("a statement much longer than the claim it cites is refused, with what to do",
          "says more than what it cites" in grown.get("error", "") and f"{len(long)} characters on {len('The tile cache is stored in SQLite.')}" in grown["error"])
    check("one of an ordinary length isn't", update(2, {"overview": [said("Alpha stores its tiles in SQLite, with no server to run.", cache)]},
                                                     dry_run=True).get("dry_run"))

    # Status written fresh
    quiet = update(2, {"overview": [said("Alpha stores tiles in SQLite.", cache)]})
    check("with no claim changed since the last version, status may stay", quiet.get("version") == 3
          and not any("status" in w for w in quiet.get("warnings", [])))
    time.sleep(1.1)  # times are kept to the second
    layer.call_tool("set_claim_status", {"claim_id": cache, "status": "supported"})
    behind = update(3, {"overview": [said("Alpha keeps tiles in SQLite.", cache)]})
    check("when the project's claims changed and status isn't sent, the update is saved with a warning to send it",
          behind.get("version") == 4 and any("didn't send status" in w and "current claims" in w for w in behind["warnings"]))
    check("an unattended run that leaves status in its old words is counted", wiki.status_carried(db, "alpha", 3, 4) == 1)
    time.sleep(1.1)
    layer.call_tool("set_claim_status", {"claim_id": blocker, "status": "supported"})
    fresh = update(4, {"status": [said("Eviction still drops tiles that are in view.", blocker)]})
    check("sending status clears it", fresh.get("version") == 5 and not any("status" in w for w in fresh.get("warnings", []))
          and wiki.status_carried(db, "alpha", 4, 5) == 0)
    print("\nAll after-compile checks passed.")


if __name__ == "__main__":
    main()
