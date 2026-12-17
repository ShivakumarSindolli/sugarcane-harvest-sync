import datetime as dt
import json
import math
import os
import pathlib
import random
import sqlite3
import uuid

import joblib
import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import fields as fl
import maturity as m

here = pathlib.Path(__file__).parent
db_p = pathlib.Path(os.environ.get("CANE_DB", here / "cane.db"))
up_d = here / "uploads"
wb_d = here.parent / "web"
td = dt.date.fromisoformat(os.environ.get("DEMO_TODAY", "2026-12-17"))
nd = 15
pr_m = {"Over-mature": 0, "Ready": 1, "Approaching": 2, "Not ready": 3}

mw = int(os.environ.get("FAIR_MAX_WAIT", 60))
fw = 0.05
ot_d = 14
lw_d = 42
lwk = 0.15
lim = 1.0
lst = 0.25
frp = float(os.environ.get("FRP_PER_TONNE", 3550))
ht = float(os.environ.get("HT_PER_TONNE", 800))
dd = 14
lt_c = 10.0
gn_c = 110
sm_c = 30
gh_c = 8

mls = [
    {"id": "M1", "name": "Mill A (Gokak)", "tcd": 5000, "lat": 16.165, "lon": 74.830},
    {"id": "M2", "name": "Mill B (north)", "tcd": 3500, "lat": 16.225, "lon": 74.795},
    {"id": "M3", "name": "Mill C (east)", "tcd": 2500, "lat": 16.125, "lon": 74.880},
]

fns = [
    "Basavaraj", "Mallappa", "Shivanand", "Siddappa", "Ramesh", "Lakshmi", "Shantavva", "Yallappa",
    "Mahadev", "Kallappa", "Sunita", "Bhimappa", "Ningappa", "Gangavva", "Ravi", "Sangappa",
]
lns = ["Patil", "Kulkarni", "Hosamani", "Naik", "Kamble", "Desai", "Hiremath", "Gadad", "Biradar", "Madar"]

ms = {
    "proposal": {
        "en": "Factory proposes harvesting plot {plot} on {date}. Reply 1 to accept, 2 to reject.",
        "hi": "कारखाना आपके प्लॉट {plot} की कटाई {date} को प्रस्तावित करता है। स्वीकार के लिए 1, अस्वीकार के लिए 2 भेजें।",
        "kn": "ಕಾರ್ಖಾನೆಯು ನಿಮ್ಮ ಪ್ಲಾಟ್ {plot} ಕಟಾವನ್ನು {date} ರಂದು ಪ್ರಸ್ತಾಪಿಸಿದೆ. ಒಪ್ಪಲು 1, ನಿರಾಕರಿಸಲು 2 ಕಳುಹಿಸಿ.",
    },
    "moved": {
        "en": "Mill breakdown: harvest of plot {plot} moved from {old} to {date}.",
        "hi": "मिल खराब: प्लॉट {plot} की कटाई {old} से {date} पर बदली गई।",
        "kn": "ಕಾರ್ಖಾನೆ ಸ್ಥಗಿತ: ಪ್ಲಾಟ್ {plot} ಕಟಾವು {old} ರಿಂದ {date} ಕ್ಕೆ ಬದಲಾಗಿದೆ.",
    },
    "rain": {
        "en": "Rain in {village}: cutting paused. Harvest of plot {plot} moved from {old} to {date}.",
        "hi": "{village} में बारिश: कटाई रुकी। प्लॉट {plot} की कटाई {old} से {date} पर बदली गई।",
        "kn": "{village} ನಲ್ಲಿ ಮಳೆ: ಕಟಾವು ನಿಲ್ಲಿಸಲಾಗಿದೆ. ಪ್ಲಾಟ್ {plot} ಕಟಾವು {old} ರಿಂದ {date} ಕ್ಕೆ ಬದಲಾಗಿದೆ.",
    },
    "replanned": {
        "en": "Plan updated: harvest of plot {plot} moved from {old} to {date}.",
        "hi": "योजना बदली: प्लॉट {plot} की कटाई {old} से {date} पर बदली गई।",
        "kn": "ಯೋಜನೆ ಬದಲಾಗಿದೆ: ಪ್ಲಾಟ್ {plot} ಕಟಾವು {old} ರಿಂದ {date} ಕ್ಕೆ ಬದಲಾಗಿದೆ.",
    },
    "grievance": {
        "en": "Complaint #{id} received. The Cane Commissioner's office can see it.",
        "hi": "शिकायत #{id} मिली। गन्ना आयुक्त कार्यालय इसे देख सकता है।",
        "kn": "ದೂರು #{id} ಸ್ವೀಕರಿಸಲಾಗಿದೆ. ಕಬ್ಬು ಆಯುಕ್ತರ ಕಚೇರಿ ಇದನ್ನು ನೋಡಬಹುದು.",
    },
    "accepted": {
        "en": "Thank you. Harvest of plot {plot} confirmed for {date}.",
        "hi": "धन्यवाद। प्लॉट {plot} की कटाई {date} को पक्की हुई।",
        "kn": "ಧನ್ಯವಾದಗಳು. ಪ್ಲಾಟ್ {plot} ಕಟಾವು {date} ರಂದು ಖಚಿತವಾಗಿದೆ.",
    },
    "rejected": {
        "en": "Noted. The factory will suggest another date for plot {plot}.",
        "hi": "दर्ज किया गया। कारखाना प्लॉट {plot} के लिए दूसरी तारीख सुझाएगा।",
        "kn": "ದಾಖಲಿಸಲಾಗಿದೆ. ಪ್ಲಾಟ್ {plot} ಗೆ ಕಾರ್ಖಾನೆ ಬೇರೆ ದಿನಾಂಕ ಸೂಚಿಸುತ್ತದೆ.",
    },
}

gf = ["Hanumant", "Maruti", "Shankar", "Raju", "Bhimsi", "Yallappa", "Kumar", "Satyappa", "Appasaheb"]
gl = ["Lamani", "Pujari", "Talwar", "Hadimani", "Walikar", "Jadhav", "Pawar", "Kamble"]

