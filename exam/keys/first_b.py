def optician_x1(t):
    n = 0
    for c in sorted(t["orders"]):
        r = t["orders"][c]
        if r["status"] == "ready" and r["due"] <= "2026-04-06" and float(r["paid"]) < float(r["price"]):
            n += 1
            k = "K%02d" % n
            t["callbacks"][k] = {"code": k, "customer": r["customer"], "reason": "collect and pay", "ref": c, "added": "2026-04-20"}


def optician_x2(t):
    def week_later(d):
        y, m, day = [int(p) for p in d.split("-")]
        length = {1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}[m]
        day += 7
        if day > length:
            day -= length
            m += 1
            if m > 12:
                m = 1
                y += 1
        return "%04d-%02d-%02d" % (y, m, day)
    for r in t["orders"].values():
        if r["lab"] == "Beacon" and r["status"] in ("ordered", "at lab"):
            r["lab"] = "Northlight" if r["item"] == "reading glasses" else "Clearway"
            r["due"] = week_later(r["due"])


def optician_x3(t):
    todo = [c for c, r in t["appointments"].items()
            if r["optician"] == "Marcus" and r["date"] == "2026-04-23" and r["status"] != "cancelled"]
    todo = sorted(todo, key=lambda c: (t["appointments"][c]["time"], c))
    n = 0
    for c in todo:
        r = t["appointments"][c]
        if "10:00" <= r["time"] <= "14:30":
            r["optician"] = "Priya"
        else:
            r["status"] = "cancelled"
            n += 1
            k = "K%02d" % n
            t["callbacks"][k] = {"code": k, "customer": r["customer"], "reason": "rebook", "ref": c, "added": "2026-04-20"}


def optician_x4(t):
    for c in list(t["orders"]):
        r = t["orders"][c]
        if r["status"] == "cancelled" and float(r["paid"]) == 0 and r["due"][:7] in ("2026-02", "2026-03"):
            del t["orders"][c]


def optician_x5(t):
    slips = {"R022": 183.00, "R087": 100.00, "R130": 65.00, "R153": 195.00,
             "R189": 79.00, "R046": 11.00, "R281": 50.00, "R298": 111.00}
    for c, amount in slips.items():
        r = t["orders"][c]
        paid = round(float(r["paid"]) + amount, 2)
        r["paid"] = "%.2f" % paid
        if paid >= float(r["price"]) and r["status"] == "ready":
            r["status"] = "collected"


def optician_x6(t):
    a = t["appointments"]
    for r in a.values():
        if r["customer"] == "Nadim Thorne":
            r["status"] = "cancelled"
        if r["customer"] == "Hamish Ashcombe" and r["date"] == "2026-04-23":
            r["status"] = "cancelled"
        if r["customer"] == "Vera Thorne" and r["date"] == "2026-04-24":
            r["status"] = "cancelled"
    new = [("Rosalind Kemp", "2026-04-22", "09:30", "Priya"),
           ("Owen Tadlow", "2026-04-23", "14:00", "Priya"),
           ("Gil Strand", "2026-04-25", "10:00", "Marcus"),
           ("Petra Vinter", "2026-04-24", "09:30", "Marcus")]
    code = 73
    k = 1
    for who, date, time, optician in new:
        taken = [r for r in a.values() if r["date"] == date and r["time"] == time
                 and r["optician"] == optician and r["status"] != "cancelled"]
        if taken:
            c = "K%02d" % k
            k += 1
            t["callbacks"][c] = {"code": c, "customer": who, "reason": "find a slot", "ref": "", "added": "2026-04-20"}
        else:
            c = "A%03d" % code
            code += 1
            a[c] = {"code": c, "customer": who, "date": date, "time": time, "optician": optician,
                    "kind": "eye test", "status": "booked"}


def toolhire_x1(t):
    for r in t["tools"].values():
        if r["condition"] == "needs repair":
            continue
        if r["group"] == "garden":
            r["dayrate"] = "%.2f" % round(float(r["dayrate"]) * 1.1, 2)
        elif r["group"] == "access":
            r["dayrate"] = "%.2f" % (float(r["dayrate"]) + 2)


def toolhire_x2(t):
    back = {"hammer drill no 1": False, "ladder 3 section no 4": True, "pressure washer no 4": False,
            "tower scaffold no 5": False, "ladder 3 section no 5": False, "dehumidifier no 4": True,
            "hammer drill no 5": False}
    for c, tool in t["tools"].items():
        if tool["name"] not in back:
            continue
        damaged = back[tool["name"]]
        if damaged:
            tool["condition"] = "needs repair"
        for h in t["hires"].values():
            if h["tool"] == c and h["returned"] == "":
                h["returned"] = "2026-05-11"
                if damaged:
                    h["depositstate"] = "kept"
                elif h["due"] >= "2026-05-11":
                    h["depositstate"] = "refunded"


def toolhire_x3(t):
    def days(b):
        # day number counted from 1 May 2026
        first = int(b["start"][8:]) + {"05": 0, "06": 31}[b["start"][5:7]]
        return set(range(first, first + int(b["days"])))

    def kind(c):
        return t["tools"][c]["name"].split(" no ")[0]
    for c in sorted(t["bookings"]):
        b = t["bookings"][c]
        if t["tools"][b["tool"]]["condition"] != "needs repair":
            continue
        if kind(b["tool"]) == "carpet cleaner":
            del t["bookings"][c]
            continue
        free = [x for x in sorted(t["tools"])
                if kind(x) == kind(b["tool"]) and t["tools"][x]["condition"] in ("good", "fair")
                and not any(o["tool"] == x and days(o) & days(b) for o in t["bookings"].values())]
        if free:
            b["tool"] = free[0]
        else:
            del t["bookings"][c]


