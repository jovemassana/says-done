def campsite_x1(t):
    for r in t["pitches"].values():
        if r["state"] != "open": continue
        cents = round(float(r["price"]) * 100)
        if r["kind"] == "tent":
            # 5% up, to the nearest 50 cents, in whole numbers
            halves = (cents * 105 + 2500) // 5000
            r["price"] = "%.2f" % (halves / 2)
        elif r["kind"] == "bungalow":
            r["price"] = "%.2f" % ((cents + 400) / 100)


def campsite_x2(t):
    todo = [(p, "fix tap") for p in sorted(t["pitches"]) if "tap leaks" in t["pitches"][p]["note"]]
    todo += [("P04", "level the ground"), ("P33", "cut back the tree")]
    n = 0
    for p, job in todo:
        n += 1
        t["jobs"]["*%d" % n] = {"code": "T%03d" % n, "pitch": p, "job": job, "who": "Marit", "due": "2026-05-11", "done": "no"}


def campsite_x3(t):
    for k in list(t["bookings"]):
        r = t["bookings"][k]
        if r["state"] == "cancelled" and r["arrival"] < "2026-07-01" and float(r["deposit"] or 0) != 100:
            del t["bookings"][k]


def campsite_x4(t):
    for r in t["bookings"].values():
        who = (r["guest"], r["arrival"])
        if who == ("Hollis Ashbrook", "2026-07-06"):
            r["deposit"] = "50.00"
            r["state"] = "confirmed"
        elif who == ("Greta Jessop", "2026-08-17"):
            r["nights"] = "5"
        elif who == ("Zelda Umberly", "2026-07-23"):
            r["state"] = "cancelled"
        elif who == ("Kaja Marlock", "2026-07-30"):
            r["people"] = "3"
        elif who == ("Nils Fenwold", "2026-09-07"):
            r["pitch"] = "P21"
        elif who == ("Lorne Kestrow", "2026-09-03"):
            r["note"] = "dog"


def campsite_x5(t):
    for r in t["pitches"].values():
        if r["zone"] == "hill": r["state"] = "closed"
    for r in t["bookings"].values():
        if t["pitches"][r["pitch"]]["zone"] == "hill" and r["arrival"] >= "2026-08-01" and r["state"] != "cancelled":
            r["state"] = "cancelled"
            if float(r["deposit"] or 0) > 0: r["note"] = "hill closed, pay back"


def campsite_x6(t):
    for r in t["bookings"].values():
        if r["state"] == "pending" and r["arrival"][:7] == "2026-07" and r["guest"] != "Viggo Wexcombe":
            r["state"] = "confirmed" if float(r["deposit"] or 0) > 0 else "cancelled"


