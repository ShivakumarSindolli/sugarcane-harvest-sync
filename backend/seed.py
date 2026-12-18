import datetime as dt
import csv
import json
import os
import random
import sys

import numpy as np
import pandas as pd

import db
import mat
import plan


def mid(g):
    rg = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
    return sum(p[1] for p in rg) / len(rg), sum(p[0] for p in rg) / len(rg)


def fields(c=None):
    fj = json.loads((db.rt / "data" / "real" / "fields.geojson").read_text())
    fl = []
    for f in fj["features"]:
        p = f["properties"]
        la, lo = mid(f["geometry"])
        fl.append((p["field_id"], p["area_ha"], p.get("ndvi_mean"), p.get("cane_score"), json.dumps(f["geometry"]), la, lo))
    with db.con() as c:
        c.execute("delete from fields")
        c.executemany("insert into fields values (?,?,?,?,?,?,?)", fl)
    return fl


def inside(la, lo, g):
    rg = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
    c = False
    j = len(rg) - 1
    for i in range(len(rg)):
        a, b = rg[i], rg[j]
        if (a[1] > la) != (b[1] > la) and lo < (b[0] - a[0]) * (la - a[1]) / (b[1] - a[1]) + a[0]:
            c = not c
        j = i
    return c


def sq(la, lo, ha):
    import math
    s = math.sqrt(ha * 10000) / 2
    dy = s / 111320
    dx = s / (111320 * math.cos(math.radians(la)))
    return {"type": "Polygon", "coordinates": [[[lo - dx, la - dy], [lo + dx, la - dy], [lo + dx, la + dy], [lo - dx, la + dy], [lo - dx, la - dy]]]}


def farms(p):
    import main
    fs = db.rows("select id, area, geo, lat, lon from fields")
    n = 0
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            la, lo = float(r["lat"]), float(r["lon"])
            hit = None
            for f in fs:
                if abs(f["lat"] - la) < 0.01 and abs(f["lon"] - lo) < 0.01 and inside(la, lo, json.loads(f["geo"])):
                    hit = f
                    break
            if hit:
                g = json.loads(hit["geo"])
            else:
                g = sq(la, lo, float(r.get("area_ha") or 1))
            with db.con() as c:
                x = c.execute("select id from farmers where phone = ? and phone != ''", (r.get("phone", ""),)).fetchone()
                fr = x[0] if x else c.execute(
                    "insert into farmers (name, phone, lang, village) values (?,?,?,?)",
                    (r["farmer"], r.get("phone", ""), r.get("lang") or "kn", r["village"]),
                ).lastrowid
                ar = main.area_ha(g)
                c.execute(
                    "insert into farms (fr, name, village, survey, crop, variety, ptype, pdate, irr, yld, mill, area, geo, lat, lon, field, at) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (fr, r.get("name") or r["farmer"], r["village"], r.get("survey", ""), "Sugarcane", r["variety"], r.get("ptype") or "plant", r["pdate"], r.get("irr", ""), float(r["yld"]) if r.get("yld") else None, 1, ar, json.dumps(g), la, lo, hit["id"] if hit else None, db.ts()),
                )
                c.execute("insert or ignore into vars values (?)", (r["variety"],))
            n += 1
    mat.score()
    plan.replan("plan", "Farm list imported", "import")
    return n


def brix(p):
    ns = {r["name"]: r["id"] for r in db.rows("select id, name from farms")}
    rw = []
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            k = r["farm"]
            fid = int(k) if k.isdigit() else ns.get(k)
            if fid:
                rw.append((fid, r["date"], float(r["brix"]), r.get("by") or "officer"))
    with db.con() as c:
        c.executemany("insert into brix (farm, d, v, by) values (?,?,?,?)", rw)
    bd = mat.train()
    mat.score()
    plan.replan("plan", "Maturity model retrained on new Brix samples", "import")
    return len(rw), (bd or {}).get("f1"), (bd or {}).get("f1_base")


