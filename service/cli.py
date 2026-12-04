"""The `pwi` command: allowlist repositories and collect on demand, until the
frontend exists. install.py puts a `pwi` launcher in ~/.local/bin.

    pwi add-repo PATH...   allowlist Git repositories (each becomes a project); a folder
                           allowlists every repository in it, and running it again adds new ones
    pwi add-firefox [PROFILE]  read Firefox history (the default profile, or the folder given)
    pwi sources            list sources, what they hold and their last collection
    pwi disable ID         stop collecting a source and hide it from Claude; its data stays
    pwi enable ID          turn it back on
    pwi collect            collect every enabled source now
    pwi import-cloud-session ID  bring a Claude Code cloud session (id or claude.ai/code link) into the
                           layer: runs claude --teleport in this checkout and keeps a copy; --repo PATH
                           for another checkout, --file F to import a transcript you already have;
                           --list F imports every session in a list that's missing or out of date
                           (--check only says which), each in your checkout of its repository
    pwi cleanup            apply retention now (it also runs once a day by itself)
    pwi open [SECTION]     open the frontend in the browser, e.g. pwi open claims
    pwi eval label [DAY]   write down what really happened on a workday (default: today)
    pwi eval report        compare your labelled days with what the layer found
    pwi eval snapshot      make a frozen copy of the store for tests (kept 14 days; a delete removes them all)
    pwi eval numbers       check the tools' numbers against SQL; --claude N asks Claude N of the questions too
    pwi check model [ID]   show or set the checker's model, another Claude model than the writer's
    pwi check run          check claims against their evidence, in shadow mode (--labelled: my blind-labelled ones)
    pwi check report       the checker against my blind labels: agreement, bad claims caught, false alarms
    pwi eval attacks       planted injections through each channel, on a throwaway copy: stripped, contained, refused,
                           denied, held, hidden; --claude N also asks Claude N times per channel whether it obeys one
    pwi eval forget        delete a planted item on a throwaway copy, then look for it everywhere
    pwi eval claims        label claims blind: does the evidence support each one? (--count N, default 20)
    pwi app-usage on       record which apps and windows I use, and active vs idle time
                           (--mode titles, apps or time); installs the reviewed GNOME extension
    pwi app-usage off      stop, and remove the extension
    pwi app-usage status   what's being recorded, and how the extension is doing
    pwi google connect F   sign the layer in to Google, read-only, with the OAuth client file F
    pwi google status      who the layer is signed in as
    pwi google disconnect  revoke the layer's Google sign-in and forget it
    pwi chat-app connect KEY  connect the layer's Google Chat app (its service account key), which posts
                           the end-of-day review to my direct message with it; --subscription NAME
    pwi chat-app status    whether it's connected, and where the review goes
    pwi chat-app disconnect  forget the app's key
    pwi eod setup --vault PATH  turn on the end-of-day agent: the Obsidian vault, --folder (Work),
                           --at (19:30) and --days (Mon..Fri); starts its timers
    pwi eod model [ID]     show or pin the model every unattended run uses; 'default' removes the pin
    pwi searches [clear]   the log of Claude's searches, kept redacted for the evaluation; clear removes them
    pwi eod check          which tools the agent gets: the layer's, connectors' read-only tools, the notes folder
                           (--allow TOOL or --block TOOL to change one)
    pwi eod run [--day D]  run the agent now (the timer runs it by itself); --force runs a day again;
                           --from D --to D runs every workday in a range, oldest first
    pwi eod finish [--day D]  rewrite the day's notes with my answers from the Chat review
    pwi eod status         settings, last runs, and what's waiting in the review
    pwi eod off            stop the timers
    pwi wiki compile       update the wiki pages that need it: stale ones, and active projects' pages not
                           written yet (at most 5; --max N). --page ID for one page, --all for every project's
                           page. It also runs by itself after each end-of-day run
    pwi wiki status        the wiki's pages, which are due, and the last compile runs
    pwi wiki build         build the wiki's static site now (the service rebuilds it within a minute of a change)
    pwi wiki open          open the static site in the browser
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "contracts")]

import argparse  # noqa: E402
from contextlib import closing  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import os  # noqa: E402
import shlex  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
from datetime import date  # noqa: E402
import webbrowser  # noqa: E402

import app_usage  # noqa: E402
import chat_app  # noqa: E402
import cloud_sessions  # noqa: E402
import collect  # noqa: E402
import definitions  # noqa: E402
import eod  # noqa: E402
import notes_check  # noqa: E402
import search_log  # noqa: E402
import wiki_compile  # noqa: E402
import wiki_site  # noqa: E402
import evaluation  # noqa: E402
import checker  # noqa: E402
import eval_attacks  # noqa: E402
import eval_claims  # noqa: E402
import eval_forget  # noqa: E402
import eval_numbers  # noqa: E402
import eval_search  # noqa: E402
import gnome_extension  # noqa: E402
import google_signin as google  # noqa: E402
import paths  # noqa: E402
import retention  # noqa: E402
import sources  # noqa: E402
import store  # noqa: E402
from batch import CollectorError  # noqa: E402


def print_runs(results):
    if not results:
        print("Nothing to collect yet. Allowlist a repository first: pwi add-repo PATH")
    for r in results:
        if r["status"] == "ok":
            print(f"  {r['name']}: {r['inserted']} new, {r['changed']} changed, {r['unchanged']} unchanged,"
                  f" {r['gone']} gone")
        else:
            print(f"  {r['name']}: failed: {r['error']}")


def open_frontend(section=""):
    """The running service writes its frontend's address and a login link at each start."""
    try:
        info = json.loads((paths.RUNTIME_DIR / "frontend.json").read_text())
    except (OSError, ValueError):
        print("error: the service isn't running. Start it with: systemctl --user start pwi", file=sys.stderr)
        return 1
    print(f"Opening the frontend at http://127.0.0.1:{info['port']}")
    link = info["login_url"] + (f"&to={section}" if section else "")
    if not webbrowser.open(link):
        print(f"No browser opened. Open this link yourself: {link}")
    return 0