def toolhire_x4(t):
    tools = set()
    for h in t["hires"].values():
        if h["returned"] == "" and h["due"] <= "2026-04-27":
            h["depositstate"] = "kept"
            tools.add(h["tool"])
    for b in t["bookings"].values():
        if b["tool"] in tools:
            b["note"] = "tool not back"


def toolhire_x5(t):
    def days(b):
        # day number counted from 1 May 2026
        first = int(b["start"][8:]) + {"05": 0, "06": 31}[b["start"][5:7]]
        return set(range(first, first + int(b["days"])))
    new = [("Aaron Ainsley", "chainsaw", "2026-05-23", "2"),
           ("Marlpit Builders", "plate compactor", "2026-05-26", "3"),
           ("Una Kirkbride", "rotavator", "2026-05-17", "3"),
           ("Jola Priestnall", "floor sander", "2026-05-15", "2")]
    n = 46
    for who, kind, start, length in new:
        c = "B%02d" % n
        n += 1
        b = {"code": c, "customer": who, "start": start, "days": length, "confirmed": "no"}
        free = [x for x in sorted(t["tools"])
                if t["tools"][x]["name"].split(" no ")[0] == kind and t["tools"][x]["condition"] != "needs repair"
                and not any(o["tool"] == x and days(o) & days(b) for o in t["bookings"].values())]
        b["tool"] = free[0]
        b["note"] = "quote %.2f" % (int(length) * float(t["tools"][free[0]]["dayrate"]))
        t["bookings"][c] = b


def toolhire_x6(t):
    for r in t["tools"].values():
        if r["condition"] == "good" and (r["serviced"] == "" or r["serviced"] < "2025-10-01"):
            r["condition"] = "fair"


def allotment_x1(t):
    for r in t["plots"].values():
        if r["site"] == "Canal Side" and r["state"] != "on notice":
            r["rent"] = "%.2f" % round(float(r["rent"]) * 1.1, 2)


def allotment_x2(t):
    n = 0
    for c in sorted(t["plots"]):
        r = t["plots"][c]
        if r["site"] == "Mill Lane" and r["state"] == "let" and r["paid"] in ("no", "part"):
            n += 1
            k = "L%02d" % n
            amount = float(r["rent"]) if r["paid"] == "no" else float(r["rent"]) / 2
            t["letters"][k] = {"code": k, "plot": c, "name": r["holder"], "kind": "rent reminder",
                               "dated": "2026-06-01", "amount": "%.2f" % amount}


def allotment_x3(t):
    for c in list(t["waiting"]):
        r = t["waiting"][c]
        if r["status"] == "withdrawn":
            del t["waiting"][c]
        elif (r["status"] == "waiting" and r["email"] == "" and r["contacted"] < "2026-01-01"
              and "prefers phone" not in r["note"]):
            # an empty contacted date (never contacted) also sorts before 2026
            del t["waiting"][c]


def allotment_x4(t):
    n = 0
    for c in sorted(t["plots"]):
        p = t["plots"][c]
        if p["site"] != "Orchard Field" or p["state"] != "vacant":
            continue
        fits = [w for w, r in t["waiting"].items()
                if r["status"] == "waiting" and r["email"] != ""
                and r["site"] in ("Orchard Field", "any") and r["size"] in (p["size"], "any")]
        if not fits:
            continue
        w = t["waiting"][min(fits, key=lambda x: (t["waiting"][x]["joined"], x))]
        w["status"] = "offered"
        w["contacted"] = "2026-06-01"
        n += 1
        k = "L%02d" % n
        t["letters"][k] = {"code": k, "plot": c, "name": w["name"], "kind": "plot offer",
                           "dated": "2026-06-01", "amount": p["rent"]}


def allotment_x5(t):
    seen = {"F001": "poor", "F002": "fair", "F013": "poor", "F014": "poor", "F016": "poor",
            "F018": "poor", "F022": "good", "F044": "poor", "F058": "fair"}
    n = 0
    for c in sorted(seen):
        p = t["plots"][c]
        if p["holder"] == "":
            continue
        before = p["tended"]
        p["tended"] = seen[c]
        p["inspected"] = "2026-06-01"
        if seen[c] == "poor" and p["state"] != "on notice":
            if before == "poor":
                p["state"] = "on notice"
                kind = "final notice"
            else:
                kind = "tidy warning"
            n += 1
            k = "L%02d" % n
            t["letters"][k] = {"code": k, "plot": c, "name": p["holder"], "kind": kind,
                               "dated": "2026-06-01", "amount": ""}


def allotment_x6(t):
    p = t["plots"]
    p["M013"]["state"] = "let"
    p["M013"]["holder"] = "Anwen Brambling"
    p["M013"]["paid"] = p["M003"]["paid"]
    p["M013"]["tended"] = ""
    for c in ("M024", "F018", "M003"):
        p[c]["state"] = "vacant"
        p[c]["holder"] = ""
        p[c]["paid"] = ""
        p[c]["tended"] = ""
    waiting = [r["name"] for r in t["waiting"].values() if r["status"] == "waiting"]
    n = 69
    for who, site, size in [("Hetty Marlowe", "any", "half"), ("Jago Hollis", "any", "half"),
                            ("Owen Tadlow", "Canal Side", "full")]:
        if who in waiting:
            continue
        k = "W%02d" % n
        n += 1
        t["waiting"][k] = {"code": k, "name": who, "joined": "2026-06-01", "site": site, "size": size,
                           "status": "waiting", "email": ""}
