"""Which claims the review asks about one by one, which it lists together, and how many it asks in a day
(docs/sota_plan.md, step 5.3, gap G12).

A click per claim, up to thirty a day, is the weakest point of the design: attention runs out, and a tired yes is
worth less than no answer. So the review spends my attention where a wrong claim would cost most:

- **One by one,** with their evidence and all four buttons: commitments, a claim that may replace an older one,
  anything not resting only on my own work (a colleague's commit, a page, mail, chat, a document), disputed claims,
  ones that may contradict another, and ones about to expire. They come first, the riskiest at the top.
- **Together, by project:** decisions, facts and blockers that rest only on my own commits and sessions and trip
  none of the above. A project's card lists them and one click confirms the ones still listed; any of them can be
  opened first, which gives it its own buttons and takes it out of the group.
- **A cap for the day** that follows how many I really answer: a little above my usual number, between LEAST and
  MOST questions. A group counts as one question. The rest follow once these are answered, as before.

Only my click verifies, grouped or not. The checker's verdict isn't used here while it's in shadow mode, and no
known-wrong card is planted: I decided against that.
"""

import math

import contradictions
import retention

MOST = 30   # questions in one review, at most
LEAST = 10  # and at least, however few I answered lately
START = 20  # before there's any history
GROUP_MAX = 8  # claims listed on one project's card
RATE_DAYS = 14
HEADROOM = 1.25
REASONS = {"expiring": "about to expire", "replaces": "may replace an older claim", "commitment": "a commitment",
           "disputed": "disputed", "contradiction": "may contradict another claim", "others": "doesn't rest only on my own work",
           "no_evidence": "its evidence is gone"}
WEIGHT = {"expiring": 6, "replaces": 5, "disputed": 4, "contradiction": 4, "commitment": 3, "others": 2, "no_evidence": 2}


def reasons(claim, expiring=(), contradicting=()):
    """Why a claim gets its own question, most pressing first; [] for one that can be listed with others."""
    found = []
    if claim["claim_id"] in expiring:
        found.append("expiring")
    if claim.get("may_replace"):
        found.append("replaces")
    if claim.get("label") == "disputed":
        found.append("disputed")
    if claim["claim_id"] in contradicting:
        found.append("contradiction")
    if claim["type"] == "commitment":
        found.append("commitment")
    rests = claim.get("rests_on") or []
    if not rests:
        found.append("no_evidence")
    elif rests != ["mine"]:
        found.append("others")
    return found


def plan(db, waiting):
    """Sorts the waiting claims into the review's questions: [{claims: [...], grouped, project, why}], the
    riskiest first, then the projects' groups. `waiting` is what reads.claims returns."""
    expiring = {c["id"] for c in retention.expiring(db)}
    pairs, _ = contradictions.candidates(db, limit=1000)
    contradicting = {c["claim_id"] for p in pairs for c in p["claims"]}
    alone, groups = [], {}
    for claim in waiting:
        why = reasons(claim, expiring, contradicting)
        if why:
            alone.append((-sum(WEIGHT[w] for w in why), len(alone), claim, why))
        else:
            groups.setdefault(claim.get("project"), []).append(claim)
    questions = [{"claims": [claim], "grouped": False, "project": claim.get("project"), "why": why}
                 for _, _, claim, why in sorted(alone, key=lambda a: a[:2])]
    for project, claims in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0] or "")):
        if len(claims) == 1:  # one claim isn't a group: it keeps its own buttons
            questions.append({"claims": claims, "grouped": False, "project": project, "why": []})
            continue
        for start in range(0, len(claims), GROUP_MAX):
            part = claims[start:start + GROUP_MAX]
            questions.append({"claims": part, "grouped": len(part) > 1, "project": project, "why": []})
    return questions


def cap(db, now=None):
    """How many questions today's review asks: a little above what I usually answer on a day I answer at all."""
    rows = db.execute(
        "SELECT substr(answered_at, 1, 10) AS day, COUNT(*) AS n FROM ("
        "  SELECT answered_at FROM review_items WHERE grouped = 0 AND answer IN ('confirmed', 'corrected', 'disputed', 'retracted')"
        "  UNION ALL"  # a group answered with one click is one question
        "  SELECT MIN(answered_at) FROM review_items WHERE grouped = 1 AND answer = 'confirmed' GROUP BY batch_id, card, answered_at)"
        f" WHERE answered_at >= datetime('now', '-{RATE_DAYS} days') GROUP BY day").fetchall()
    if not rows:
        return START
    usual = sorted(r["n"] for r in rows)[len(rows) // 2]
    return max(LEAST, min(MOST, math.ceil(usual * HEADROOM)))