def printshop_x1(t):
    for r in t["papers"].values():
        if r["supplier"] == "Fold and Sons":
            up = 103 if r["name"] in ("Yellow poster", "Pink poster") else 108
            mills = round(float(r["price"]) * 1000)
            r["price"] = "%.3f" % ((mills * up + 50) // 100 / 1000)
        elif r["supplier"] == "":
            r["supplier"] = "Pulp & Ream"


def printshop_x2(t):
    for k in list(t["orders"]):
        r = t["orders"][k]
        if r["state"] == "cancelled" and r["due"] < "2026-04-01":
            if r["product"] == "business cards" and t["customers"][r["customer"]]["name"] == "Magpie Tea Room": continue
            del t["orders"][k]


def printshop_x3(t):
    t["customers"]["*1"] = {"name": "Willow Garage", "email": "willow.garage@example.org", "town": "Harle", "discount": "0", "account": "no", "note": ""}
    t["orders"]["*1"] = {"customer": "*1", "product": "business cards", "quantity": "250", "paper": "S19", "price": "43.00", "due": "2026-06-08", "state": "new", "note": ""}
    t["orders"]["*2"] = {"customer": "C047", "product": "flyers", "quantity": "500", "paper": "S06", "price": "38.50", "due": "2026-06-05", "state": "new", "note": ""}
    t["orders"]["*3"] = {"customer": "C035", "product": "posters", "quantity": "50", "paper": "S23", "price": "", "due": "2026-06-09", "state": "new", "note": ""}
    t["orders"]["*4"] = {"customer": "C055", "product": "tickets", "quantity": "100", "paper": "S17", "price": "25.40", "due": "2026-06-04", "state": "new", "note": "rush"}


def printshop_x4(t):
    for r in t["orders"].values():
        if t["customers"][r["customer"]]["discount"] == "15" and r["state"] in ("new", "proof sent") and r["price"]:
            cents = round(float(r["price"]) * 100)
            tens = (cents * 85 + 500) // 1000
            r["price"] = "%.2f" % (tens / 10)


def printshop_x5(t):
    for r in t["orders"].values():
        if r["state"] == "printing" and r["due"] <= "2026-05-15" and r["product"] != "stickers":
            r["state"] = "ready"


def printshop_x6(t):
    old = [k for k, p in t["papers"].items() if p["name"] == "Cream laid" and p["weight"] == "160"][0]
    new = [k for k, p in t["papers"].items() if p["name"] == "Silk" and p["weight"] == "300"][0]
    t["papers"][old]["sheets"] = "0"
    t["papers"][old]["minimum"] = "0"
    for r in t["orders"].values():
        if r["paper"] != old or r["state"] not in ("new", "proof sent"): continue
        if r["product"] == "menus" and t["customers"][r["customer"]]["name"] == "Harbour Cycles": continue
        r["paper"] = new
        r["note"] = r["note"] + ", paper changed" if r["note"] else "paper changed"


def choir_x1(t):
    came_in = [
        ("Aveline Overbury", "autumn 2026", "2026-12-02", "bank"),
        ("Clemence Swanborough", "autumn 2026", "2026-12-02", "bank"),
        ("Dunstan Underhay", "autumn 2026", "2026-12-03", "bank"),
        ("Hamish Tidewell", "autumn 2026", "2026-12-03", "cash"),
        ("Katrin Nightingale", "spring 2026", "2026-12-04", "bank"),
        ("Katrin Nightingale", "autumn 2026", "2026-12-04", "bank"),
        ("Tobias Ridgewell", "autumn 2026", "2026-12-07", "bank"),
        ("Ursel Crowhurst", "autumn 2026", "2026-12-07", "card"),
    ]
    for name, term, day, how in came_in:
        for r in t["fees"].values():
            if t["members"][r["member"]]["name"] == name and r["term"] == term:
                r["paid"] = day
                r["how"] = how


def choir_x2(t):
    for r in t["fees"].values():
        if r["term"] == "autumn 2026" and float(r["amount"]) == 45 and r["paid"] == "":
            if r["note"] == "": r["note"] = "reminded once"
            elif r["note"] == "reminded once": r["note"] = "reminded twice"


def choir_x3(t):
    n = 0
    for k, m in t["members"].items():
        if m["voice"] in ("tenor", "bass") and m["state"] == "active" and m["rate"] in ("full", "reduced"):
            n += 1
            t["fees"]["*%d" % n] = {"member": k, "term": "spring 2027", "amount": "48.00" if m["rate"] == "full" else "25.00", "due": "2027-01-31", "paid": "", "how": "", "note": ""}


def choir_x4(t):
    gone = [k for k, m in t["members"].items() if m["state"] == "left" and m["name"] != "Hamish Dovedale"]
    for k in list(t["fees"]):
        if t["fees"][k]["member"] in gone: del t["fees"][k]
    for k in gone: del t["members"][k]


def choir_x5(t):
    seven = ["Kyrie in G", "Snow, Softly", "Holly Round", "Star over the Harbour", "Shepherds, Wake", "A Carol for Nobody", "Goodnight, Good Neighbours"]
    for r in t["scores"].values():
        if r["title"] in seven:
            r["concert"] = "yes"
            r["shelf"] = "1"
        else:
            r["concert"] = "no"


def choir_x6(t):
    for k, m in t["members"].items():
        if m["state"] == "active" and m["joined"] < "2015-01-01" and m["rate"] == "full":
            m["rate"] = "reduced"
            for r in t["fees"].values():
                if r["member"] == k and r["term"] == "autumn 2026" and r["paid"] == "":
                    r["amount"] = "25.00"
