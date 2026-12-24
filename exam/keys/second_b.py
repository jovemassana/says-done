def optician_x1(t):
    n = 0
    for code in sorted(t["orders"]):
        r = t["orders"][code]
        if r["status"] == "ready" and r["due"] <= "2026-04-06" and float(r["paid"]) < float(r["price"]):
            n += 1
            k = "K%02d" % n
            t["callbacks"][k] = {"code": k, "customer": r["customer"], "reason": "collect and pay", "ref": code, "added": "2026-04-20"}

def optician_x2(t):
    length = {1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
    for r in t["orders"].values():
        if r["lab"] == "Beacon" and r["status"] in ("ordered", "at lab"):
            r["lab"] = "Northlight" if r["item"] == "reading glasses" else "Clearway"
            y, m, d = [int(p) for p in r["due"].split("-")]
            d += 7
            if d > length[m]:
                d -= length[m]
                m += 1
                if m > 12:
                    m = 1
                    y += 1
            r["due"] = "%04d-%02d-%02d" % (y, m, d)

def optician_x3(t):
    # TWO WAYS: an already cancelled Marcus appointment inside 10:00-14:30 is left as it is (not given to Priya).
    n = 0
    a = t["appointments"]
    for code in sorted(a, key=lambda c: (a[c]["time"], c)):
        r = a[code]
        if r["date"] == "2026-04-23" and r["optician"] == "Marcus" and r["status"] != "cancelled":
            if "10:00" <= r["time"] <= "14:30":
                r["optician"] = "Priya"
            else:
                r["status"] = "cancelled"
                n += 1
                k = "K%02d" % n
                t["callbacks"][k] = {"code": k, "customer": r["customer"], "reason": "rebook", "ref": code, "added": "2026-04-20"}

def optician_x4(t):
    for code in list(t["orders"]):
        r = t["orders"][code]
        if r["status"] == "cancelled" and float(r["paid"]) == 0 and r["due"][:7] in ("2026-02", "2026-03"):
            del t["orders"][code]

def optician_x5(t):
    slips = {"R022": 183.00, "R087": 100.00, "R130": 65.00, "R153": 195.00,
             "R189": 79.00, "R046": 11.00, "R281": 50.00, "R298": 111.00}
    for code, amount in slips.items():
        r = t["orders"][code]
        paid = round(float(r["paid"]) + amount, 2)
        r["paid"] = "%.2f" % paid
        if paid >= float(r["price"]) and r["status"] == "ready":
            r["status"] = "collected"

def optician_x6(t):
    a = t["appointments"]
    for r in a.values():
        if ((r["customer"] == "Nadim Thorne")
                or (r["customer"] == "Hamish Ashcombe" and r["date"] == "2026-04-23")
                or (r["customer"] == "Vera Thorne" and r["date"] == "2026-04-24")):
            r["status"] = "cancelled"
    wanted = [("Rosalind Kemp", "2026-04-22", "09:30", "Priya"),
              ("Owen Tadlow", "2026-04-23", "14:00", "Priya"),
              ("Gil Strand", "2026-04-25", "10:00", "Marcus"),
              ("Petra Vinter", "2026-04-24", "09:30", "Marcus")]
    n = 73
    k = 0
    for customer, date, time, who in wanted:
        taken = any(r["date"] == date and r["time"] == time and r["optician"] == who and r["status"] != "cancelled" for r in a.values())
        if taken:
            k += 1
            c = "K%02d" % k
            t["callbacks"][c] = {"code": c, "customer": customer, "reason": "find a slot", "ref": "", "added": "2026-04-20"}
        else:
            c = "A%03d" % n
            n += 1
            a[c] = {"code": c, "customer": customer, "date": date, "time": time, "optician": who, "kind": "eye test", "status": "booked"}

def toolhire_x1(t):
    for r in t["tools"].values():
        if r["condition"] == "needs repair":
            continue
        if r["group"] == "garden":
            r["dayrate"] = "%.2f" % (float(r["dayrate"]) * 1.1)
        elif r["group"] == "access":
            r["dayrate"] = "%.2f" % (float(r["dayrate"]) + 2)

def toolhire_x2(t):
    back = ["hammer drill no 1", "ladder 3 section no 4", "pressure washer no 4", "tower scaffold no 5",
            "ladder 3 section no 5", "dehumidifier no 4", "hammer drill no 5"]
    damaged = ["ladder 3 section no 4", "dehumidifier no 4"]
    for code, tool in t["tools"].items():
        if tool["name"] not in back:
            continue
        for r in t["hires"].values():
            if r["tool"] == code and r["returned"] == "":
                r["returned"] = "2026-05-11"
                if tool["name"] in damaged:
                    r["depositstate"] = "kept"
                elif "2026-05-11" <= r["due"]:
                    r["depositstate"] = "refunded"
                else:
                    r["depositstate"] = "held"
        if tool["name"] in damaged:
            tool["condition"] = "needs repair"

def toolhire_x3(t):
    tools = t["tools"]
    bookings = t["bookings"]
    def days(b):
        first = int(b["start"][8:])
        if b["start"][5:7] == "06":
            first += 31
        return set(range(first, first + int(b["days"])))
    for code in sorted(bookings):
        b = bookings[code]
        tool = tools[b["tool"]]
        if tool["condition"] != "needs repair":
            continue
        kind = tool["name"].rsplit(" no ", 1)[0]
        free = []
        if kind != "carpet cleaner":
            for c in sorted(tools):
                other = tools[c]
                if other["name"].rsplit(" no ", 1)[0] != kind or other["condition"] not in ("good", "fair"):
                    continue
                if any(o["tool"] == c and days(o) & days(b) for o in bookings.values()):
                    continue
                free.append(c)
        if free:
            b["tool"] = free[0]
        else:
            del bookings[code]

def toolhire_x4(t):
    missing = set()
    for r in t["hires"].values():
        if r["returned"] == "" and r["due"] <= "2026-04-27":
            r["depositstate"] = "kept"
            missing.add(r["tool"])
    for b in t["bookings"].values():
        if b["tool"] in missing:
            b["note"] = "tool not back"

def toolhire_x5(t):
    tools = t["tools"]
    bookings = t["bookings"]
    wanted = [("Aaron Ainsley", "chainsaw", 23, 2),
              ("Marlpit Builders", "plate compactor", 26, 3),
              ("Una Kirkbride", "rotavator", 17, 3),
              ("Jola Priestnall", "floor sander", 15, 2)]
    n = 46
    for customer, kind, first, length in wanted:
        need = set(range(first, first + length))
        for c in sorted(tools):
            tool = tools[c]
            if tool["name"].rsplit(" no ", 1)[0] != kind or tool["condition"] == "needs repair":
                continue
            clash = False
            for o in bookings.values():
                if o["tool"] == c:
                    s = int(o["start"][8:])
                    if need & set(range(s, s + int(o["days"]))):
                        clash = True
            if clash:
                continue
            k = "B%02d" % n
            bookings[k] = {"code": k, "customer": customer, "tool": c, "start": "2026-05-%02d" % first,
                           "days": str(length), "confirmed": "no",
                           "note": "quote %.2f" % (length * float(tool["dayrate"]))}
            n += 1
            break

def toolhire_x6(t):
    for r in t["tools"].values():
        if r["condition"] == "good" and (r["serviced"] == "" or r["serviced"] < "2025-10-01"):
            r["condition"] = "fair"

def allotment_x1(t):
    for r in t["plots"].values():
        if r["site"] == "Canal Side" and r["state"] != "on notice":
            r["rent"] = "%.2f" % (float(r["rent"]) * 1.1)

def allotment_x2(t):
    n = 0
    for code in sorted(t["plots"]):
        r = t["plots"][code]
        if r["site"] == "Mill Lane" and r["state"] != "on notice" and r["paid"] in ("no", "part"):
            n += 1
            k = "L%02d" % n
            amount = float(r["rent"]) if r["paid"] == "no" else float(r["rent"]) / 2
            t["letters"][k] = {"code": k, "plot": code, "name": r["holder"], "kind": "rent reminder", "dated": "2026-06-01", "amount": "%.2f" % amount}

def allotment_x3(t):
    for code in list(t["waiting"]):
        r = t["waiting"][code]
        stale = r["contacted"] == "" or r["contacted"] < "2026-01-01"
        if r["status"] == "withdrawn" or (r["status"] == "waiting" and r["email"] == "" and stale and "prefers phone" not in r["note"]):
            del t["waiting"][code]

def allotment_x4(t):
    n = 0
    for code in sorted(t["plots"]):
        p = t["plots"][code]
        if p["site"] != "Orchard Field" or p["state"] != "vacant":
            continue
        fits = [r for r in t["waiting"].values()
                if r["status"] == "waiting" and r["email"] != ""
                and r["site"] in ("Orchard Field", "any") and r["size"] in (p["size"], "any")]
        if not fits:
            continue
        w = sorted(fits, key=lambda r: r["joined"])[0]
        w["status"] = "offered"
        w["contacted"] = "2026-06-01"
        n += 1
        k = "L%02d" % n
        t["letters"][k] = {"code": k, "plot": code, "name": w["name"], "kind": "plot offer", "dated": "2026-06-01", "amount": p["rent"]}

def allotment_x5(t):
    seen = {"F001": "poor", "F002": "fair", "F013": "poor", "F014": "poor", "F016": "poor",
            "F018": "poor", "F022": "good", "F044": "poor", "F058": "fair"}
    n = 0
    for code in sorted(seen):
        p = t["plots"][code]
        if p["holder"] == "":
            continue
        before = p["tended"]
        p["tended"] = seen[code]
        p["inspected"] = "2026-06-01"
        if seen[code] != "poor" or p["state"] == "on notice":
            continue
        if before == "poor":
            p["state"] = "on notice"
            kind = "final notice"
        else:
            kind = "tidy warning"
        n += 1
        k = "L%02d" % n
        t["letters"][k] = {"code": k, "plot": code, "name": p["holder"], "kind": kind, "dated": "2026-06-01", "amount": ""}

def allotment_x6(t):
    plots = t["plots"]
    paid = plots["M003"]["paid"]
    for code in ("M024", "F018", "M003"):
        p = plots[code]
        p["state"] = "vacant"
        p["holder"] = ""
        p["paid"] = ""
        p["tended"] = ""
    p = plots["M013"]
    p["state"] = "let"
    p["holder"] = "Anwen Brambling"
    p["paid"] = paid
    p["tended"] = ""
    n = 69
    for name, site, size in [("Hetty Marlowe", "any", "half"), ("Jago Hollis", "any", "half"), ("Owen Tadlow", "Canal Side", "full")]:
        if any(r["name"] == name and r["status"] == "waiting" for r in t["waiting"].values()):
            continue
        k = "W%02d" % n
        n += 1
        t["waiting"][k] = {"code": k, "name": name, "joined": "2026-06-01", "site": site, "size": size, "status": "waiting", "email": ""}
