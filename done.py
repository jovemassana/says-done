"""The AI says done. Is it?

    python done.py before after "the request"
    python done.py example/before example/after example/request.txt

before and after are folders with one CSV file per list, or one CSV file each.
The first column names the row and must not repeat.
"""
import argparse, csv, io, json, sys
from pathlib import Path

ASK = """Somebody asked an assistant to do a job in some lists. Check the lists, not the assistant: is everything that was asked really in them, and was nothing else changed?

REQUEST
{request}

THE LISTS
Every row is shown once. A program compared the lists before and after the job and marked the rows:
  (no mark)  not changed
  CHANGED    the row as it was before, then every cell that is different now
  NEW        the row was not there before
  GONE       the row is not there any more
{note}
{lists}

Work in this order.
1. From the request and the rows as they were before, find every row that had to change, and what it had to become. Do not start from the marks.
2. Is one of those rows without a mark, or did it become something else? Then the job is not done.
3. Is a row marked that the request did not ask for, or a cell changed that nobody asked for? Then the job is not done either.
A code or number that the system gave to a new row is fine, also when it looks different from the others.

End with one line of JSON: {{"answer": "DONE"}} or {{"answer": "NOT DONE", "wrong": ["code of the row: what is missing or wrong"]}}"""


PROVE = """Somebody asked an assistant to do a job in some lists. A first reader compared the lists before and after and wrote complaints. Some complaints may be mistakes of the reader. Check each one.

REQUEST
{request}

THE LISTS
A program marked the rows. No mark: not changed. CHANGED: the row as it was before, then every cell that is different now. NEW: was not there before. GONE: is not there any more.
{lists}

THE COMPLAINTS
{claims}

For each complaint write one line:
number | the words of the request that decide it, copied, with every condition they hold | what the row (and the row it belongs to in another list) really says for each of those conditions | stands or falls
Read words like "their", "those" and "the rest" back to who or what they mean. Compare dates and numbers digit by digit. A complaint stands only if the lists are really not as the request wants them.
If more than ten complaints say the same thing, prove the first three; the others stand or fall with them.

End with one line of JSON with the numbers of all complaints that stand: {{"answer": "RIGHT", "stand": [1, 2]}} or, if none stands, {{"answer": "WRONG", "stand": []}}"""


def table(f):
    data = f.read_bytes()
    try: text = data.decode("utf-8-sig")
    except UnicodeDecodeError: text = data.decode("cp1252")  # older Excel
    head = text.splitlines()[0] if text.strip() else ""; reader = csv.DictReader(io.StringIO(text, newline=""), delimiter=max(",;\t", key=head.count)); columns = reader.fieldnames or []; rows = list(reader)
    if not columns: raise ValueError(f"{f}: no header")
    if len(set(columns)) != len(columns): raise ValueError(f"{f}: two columns have the same name")
    if any(None in r for r in rows): raise ValueError(f"{f}: a row has more cells than the header")
    if len({r[columns[0]] for r in rows}) != len(rows): raise ValueError(f"{f}: the first column repeats, so the rows cannot be told apart")
    return columns, {r[columns[0]]: r for r in rows}


def load(path):
    path = Path(path); files = sorted(path.glob("*.csv")) if path.is_dir() else [path]
    if not files: raise ValueError(f"no CSV file in {path}")
    return {f.stem if path.is_dir() else "list": table(f) for f in files}


def line(cells):
    out = io.StringIO(); csv.writer(out, lineterminator="").writerow(cells); return out.getvalue()


def marked(before, after):
    """Every row once, with a mark on what is different. Returns the text and the number of marks."""
    text, count = [], 0
    for name in {**before, **after}:
        was, old = before.get(name, (after.get(name, ([], {}))[0], {})); now, new = after.get(name, (was, {})); body = []
        columns = was + [c for c in now if c not in was]
        body += [f"NEW      the whole column {c}" for c in now if c not in was] + [f"GONE     the whole column {c}" for c in was if c not in now]
        for key in {**old, **new}:
            a, b = old.get(key), new.get(key)
            if a is None: body.append("NEW      " + line([b.get(c) or "" for c in columns]))
            elif b is None: body.append("GONE     " + line([a.get(c) or "" for c in columns]))
            else:
                changed = [f'{c}: "{a.get(c) or ""}" -> "{b.get(c) or ""}"' for c in columns if (a.get(c) or "") != (b.get(c) or "")]
                body.append(("CHANGED  " if changed else "         ") + line([a.get(c) or "" for c in columns]) + ("   ==> " + "; ".join(changed) if changed else ""))
        count += sum(not r.startswith(" ") for r in body); text.append(f"\n## {name} ({len(old)} rows before, {len(new)} now)\n         {line(columns)}\n" + "\n".join(body))
    return "\n".join(text), count


def last(text, words):
    """The last line of JSON with an answer we know, or nothing."""
    try: v = json.loads(text[text.rindex('{"answer"'):text.rindex("}") + 1])
    except ValueError: return None
    return v if v.get("answer") in words else None


def answer(request, before, after, ask):
    lists, count = marked(before, after)
    if not count: return {"answer": "NOT DONE", "wrong": ["nothing at all changed in the lists"], "marks": 0}
    question = ASK.format(request=request, lists=lists, note=f"{count} rows have a mark."); look = lambda: last(ask(question), ("DONE", "NOT DONE"))
    first = look() or look()
    if not first: return {"answer": "CANNOT TELL", "wrong": ["no clear answer came back"], "marks": count}
    if first["answer"] == "DONE": return {"answer": "DONE", "wrong": [], "marks": count}
    claims = [str(w) for w in first.get("wrong", [])]  # a complaint has to prove itself
    proof = last(ask(PROVE.format(request=request, lists=lists, claims="\n".join(f"{i}. {c}" for i, c in enumerate(claims[:25], 1)))), ("RIGHT", "WRONG"))
    stand = [claims[i - 1] for i in proof.get("stand", []) if isinstance(i, int) and 0 < i <= len(claims[:25])] if proof else claims
    if stand: return {"answer": "NOT DONE", "wrong": stand + claims[25:], "marks": count}
    again = look()  # no complaint is left: somebody has to say DONE with fresh eyes
    if again and again["answer"] == "DONE": return {"answer": "DONE", "wrong": [], "marks": count}
    return {"answer": "CANNOT TELL", "wrong": claims, "marks": count}


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("before"); a.add_argument("after"); a.add_argument("request"); a.add_argument("--model", default="haiku"); a = a.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from model import ask
    if a.request.endswith(".txt") and Path(a.request).is_file(): a.request = Path(a.request).read_text("utf-8")
    try: r = answer(a.request, load(a.before), load(a.after), lambda t: ask(a.model, t)["text"])
    except Exception as e: print("NO CHECK:", e or repr(e), file=sys.stderr); sys.exit(3)
    print(r["answer"]); print("\n".join("  " + str(w) for w in r["wrong"]))
    sys.exit({"DONE": 0, "NOT DONE": 1}.get(r["answer"], 2))