st_m = {
    "en": "Gang {gang} ({leader}), {date}: start 06:00. {jobs}. Gate slots: {slots}. Total {tonnes} t, ~{km} km.",
    "kn": "ತಂಡ {gang} ({leader}), {date}: ಬೆಳಿಗ್ಗೆ 06:00 ಕ್ಕೆ ಆರಂಭಿಸಿ. {jobs}. ಗೇಟ್ ಸಮಯ: {slots}. ಒಟ್ಟು {tonnes} ಟನ್, ~{km} ಕಿ.ಮೀ.",
}
jb_m = {"en": "Plot {plot} ({village}, {farmer}) {t} t", "kn": "ಪ್ಲಾಟ್ {plot} ({village}, {farmer}) {t} ಟನ್"}

sch = """
create table plots (id text primary key, farmer_id text, farmer_name text, village text, variety text,
    planting_date text, area_ha real, tonnes real, maturity text, confidence real, brix real,
    days_to_ready integer, ready_start text, ready_end text, geometry text, field_id text,
    ready_since text, registered text, lat real, lon real);
create table capacity (date text primary key, tcd real);
create table schedule (date text, plot_id text, tonnes real);
create table proposals (id integer primary key autoincrement, plot_id text, farmer_id text, slot text,
    status text, created text);
create table alerts (id integer primary key autoincrement, farmer_id text, date text, kind text,
    en text, hi text, kn text);
create table scans (id integer primary key autoincrement, plot_id text, file text, created text);
create table rain (village text, date text);
create table audit (id integer primary key autoincrement, created text, kind text, plot_id text,
    old_slot text, new_slot text, reason text);
create table grievances (id integer primary key autoincrement, farmer_id text, plot_id text, category text,
    text text, created text, status text);
create table deliveries (id integer primary key autoincrement, farmer_id text, plot_label text, cut_date text,
    weighed_date text, paid_date text, tonnes real);
"""
ns = "after the next 15 days"


def db():
    c = sqlite3.connect(db_p)
    c.row_factory = sqlite3.Row
    return c


def mp(g):
    if isinstance(g, str):
        g = json.loads(g)
    rg = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
    a = 0.0
    b = 0.0
    for p in rg:
        a += p[0]
        b += p[1]
    return b / len(rg), a / len(rg)