def gangs(p):
    m = db.mill()
    n = 0
    with open(p, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            db.run(
                "insert into gangs (code, leader, phone, cap, village, lat, lon, mill) values (?,?,?,?,?,?,?,?)",
                (r["code"], r["leader"], r.get("phone", ""), float(r["cap"]), r["village"], float(r["lat"]), float(r["lon"]), m["id"]),
            )
            n += 1
    return n


def go():
    db.dp.unlink(missing_ok=True)
    db.init()
    sd = json.loads((db.rt / "data" / "seed.json").read_text())
    for k, v in sd["cfg"].items():
        db.s(k, v)
    dm = sd["demo"]
    on = int(os.environ.get("CANE_DEMO", dm["on"]))
    db.s("demo", on)
    m = sd["mill"]
    with db.con() as c:
        c.execute(
            "insert into mills (name, lat, lon, tcd, fee, gate_open, slot_min, load_t) values (?,?,?,?,?,?,?,?)",
            (m["name"], m["lat"], m["lon"], m["tcd"], m["fee"], m["gate_open"], m["slot_min"], m["load_t"]),
        )
        c.executemany("insert into vars values (?)", [(v,) for v in sd["varieties"]])
    fl = fields()
    if not on:
        mat.mp.unlink(missing_ok=True)
        me = db.run("insert into farmers (name, phone, lang, village) values (?,?,?,?)", ("", "", "kn", ""))
        db.run("insert or replace into mem values (?,?,?,?,?,?)", (me, 1, "member", m["fee"], db.today().isoformat(), "preset"))
        db.s("me", me)
        return
    pl = pd.read_csv(db.rt / "data" / "synthetic" / "plots.csv")
    w = pd.read_csv(db.rt / "data" / "real" / "weather_openmeteo.csv", skiprows=3)
    w = w.rename(columns={w.columns[0]: "d", "precipitation_sum (mm)": "rain"})
    with db.con() as c:
        for v in pl.village.unique():
            c.executemany("insert or replace into wx values (?,?,?)", [(v, r.d, float(r.rain or 0)) for r in w.itertuples()])
    ok = [f for f in fl if f[1] >= 0.3]
    sc = np.array([(f[3] or 0) + 0.02 for f in ok]) ** 3
    ix = np.random.default_rng(5).choice(len(ok), size=len(pl), replace=False, p=sc / sc.sum())
    r1 = random.Random(1)
    with db.con() as c:
        for i, p in enumerate(pl.itertuples()):
            f = ok[ix[i]]
            nm = r1.choice(dm["first"]) + " " + r1.choice(dm["last"])
            fr = c.execute(
                "insert into farmers (name, phone, lang, village, demo) values (?,?,?,?,1)",
                (nm, "", "kn", p.village),
            ).lastrowid
            yl = round(f[1] * p.expected_tonnes / (p.area_acres * 0.4047), 1)
            c.execute(
                "insert into farms (fr, name, village, survey, crop, variety, ptype, pdate, irr, yld, mill, area, geo, lat, lon, field, at, demo) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,1)",
                (fr, p.plot_id, p.village, "", "Sugarcane", p.variety, "plant", p.planting_date, "", yl, 1, f[1], f[4], f[5], f[6], f[0], db.ts()),
            )
        bx = pd.read_csv(db.rt / "data" / "synthetic" / "brix_readings.csv")
        ids = {r[0]: r[1] for r in c.execute("select name, id from farms")}
        c.executemany(
            "insert into brix (farm, d, v, by) values (?,?,?,?)",
            [(ids[r.plot_id], r.date, float(r.brix), "demo") for r in bx.itertuples()],
        )
        vp = {r[0]: (r[1], r[2]) for r in c.execute("select village, avg(lat), avg(lon) from farms group by village")}
        r2 = random.Random(21)
        vs = sorted(vp)
        for i in range(dm["gangs"]):
            v = vs[i % len(vs)]
            la, lo = vp[v]
            c.execute(
                "insert into gangs (code, leader, phone, cap, village, lat, lon, mill) values (?,?,?,?,?,?,?,1)",
                (f"G-{i + 1:03d}", r2.choice(dm["gang_first"]) + " " + r2.choice(dm["gang_last"]), "", r2.randrange(dm["gang_cap"][0], dm["gang_cap"][1] + 1), v, la + r2.uniform(-0.01, 0.01), lo + r2.uniform(-0.01, 0.01)),
            )
    mat.train()
    mat.score()
    okb = float(db.g("brix_ok"))
    t = db.today().isoformat()
    fs = db.rows("select farm, min(d) d from brix where v >= ? and d <= ? group by farm", (okb, t))
    with db.con() as c:
        for r in fs:
            c.execute("update est set since = ? where farm = ? and stage in ('Ready', 'Over-mature')", (r["d"], r["farm"]))
    plan.replan("plan", "First plan from the maturity model and fair queue", "seed")
    me = None
    lo = (db.today() + dt.timedelta(days=2)).isoformat()
    for r in db.rows("select p.farm, p.d, f.fr from props p join farms f on f.id = p.farm where p.st = 'wait' order by p.d, p.farm"):
        if r["d"] > lo:
            me = r["fr"]
            break
    if me is None:
        me = 1
    with db.con() as c:
        c.execute("update farmers set name = ?, lang = 'kn' where id = ?", ("Basavaraj Patil", me))
        c.execute("update farms set name = ? where fr = ?", ("Hosur tota", me))
        c.execute("insert or replace into mem values (?,?,?,?,?,?)", (me, 1, "member", m["fee"], t, "demo"))
    db.s("me", me)


if __name__ == "__main__":
    a = sys.argv[1:]
    w = a[0] if a else "new"
    db.init()
    if w == "new":
        go()
        print("ready, app account", db.g("me"), "demo" if db.g("demo") else "real")
    elif w == "farms":
        print(farms(a[1]), "farms imported")
    elif w == "brix":
        print("brix rows, model f1, age-only f1:", brix(a[1]))
    elif w == "gangs":
        print(gangs(a[1]), "gangs imported")
    elif w == "fields":
        print(len(fields()), "fields loaded")
    elif w == "train":
        bd = mat.train()
        m = db.g("model") or {}
        print("rows", m.get("n"), "features", m.get("cols"), "model f1", m.get("f1"), "age-only f1", m.get("f1_base"), "used" if bd else "not used")
        mat.score()
        print(len(plan.replan("plan", "Maturity model retrained", "cli")[0]), "farms moved")
    elif w == "score":
        mat.score()
        print(len(plan.replan("plan", "Rescored", "cli")[0]), "farms moved")
