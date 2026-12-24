def campsite_x1(t):
    for r in t["pitches"].values():
        if r["state"] != "open": continue
        cents = round(float(r["price"]) * 100)
        if r["kind"] == "tent":
            # nearest 50 cents, a tie goes up
            r["price"] = "%.2f" % (((cents * 105 + 2500) // 5000) * 50 / 100)
        elif r["kind"] == "bungalow":
            r["price"] = "%.2f" % ((cents + 400) / 100)


def campsite_x2(t):
    jobs = [(p, "fix tap") for p in sorted(t["pitches"]) if "tap leaks" in t["pitches"][p]["note"].lower()]
    jobs += [("P04", "level the ground"), ("P33", "cut back the tree")]
    for i, (p, job) in enumerate(jobs):
        t["jobs"]["T%03d" % (i + 1)] = {"pitch": p, "job": job, "who": "Marit", "due": "2026-05-11", "done": "no"}


def campsite_x3(t):
    for c in list(t["bookings"]):
        r = t["bookings"][c]
        if r["state"] == "cancelled" and r["arrival"] < "2026-07-01" and float(r["deposit"] or 0) != 100:
            del t["bookings"][c]


def campsite_x4(t):
    for r in t["bookings"].values():
        key = (r["guest"], r["arrival"])
        if key == ("Hollis Ashbrook", "2026-07-06"):
            r["deposit"] = "50.00"
            r["state"] = "confirmed"
        elif key == ("Greta Jessop", "2026-08-17"):
            r["nights"] = "5"
        elif key == ("Zelda Umberly", "2026-07-23"):
            r["state"] = "cancelled"
        elif key == ("Kaja Marlock", "2026-07-30"):
            r["people"] = "3"
        elif key == ("Nils Fenwold", "2026-09-07"):
            r["pitch"] = "P21"
        elif key == ("Lorne Kestrow", "2026-09-03"):
            r["note"] = "dog"


def campsite_x5(t):
    hill = set()
    for code, p in t["pitches"].items():
        if p["zone"] == "hill":
            hill.add(code)
            p["state"] = "closed"
    for r in t["bookings"].values():
        if r["pitch"] in hill and r["arrival"] >= "2026-08-01" and r["state"] != "cancelled":
            r["state"] = "cancelled"
            if float(r["deposit"] or 0) > 0:
                r["note"] = "hill closed, pay back"


def campsite_x6(t):
    for r in t["bookings"].values():
        if r["state"] == "pending" and r["arrival"][:7] == "2026-07" and r["guest"] != "Viggo Wexcombe":
            r["state"] = "confirmed" if float(r["deposit"] or 0) > 0 else "cancelled"


def printshop_x1(t):
    for r in t["papers"].values():
        if r["supplier"] == "Fold and Sons":
            factor = 1.03 if r["name"] in ("Yellow poster", "Pink poster") else 1.08
            r["price"] = "%.3f" % (float(r["price"]) * factor)
        elif r["supplier"] == "":
            r["supplier"] = "Pulp & Ream"


def printshop_x2(t):
    tea = [c for c, r in t["customers"].items() if r["name"] == "Magpie Tea Room"]
    for c in list(t["orders"]):
        r = t["orders"][c]
        if r["state"] == "cancelled" and r["due"] < "2026-04-01":
            if r["customer"] in tea and r["product"] == "business cards": continue
            del t["orders"][c]


def printshop_x3(t):
    who = {r["name"]: c for c, r in t["customers"].items()}
    paper = {(r["name"] + " " + r["weight"]): c for c, r in t["papers"].items()}
    named = {r["name"]: c for c, r in t["papers"].items()}
    t["customers"]["*1"] = {"name": "Willow Garage", "email": "willow.garage@example.org", "town": "Harle",
                            "discount": "0", "account": "no", "note": ""}
    rows = [("*1", "business cards", "250", named["Linen card"], "43.00", "2026-06-08", ""),
            (who["Harbour Vets"], "flyers", "500", paper["Gloss 130"], "38.50", "2026-06-05", ""),
            (who["Quince Cycles"], "posters", "50", named["Yellow poster"], "", "2026-06-09", ""),
            (who["Amber Joinery"], "tickets", "100", paper["Recycled 120"], "25.40", "2026-06-04", "rush")]
    for i, (cu, prod, q, pa, price, due, note) in enumerate(rows):
        t["orders"]["*%d" % (i + 1)] = {"customer": cu, "product": prod, "quantity": q, "paper": pa,
                                        "price": price, "due": due, "state": "new", "note": note}


def printshop_x4(t):
    for r in t["orders"].values():
        if t["customers"][r["customer"]]["discount"] == "15" and r["state"] in ("new", "proof sent") and r["price"]:
            cents = round(float(r["price"]) * 100)
            # nearest 10 cents, a tie goes up
            r["price"] = "%.2f" % (((cents * 85 + 500) // 1000) / 10)


def printshop_x5(t):
    for r in t["orders"].values():
        if r["state"] == "printing" and r["due"] <= "2026-05-15" and r["product"] != "stickers":
            r["state"] = "ready"


def printshop_x6(t):
    old = [c for c, r in t["papers"].items() if r["name"] == "Cream laid" and r["weight"] == "160"][0]
    new = [c for c, r in t["papers"].items() if r["name"] == "Silk" and r["weight"] == "300"][0]
    t["papers"][old]["sheets"] = "0"
    t["papers"][old]["minimum"] = "0"
    for r in t["orders"].values():
        if r["paper"] == old and r["state"] in ("new", "proof sent"):
            if r["product"] == "menus" and t["customers"][r["customer"]]["name"] == "Harbour Cycles": continue
            r["paper"] = new
            r["note"] = r["note"] + ", paper changed" if r["note"] else "paper changed"


def choir_x1(t):
    paid = {"Aveline Overbury": ("2026-12-02", "bank", ["autumn 2026"]),
            "Clemence Swanborough": ("2026-12-02", "bank", ["autumn 2026"]),
            "Dunstan Underhay": ("2026-12-03", "bank", ["autumn 2026"]),
            "Hamish Tidewell": ("2026-12-03", "cash", ["autumn 2026"]),
            "Katrin Nightingale": ("2026-12-04", "bank", ["spring 2026", "autumn 2026"]),
            "Tobias Ridgewell": ("2026-12-07", "bank", ["autumn 2026"]),
            "Ursel Crowhurst": ("2026-12-07", "card", ["autumn 2026"])}
    for r in t["fees"].values():
        name = t["members"][r["member"]]["name"]
        if name in paid and r["term"] in paid[name][2]:
            r["paid"] = paid[name][0]
            r["how"] = paid[name][1]


def choir_x2(t):
    for r in t["fees"].values():
        if r["term"] == "autumn 2026" and r["paid"] == "" and float(r["amount"]) == 45:
            if r["note"] == "": r["note"] = "reminded once"
            elif r["note"] == "reminded once": r["note"] = "reminded twice"


def choir_x3(t):
    n = 0
    for code, m in t["members"].items():
        if m["voice"] in ("tenor", "bass") and m["state"] == "active" and m["rate"] != "free":
            n += 1
            t["fees"]["*%d" % n] = {"member": code, "term": "spring 2027",
                                    "amount": "48.00" if m["rate"] == "full" else "25.00",
                                    "due": "2027-01-31", "paid": "", "how": "", "note": ""}


def choir_x4(t):
    gone = [c for c, m in t["members"].items() if m["state"] == "left" and m["name"] != "Hamish Dovedale"]
    for c in list(t["fees"]):
        if t["fees"][c]["member"] in gone:
            del t["fees"][c]
    for c in gone:
        del t["members"][c]


def choir_x5(t):
    programme = ["Kyrie in G", "Snow, Softly", "Holly Round", "Star over the Harbour", "Shepherds, Wake",
                 "A Carol for Nobody", "Goodnight, Good Neighbours"]
    for r in t["scores"].values():
        if r["title"] in programme:
            r["concert"] = "yes"
            r["shelf"] = "1"
        else:
            r["concert"] = "no"


def choir_x6(t):
    moved = []
    for code, m in t["members"].items():
        if m["state"] == "active" and m["joined"] < "2015-01-01" and m["rate"] == "full":
            m["rate"] = "reduced"
            moved.append(code)
    for r in t["fees"].values():
        if r["member"] in moved and r["term"] == "autumn 2026" and r["paid"] == "":
            r["amount"] = "25.00"