def km(a, b):
    x1, y1, x2, y2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((x2 - x1) / 2) ** 2 + math.cos(x1) * math.cos(x2) * math.sin((y2 - y1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def gn(vs):
    v = [x for x in vs if x is not None]
    v.sort()
    n = len(v)
    if n == 0 or sum(v) == 0:
        return 0.0
    c = 0.0
    for i, x in enumerate(v):
        c += (i + 1) * x
    return round((2 * c) / (n * sum(v)) - (n + 1) / n, 3)


def wd(p):
    if not p["ready_since"]:
        return 0
    return max(0, (td - dt.date.fromisoformat(p["ready_since"])).days)


def fk(p, h):
    w = wd(p)
    dl = mw - w
    u = dl < h
    sc = p["brix"] + fw * w
    return (0 if u else 1, max(dl, 0) if u else 0, -w if u else 0, pr_m[p["maturity"]], -sc)


def tcd_v():
    return json.loads((m.SYN / "mills.json").read_text())["mill_capacity_tcd"]


def rmap():
    b = m.load_brix()
    b = b[(b.brix >= m.b_ok) & (b.date <= pd.Timestamp(td))]
    out = {}
    for k, v in b.groupby("plot_id").date.min().items():
        out[k] = str(v.date())
    return out


def ppl():
    df = pd.read_csv(m.SYN / "plots.csv")
    rd = m.load_brix().sort_values("date").groupby("plot_id").last()
    sh = {}
    for f in fl.registered_plots()["features"]:
        sh[f["properties"]["plot_id"]] = f
    bd = joblib.load(m.MODEL_PATH)

    nw = pd.DataFrame({
        "plot_id": df.plot_id,
        "date": pd.Timestamp(td),
        "crop_age_days": (pd.Timestamp(td) - pd.to_datetime(df.planting_date)).dt.days,
        "variety": df.variety,
        "rain_last30_mm": df.plot_id.map(rd.rain_last30_mm).fillna(15.0),
    })
    x = m.add_features(nw)
    for c in bd["features"]:
        if c not in x:
            x[c] = float("nan")
    x = x[bd["features"]]
    cl = bd["classifier"]
    pr = cl.predict_proba(x)
    df["maturity"] = cl.classes_[pr.argmax(1)]
    df["confidence"] = pr.max(1).round(2)
    df["brix"] = bd["brix_regressor"].predict(x).round(1)
    df["days"] = bd["days_regressor"].predict(x).clip(0).round().astype(int)
    df["age"] = nw.crop_age_days
    r1 = random.Random(1)
    r2 = random.Random(7)
    rm = rmap()
    rs = []
    for p in df.itertuples():
        if p.maturity in ("Ready", "Over-mature"):
            d1 = 0
            d2 = max(7, m.old_a - p.age)
        else:
            d1 = max(p.days, 1)
            d2 = 60
        s0 = td + dt.timedelta(days=d1)
        f = sh[p.plot_id]
        sc = rm.get(p.plot_id) if p.maturity in ("Ready", "Over-mature") else None
        if p.maturity in ("Ready", "Over-mature") and not sc:
            sc = str(td)
        rg = dt.date.fromisoformat(p.planting_date) + dt.timedelta(days=r2.randrange(0, 61))
        la, lo = mp(f["geometry"])
        nm = r1.choice(fns) + " " + r1.choice(lns)
        rs.append((
            p.plot_id, p.farmer_id, nm, p.village, p.variety, p.planting_date,
            f["properties"]["area_ha"], f["properties"]["expected_tonnes"], p.maturity,
            float(p.confidence), float(p.brix), d1, str(s0), str(s0 + dt.timedelta(days=int(d2))),
            json.dumps(f["geometry"]), f["properties"]["field_id"], sc, str(rg), la, lo,
        ))
    return rs


def alrt(c, fid, kd, **kw):
    t = ms[kd]
    c.execute(
        "insert into alerts (farmer_id, date, kind, en, hi, kn) values (?,?,?,?,?,?)",
        (fid, str(td), kd, t["en"].format(**kw), t["hi"].format(**kw), t["kn"].format(**kw)),
    )


def aud(c, kd, pid, old, nw, rsn):
    c.execute(
        "insert into audit (created, kind, plot_id, old_slot, new_slot, reason) values (?,?,?,?,?,?)",
        (dt.datetime.now().isoformat(timespec="seconds"), kd, pid, old, nw, rsn),
    )


def mkp(c, pid, sl, st="waiting"):
    fid = c.execute("select farmer_id from plots where id = ?", (pid,)).fetchone()[0]
    cr = c.execute(
        "insert into proposals (plot_id, farmer_id, slot, status, created) values (?,?,?,?,?)",
        (pid, fid, sl, st, str(td)),
    )
    alrt(c, fid, "proposal", plot=pid, date=sl)
    return cr.lastrowid


def pln(c):
    cp = {}
    for r in c.execute("select * from capacity order by date"):
        cp[r["date"]] = r["tcd"]
    ds = list(cp)
    us = {d: 0.0 for d in ds}
    ps = {(r["village"], r["date"]) for r in c.execute("select * from rain")}
    rj = {(r["plot_id"], r["slot"]) for r in c.execute("select plot_id, slot from proposals where status = 'rejected'")}
    out = []
    lk = c.execute(
        "select p.id, p.tonnes, p.village, pr.slot from proposals pr join plots p on p.id = pr.plot_id where pr.status = 'accepted'"
    ).fetchall()
    dn = set()
    for r in lk:
        if r["id"] in dn or (r["village"], r["slot"]) in ps:
            continue
        if r["slot"] in cp and us[r["slot"]] + r["tonnes"] <= cp[r["slot"]]:
            us[r["slot"]] += r["tonnes"]
            out.append((r["slot"], r["id"], r["tonnes"]))
            dn.add(r["id"])
    rs = c.execute("select * from plots where maturity != 'Not ready' or days_to_ready < ?", (nd,)).fetchall()
    q = sorted(rs, key=lambda r: fk(r, nd))
    for r in q:
        if r["id"] in dn:
            continue
        for d in ds[min(r["days_to_ready"], nd):]:
            if (r["village"], d) in ps or (r["id"], d) in rj:
                continue
            if us[d] + r["tonnes"] <= cp[d]:
                us[d] += r["tonnes"]
                out.append((d, r["id"], r["tonnes"]))
                break
    out.sort(key=lambda x: x[0])
    c.execute("delete from schedule")
    c.executemany("insert into schedule values (?,?,?)", out)


def rpl(c, kd, rsn, **kw):
    bf = {r["plot_id"]: r["date"] for r in c.execute("select * from schedule")}
    pln(c)
    af = {r["plot_id"]: r["date"] for r in c.execute("select * from schedule")}
    mv = []
    for pid in sorted(set(bf) | set(af)):
        o = bf.get(pid)
        n = af.get(pid)
        if n == o:
            continue
        p = c.execute("select farmer_id, village from plots where id = ?", (pid,)).fetchone()
        if o:
            alrt(c, p["farmer_id"], kd, plot=pid, old=o, date=n or ns, village=p["village"], **kw)
        aud(c, kd, pid, o, n, rsn)
        mv.append({"plot_id": pid, "from": o, "to": n})
    return mv


def rst():
    db_p.unlink(missing_ok=True)
    tc = tcd_v()
    with db() as c:
        c.executescript(sch)
        c.executemany("insert into plots values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", ppl())
        cr = [(str(td + dt.timedelta(days=d)), tc) for d in range(nd)]
        c.executemany("insert into capacity values (?,?)", cr)
        pln(c)
        aud(c, "plan", None, None, None, "Initial 15-day plan from the maturity model and fair queue")

        r1 = random.Random(3)
        pr = c.execute("select * from schedule order by date, plot_id limit 40").fetchall()
        for i, r in enumerate(pr):
            st = "waiting" if i == 0 else r1.choice(["accepted", "accepted", "rejected", "waiting"])
            mkp(c, r["plot_id"], r["date"], st)

        r2 = random.Random(9)
        fs = [r[0] for r in c.execute("select farmer_id from plots order by farmer_id")]
        s0 = dt.date(2026, 10, 20)
        dr = []
        for f in r2.sample(fs, 350):
            ct = s0 + dt.timedelta(days=r2.randrange(0, (td - s0).days + 1))
            w = ct + dt.timedelta(days=r2.choice([0, 0, 1]))
            p = w + dt.timedelta(days=r2.randrange(6, 35))
            dr.append((
                f, f + "-earlier", str(ct), str(w) if w <= td else None,
                str(p) if p <= td else None, round(r2.uniform(25, 160), 1),
            ))
        c.executemany(
            "insert into deliveries (farmer_id, plot_label, cut_date, weighed_date, paid_date, tonnes) values (?,?,?,?,?,?)",
            dr,
        )


def chk_db():
    with db() as c:
        return c.execute("select 1 from sqlite_master where name = 'deliveries'").fetchone() is not None


app = FastAPI(title="Cane harvest desk API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.on_event("startup")
def on_start():
    if not db_p.exists() or not chk_db():
        rst()


def sl_for(c, pid):
    r = c.execute("select date from schedule where plot_id = ?", (pid,)).fetchone()
    return r["date"] if r else None


def p_obj(c, r):
    ls = c.execute("select id, slot, status from proposals where plot_id = ? order by id desc limit 1", (r["id"],)).fetchone()
    ag = (td - dt.date.fromisoformat(r["planting_date"])).days
    return {
        "plot_id": r["id"], "farmer_id": r["farmer_id"], "farmer_name": r["farmer_name"], "village": r["village"],
        "field_id": r["field_id"], "variety": r["variety"], "area_ha": r["area_ha"], "expected_tonnes": r["tonnes"],
        "crop_age_days": ag,
        "maturity": r["maturity"], "confidence": r["confidence"], "brix_estimate": r["brix"],
        "days_to_ready": r["days_to_ready"], "ready_window": [r["ready_start"], r["ready_end"]],
        "suggested_slot": sl_for(c, r["id"]), "proposal": dict(ls) if ls else None,
    }


def q_info(c):
    pl = [dict(r) for r in c.execute("select * from plots")]
    sc = [(r["date"], r["plot_id"]) for r in c.execute("select date, plot_id from schedule order by date, rowid")]
    cp = tcd_v()
    by_id = {p["id"]: p for p in pl}
    out = {}
    pos = 0
    for d, pid in sc:
        pos += 1
        out[pid] = {"position": pos, "expected_date": d, "in_plan": True}
    rst_l = [p for p in pl if p["id"] not in out]
    rst_l.sort(key=lambda p: (p["ready_start"], -p["brix"]))
    dy = td + dt.timedelta(days=nd)
    us = 0.0
    for p in rst_l:
        pos += 1
        rd = dt.date.fromisoformat(p["ready_start"])
        if rd > dy:
            dy = rd
            us = 0.0
        if us + p["tonnes"] > cp:
            dy = dy + dt.timedelta(days=1)
            us = 0.0
        us += p["tonnes"]
        out[p["id"]] = {"position": pos, "expected_date": str(dy), "in_plan": False}
    for pid, q in out.items():
        p = by_id[pid]
        if p["ready_since"] or p["maturity"] in ("Ready", "Over-mature"):
            s0 = dt.date.fromisoformat(p["ready_since"] or p["ready_start"])
            q["wait_days"] = max(0, (dt.date.fromisoformat(q["expected_date"]) - s0).days)
        else:
            q["wait_days"] = None
        q["long_wait"] = bool(q["wait_days"] is not None and q["wait_days"] >= lw_d)
    return out


def py_row(d):
    ct = dt.date.fromisoformat(d["cut_date"])
    if d["paid_date"] and dt.date.fromisoformat(d["paid_date"]) <= td:
        st = "paid"
    elif d["weighed_date"] and dt.date.fromisoformat(d["weighed_date"]) <= td:
        st = "weighed"
    elif ct <= td:
        st = "cut"
    else:
        st = "scheduled"
    ds = (td - ct).days if ct <= td else None
    ov = st in ("cut", "weighed") and ds is not None and ds > dd
    am = round(d["tonnes"] * (frp - ht))
    return {**d, "status": st, "days_since_cut": ds, "amount_rs": am, "overdue": ov}


def py_sum(rs):
    ol = ["weighed", "cut", "scheduled", "paid"]
    sr = sorted(rs, key=lambda r: (not r["overdue"], ol.index(r["status"])))
    tp = sr[0] if sr else None
    up = sum(r["amount_rs"] for r in rs if r["status"] in ("cut", "weighed"))
    return {
        "status": tp["status"] if tp else None,
        "overdue": any(r["overdue"] for r in rs),
        "days_since_cut": tp["days_since_cut"] if tp else None,
        "unpaid_rs": up,
    }


def fr_st(ws):
    w = [x for x in ws if x is not None]
    if not w:
        return {"plots": 0, "max_wait_days": 0, "avg_wait_days": 0, "gini": 0, "over_cap": 0}
    c1 = sum(1 for x in w if x > mw)
    c2 = sum(1 for x in w if x >= lw_d)
    return {
        "plots": len(w), "max_wait_days": max(w), "avg_wait_days": round(sum(w) / len(w), 1),
        "gini": gn(w), "over_cap": c1, "over_6_weeks": c2, "cap_days": mw,
    }


@app.post("/reset")
def reset():
    rst()
    return {"ok": True}


@app.get("/plots")
def plots():
    with db() as c:
        rs = c.execute("select * from plots").fetchall()
        fs = [{"type": "Feature", "geometry": json.loads(r["geometry"]), "properties": p_obj(c, r)} for r in rs]
        return {"type": "FeatureCollection", "synthetic": True, "features": fs}


@app.get("/fields")
def fields():
    gj = fl.load_fields()
    with db() as c:
        rg = {r["field_id"]: r for r in c.execute("select id, field_id, maturity from plots")}
    fs = []
    for f in gj["features"]:
        r = rg.get(f["properties"]["field_id"])
        pr = dict(f["properties"])
        pr["plot_id"] = r["id"] if r else None
        pr["maturity"] = r["maturity"] if r else None
        fs.append({"type": "Feature", "geometry": f["geometry"], "properties": pr})
    return {"type": "FeatureCollection", "synthetic": gj["synthetic"], "features": fs}


@app.get("/plots/{plot_id}")
def plot(plot_id: str):
    with db() as c:
        r = c.execute("select * from plots where id = ?", (plot_id,)).fetchone()
        if not r:
            raise HTTPException(404, "No such plot")
        return p_obj(c, r)


@app.get("/schedule")
def schedule():
    with db() as c:
        ds = []
        for cp in c.execute("select * from capacity order by date").fetchall():
            rs = c.execute(
                "select s.plot_id, s.tonnes, p.farmer_id, p.farmer_name, p.village, p.maturity, p.brix from schedule s join plots p on p.id = s.plot_id where s.date = ? order by p.brix desc",
                (cp["date"],),
            ).fetchall()
            tn = sum(r["tonnes"] for r in rs)
            pct = round(100 * tn / cp["tcd"], 1) if cp["tcd"] else 0
            ds.append({"date": cp["date"], "capacity_tcd": cp["tcd"], "tonnes": round(tn, 1), "capacity_used_pct": pct, "plots": [dict(r) for r in rs]})
        return {"start": str(td), "days": ds}


class Bd(BaseModel):
    capacity_pct: float = 0


@app.post("/breakdown")
def breakdown(body: Bd = Bd()):
    t0 = str(td)
    with db() as c:
        tc = tcd_v()
        c.execute("update capacity set tcd = ? where date = ?", (tc * body.capacity_pct / 100, t0))
        mv = rpl(c, "moved", f"Mill breakdown on {t0} (capacity {body.capacity_pct:g} %)")
    return {"date": t0, "moved": len(mv), "changes": mv}


class Rn(BaseModel):
    villages: list[str] = []
    days: int = 1


@app.get("/rain")
def rain_status():
    with db() as c:
        vs = [r[0] for r in c.execute("select distinct village from plots order by village")]
        ps = [dict(r) for r in c.execute("select * from rain order by date, village")]
    return {"villages": vs, "paused": ps}


@app.post("/rain")
def rain(body: Rn = Rn()):
    with db() as c:
        av = [r[0] for r in c.execute("select distinct village from plots order by village")]
        vs = body.villages or av
        uk = set(vs) - set(av)
        if uk:
            raise HTTPException(404, "Unknown village: " + ", ".join(sorted(uk)))
        ds = [str(td + dt.timedelta(days=d)) for d in range(max(1, min(body.days, nd)))]
        c.executemany("insert into rain values (?,?)", [(v, d) for v in vs for d in ds])
        mv = rpl(c, "rain", "Rain: cutting paused in " + ", ".join(vs) + " on " + ", ".join(ds))
    return {"villages": vs, "dates": ds, "moved": len(mv), "changes": mv}


@app.post("/proposals/{plot_id}")
def propose(plot_id: str):
    with db() as c:
        if not c.execute("select 1 from plots where id = ?", (plot_id,)).fetchone():
            raise HTTPException(404, "No such plot")
        sl = sl_for(c, plot_id)
        if not sl:
            raise HTTPException(409, "Plot has no slot in the 15-day plan")
        pid = mkp(c, plot_id, sl)
        return {"id": pid, "plot_id": plot_id, "slot": sl, "status": "waiting", "sms_sent": True}


class Rp(BaseModel):
    accept: bool


@app.post("/proposals/{proposal_id}/respond")
def respond(proposal_id: int, body: Rp):
    with db() as c:
        p = c.execute("select * from proposals where id = ?", (proposal_id,)).fetchone()
        if not p:
            raise HTTPException(404, "No such proposal")
        st = "accepted" if body.accept else "rejected"
        c.execute("update proposals set status = ? where id = ?", (st, proposal_id))
        alrt(c, p["farmer_id"], st, plot=p["plot_id"], date=p["slot"])
        mv = []
        if not body.accept:
            mv = rpl(c, "replanned", f"Farmer rejected slot {p['slot']} for plot {p['plot_id']}")
        return {"id": proposal_id, "status": st, "moved": len(mv)}


@app.get("/alerts")
def alerts(farmer: str | None = None):
    with db() as c:
        if farmer:
            rs = c.execute("select * from alerts where farmer_id = ? order by id desc", (farmer,))
        else:
            rs = c.execute("select * from alerts order by id desc limit 100")
        return [dict(r) for r in rs]


@app.get("/farmers")
def farmers():
    with db() as c:
        rs = c.execute("select * from plots order by farmer_id").fetchall()
        q = q_info(c)
        dv = {}
        for d in c.execute("select * from deliveries"):
            dv.setdefault(d["farmer_id"], []).append(py_row(dict(d)))
        out = []
        for r in rs:
            qi = q[r["id"]]
            cr = {"status": "scheduled", "overdue": False, "days_since_cut": None, "amount_rs": 0}
            ps = py_sum(dv.get(r["farmer_id"], []) + [cr])
            out.append({
                "farmer_id": r["farmer_id"], "name": r["farmer_name"], "village": r["village"],
                "plot_id": r["id"], "maturity": r["maturity"], "slot": sl_for(c, r["id"]),
                "queue_position": qi["position"], "expected_date": qi["expected_date"],
                "wait_days": qi["wait_days"], "long_wait": qi["long_wait"],
                "payment_status": ps["status"], "payment_overdue": ps["overdue"],
                "days_since_cut": ps["days_since_cut"], "unpaid_rs": ps["unpaid_rs"],
            })
        return out


@app.get("/farmers/{farmer_id}")
def farmer(farmer_id: str):
    with db() as c:
        if farmer_id == "demo":
            r0 = c.execute("select farmer_id from proposals where status = 'waiting' order by id limit 1").fetchone()
            farmer_id = r0[0] if r0 else "F001"
        rs = c.execute("select * from plots where farmer_id = ?", (farmer_id,)).fetchall()
        if not rs:
            raise HTTPException(404, "No such farmer")
        wt = c.execute("select * from proposals where farmer_id = ? and status = 'waiting' order by id desc", (farmer_id,)).fetchall()
        q = q_info(c)
        qi = q[rs[0]["id"]]
        pys = [py_row(dict(d)) for d in c.execute("select * from deliveries where farmer_id = ? order by cut_date", (farmer_id,))]
        for p in c.execute("select id, tonnes from plots where farmer_id = ?", (farmer_id,)):
            pq = q[p["id"]]
            ct = pq["expected_date"] == str(td)
            pys.append({
                "plot_label": p["id"], "farmer_id": farmer_id, "cut_date": pq["expected_date"],
                "weighed_date": None, "paid_date": None, "tonnes": p["tonnes"],
                "status": "cut" if ct else "scheduled",
                "days_since_cut": 0 if ct else None,
                "amount_rs": round(p["tonnes"] * (frp - ht)), "overdue": False,
            })
        return {
            "farmer_id": farmer_id, "name": rs[0]["farmer_name"],
            "plots": [p_obj(c, r) for r in rs], "proposals": [dict(p) for p in wt],
            "queue": {**qi, "total": len(q)}, "payments": pys, "payment_summary": py_sum(pys),
        }


@app.get("/queue")
def queue():
    with db() as c:
        q = q_info(c)
        pl = {r["id"]: r for r in c.execute("select id, farmer_id, farmer_name, village, maturity from plots")}
    rs = []
    for k, v in q.items():
        rs.append({
            "plot_id": k, "farmer_id": pl[k]["farmer_id"], "name": pl[k]["farmer_name"],
            "village": pl[k]["village"], "maturity": pl[k]["maturity"], **v,
        })
    rs.sort(key=lambda r: r["position"])
    return {"fairness": fr_st([r["wait_days"] for r in rs]), "long_wait_days": lw_d, "queue": rs, "synthetic": True}


def sim(pl, tc, h, pol):
    rg = random.Random(11)
    if pol == "status_quo":
        ol = sorted(pl, key=lambda p: p["registered"])
    elif pol == "maturity_only":
        ol = sorted(pl, key=lambda p: (pr_m[p["maturity"]], -p["brix"]))
    else:
        ol = sorted(pl, key=lambda p: fk(p, h))
    rm = list(ol)
    bk = 0.0
    ds = []
    cs = []
    for d in range(h):
        dt1 = td + dt.timedelta(days=d)
        tgt = tc * rg.uniform(0.6, 1.2) if pol == "status_quo" else tc * rg.uniform(0.95, 1.05) - bk
        sp = 0.0
        lf = []
        for i, p in enumerate(rm):
            if sp >= tgt - 10:
                lf.extend(rm[i:])
                break
            ok = rg.random() < 0.75 if pol == "status_quo" else dt.date.fromisoformat(p["ready_start"]) <= dt1
            if ok and sp + p["tonnes"] <= tgt:
                sp += p["tonnes"]
                cs.append((p, dt1))
            else:
                lf.append(p)
        rm = lf
        av = bk + sp
        cr = min(tc, av)
        st = bk
        bk = av - cr
        ds.append({"date": str(dt1), "supply_t": round(sp), "crushed_t": round(cr), "queue_t": round(bk), "stale_t": round(min(st, cr)), "capacity_t": tc})
    return ds, cs, rm


@app.get("/impact")
def impact(days: int = 12):
    days = max(5, min(days, 60))
    with db() as c:
        pl = [dict(r) for r in c.execute("select * from plots")]
    tc = tcd_v()
    out = {}
    for pol in ("status_quo", "maturity_only", "optimized"):
        ds, cs, rm = sim(pl, tc, days, pol)
        en = td + dt.timedelta(days=days)
        ws = []
        lt = 0.0
        imt = 0.0
        for p, dt1 in cs:
            rd = dt.date.fromisoformat(p["ready_since"] or p["ready_start"])
            if dt1 < rd:
                imt += p["tonnes"]
                lt += p["tonnes"] * lim / 100
                continue
            w = (dt1 - rd).days
            ws.append(w)
            lt += p["tonnes"] * lwk * w / 7 / 100
        for p in rm:
            rd = dt.date.fromisoformat(p["ready_since"] or p["ready_start"])
            if rd <= en:
                w = (en - rd).days
                ws.append(w)
                lt += p["tonnes"] * lwk * w / 7 / 100
        sl = sum(d["stale_t"] for d in ds) * lst / 100
        idl = sum(max(0, tc - d["crushed_t"]) for d in ds)
        out[pol] = {
            "days": ds,
            "kpis": {
                "idle_capacity_t": round(idl),
                "overnight_queue_t": round(sum(d["queue_t"] for d in ds)),
                "max_queue_t": max(d["queue_t"] for d in ds),
                "avg_wait_days": round(sum(ws) / len(ws), 1) if ws else 0,
                "max_wait_days": max(ws) if ws else 0,
                "wait_gini": gn(ws),
                "immature_cut_t": round(imt),
                "sugar_loss_t": round(lt + sl, 1),
                "full_crushing_days": sum(d["crushed_t"] >= 0.95 * tc for d in ds),
                "crushed_t": round(sum(d["crushed_t"] for d in ds)),
                "supply_min_t": min(d["supply_t"] for d in ds),
                "supply_max_t": max(d["supply_t"] for d in ds),
            },
        }
    return {
        "horizon_days": days, "capacity_tcd": tc, "synthetic": True,
        "assumptions": {
            "recovery_loss_pct_points_per_week_after_ready": lwk,
            "immature_cut_recovery_loss_pct_points": lim,
            "stale_cane_loss_pct_points_per_night_at_gate": lst,
            "status_quo_daily_supply_pct_of_capacity": [60, 120],
            "status_quo_order": "registration date, no maturity info",
            "optimized_execution_noise_pct": 5,
            "horizon_note": "12 days of mature cane at 5000 TCD",
        },
        **out,
    }


def hm_s(mn):
    mn = int(mn) % (24 * 60)
    return f"{mn // 60:02d}:{mn % 60:02d}"


def g_day(c, d):
    pl = [dict(r) for r in c.execute(
        "select p.id, p.village, s.tonnes, p.lat, p.lon, p.farmer_name from schedule s join plots p on p.id = s.plot_id where s.date = ?",
        (d,),
    )]
    vp = {r["village"]: (r["lat"], r["lon"]) for r in c.execute("select village, avg(lat) lat, avg(lon) lon from plots group by village")}
    rg = random.Random(21)
    vs = sorted(vp)
    gs = []
    for i in range(gn_c):
        v = vs[i % len(vs)]
        la, lo = vp[v]
        gs.append({
            "id": f"G-{i + 1:03d}", "leader": rg.choice(gf) + " " + rg.choice(gl),
            "home_village": v, "lat": la + rg.uniform(-0.01, 0.01), "lon": lo + rg.uniform(-0.01, 0.01),
            "capacity_t": rg.randrange(40, 61), "phone": f"+91 9{rg.randrange(10**8, 10**9)}",
        })

    fr = {g["id"]: g["capacity_t"] for g in gs}
    ps = {g["id"]: (g["lat"], g["lon"]) for g in gs}
    hm = dict(ps)
    jbs = []
    tkm = 0.0
    for p in sorted(pl, key=lambda x: (x["village"], x["id"])):
        lf = p["tonnes"]
        pt = (p["lat"], p["lon"])
        while lf > 0.05:
            op = [g for g in fr if fr[g] > 0.05]
            if not op:
                break
            g = min(op, key=lambda x: km(ps[x], pt))
            tk = min(fr[g], lf)
            dk = km(ps[g], pt)
            tkm += dk
            jbs.append({
                "gang_id": g, "plot_id": p["id"], "village": p["village"], "farmer": p["farmer_name"],
                "tonnes": round(tk, 1), "km": round(dk, 1), "lat": p["lat"], "lon": p["lon"],
            })
            fr[g] -= tk
            lf -= tk
            ps[g] = pt

    r5 = random.Random(5)
    og = list(hm)
    r5.shuffle(og)
    rf = {g["id"]: g["capacity_t"] for g in gs}
    rp = dict(hm)
    bkm = 0.0
    gi = 0
    for p in sorted(pl, key=lambda x: x["id"]):
        lf = p["tonnes"]
        while lf > 0.05 and gi < len(og):
            g = og[gi]
            tk = min(rf[g], lf)
            bkm += km(rp[g], (p["lat"], p["lon"]))
            rp[g] = (p["lat"], p["lon"])
            rf[g] -= tk
            lf -= tk
            if rf[g] <= 0.05:
                gi += 1

    tc = tcd_v()
    ml_p = (mls[0]["lat"], mls[0]["lon"])
    psl = tc / (24 * 60 / sm_c)
    lds = []
    ck = {}
    for j in jbs:
        ct = max(1, math.ceil(j["tonnes"] / lt_c))
        for k in range(ct):
            t = min(lt_c, j["tonnes"] - k * lt_c)
            st = ck.get(j["gang_id"], 6 * 60)
            rd = st + t / 6 * 60
            ck[j["gang_id"]] = rd
            dk = km((j["lat"], j["lon"]), ml_p)
            lds.append({**j, "tonnes": round(t, 1), "ready_min": rd, "to_mill_km": round(dk, 1)})
    lds.sort(key=lambda l: l["ready_min"] + l["to_mill_km"] / 20 * 60)
    su = {}
    tks = {f"T-{i + 1:03d}": 0.0 for i in range(140)}
    ol = []
    for i, l in enumerate(lds):
        el = l["ready_min"] + l["to_mill_km"] / 20 * 60
        s = max(gh_c * 60, int(el // sm_c) * sm_c)
        while su.get(s, 0) + l["tonnes"] > psl + 0.01:
            s += sm_c
        su[s] = su.get(s, 0) + l["tonnes"]
        tk = min(tks, key=tks.get)
        tks[tk] = s + sm_c + l["to_mill_km"] / 20 * 60
        ol.append({
            "load": f"L{i + 1:04d}", "truck": tk, "gang_id": l["gang_id"], "plot_id": l["plot_id"],
            "village": l["village"], "tonnes": l["tonnes"], "slot": hm_s(s), "slot_min": s,
            "day_offset": s // (24 * 60),
        })
    return gs, jbs, round(tkm, 1), round(bkm, 1), ol, psl


def c_dt(d):
    x = d or str(td)
    if not (td <= dt.date.fromisoformat(x) < td + dt.timedelta(days=nd)):
        raise HTTPException(400, "Date outside the 15-day plan")
    return x


@app.get("/gangs")
def gangs(date: str | None = None):
    d = c_dt(date)
    with db() as c:
        gs, jbs, tkm, bkm, lds, _ = g_day(c, d)
    sh = []
    for g in gs:
        mn = [j for j in jbs if j["gang_id"] == g["id"]]
        if not mn:
            continue
        sls = [l["slot"] for l in sorted(lds, key=lambda l: l["slot_min"]) if l["gang_id"] == g["id"]]
        tn = round(sum(j["tonnes"] for j in mn), 1)
        kv = round(sum(j["km"] for j in mn), 1)
        sms = {}
        for lg in ("en", "kn"):
            js = "; ".join(jb_m[lg].format(plot=j["plot_id"], village=j["village"], farmer=j["farmer"], t=j["tonnes"]) for j in mn)
            sms[lg] = st_m[lg].format(gang=g["id"], leader=g["leader"], date=d, slots=", ".join(sls), tonnes=tn, km=kv, jobs=js)
        sh.append({**g, "jobs": mn, "slots": sls, "tonnes": tn, "km": kv, "sms": sms})
    return {
        "date": d, "synthetic": True, "gangs_total": len(gs), "gangs_working": len(sh),
        "tonnes": round(sum(j["tonnes"] for j in jbs), 1), "km_total": tkm,
        "km_unplanned_baseline": bkm, "sheets": sh,
    }


@app.get("/gate-slots")
def gate_slots(date: str | None = None):
    d = c_dt(date)
    with db() as c:
        _, _, _, _, lds, psl = g_day(c, d)
    bs = {}
    for l in lds:
        bs.setdefault(l["slot_min"], []).append(l)
    sls = [{"slot": hm_s(k), "next_day": k >= 24 * 60, "loads": len(v), "tonnes": round(sum(l["tonnes"] for l in v), 1)} for k, v in sorted(bs.items())]

    tc = tcd_v()
    rt = tc / (24 * 60)
    ars = sorted(15 * 60 + (i * 6 * 60) / max(1, len(lds)) for i in range(len(lds)))
    qt = 0.0
    pk = 0.0
    tp = 15 * 60
    ws = []
    for a, l in zip(ars, lds):
        qt = max(0.0, qt - (a - tp) * rt)
        ws.append(qt / rt / 60)
        qt += l["tonnes"]
        pk = max(pk, qt)
        tp = a

    return {
        "date": d, "synthetic": True, "slot_minutes": sm_c, "slot_capacity_t": round(psl, 1),
        "loads": lds, "slots": sls, "trucks_used": len({l["truck"] for l in lds}),
        "with_slots": {"max_loads_per_slot": max((s["loads"] for s in sls), default=0), "max_wait_hours": round(sm_c / 60, 1)},
        "without_slots": {"peak_tractors_waiting": round(pk / lt_c), "avg_wait_hours": round(sum(ws) / max(1, len(ws)), 1), "max_wait_hours": round(max(ws, default=0), 1)},
    }


class Gr(BaseModel):
    farmer_id: str
    plot_id: str | None = None
    category: str = "other"
    text: str = ""


@app.post("/grievances")
def file_grievance(body: Gr):
    with db() as c:
        if not c.execute("select 1 from plots where farmer_id = ?", (body.farmer_id,)).fetchone():
            raise HTTPException(404, "No such farmer")
        cr = c.execute(
            "insert into grievances (farmer_id, plot_id, category, text, created, status) values (?,?,?,?,?,?)",
            (body.farmer_id, body.plot_id, body.category, body.text[:1000], str(td), "open"),
        )
        alrt(c, body.farmer_id, "grievance", id=cr.lastrowid)
        return {"id": cr.lastrowid, "status": "open"}


@app.get("/grievances")
def list_grievances():
    with db() as c:
        return [dict(r) for r in c.execute(
            "select g.*, p.farmer_name, p.village from grievances g left join plots p on p.farmer_id = g.farmer_id group by g.id order by g.id desc"
        )]


@app.get("/payments")
def payments():
    with db() as c:
        nms = {r["farmer_id"]: (r["farmer_name"], r["village"]) for r in c.execute("select * from plots")}
        rs = [py_row(dict(d)) for d in c.execute("select * from deliveries order by cut_date")]
    for r in rs:
        r["name"], r["village"] = nms.get(r["farmer_id"], ("", ""))
    ct = {}
    ov = [r for r in rs if r["overdue"]]
    for r in rs:
        ct[r["status"]] = ct.get(r["status"], 0) + 1
    return {
        "synthetic": True, "frp_per_tonne": frp, "ht_per_tonne": ht,
        "due_days": dd, "counts": ct, "overdue": len(ov),
        "overdue_rs": sum(r["amount_rs"] for r in ov), "deliveries": rs,
    }


@app.get("/audit")
def audit_log(limit: int = 300):
    with db() as c:
        return [dict(r) for r in c.execute("select * from audit order by id desc limit ?", (limit,))]


def m_sum(al, h):
    rs = []
    for ml in mls:
        mn = [p for p, mid in al if mid == ml["id"]]
        t = sum(p["tonnes"] for p in mn)
        cp = ml["tcd"] * h
        hl = sum(km((p["lat"], p["lon"]), (ml["lat"], ml["lon"])) for p in mn) / max(1, len(mn))
        rs.append({
            "mill": ml["id"], "name": ml["name"], "tcd": ml["tcd"], "capacity_t": cp,
            "allocated_t": round(t), "utilisation_pct": round(100 * min(t, cp) / cp, 1),
            "surplus_t": round(max(0, t - cp)), "idle_t": round(max(0, cp - t)),
            "avg_haul_km": round(hl, 1),
        })
    return rs


@app.get("/regulator")
def regulator():
    q = queue()
    rd = [r for r in q["queue"] if r["wait_days"] is not None]
    ot = sum(r["wait_days"] <= ot_d for r in rd)
    with db() as c:
        pl = [dict(r) for r in c.execute("select * from plots where maturity != 'Not ready' or days_to_ready < ?", (nd,))]
        ks = dict(c.execute("select kind, count(*) from audit group by kind").fetchall())
    py = payments()

    h = 7
    rad = 15
    nr = [(p, min(mls, key=lambda ml: km((p["lat"], p["lon"]), (ml["lat"], ml["lon"])))["id"]) for p in pl]
    lf = {ml["id"]: ml["tcd"] * h for ml in mls}
    bl = []
    for p in sorted(pl, key=lambda p: -p["brix"]):
        n_m = [ml for ml in mls if km((p["lat"], p["lon"]), (ml["lat"], ml["lon"])) <= rad] or mls
        ml = max(n_m, key=lambda x: lf[x["id"]] / x["tcd"])
        lf[ml["id"]] -= p["tonnes"]
        bl.append((p, ml["id"]))

    return {
        "synthetic": True, "on_time_days": ot_d,
        "on_time_pct": round(100 * ot / len(rd), 1) if rd else 100.0,
        "fairness": q["fairness"],
        "longest_waits": sorted(rd, key=lambda r: -r["wait_days"])[:15],
        "audit_counts": ks, "audit": audit_log(200), "grievances": list_grievances(),
        "payments": {k: py[k] for k in ("counts", "overdue", "overdue_rs", "due_days", "frp_per_tonne")},
        "mills": {"horizon_days": h, "radius_km": rad, "synthetic": True, "mills": mls, "nearest": m_sum(nr, h), "balanced": m_sum(bl, h)},
    }


@app.post("/scan")
async def scan(photo: UploadFile = File(...), plot_id: str | None = Form(None)):
    up_d.mkdir(exist_ok=True)
    nm = f"{uuid.uuid4().hex}_{pathlib.Path(photo.filename or 'photo.jpg').name}"
    (up_d / nm).write_bytes(await photo.read())
    st = None
    with db() as c:
        c.execute("insert into scans (plot_id, file, created) values (?,?,?)", (plot_id, nm, str(td)))
        if plot_id:
            r = c.execute("select maturity, brix from plots where id = ?", (plot_id,)).fetchone()
            st = dict(r) if r else None
    return {"saved": nm, "photo_result": "pending", "message": "Photo saved.", "satellite_stage": st}


@app.get("/stats")
def stats():
    with db() as c:
        c1 = dict(c.execute("select status, count(*) from proposals group by status").fetchall())
        c2 = dict(c.execute("select maturity, count(*) from plots group by maturity").fetchall())
    return {"accepted": c1.get("accepted", 0), "rejected": c1.get("rejected", 0), "waiting": c1.get("waiting", 0), "plots_by_maturity": c2, "synthetic": True}


if wb_d.exists():
    app.mount("/", StaticFiles(directory=wb_d, html=True), name="web")
