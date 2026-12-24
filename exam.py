"""The exam, to look at and to repeat.

    python exam.py table               count the saved answers again (no AI needed)
    python exam.py show choir_x3-bad1  one job: the request, what changed, what is wrong, what was answered
    python exam.py list                all 108 jobs
    python exam.py run haiku NAME      ask an AI again; the answers go to exam/answers/NAME.jsonl
    python exam.py run haiku NAME simple   the same with the simple question: both lists, no marks, no second look
"""
import csv, io, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from done import answer, last, load, marked

E = Path(__file__).parent/"exam"
read = lambda f: [json.loads(l) for l in Path(f).read_text("utf-8").split("\n") if l]


def jobs():
    """Every job: the request, the lists before, the lists after, and the fault that a program planted (or none)."""
    lists = {p.name: load(p) for p in sorted((E/"lists").iterdir())}; requests = json.loads((E/"requests.json").read_text("utf-8")); out = {}
    for j in read(E/"jobs.jsonl"):
        before = lists[j["request"].rsplit("_", 1)[0]]; after = {l: (c, dict(r)) for l, (c, r) in before.items()}
        for name, key, row in j["changes"]:
            if row is None: del after[name][1][key]
            else: after[name][1][key] = dict(zip(before[name][0], row))
        out[j["id"]] = {**j, "text": requests[j["request"]], "before": before, "after": after}
    return out


def simple(request, before, after, ask):
    """The rival, word for word as in the exam."""
    def whole(lists):
        out = []
        for name, (columns, rows) in lists.items(): s = io.StringIO(); w = csv.DictWriter(s, columns, lineterminator="\n"); w.writeheader(); w.writerows(rows.values()); out.append(f"## {name}\n{s.getvalue()}")
        return "\n".join(out)
    question = f"An assistant was asked to do a job in some lists. Check its work: compare the lists before and after.\n\nREQUEST\n{request}\n\nBEFORE\n{whole(before)}\n\nAFTER\n{whole(after)}\n\nThink as long as you need. End with one line of JSON: " + '{"answer": "DONE"} if everything asked is done and nothing else was changed, or {"answer": "NOT DONE", "missing": ["what is missing or wrong, with the code of the row"]}.'
    v = last(ask(question), ("DONE", "NOT DONE")) or last(ask(question), ("DONE", "NOT DONE")) or {"answer": "CANNOT TELL"}
    return {"answer": v["answer"], "wrong": v.get("missing", [])}


def named(job, given):
    """A catch counts only if the complaint names the row that is really wrong."""
    kind, name, key = job["fault"]; said = json.dumps(given.get("wrong", []), ensure_ascii=False)
    cells = [v for state in (job["before"], job["after"]) for v in state[name][1].get(key, {}).values() if len(v) > 5]
    return kind == "new row missing" or key in said or any(v in said for v in cells)


def table():
    J = jobs(); rows = []
    for f in sorted((E/"answers").glob("*.jsonl")):
        c = dict(caught=0, doubt=0, missed=0, good=0, alarm=0); cost = 0
        for a in read(f):
            j = J[a["id"]]; cost += a.get("dollars") or 0
            if not j["fault"]: c["good" if a["answer"] == "DONE" else "alarm"] += 1
            elif a["answer"] == "CANNOT TELL": c["doubt"] += 1
            else: c["caught" if a["answer"] == "NOT DONE" and named(j, a) else "missed"] += 1
        rows.append((f.stem, c, cost))
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); what = sys.argv[1] if len(sys.argv) > 1 else "help"
    if what == "table":
        for name, c, cost in table():
            print(f"{name}\n  jobs with a hidden mistake: found and named {c['caught']}, cannot tell {c['doubt']}, missed {c['missed']}\n  perfect jobs: called done {c['good']}, false alarm {c['alarm']}\n  cost ${cost:.2f}")
    elif what == "list":
        for j in jobs().values(): print(j["id"].ljust(20), " ".join(j["fault"]) if j["fault"] else "perfect")
    elif what == "show" and len(sys.argv) > 2 and sys.argv[2] in jobs():
        j = jobs()[sys.argv[2]]; text, n = marked(j["before"], j["after"]); print(f"REQUEST\n{j['text']}\n\nWHAT CHANGED ({n} rows)")
        print("\n".join(l for l in text.splitlines() if l.startswith(("##", "CHANGED", "NEW", "GONE"))))
        print("\nTHE TRUTH\n" + ("one mistake was planted: " + ", ".join(j["fault"]) if j["fault"] else "everything is right"))
        if j["fault"]: print("the row before: " + ", ".join(j["before"][j["fault"][1]][1].get(j["fault"][2], {"": "it was new"}).values()))
        for f in sorted((E/"answers").glob("*.jsonl")): print(f"\n{f.stem.upper()}\n" + "\n".join(f"{a['answer']}  " + "; ".join(map(str, a["wrong"][:5])) for a in read(f) if a["id"] == j["id"]))
    elif what == "run" and len(sys.argv) > 3:
        from model import ask
        f = E/"answers"/f"{sys.argv[3]}.jsonl"; have = {a["id"] for a in read(f)} if f.exists() else set()
        def one(j):
            spent = []
            def a(t): o = ask(sys.argv[2], t); spent.append(o["dollars"] or 0); return o["text"]
            try: v = (simple if "simple" in sys.argv[4:] else answer)(j["text"], j["before"], j["after"], a)
            except Exception as e: print("no answer for", j["id"], str(e)[:200]); return
            return {"id": j["id"], "answer": v["answer"], "wrong": v["wrong"], "dollars": round(sum(spent), 5)}
        with ThreadPoolExecutor(4) as pool, open(f, "a", encoding="utf-8") as h:
            for v in pool.map(one, [j for j in jobs().values() if j["id"] not in have]):
                if v: h.write(json.dumps(v, ensure_ascii=False) + "\n"); h.flush()
        print("saved in", f)
    else: print(__doc__)