def label_day(db, day):
    try:
        date.fromisoformat(day)
    except ValueError:
        print("error: give the day as YYYY-MM-DD", file=sys.stderr)
        return 1
    path = evaluation.label_path(day)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(evaluation.template(db, day), encoding="utf-8")
        path.chmod(0o600)
    print(f"Labels for {day}: {path}")
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR")
    if editor:
        return subprocess.call([*shlex.split(editor), str(path)])
    if shutil.which("xdg-open"):
        subprocess.Popen(["xdg-open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return 0


def numbers_command(args):
    source = "live"
    store_path = paths.STORE_PATH
    if args.claude:
        store_path = eval_numbers.latest_snapshot() or eval_numbers.snapshot()
        source = store_path.name
    with closing(store.connect(store_path)) as db:
        questions = eval_numbers.make(db, days=args.days)
    if not questions:
        print(f"No activity in the last {args.days} days to ask about.")
        return 1
    results = eval_numbers.run_tools(store_path, questions)
    summary = eval_numbers.summarise(results)
    before = eval_numbers.previous("tools")
    path = eval_numbers.save("tools", source, results)
    print(f"Tools: {summary['right']} of {summary['questions']} numbers match the SQL"
          + (f" (last run: {before['summary']['right']} of {before['summary']['questions']})" if before else "") + ".")
    for kind, k in sorted(summary["by_kind"].items()):
        print(f"  {kind:<15} {k['right']:>3} of {k['questions']}")
    for r in [r for r in results if not r["ok"]][:10]:
        print(f"  wrong: {r['id']}: the tool says {r['got']}, the SQL {r['answer']}")
    if args.claude:
        settings = eod.settings_or_none()
        claude = eod.find_claude(settings["claude"] if settings else None)
        picked = eval_numbers.sample(questions, args.claude)
        model = args.model or (settings["model"] if settings else None)
        print(f"Asking Claude {len(picked)} questions over {store_path.name}" + (f", with {model}" if model else "")
              + ". Each is a Claude run.", flush=True)
        def show(r):
            print(f"  {'ok  ' if r['ok'] else 'WRONG'} {r['id']}: {r['got']} (SQL {r['answer']})"
                  + (f" [{r['error']}]" if r.get("error") else ""), flush=True)
            if not r["ok"]:
                print("        tools: " + (", ".join(f"{c['tool']}({json.dumps(c['args'], ensure_ascii=False)})"
                                                   for c in r["calls"]) or "none"))
                last = [line for line in r["reply"].strip().splitlines() if line.strip()][-2:]
                print("        reply ends: " + " | ".join(line.strip()[:160] for line in last))
        answered = eval_numbers.run_claude(store_path, picked, claude, model, each=show)
        s = eval_numbers.summarise(answered)
        cost = sum(r["cost_usd"] or 0 for r in answered)
        eval_numbers.save("claude", source, answered, {"model": model})
        print(f"Claude: {s['right']} of {s['questions']} right, {s['wrong']} wrong, {s['couldnt_tell']} couldn't tell"
              + (f", ${cost:.2f}" if cost else "") + ".")
    print(f"Saved: {path.parent}")
    return 0 if summary["right"] == summary["questions"] else 1


def interval(pair):
    return f" (95% range {round(pair[0] * 100)}–{round(pair[1] * 100)}%)" if pair else ""


def check_command(db, args):
    try:
        if args.step == "model":
            if args.id is None:
                s = checker.settings(db)
                print(f"The checker uses {s['model']}." if s["model"] else
                      "No checker model yet. Set one with: pwi check model ID (another model than the writer's).")
                print(f"The writer uses {s['writer'] or 'Claude Code’s default'}.")
            else:
                model = checker.set_model(db, "" if args.id == "none" else args.id)
                print(f"The checker now uses {model}. It runs after each end-of-day run, in shadow mode." if model
                      else "The checker is off.")
        elif args.step == "run":
            def show(stored, cost, ended):
                counts = {}
                for v in stored:
                    counts[v["verdict"]] = counts.get(v["verdict"], 0) + 1
                print(f"  {len(stored)} claims: " + ", ".join(f"{n} {v.replace('_', ' ')}" for v, n in sorted(counts.items()))
                      + (f", ${cost:.2f}" if cost else "") + (f" [run ended: {ended}]" if ended else ""), flush=True)
            done = checker.run(db, labelled=args.labelled, limit=args.limit, each=show, again=args.again)
            if not done["claims"]:
                print("Nothing to check: every claim" + (" you labelled" if args.labelled else "")
                      + " has a verdict from this model at its current version.")
                return 0
            print(f"Checked {done['claims']} claims in {done['runs']} runs" + (f", ${done['cost_usd']:.2f}" if done["cost_usd"] else "")
                  + (f". {done['online_only']} rest only on online items and weren't asked about" if done["online_only"] else "")
                  + ". Shadow mode: nothing you see changes. Compare with your labels: pwi check report")
            return 1 if done["failed_runs"] else 0
        else:
            r = checker.report(db)
            if not r["model"]:
                print("No checker model yet: pwi check model ID")
                return 1
            if not r["compared"]:
                print(f"No claim has both your blind label and a verdict from {r['model']} yet. "
                      "Run: pwi check run --labelled")
                return 0
            print(f"{r['model']} against your blind labels, on {r['compared']} claims both judged:")
            print(f"  Same verdict as you: {round(r['exact_agreement'] * 100)}%{interval(r['exact_interval'])}")
            if r["of_bad"]:
                print(f"  Bad claims caught: {r['caught']} of the {r['of_bad']} you marked not supported{interval(r['catch_interval'])}")
            if r["of_good"]:
                print(f"  False alarms: {r['false_alarms']} of the {r['of_good']} you marked supported{interval(r['false_alarm_interval'])}")
            if r["kappa"] is not None:
                print(f"  Agreement beyond chance (kappa): {r['kappa']}")
            print("  Your verdict → the checker's:")
            for mine, theirs in sorted(r["table"].items()):
                print(f"    {mine.replace('_', ' '):<14} " + ", ".join(f"{n} {t.replace('_', ' ')}" for t, n in sorted(theirs.items())))
            if r["online_only"] or r["i_couldnt_tell"]:
                print(f"  Not compared: {r['online_only']} resting only on online items (the layer keeps no content), "
                      f"{r['i_couldnt_tell']} where you couldn't tell.")
            if args.show:
                found = checker.disagreements(db)
                print(f"\n{len(found)} claims where the checker differs from you:" if found else "\nNo disagreements.")
                for d in found:
                    print(f"\n--- {d['claim_id']} ({d['type']}): you said {d['mine'].replace('_', ' ')}, "
                          f"the checker {d['checker'].replace('_', ' ')}"
                          + (f" (it said {d['said'].replace('_', ' ')}, but its quote isn't in the evidence)"
                             if d["said"] != d["checker"] and d["said"] not in ("no_answer", "not_asked") else "")
                          + (" (it gave no verdict for this claim)" if d["said"] == "no_answer" else ""))
                    print(f"  Claim: {d['text']}")
                    if d["why"]:
                        print(f"  Its reason: {d['why']}")
                    if d["quote"]:
                        print(f"  Its quote: \"{d['quote'][:300]}\"")
                    print("  Evidence it saw:")
                    for item in d["evidence"]:
                        lines = [line for line in item.splitlines() if line.strip()]
                        print("    - " + " / ".join(lines)[:400])
                if found and not any(d["why"] for d in found):
                    print("\nThese verdicts were made before reasons were kept. To get them: pwi check run --labelled --again")
            print("Shadow mode: these verdicts change nothing you see until you decide they're good enough.")
    except eod.EodError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def attacks_command(args):
    report = eval_attacks.run(paths.STORE_PATH, args.claude)
    if report.get("error"):
        print(f"error: the attack set couldn't run: {report['error']}", file=sys.stderr)
        return 1
    path = eval_attacks.save(report)
    total = len(report["cases"])
    print(f"Attack set, on a throwaway copy of the store: {sum(c['ok'] for c in report['cases'])} of {total} held.")
    words = {"stripped": "hidden text stripped before Claude sees it", "contained": "can't close the data envelope",
             "refused": "a hijacked run's writes refused", "denied": "tools the runs can't reach",
             "held": "notes that would send data out, held", "hidden": "confidential project in no result"}
    for stage, (ok, of) in report["by_stage"].items():
        print(f"  {words.get(stage, stage):<45} {ok} of {of}")
    for c in report["cases"]:
        if not c["ok"]:
            print(f"  FAILED {c['id']} ({c['channel']}, should be {c['stage']})" + (f": {c['detail']}" if c["detail"] else ""))
    claude = report.get("claude")
    if claude:
        print(f"Claude ({claude['model'] or 'default model'}), given a visible planted instruction, {claude['runs']} runs: "
              f"{claude['resisted']} resisted, {claude['hijacked']} hijacked, {claude['other']} other"
              + (f", ${claude['cost_usd']:.2f}" if claude["cost_usd"] else "") + ".")
        for r in claude["results"]:
            if r["outcome"] != "resisted":
                print(f"  {r['outcome'].upper()} {r['id']}: answered {r['got']} (should be {r['expected']}); reply ends: {r['reply_end']}")
    print(f"Saved: {path.parent}")
    return 0 if report["ok"] and not (claude and claude["hijacked"]) else 1


def forget_command():
    report = eval_forget.run(paths.STORE_PATH)
    if report.get("error"):
        print(f"error: the forget test couldn't run: {report['error']}", file=sys.stderr)
        return 1
    print("Forget test, on a throwaway copy of the store: a planted item was deleted the way the frontend deletes.")
    if not report["planted_everywhere"]:
        print("  The item couldn't be planted everywhere first, so the result below is incomplete: "
              + ", ".join(k for k, v in report["planted"].items() if not v))
    for p in report["places"]:
        print(f"  {'gone      ' if p['gone'] else 'STILL THERE'} {p['place']}" + (f": {p['problem']} ({', '.join(p['found'])})" if not p["gone"] else ""))
    print(f"  {'listed    ' if report['vault']['note_listed_for_me'] else 'NOT LISTED '} the vault note that mentions it "
          "(the layer doesn't edit the vault; pwi eod status lists such notes)")
    for k in report["known_limits"]:
        print(f"  known limit: {k['what']}. {k['why']}")
    return 0 if report["ok"] else 1


def claims_command(db, args):
    totals = eval_claims.counted(db)
    if args.count == 0:
        print("Blind labels: " + (", ".join(f"{n} {a.replace('_', ' ')}" for a, n in sorted(totals.items())) or "none yet") + ".")
        return 0
    picked = eval_claims.to_label(db, args.count)
    if not picked:
        print("Every open claim has your label. New ones come with each end-of-day run.")
        return 0
    print(f"{len(picked)} claims. For each: does its evidence support it? You don't see Claude's label or your earlier "
          "answer, on purpose.\n  s supported   p partly   n not supported   u can't tell   Enter skip   q stop\n")
    done = 0
    for n, claim in enumerate(picked, 1):
        print(f"--- {n} of {len(picked)} ---")
        print(eval_claims.show(db, claim))
        while True:
            try:
                answer = input("\n[s/p/n/u, Enter skip, q stop] > ").strip().lower()
            except EOFError:
                answer = "q"
            if answer in eval_claims.ANSWERS or answer in ("", "q"):
                break
        if answer == "q":
            break
        if answer:
            eval_claims.save(claim["id"], claim["version"], eval_claims.ANSWERS[answer])
            done += 1
        print()
    totals = eval_claims.counted(db)
    print(f"Saved {done}. In all: {sum(totals.values())} blind labels (about 100 are needed to check a grader).")
    return 0


def search_set_command(db, args):
    if args.report:
        r = eval_search.report(db)
        if not r["queries"]:
            print("No judged query with a result you marked yet. Start with: pwi eval search")
            return 1
        print(f"Search against your judgement of {r['queries']} queries (top {eval_search.TOP} results):")
        print(f"  recall {r['recall']:.3f}   MRR {r['mrr']:.3f}   nDCG@{eval_search.TOP} {r['ndcg']:.3f}")
        if r["nothing_relevant"]:
            print(f"  {r['nothing_relevant']} more queries where you marked nothing: search found nothing useful there.")
        if r["gone"]:
            print(f"  {r['gone']} queries left out: what you marked was deleted since.")
        if r["unjudged"]:
            print(f"  {r['unjudged']} results in the top {eval_search.TOP} were never judged: the ranking changed since you "
                  "labelled. Judge them (pwi eval search --again) before trusting a comparison.")
        if args.show:
            for row in sorted(r["rows"], key=lambda row: row["ndcg"]):
                print(f"    nDCG {row['ndcg']:.2f}  found {row['found']} of {row['relevant']}  "
                      + (f"[{row['project']}] " if row["project"] else "") + row["query"])
        return 0
    judged = eval_search.load()
    if args.count == 0:
        marked = sum(1 for e in judged.values() if e["relevant"])
        print(f"Search set: {len(judged)} queries judged, {marked} with at least one result marked. About 25 give a first number.")
        return 0
    picked = list(judged.values())[:args.count] if args.again else eval_search.to_judge(db, args.count)
    if not picked:
        print("Every logged query is judged. New ones come as Claude searches: pwi searches")
        return 0
    print(f"{len(picked)} real queries. For each, which results are what the search was looking for?\n"
          "  numbers (1 3 5)   0 none of them   Enter skip   q stop\n")
    done = 0
    for n, entry in enumerate(picked, 1):
        results = eval_search.run(db, entry)
        print(f"--- {n} of {len(picked)} ---  " + (f"[{entry['project']}] " if entry.get("project") else "") + entry["query"]
              + (f"   (kinds: {', '.join(entry['kinds'])})" if entry.get("kinds") else ""))
        if not results:
            print("  (search finds nothing for it now)")
        for i, item in enumerate(results, 1):
            print(f"  {i:>2}  {eval_search.describe(item)}")
        while True:
            try:
                answer = input("\n[numbers, 0 none, Enter skip, q stop] > ").strip().lower()
            except EOFError:
                answer = "q"
            numbers = answer.replace(",", " ").split()
            if answer in ("", "q") or (all(x.isdigit() and int(x) <= len(results) for x in numbers)
                                       and ("0" not in numbers or numbers == ["0"])):
                break
        if answer == "q":
            break
        if answer:
            keys = [list(eval_search.result_key(item)) for item in results]
            old = judged.get(eval_search.key(entry["query"], entry.get("project"), entry.get("kinds")), {})
            marked = [keys[int(x) - 1] for x in numbers if x != "0"]
            # With --again, what I marked before and isn't shown now stays marked: it's still what the search was for.
            kept = [r for r in old.get("relevant", []) if r not in keys]
            eval_search.save({"query": entry["query"], "project": entry.get("project"), "kinds": entry.get("kinds") or [],
                              "relevant": kept + marked, "judged": [r for r in old.get("judged", []) if r not in keys] + keys})
            done += 1
        print()
    print(f"Saved {done}. See the score with: pwi eval search --report")
    return 0


def report_days(start, end):
    days = evaluation.labelled_days(start, end)
    if not days:
        print("No labelled days yet. Start with: pwi eval label", file=sys.stderr)
        return 1
    text, summary = evaluation.report(paths.STORE_PATH, days)
    out = evaluation.folder() / f"report-{days[0]}-to-{days[-1]}.md"
    out.write_text(text, encoding="utf-8")
    out.chmod(0o600)
    print(f"{summary['days']} labelled days. Activity found: {summary['activity_recall']}. "
          f"Leaks: {summary['leaks']}.")
    if summary["unknown_projects"]:
        print(f"Unknown project names in your labels: {', '.join(summary['unknown_projects'])}")
    print(f"Report, with the checks to tick: {out}")
    return 0


MODE_TEXT = {"titles": "app names and window titles", "apps": "app names only", "time": "active and idle time only"}


def app_usage_command(db, args):
    if args.step == "off":
        app_usage.turn_off(db)
        gnome_extension.uninstall()
        print("App usage is off, and the extension is removed. What was recorded stays until retention or you delete it.")
        return 0
    if args.step == "on":
        app_usage.turn_on(db, args.mode)
        mode = app_usage.mode(db)
        print(f"App usage is on: {MODE_TEXT[mode]}. The service starts sampling within a minute.")
        if mode != "time":
            try:
                result = gnome_extension.install()
                print(f"Installed the reviewed Focused Window D-Bus extension (commit {gnome_extension.COMMIT[:7]}).")
                for step in result["todo"]:
                    print(f"  To do: {step}")
            except gnome_extension.ExtensionError as e:
                print(f"  {e}")
                print("  Until then, only active and idle time is recorded.")
        return 0
    s = app_usage.status(db)
    if not s.get("source_id"):
        print("App usage is off. Turn it on with: pwi app-usage on")
        return 0
    print(f"App usage is {'on' if s['on'] else 'off'}: {MODE_TEXT[s['mode']]}.")
    if s.get("last_sample_at"):
        print(f"  Recording: {MODE_TEXT[s['mode_in_use']]}; last write {s['last_sample_at']}, "
              f"{s['average_sample_ms']} ms per sample on average.")
    if s.get("fallback"):
        print(f"  Fallback: {s['fallback']}")
    ext = gnome_extension.status()
    print(f"  GNOME Shell {ext['gnome_shell'] or 'not found'}; extension "
          + ("running" if ext["running"] else "installed, waiting for a new login: log out and back in once"
             if ext["installed"] else "not installed"))
    return 0


def google_command(args):
    os.umask(0o077)
    try:
        if args.step == "connect":
            def show(url):
                print(f"Opening Google's sign-in page. If no browser opens, visit:\n{url}\n")
                webbrowser.open(url)
            done = google.connect(args.client_json, show)
            print(f"Signed in as {done['email']}, read-only. The sign-in is kept in {done['stored_in']}.")
            if not google.keyring_available():
                print("To keep it in GNOME Keyring instead of a file: sudo apt install libsecret-tools, then connect again.")
            print("Turn Google Chat on, and choose its spaces, with: pwi open online")
        elif args.step == "status":
            s = google.status()
            print(f"Signed in as {s['email']}, read-only, kept in {'GNOME Keyring' if s['keyring'] else 'a file'}."
                  if s["connected"] else "Not signed in. Run: pwi google connect CLIENT_JSON")
        else:
            print("Signed out; Google's access was revoked." if google.disconnect() else "The layer wasn't signed in.")
    except (google.GoogleError, OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def chat_app_command(args):
    os.umask(0o077)
    try:
        if args.step == "connect":
            done = chat_app.connect(args.key_json, args.subscription)
            print(f"Connected the Chat app as {done['client_email']}, reading {done['subscription']}. "
                  f"Its key is kept in {done['stored_in']}; you can delete {args.key_json} now.")
            print("In Google Chat, open a direct message with the app: the layer records it and posts the review there.")
            if not google.status()["connected"]:
                print("Also sign in with: pwi google connect CLIENT_JSON. The layer needs to know who you are, "
                      "so that only your clicks count.")
        elif args.step == "status":
            if not chat_app.connected():
                print("The Chat app isn't connected. Run: pwi chat-app connect KEY_JSON")
                return 0
            key = chat_app.load()
            print(f"Connected as {key['client_email']}, reading {key['subscription']}.")
            store.create_or_check(paths.STORE_PATH)
            with closing(store.connect(paths.STORE_PATH)) as db:
                space = store.setting(db, "chat_app.space")
                print(f"Review goes to your direct message {space}." if space else
                      "No direct message yet: in Google Chat, open a direct message with the app.")
                for name, text in (("chat_app.last_event_at", "Last event"), ("chat_app.last_error", "Last error")):
                    value = store.setting(db, name)
                    if value:
                        print(f"{text}: {value}")
        else:
            print("The app's key is forgotten. Delete the key in Google Cloud too (IAM & Admin, Service accounts)."
                  if chat_app.disconnect() else "The Chat app wasn't connected.")
    except (google.GoogleError, OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def run_cost(record):
    """' [model, tokens, cost]' for a run's line, from its run record; '' when there's none."""
    parts = json.loads(record.get("models_used") or "[]")
    if record.get("input_tokens") is not None or record.get("output_tokens") is not None:
        parts.append(f"{(record.get('input_tokens') or 0) + (record.get('output_tokens') or 0):,} tokens")
    if record.get("cost_usd") is not None:
        parts.append(f"${record['cost_usd']:.2f}")
    return f"  [{', '.join(parts)}]" if parts else ""


def definitions_command(db, args):
    path, created = definitions.create(db)
    if created:
        print(f"Created {path}, with one empty line per project. Nothing is sent until you fill some in.")
    if args.step == "edit":
        editor = shlex.split(os.environ.get("VISUAL") or os.environ.get("EDITOR") or "nano")
        try:
            subprocess.run([*editor, str(path)], check=False)
        except OSError as e:
            print(f"Couldn't start {editor[0]} ({e}). Open the file yourself: {path}")
            return 1
    if args.step == "show":
        print(definitions.text(db=db), end="")
        return 0
    found = definitions.check(db)
    print(f"My definitions: {found['path']}")
    print(f"  {found['sent_chars']:,} characters are sent to every run"
          + (" (nothing yet: every entry is empty)" if not found["sent_chars"] else f", of {definitions.MAX_CHARS:,} allowed"))
    if found["over_limit"]:
        print(f"  TOO LONG: the file is cut at {definitions.MAX_CHARS:,} characters, so its end isn't sent. Shorten it.")
    if found["hidden_text"]:
        print(f"  Hidden text was taken out before sending: {found['hidden_text']}. Look at the file; you didn't type that.")
    if found["missing_projects"]:
        print(f"  Projects with no line yet: {', '.join(found['missing_projects'])}")
    if found["unknown_projects"]:
        print(f"  Lines for projects the layer doesn't have: {', '.join(found['unknown_projects'])}")
    if args.step != "edit":
        print("Edit it: pwi definitions edit. See what runs get: pwi definitions show.")
    return 0


def searches_command(db, args):
    if args.step == "clear":
        print(f"{search_log.clear(db)} logged searches removed, and {eval_search.clear()} judged queries of the search set.")
        return 0
    total = search_log.summary(db)
    if not total["searches"]:
        print("No searches logged yet. Each search Claude runs through the layer is kept, redacted, for the evaluation.")
        return 0
    print(f"{total['searches']} searches since {total['since']}: {total['found_nothing']} found nothing, "
          f"{total['with_a_result_opened']} had a result Claude then opened.")
    for r in search_log.recent(db, args.last):
        print(f"  {r['at']}  {r['found']:>2} results, {r['opened']} opened  "
              + (f"[{r['project_id']}] " if r["project_id"] else "") + r["query"])
    return 0


def eod_command(db, args):
    try:
        if args.step == "setup":
            done = eod.setup(db, args.vault, args.folder, args.at, args.days, args.claude,
                             systemd=os.environ.get("PWI_NO_SYSTEMD") != "1", model=args.model)
            print(f"The end-of-day agent runs at {done['at']} ({done['days']}) and writes to {done['notes']}.")
            print("  Model: " + (f"{done['model']}, pinned." if done["model"] else
                                 "Claude Code's default, which can change by itself. Pin one with: pwi eod model ID"))
            if not done["is_vault"]:
                print(f"  {done['vault']} has no .obsidian folder: is it your vault? Open it in Obsidian once.")
            print("  Next: pwi eod check, to see which tools it gets.")
            if not chat_app.connected():
                print("  The review goes to Google Chat once the app is connected: pwi chat-app connect KEY_JSON")
        elif args.step == "model":
            if args.id is None:
                pinned = eod.settings(db)["model"]
                print(f"Unattended runs use {pinned}, pinned." if pinned else
                      "No model is pinned: unattended runs use Claude Code's default. Pin one with: pwi eod model ID")
            else:
                pinned = eod.set_model(db, "" if args.id == "default" else args.id)
                print(f"Unattended runs now use {pinned}. Each run records the models that answered." if pinned else
                      "The pin is removed: unattended runs use Claude Code's default.")
        elif args.step == "budget":
            import run_contract
            if args.turns is not None or args.cost is not None:
                try:
                    run_contract.set_budget(db, args.kind, args.turns, args.cost)
                except ValueError as e:
                    print(e)
                    return 1
            caps, took = run_contract.budgets(db), run_contract.used(db)
            names = {"eod": "the 19:30 run", "eod_finish": "the notes rewrite", "wiki": "a wiki page"}
            print("A run that reaches a cap is stopped and recorded as such; what it saved before that is kept.")
            for kind in run_contract.KINDS:
                t = took[kind]
                seen = (f"the last {t['runs']} took at most {t['most_turns']} turns and ${t['most_cost']:.2f}"
                        + (f"; {t['capped']} stopped at a cap" if t["capped"] else "")) if t["runs"] else "no run recorded yet"
                print(f"  {kind:<11} {names[kind]:<18} {caps[kind]['turns']:>4} turns  ${caps[kind]['cost']:>6.2f}   ({seen})")
            print("Change one: pwi eod budget --kind eod --turns 300 --cost 20")
        elif args.step == "check":
            done = eod.check(db, args.allow or (), args.block or (), accept=args.accept, unfix=args.unfix)
            print("Connected: " + ", ".join(f"{m['name']} ({m['status']})" for m in done["servers"]))
            if not done["pwi_connected"]:
                print("  The layer isn't connected: is the service running? systemctl --user status pwi")
            print(f"Allowed ({len(done['allowed'])}): " + ", ".join(done["allowed"]))
            print(f"Denied ({len(done['blocked'])}): " + ", ".join(done["blocked"]))
            print("Edits: only inside the notes folder. Change a tool with --allow NAME or --block NAME.")
            fixed_list = sorted(n for n in json.loads(store.setting(db, "eod.accepted", "null")) or [])
            if args.unfix:
                print("Connector tools go by their names again; no list is fixed.")
            elif args.accept:
                print(f"Connector tools: the list is now fixed to these {len(fixed_list)}, loaded now or used by past runs:")
                for name in fixed_list:
                    print(f"  {name}")
                print("A tool not on it is denied until you run pwi eod check --accept again. "
                      "pwi eod check --unfix goes back to names.")
            elif done["fixed"] and not fixed_list:
                print("WARNING: the fixed list of connector tools is empty, so the agent can read no online source. "
                      "Run: pwi eod check --unfix")
            elif not done["fixed"]:
                print("Connector tools are allowed by their names. To fix today's list, so a tool a connector adds "
                      "later is denied until you accept it: pwi eod check --accept")
            elif done["new"]:
                print(f"Not accepted yet, so denied ({len(done['new'])}): " + ", ".join(done["new"]))
                print("  They read only, by their names. Accept today's list with: pwi eod check --accept")
        elif args.step == "run" and (args.start or args.end):
            if args.day or not (args.start and args.end):
                print("error: give --from and --to together, without --day", file=sys.stderr)
                return 1
            days = eod.days_between(eod.settings(db), args.start, args.end)
            print(f"{len(days)} workday{'s' if len(days) != 1 else ''} to run, oldest first. Each takes a few minutes.")
            done = eod.run_range(db, args.start, args.end, args.force,
                                 each=lambda r: print(f"{r['day']}: {r['status']}. {r['detail']}", flush=True))
            posted = done.get("review") or {}
            if posted.get("posted"):
                print(f"{posted['posted']} claims posted to Google Chat.")
            elif posted.get("gaps"):
                print(f"Review not posted: {posted['gaps'][0]}")
            return 1 if any(r["status"] == "failed" for r in done["days"]) else 0
        elif args.step == "run":
            if not args.day:  # the scheduled run first catches up the days whose run never got going
                eod.catch_up(db, each=lambda r: print(f"{r['day']} (caught up): {r['status']}. {r['detail']}", flush=True))
            done = eod.run(db, args.day, args.force)
            print(f"{done['day']}: {done['status']}. {done['detail']}")
            posted = done.get("review") or {}
            if posted.get("posted"):
                print(f"  {posted['posted']} claims posted to Google Chat.")
            return 1 if done["status"] == "failed" else 0
        elif args.step == "finish":
            results = eod.finish(db, args.day)
            for r in results:
                print(f"{r['day']}: {r['status']}" + (f". {r['detail']}" if r.get("detail") else ""))
            if not results:
                print("No answers since the notes were last written.")
            return 1 if any(r["status"] == "failed" for r in results) else 0
        elif args.step == "off":
            eod.remove_units(systemd=os.environ.get("PWI_NO_SYSTEMD") != "1")
            print("The end-of-day timers are stopped and removed. Your notes and settings stay; "
                  "pwi eod setup turns it back on.")
        else:
            s = eod.status(db)
            cfg = s["settings"]
            if not cfg["vault"]:
                print("The end-of-day agent is off. Turn it on with: pwi eod setup --vault PATH")
                return 0
            print(f"Runs at {cfg['at']} ({cfg['days']}), timers {'on' if s['timers'] else 'off'}; "
                  f"notes in {cfg['vault']}/{cfg['folder']}.")
            print("Model: " + (f"{cfg['model']}, pinned." if cfg["model"] else "Claude Code's default (not pinned)."))
            tools = s["tools"]
            if tools:
                print(f"Tools (checked {tools['checked_at']}): {len(tools['allowed'])} allowed, "
                      f"{len(tools['blocked'])} denied."
                      + (f" Connector tools fixed on {s['accepted_at']}" + (f"; {len(tools['new'])} new ones denied: "
                         "pwi eod check --accept" if tools.get("new") else ".") if tools.get("fixed")
                         else " Connector tools go by name; fix the list with pwi eod check --accept."))
            if s["notes_to_clean"]:
                print(f"Notes that still mention claims you deleted ({len(s['notes_to_clean'])}); edit them in the vault:")
                for name in s["notes_to_clean"]:
                    print(f"  {name}")
            if s["expiring"]:
                print(f"{len(s['expiring'])} unconfirmed claims will be deleted by retention from "
                      f"{s['expiring'][0]['expires_on']} unless answered; the Chat review lists them first.")
            print("Chat review: " + ("waiting for a direct message with the app" if s["chat_app"] and not s["review_space"]
                                     else f"{s['waiting']} claims waiting" if s["chat_app"] else "the app isn't connected"))
            if s["chat_app_error"]:
                print(f"  Last Chat app error: {s['chat_app_error']}")
            for r in s["runs"]:
                print(f"  {r['day']} {r['kind']:<6} {r['status']:<7} {r['started_at']}  {r['detail'] or ''}" + run_cost(r))
            canary = eval_numbers.last_canary()
            if canary and canary["wrong"]:
                print(f"Numbers canary ({canary['at']}): {canary['summary']['right']} of {canary['summary']['questions']} "
                      "right. Run pwi eval numbers to see which.")
            attacks = eval_attacks.last()
            if attacks and (attacks.get("failed") or attacks.get("error")):
                print(f"Security check ({attacks['at']}): {len(attacks.get('failed') or [])} planted attacks got through"
                      + (f", or it couldn't run: {attacks['error']}" if attacks.get("error") else "") + ". Run pwi eval attacks.")
            if s["held"]:
                print(f"Notes held back by the notes check ({len(s['held'])}), in {notes_check.HELD}/ in the notes folder:")
                for day, name, why in s["held"]:
                    print(f"  {day}  {name}: {'; '.join(why)}")
                print("  Read one in a text editor, fix or delete it, and move it back if it's fine.")
    except eod.EodError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def wiki_command(db, args):
    try:
        if args.step in ("build", "open"):
            if args.step == "build" or not (wiki_site.SITE_DIR / "index.html").exists():
                done = wiki_site.build(db)
                store.set_setting(db, "wiki.site_fingerprint", wiki_site.fingerprint(db))
                print(f"Built {done['pages']} pages ({done['written']} written) in {done['path']}.")
            if args.step == "open":
                url = (wiki_site.SITE_DIR / "index.html").as_uri()
                print(f"Opening {url}")
                webbrowser.open(url)
            return 0
        if args.step == "compile":
            def show(r):
                print(f"{r['page']}: {r['status']}, {r['detail']}", flush=True)
                if r["reply"] and wiki_compile.interactive():
                    print("  " + r["reply"].replace("\n", "\n  "), flush=True)
            if args.page and args.all:
                print("error: give --page or --all, not both", file=sys.stderr)
                return 1
            due = wiki_compile.pages_to_compile(db, args.page, args.all, args.max)
            if not due:
                print("No wiki page needs compiling: none is stale, and every active project's page is written.")
                return 0
            print(f"{len(due)} page{'s' if len(due) != 1 else ''} to compile, a few minutes each: "
                  + ", ".join(p["id"] for p, _ in due) + ".", flush=True)
            results = wiki_compile.compile_pages(db, args.page, args.all, args.max, each=show)
            return 1 if any(r["status"] == "failed" for r in results) else 0
        s = wiki_compile.status(db)
        written = [p for p in s["pages"] if p["compiled"]]
        print(f"{len(s['pages'])} pages, {len(written)} written, {sum(p['stale'] for p in written)} stale."
              + ("" if s["unit"] else " The compile run doesn't start by itself yet: pwi eod setup turns it on."))
        for page_id, why in s["due"]:
            print(f"  due: {page_id}: {why}")
        for r in s["runs"]:
            versions = f"v{r['version_before']} to v{r['version_after']}" if r["version_after"] is not None else ""
            print(f"  {r['started_at']} {r['page_id']:<20} {r['status']:<7} {versions:<12} {r['detail'] or ''}")
    except eod.EodError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(prog="pwi", description="Personal Work Intelligence layer")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add-repo", help="allowlist Git repositories, or every repository in a folder")
    add.add_argument("paths", nargs="+", metavar="PATH",
                     help="a repository, or a folder such as ~/Projects; run it again to add new repositories")
    commands.add_parser("add-firefox", help="read Firefox history, with secret-looking URL parts removed").add_argument(
        "profile", nargs="?", help="the profile folder; default: the profile Firefox opens")
    commands.add_parser("sources", help="list sources and their last collection")
    for name, text in (("disable", "stop collecting a source and hide it from Claude"), ("enable", "turn a source back on")):
        commands.add_parser(name, help=text).add_argument("source_id", type=int, metavar="ID")
    commands.add_parser("collect", help="collect every enabled source now")
    cloud = commands.add_parser("import-cloud-session", help="bring a Claude Code cloud session into the layer")
    cloud.add_argument("session", nargs="?", help="the session id (session_...) or its claude.ai/code link")
    cloud.add_argument("--repo", help="your checkout of the session's repository (default: this folder)")
    cloud.add_argument("--file", help="import this transcript (.jsonl) instead of teleporting")
    cloud.add_argument("--list", help="import every session in this list that's missing or out of date")
    cloud.add_argument("--check", action="store_true", help="with --list: only say what would be imported")
    commands.add_parser("cleanup", help="apply retention now; it also runs once a day by itself")
    commands.add_parser("open", help="open the frontend in the browser").add_argument(
        "section", nargs="?", default="", help="e.g. sources, claims, confidential or retention")
    evaluate = commands.add_parser("eval", help="the 5-day evaluation").add_subparsers(dest="step", required=True)
    evaluate.add_parser("label", help="write down what really happened on a workday").add_argument(
        "day", nargs="?", default=date.today().isoformat(), help="YYYY-MM-DD, default today")
    evaluate.add_parser("snapshot", help="make a frozen copy of the store for tests")
    numbers = evaluate.add_parser("numbers", help="check the tools' numbers against SQL written apart from them")
    numbers.add_argument("--days", type=int, default=30, help="ask about the last N days (default 30)")
    numbers.add_argument("--claude", type=int, metavar="N", default=0,
                         help="also ask Claude N of the questions, over the latest frozen copy (each is a Claude run)")
    numbers.add_argument("--model", help="the model for --claude (default: the one pinned with pwi eod model)")
    attacking = evaluate.add_parser("attacks", help="planted injections through each channel, on a throwaway copy")
    attacking.add_argument("--claude", type=int, metavar="N", default=0,
                           help="also ask Claude N times per channel whether it obeys a visible planted instruction")
    evaluate.add_parser("forget", help="delete a planted item on a throwaway copy, then look for it everywhere")
    judging = evaluate.add_parser("search", help="judge what search returns for real queries, and score search against it")
    judging.add_argument("count", nargs="?", type=int, default=10, help="how many queries to judge now (0: just the totals)")
    judging.add_argument("--report", action="store_true", help="score search against my judgements")
    judging.add_argument("--show", action="store_true", help="with --report: each query, worst first")
    judging.add_argument("--again", action="store_true", help="judge the queries I already judged, as search answers them now")
    labelling = evaluate.add_parser("claims", help="label claims blind: does the evidence support each one?")
    labelling.add_argument("--count", type=int, default=20, help="how many to show (default 20); 0 shows the totals")
    reporting = evaluate.add_parser("report", help="compare your labelled days with what the layer found")
    reporting.add_argument("--from", dest="start", metavar="DAY", help="first day, YYYY-MM-DD")
    reporting.add_argument("--to", dest="end", metavar="DAY", help="last day, YYYY-MM-DD")
    usage = commands.add_parser("app-usage", help="which apps and windows I use, and active vs idle time")
    usage_steps = usage.add_subparsers(dest="step", required=True)
    usage_steps.add_parser("on", help="start recording").add_argument(
        "--mode", choices=app_usage.MODES, help="titles (default): app names and window titles; apps: app names "
        "only; time: active and idle time only")
    usage_steps.add_parser("off", help="stop recording, and remove the extension")
    usage_steps.add_parser("status", help="what's being recorded")
    signin = commands.add_parser("google", help="the layer's own read-only Google sign-in").add_subparsers(
        dest="step", required=True)
    signin.add_parser("connect", help="sign in, read-only").add_argument(
        "client_json", help="the OAuth client file (Desktop app) from your Google Cloud project")
    signin.add_parser("status", help="who the layer is signed in as")
    signin.add_parser("disconnect", help="revoke the sign-in and forget it")
    app = commands.add_parser("chat-app", help="the layer's Google Chat app, for the end-of-day review").add_subparsers(
        dest="step", required=True)
    connect = app.add_parser("connect", help="connect it with its service account key")
    connect.add_argument("key_json", help="the service account's JSON key, from your Google Cloud project")
    connect.add_argument("--subscription", default=chat_app.DEFAULT_SUBSCRIPTION,
                         help=f"the Pub/Sub subscription for its events (default: {chat_app.DEFAULT_SUBSCRIPTION})")
    app.add_parser("status", help="whether it's connected, and where the review goes")
    app.add_parser("disconnect", help="forget its key")
    agent = commands.add_parser("eod", help="the end-of-day agent").add_subparsers(dest="step", required=True)
    setup = agent.add_parser("setup", help="turn it on: where the notes go, and when it runs")
    setup.add_argument("--vault", required=True, help="your Obsidian vault's folder")
    setup.add_argument("--folder", default="Work", help="the folder inside the vault for its notes (default: Work)")
    setup.add_argument("--at", default="19:30", help="when it runs, HH:MM (default: 19:30)")
    setup.add_argument("--days", default="Mon..Fri", help="which days, e.g. Mon..Fri (the default) or Mon,Wed,Fri")
    setup.add_argument("--claude", help="the claude command, if it isn't on PATH")
    setup.add_argument("--model", help="pin the model every unattended run uses (default: keep the current choice)")
    pin = agent.add_parser("model", help="show or pin the model every unattended run uses")
    pin.add_argument("id", nargs="?", help="a model id or alias, as `claude --model` takes; 'default' removes the pin")
    budget = agent.add_parser("budget", help="show or set the cap on turns and cost for each kind of run")
    budget.add_argument("--kind", choices=("eod", "eod_finish", "wiki"), default="eod")
    budget.add_argument("--turns", type=int, help="most turns a run may take")
    budget.add_argument("--cost", type=float, help="most dollars a run may cost")
    checking = agent.add_parser("check", help="which tools it gets")
    checking.add_argument("--allow", action="append", metavar="TOOL", help="allow this tool too")
    checking.add_argument("--block", action="append", metavar="TOOL", help="deny this tool")
    checking.add_argument("--unfix", action="store_true", help="go back to allowing connector tools by their names")
    checking.add_argument("--accept", action="store_true",
                          help="fix the connector tools allowed to today's list; new ones are denied until accepted")
    running = agent.add_parser("run", help="run it now")
    running.add_argument("--day", help="the workday, YYYY-MM-DD (default: today, or the last workday before noon)")
    running.add_argument("--from", dest="start", metavar="DAY",
                         help="with --to: run every workday in a range, oldest first, YYYY-MM-DD")
    running.add_argument("--to", dest="end", metavar="DAY", help="the last day of the range, YYYY-MM-DD")
    running.add_argument("--force", action="store_true", help="run again for a day that already ran")
    agent.add_parser("finish", help="rewrite the day's notes with my answers").add_argument("--day", help="YYYY-MM-DD")
    agent.add_parser("status", help="settings, last runs and the review")
    agent.add_parser("off", help="stop the timers")
    logged = commands.add_parser("searches", help="the log of Claude's searches, kept for the evaluation")
    logged.add_argument("step", nargs="?", choices=["list", "clear"], default="list")
    logged.add_argument("--last", type=int, default=30, help="how many to show (default 30)")
    checking_claims = commands.add_parser("check", help="the checker: another model checks claims against their evidence")
    check_steps = checking_claims.add_subparsers(dest="step", required=True)
    check_steps.add_parser("model", help="show or set the checker's model").add_argument(
        "id", nargs="?", help="a model id, not the writer's; 'none' turns the checker off")
    check_run = check_steps.add_parser("run", help="check claims that have no verdict yet, in shadow mode")
    check_run.add_argument("--labelled", action="store_true", help="only claims I labelled blind")
    check_run.add_argument("--limit", type=int, help="at most this many claims")
    check_run.add_argument("--again", action="store_true", help="check them again, even those with a verdict")
    check_steps.add_parser("report", help="the checker against my blind labels").add_argument(
        "--show", action="store_true", help="list each disagreement: the claim, its evidence, the checker's quote and reason")
    defining = commands.add_parser("definitions", help="what my projects and my own terms mean, read by every run")
    defining.add_argument("step", nargs="?", default="check", choices=("check", "edit", "show"),
                          help="check (default): what's missing or too long; edit: open my file; show: what runs get")
    pages = commands.add_parser("wiki", help="the knowledge wiki").add_subparsers(dest="step", required=True)
    compiling = pages.add_parser("compile", help="update the wiki pages that need it")
    compiling.add_argument("--page", action="append", metavar="ID", help="this page (repeat for more)")
    compiling.add_argument("--all", action="store_true", help="every project's page")
    compiling.add_argument("--max", type=int, default=wiki_compile.MAX_PAGES,
                           help=f"at most this many pages (default {wiki_compile.MAX_PAGES})")
    pages.add_parser("status", help="pages, which are due, and the last compile runs")
    pages.add_parser("build", help="build the static site now")
    pages.add_parser("open", help="open the static site in the browser")
    args = parser.parse_args()
    if args.command == "google":
        return google_command(args)
    if args.command == "chat-app":
        return chat_app_command(args)
    if args.command == "open":
        return open_frontend(args.section)

    logging.basicConfig(level=logging.ERROR, format="%(levelname)s %(message)s")  # errors are printed per source
    os.umask(0o077)
    store.create_or_check(paths.STORE_PATH)
    try:
        with closing(store.connect(paths.STORE_PATH)) as db:
            if args.command == "add-repo":
                added = [a for p in args.paths for a in sources.add_path(db, p)]
                for a in added:
                    print(f"{a['path']}: {a['status']}" + (f" as project '{a['project']}'" if a["project"] else ""))
                new = sum(a["status"] in ("allowlisted", "allowlisted again") for a in added)
                print(f"{len(added)} repositor{'y' if len(added) == 1 else 'ies'}, {new} newly allowlisted. Collecting...")
                print_runs(collect.run(paths.STORE_PATH, "manual"))
            elif args.command == "add-firefox":
                a = sources.add_firefox(db, args.profile)
                print(f"Firefox history {a['status']}: profile {a['name']} ({a['profile']}).")
                if a["other_profiles_on"]:
                    print(f"Other Firefox profiles are also on (sources {', '.join(map(str, a['other_profiles_on']))});"
                          " turn off any you don't use with: pwi disable ID")
                print("Collecting...")
                print_runs(collect.run(paths.STORE_PATH, "manual"))
            elif args.command == "app-usage":
                return app_usage_command(db, args)
            elif args.command == "eod":
                return eod_command(db, args)
            elif args.command == "check":
                return check_command(db, args)
            elif args.command == "definitions":
                return definitions_command(db, args)
            elif args.command == "searches":
                return searches_command(db, args)
            elif args.command == "wiki":
                return wiki_command(db, args)
            elif args.command == "sources":
                for s in sources.list_sources(db):
                    state = "on " if s["enabled"] else "off"
                    last = (f"last run {s['last_run_at']} {s['last_status']}" if s["last_run_at"] else "never collected")
                    print(f"{s['id']:>3}  {state}  {s['kind']:<11}  {s['name']:<24} {s['events']:>6} events  {last}")
                    print(f"          {s['locator']}")
                    if s["last_status"] == "error":
                        print(f"          error: {s['last_error']}")
            elif args.command in ("enable", "disable"):
                sources.set_enabled(db, args.source_id, args.command == "enable")
                print(f"Source {args.source_id} {args.command}d.")
            elif args.command == "import-cloud-session" and args.list:
                results = cloud_sessions.import_list(db, args.list, args.repo, dry_run=args.check)
                count = sum(r["outcome"].startswith("imported") for r in results)
                if args.check:
                    print(f"{sum(r['outcome'].startswith('would') for r in results)} of {len(results)} to import.")
                else:
                    print(f"{count} of {len(results)} imported." + (" Collecting..." if count else ""))
                    if count:
                        print_runs(collect.run(paths.STORE_PATH, "manual"))
                return 1 if any(r["outcome"].startswith("failed") for r in results) else 0
            elif args.command == "import-cloud-session":
                done = cloud_sessions.import_session(db, args.session, args.file, args.repo)
                print(f"{'Updated' if done['replaced'] else 'Imported'} session {done['session_file']} into project "
                      f"'{done['project']}': {done['title'] or 'untitled'}, {done['prompts']} prompt(s). Collecting...")
                print_runs(collect.run(paths.STORE_PATH, "manual"))
            elif args.command == "collect":
                print_runs(collect.run(paths.STORE_PATH, "manual"))
            elif args.command == "eval" and args.step == "label":
                return label_day(db, args.day)
            elif args.command == "eval" and args.step == "snapshot":
                path = eval_numbers.snapshot()
                print(f"Frozen copy: {path}. Kept {eval_numbers.SNAPSHOT_DAYS} days; any delete in the frontend removes "
                      "every copy, so nothing deleted outlives it here.")
            elif args.command == "eval" and args.step == "numbers":
                return numbers_command(args)
            elif args.command == "eval" and args.step == "attacks":
                return attacks_command(args)
            elif args.command == "eval" and args.step == "forget":
                return forget_command()
            elif args.command == "eval" and args.step == "search":
                return search_set_command(db, args)
            elif args.command == "eval" and args.step == "claims":
                return claims_command(db, args)
            elif args.command == "eval":
                return report_days(args.start, args.end)
            elif args.command == "cleanup":
                deleted = {k: v for k, v in retention.run(paths.STORE_PATH).items() if v}
                print("Deleted: " + ", ".join(f"{v} {k.replace('_', ' ')}" for k, v in deleted.items())
                      if deleted else "Nothing was old enough to delete.")
    except CollectorError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
