import asyncio
import datetime as dt
import json
import math
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import db
import jobs
import mat
import pay
import plan
import sat
import seed

wb_dir = db.rt / "web"


@asynccontextmanager
async def life(a):
    db.init()
    if not db.g("frp"):
        await asyncio.to_thread(seed.go)
    if db.one("select count(*) n from sched where farm not in (select id from af)")["n"]:
        await asyncio.to_thread(plan.replan, "plan", "App farms only", "system")
    tk = None
    if os.environ.get("CANE_JOBS", "1") == "1":
        tk = asyncio.create_task(jobs.loop())
    yield
    if tk:
        tk.cancel()


app = FastAPI(title="Cane Sync", lifespan=life)
og = [x for x in os.environ.get("CANE_ORIGINS", "").split(",") if x]
app.add_middleware(CORSMiddleware, allow_origins=og or ["*"], allow_methods=["*"], allow_headers=["*"])


def need(x, m="Not found"):
    if not x:
        raise HTTPException(404, m)
    return x


def age_m(pd):
    return round((db.today() - dt.date.fromisoformat(pd)).days / 30.4)


async def push(t, frs=None):
    await jobs.bc({"t": t, "f": frs or []})


@app.websocket("/ws")
async def ws(w: WebSocket):
    await w.accept()
    jobs.subs.add(w)
    try:
        while True:
            await w.receive_text()
    except WebSocketDisconnect:
        jobs.subs.discard(w)


@app.get("/api/me")
def me():
    fr = db.g("me")
    f = db.one("select * from farmers where id = ?", (fr,))
    return {"fr": fr, "name": f["name"] if f else "", "lang": f["lang"] if f else "kn", "demo": db.g("demo")}


@app.get("/api/cfg")
def cfg():
    return {"cfg": db.allcfg(), "mill": db.mill(), "vars": [r["name"] for r in db.rows("select name from vars")]}


@app.put("/api/cfg")
async def put_cfg(b: dict):
    with db.con() as c:
        for k, v in b.items():
            o = c.execute("select v from cfg where k = ?", (k,)).fetchone()
            c.execute("insert or replace into cfg values (?, ?)", (k, json.dumps(v)))
            db.aud(c, "cfg", None, o[0] if o else None, json.dumps(v), "admin", f"Setting {k} changed")
    await push("cfg")
    return cfg()


@app.put("/api/mill")
async def put_mill(b: dict):
    m = db.mill()
    ks = ["name", "lat", "lon", "tcd", "fee", "gate_open", "slot_min", "load_t"]
    with db.con() as c:
        for k in ks:
            if k in b:
                c.execute(f"update mills set {k} = ? where id = ?", (b[k], m["id"]))
                db.aud(c, "cfg", None, str(m[k]), str(b[k]), "admin", f"Mill {k} changed")
    plan.replan("plan", "Mill settings changed", "admin")
    await push("plan")
    return db.mill()


@app.get("/api/fields")
def fields(b: str, reg: int = 1, lim: int = 3000):
    s, w, n, e = map(float, b.split(","))
    rs = db.rows(
        "select fl.*, f.id farm from fields fl left join af f on f.field = fl.id where fl.lat between ? and ? and fl.lon between ? and ? limit ?",
        (s, n, w, e, lim),
    )
    out = []
    for r in rs:
        if not reg and r["farm"]:
            continue
        out.append({"type": "Feature", "geometry": json.loads(r["geo"]), "properties": {
            "id": r["id"], "area": r["area"], "score": r["score"], "farm": r["farm"],
        }})
    return {"type": "FeatureCollection", "features": out}


def fobj(r, q=None, sl=None):
    return {
        "id": r["id"], "name": r["name"], "fr": r["fr"], "fname": r.get("fname"), "village": r["village"],
        "variety": r["variety"], "area": r["area"], "age_m": age_m(r["pdate"]), "pdate": r["pdate"],
        "ptype": r["ptype"], "irr": r["irr"], "survey": r["survey"], "mill": r["mill"],
        "stage": r.get("stage"), "conf": r.get("conf"), "trend": r.get("trend"), "rf": r.get("rf"), "rt": r.get("rt"),
        "since": r.get("since"), "tonnes": r.get("tonnes"), "slot": sl, "pos": q["pos"] if q else None,
        "exp": q["exp"] if q else None, "wait": q["wait"] if q else None, "lng": q["lng"] if q else 0,
    }


def frows(where="", a=()):
    return db.rows(
        "select f.*, fr.name fname, e.stage, e.conf, e.trend, e.rf, e.rt, e.since, e.tonnes from af f join farmers fr on fr.id = f.fr left join est e on e.farm = f.id " + where,
        a,
    )


@app.get("/api/farms")
def farms(b: str | None = None):
    if b:
        s, w, n, e = map(float, b.split(","))
        rs = frows("where f.lat between ? and ? and f.lon between ? and ?", (s, n, w, e))
    else:
        rs = frows()
    qs = {r["farm"]: r for r in db.rows("select * from q")}
    sl = {r["farm"]: r["d"] for r in db.rows("select farm, min(d) d from sched group by farm")}
    td = db.today().isoformat()
    fs = []
    for r in rs:
        p = fobj(r, qs.get(r["id"]), sl.get(r["id"]))
        p["today"] = sl.get(r["id"]) == td
        fs.append({"type": "Feature", "geometry": json.loads(r["geo"]), "properties": p})
    return {"type": "FeatureCollection", "features": fs}


@app.get("/api/farms/{fid}")
def farm(fid: int):
    r = need(frows("where f.id = ?", (fid,)))[0]
    q = db.one("select * from q where farm = ?", (fid,))
    s = db.one("select min(d) d from sched where farm = ?", (fid,))
    o = fobj(r, q, s["d"] if s else None)
    o["ndvi"] = db.rows("select d, v from ndvi where farm = ? order by d", (fid,))
    o["geo"] = json.loads(r["geo"])
    return o


class Fm(BaseModel):
    fr: int | None = None
    fname: str | None = None
    name: str
    village: str
    survey: str = ""
    crop: str = "Sugarcane"
    variety: str
    ptype: str = "plant"
    pdate: str
    irr: str = ""
    yld: float | None = None
    mill: int | None = None
    geo: dict
    field: str | None = None
    lang: str | None = None


def area_ha(g):
    import math
    rg = g["coordinates"][0] if g["type"] == "Polygon" else g["coordinates"][0][0]
    la0 = math.radians(sum(p[1] for p in rg) / len(rg))
    k = 111320.0
    xs = [p[0] * k * math.cos(la0) for p in rg]
    ys = [p[1] * k for p in rg]
    a = 0.0
    for i in range(len(rg)):
        j = (i + 1) % len(rg)
        a += xs[i] * ys[j] - xs[j] * ys[i]
    return round(abs(a) / 2 / 10000, 2)


bg = set()


async def fresh(fid):
    try:
        fs = db.rows("select id, geo from af where id = ?", (fid,))
        n = await asyncio.to_thread(sat.pull, fs, "ndvi")
        await asyncio.to_thread(mat.score_one, fid)
        mv, hit = await asyncio.to_thread(plan.replan, "plan", "Satellite readings added for a new farm", "system")
        db.s("ndvi_new", {"farm": fid, "n": n, "at": db.ts()})
        await push("farm")
        await push("plan")
        await push("alert", hit)
    except Exception as e:
        db.s("ndvi_err", str(e)[:200])


def later(fid):
    if not os.environ.get("EE_PROJECT"):
        return
    tk = asyncio.create_task(fresh(fid))
    bg.add(tk)
    tk.add_done_callback(bg.discard)


@app.post("/api/farms")
async def add_farm(b: Fm):
    fr = b.fr or db.g("me")
    if not db.one("select id from farmers where id = ?", (fr,)):
        raise HTTPException(404, "No such farmer")
    dt.date.fromisoformat(b.pdate)
    ar = area_ha(b.geo)
    la, lo = seed.mid(b.geo)
    with db.con() as c:
        if b.fname:
            c.execute("update farmers set name = ?, village = ? where id = ?", (b.fname, b.village, fr))
        if b.lang:
            c.execute("update farmers set lang = ? where id = ?", (b.lang, fr))
        fid = c.execute(
            "insert into farms (fr, name, village, survey, crop, variety, ptype, pdate, irr, yld, mill, area, geo, lat, lon, field, at) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (fr, b.name, b.village, b.survey, b.crop, b.variety, b.ptype, b.pdate, b.irr, b.yld, b.mill or db.mill()["id"], ar, json.dumps(b.geo), la, lo, b.field, db.ts()),
        ).lastrowid
        db.aud(c, "farm", fid, None, b.name, "farmer app", "New farm registered")
    mat.score_one(fid)
    mv, hit = plan.replan("plan", "New farm registered", "farmer app")
    await push("farm")
    await push("alert", hit)
    later(fid)
    return farm(fid)


@app.put("/api/farms/{fid}")
async def edit_farm(fid: int, b: dict):
    need(db.one("select id from af where id = ?", (fid,)))
    ks = ["name", "village", "survey", "variety", "ptype", "pdate", "irr", "yld"]
    with db.con() as c:
        for k in ks:
            if k in b:
                c.execute(f"update farms set {k} = ? where id = ?", (b[k], fid))
    mat.score_one(fid)
    plan.replan("plan", "Farm details changed", "farmer app")
    await push("farm")
    return farm(fid)


def track(fid, sl):
    w = db.rows("select * from wb where farm = ? order by id", (fid,))
    cp = db.rows("select * from cpay where farm = ? order by id", (fid,))
    st = "none"
    if sl:
        st = "sched"
        td = db.today().isoformat()
        if sl <= td:
            st = "cut"
    if w:
        st = "weighed"
    if cp and all(x["paid"] for x in cp):
        st = "paid"
    return st, w


@app.get("/api/farmer/{fr}")
def farmer(fr: int):
    f = need(db.one("select * from farmers where id = ?", (fr,)))
    out = []
    tot = db.one("select count(*) n from q")["n"]
    for r in frows("where f.fr = ? order by f.id", (fr,)):
        q = db.one("select * from q where farm = ?", (r["id"],))
        s = db.one("select min(d) d from sched where farm = ?", (r["id"],))
        o = fobj(r, q, s["d"] if s else None)
        o["prop"] = db.one("select * from props where farm = ? and st in ('wait', 'ok') and d >= ? order by st = 'wait' desc, d, id limit 1", (r["id"], db.today().isoformat()))
        o["days"] = db.rows("select d, t, tr, tk, rd from sched where farm = ? order by d", (r["id"],))
        st, w = track(r["id"], o["slot"])
        o["track"] = st
        o["wb"] = w
        g = None
        if o["slot"]:
            gs, jbs, _, _, _, _ = plan.gday(o["slot"])
            gm = {x["id"]: x for x in gs}
            for j in jbs:
                if j["farm"] == r["id"]:
                    g = {"code": gm[j["gang"]]["code"], "leader": gm[j["gang"]]["leader"]}
                    break
        o["gang"] = g
        o["ndvi"] = db.rows("select d, v from ndvi where farm = ? order by d", (r["id"],))
        out.append(o)
    ms = db.rows("select * from mem where fr = ?", (fr,))
    py = db.rows("select c.*, w.t, w.d wd, f.name farm_name from cpay c join wb w on w.id = c.wb join af f on f.id = c.farm where f.fr = ? order by c.id desc", (fr,))
    up = []
    frp = float(db.g("frp"))
    ht = float(db.g("ht"))
    for o in out:
        if o["slot"] and o["track"] in ("sched", "cut"):
            up.append({"farm_name": o["name"], "d": o["slot"], "t": o["tonnes"], "amt": round(o["tonnes"] * (frp - ht)), "due_days": db.g("due_days")})
    mn = {str(r["id"]): r["name"] for r in db.rows("select id, name from mills")}
    return {"farmer": f, "farms": out, "total": tot, "mem": ms, "mills": mn, "pays": py, "upcoming": up, "today": db.today().isoformat()}


@app.get("/api/alerts")
def alerts(fr: int, after: int = 0):
    return db.rows("select * from alerts where fr = ? and id > ? and (json_extract(vals, '$.farm') is null or json_extract(vals, '$.farm') in (select id from af)) order by id desc limit 200", (fr, after))


@app.post("/api/alerts/{aid}/seen")
def seen_one(aid: int):
    db.run("update alerts set seen = 1 where id = ?", (aid,))
    return {"ok": True}


@app.post("/api/alerts/seen")
def seen(b: dict):
    db.run("update alerts set seen = 1 where fr = ?", (b["fr"],))
    return {"ok": True}


def calc(fid, d, tr=None, tk=None):
    f = need(db.one("select f.*, e.tonnes from af f left join est e on e.farm = f.id where f.id = ?", (fid,)), "No such farm")
    m = db.mill()
    k = plan.km((f["lat"], f["lon"]), (m["lat"], m["lon"])) if f["lat"] is not None else 0
    r = plan.rounds(k)
    with db.con() as c:
        fl = plan.fleet(c, [d])[d]
    u = db.one("select coalesce(sum(tr), 0) tr, coalesce(sum(tk), 0) tk from sched where d = ? and farm != ?", (d, fid))
    s0 = db.one("select tr, tk from sched where d = ? and farm = ?", (d, fid))
    ftr = fl[0] - u["tr"]
    ftk = fl[1] - u["tk"]
    if tr is None:
        tr = s0["tr"] if s0 else min(ftr, 1)
    if tk is None:
        tk = s0["tk"] if s0 else 0
    trc = float(db.g("tractor_t"))
    tkc = float(db.g("truck_t"))
    fd = float(db.g("cut_tph")) * float(db.g("work_h"))
    got = db.one("select coalesce(sum(t), 0) t from wb where farm = ? and d >= ?", (fid, db.g("season_start")))["t"]
    rem = max(0.0, (f["tonnes"] or 0) - got)
    cap = tr * r * trc + tk * r * tkc
    t = round(min(cap, fd, rem), 1)
    if tr * trc + tk * tkc > 0:
        r = min(r, max(1, math.ceil(t / (tr * trc + tk * tkc) - 1e-9)))
    return {
        "farm": fid, "name": f["name"], "village": f["village"], "d": d, "km": round(k, 1), "rd": r, "tr": tr, "tk": tk, "free_tr": ftr, "free_tk": ftk,
        "trc": trc, "tkc": tkc, "fd": fd, "rem": round(rem, 1), "cap": round(cap, 1), "t": t,
        "trip_h": round(2 * k / float(db.g("truck_kmh")), 1), "load_h": float(db.g("load_h")),
    }


@app.get("/api/props/{fid}/calc")
def prop_calc(fid: int, d: str | None = None, tr: int | None = None, tk: int | None = None):
    if not d:
        s = db.one("select min(d) d from sched where farm = ?", (fid,))
        d = s["d"] if s and s["d"] else db.today().isoformat()
    return calc(fid, d, tr, tk)


@app.post("/api/props/{fid}")
async def propose(fid: int, b: dict | None = None):
    b = b or {}
    d = b.get("d")
    if not d:
        s = need(db.one("select min(d) d from sched where farm = ?", (fid,)), "Farm has no date in the plan")
        d = need(s["d"], "Farm has no date in the plan")
    dt.date.fromisoformat(d)
    if d < db.today().isoformat():
        raise HTTPException(400, "Date is in the past")
    x = calc(fid, d, b.get("tr"), b.get("tk"))
    if x["tr"] < 0 or x["tk"] < 0 or x["tr"] > x["free_tr"] or x["tk"] > x["free_tk"]:
        raise HTTPException(400, f"Only {x['free_tr']} tractors and {x['free_tk']} trucks are free on {d}")
    if x["t"] < 0.5:
        raise HTTPException(400, "Pick at least one vehicle")
    f = db.one("select fr from af where id = ?", (fid,))
    with db.con() as c:
        c.execute("update props set st = 'moved' where farm = ? and d = ? and st in ('wait', 'ok')", (fid, d))
        pid = c.execute("insert into props (farm, d, st, at, t, tr, tk, rd) values (?,?,?,?,?,?,?,?)", (fid, d, "wait", db.ts(), x["t"], x["tr"], x["tk"], x["rd"])).lastrowid
        db.alert(c, f["fr"], "prop", farm=fid, d=d, t=x["t"], tr=x["tr"], tk=x["tk"], rd=x["rd"])
    _, hit = plan.replan("plan", "Proposal sent from the desk", "mill desk")
    await push("plan")
    await push("alert", [f["fr"]] + hit)
    return {"id": pid, **x}


@app.get("/api/fleet")
def fleet_get(d: str | None = None):
    d = d or db.today().isoformat()
    with db.con() as c:
        fl = plan.fleet(c, [d])[d]
    u = db.one("select coalesce(sum(tr), 0) tr, coalesce(sum(tk), 0) tk, coalesce(sum(t), 0) t, count(*) n from sched where d = ?", (d,))
    return {"d": d, "tr": fl[0], "tk": fl[1], "trc": float(db.g("tractor_t")), "tkc": float(db.g("truck_t")),
            "used_tr": u["tr"], "used_tk": u["tk"], "t": round(u["t"], 1), "n": u["n"]}


@app.put("/api/fleet")
async def fleet_set(b: dict):
    d = b.get("d") or db.today().isoformat()
    tr = int(b["tr"])
    tk = int(b["tk"])
    if tr < 0 or tk < 0:
        raise HTTPException(400, "Vehicle counts can't be negative")
    db.run("insert or replace into fleet values (?,?,?)", (d, tr, tk))
    plan.replan("plan", f"Vehicles set to {tr} tractors, {tk} trucks", "mill desk")
    await push("plan")
    await push("alert")
    return fleet_get(d)


@app.post("/api/props/{pid}/ans")
async def answer(pid: int, b: dict):
    p = need(db.one("select p.*, f.fr from props p join af f on f.id = p.farm where p.id = ?", (pid,)))
    if p["st"] != "wait":
        raise HTTPException(409, "Already answered")
    ok = bool(b.get("ok"))
    st = "ok" if ok else "no"
    with db.con() as c:
        c.execute("update props set st = ?, ans = ? where id = ?", (st, db.ts(), pid))
        db.alert(c, p["fr"], st, farm=p["farm"], d=p["d"])
        db.aud(c, "accepted" if ok else "rejected", p["farm"], p["d"], p["d"] if ok else None, "farmer app", "Farmer answered the proposed date")
    hit = []
    if not ok:
        _, hit = plan.replan("no", f"Farmer rejected {p['d']}", "farmer app")
    await push("plan")
    await push("alert", [p["fr"]] + hit)
    return {"id": pid, "st": st}


def qstats():
    rs = db.rows("select q.*, e.since from q join est e on e.farm = q.farm")
    ws = [r["wait"] for r in rs if r["wait"] is not None]
    cap = int(db.g("wait_cap"))
    pr = {r["st"]: r["n"] for r in db.rows("select st, count(*) n from props where farm in (select id from af) group by st")}
    return {
        "acc": pr.get("ok", 0), "rej": pr.get("no", 0), "wait": pr.get("wait", 0),
        "max": max(ws) if ws else 0, "avg": round(sum(ws) / len(ws), 1) if ws else 0,
        "over": sum(1 for w in ws if w > cap), "gini": plan.gini(ws), "cap": cap,
    }


@app.get("/api/desk")
def desk():
    td = db.today().isoformat()
    m = db.mill()
    cp = db.one("select tcd from cap where d = ?", (td,))
    gs, jbs, _, _, _, _ = plan.gday(td)
    gm = {g["id"]: g["code"] for g in gs}
    fg = {}
    for j in jbs:
        fg.setdefault(j["farm"], []).append(gm[j["gang"]])
    ar = {r["farm"]: r["t"] for r in db.rows("select farm, sum(t) t from wb where farm in (select id from af) and d = ? group by farm", (td,))}
    rs = db.rows(
        "select s.farm, s.t, s.tr, s.tk, s.rd, p.st pst, f.name, f.village, fr.name fname from sched s join af f on f.id = s.farm join farmers fr on fr.id = f.fr left join props p on p.id = s.pid where s.d = ? order by f.village, f.id",
        (td,),
    )
    fs = []
    for r in rs:
        a = ar.get(r["farm"], 0)
        st = "weighed" if a >= r["t"] * 0.95 else ("part" if a > 0 else "planned")
        fs.append({**r, "arr": round(a, 1), "st": st, "gang": ", ".join(sorted(set(fg.get(r["farm"], []))))})
    pf = {r["farm"] for r in rs}
    for fm, a in ar.items():
        if fm in pf:
            continue
        x = db.one("select f.name, f.village, fr.name fname from af f join farmers fr on fr.id = f.fr where f.id = ?", (fm,))
        fs.append({"farm": fm, "t": 0, **x, "arr": round(a, 1), "st": "off", "gang": ""})
    nx = db.rows(
        "select q.farm, q.wait, f.name, f.village, fr.name fname from q join af f on f.id = q.farm join farmers fr on fr.id = f.fr where q.wait is not null order by q.pos limit 5"
    )
    return {
        "d": td, "tcd": m["tcd"], "cap": cp["tcd"] if cp else m["tcd"],
        "planned": round(sum(r["t"] for r in rs), 1), "arrived": round(sum(ar.values()), 1),
        "crushed": db.g("crushed_" + td, 0), "farms": fs,
        "pauses": db.rows("select * from pauses where on_ = 1 order by id desc"),
        "rain": jobs.rain_hint(), "q": {**qstats(), "next": nx},
        "vils": [r["village"] for r in db.rows("select distinct village from af order by village")],
        "all": db.rows("select f.id farm, f.name, f.village, fr.name fname from af f join farmers fr on fr.id = f.fr order by f.name"),
        "unreg": db.one("select count(*) n from fields fl left join af f on f.field = fl.id where f.id is null and fl.score >= 0.7")["n"],
    }


class Ps(BaseModel):
    kind: str
    pct: float = 0
    d1: str | None = None
    d2: str | None = None
    vils: list[str] = []
    why: str = ""


@app.post("/api/pause")
async def pause(b: Ps):
    if b.kind not in ("mill", "rain"):
        raise HTTPException(400, "kind must be mill or rain")
    td = db.today().isoformat()
    d1 = b.d1 or td
    d2 = b.d2 or d1
    vs = b.vils or [r["village"] for r in db.rows("select distinct village from af")]
    db.run(
        "insert into pauses (kind, mill, vils, d1, d2, pct, why, on_, at) values (?,?,?,?,?,?,?,1,?)",
        (b.kind, db.mill()["id"], json.dumps(vs if b.kind == "rain" else []), d1, d2, b.pct, b.why, db.ts()),
    )
    if b.kind == "mill":
        why = f"Mill pause {d1} to {d2}, capacity {b.pct:g}%" + (f": {b.why}" if b.why else "")
    else:
        why = "Rain pause in " + ", ".join(vs) + f", {d1} to {d2}"
    mv, hit = plan.replan(b.kind, why, "mill desk")
    await push("plan")
    await push("alert", hit)
    return {"moved": len(mv), "changes": mv}


@app.post("/api/pause/{pid}/end")
async def end_pause(pid: int):
    need(db.one("select id from pauses where id = ?", (pid,)))
    db.run("update pauses set on_ = 0 where id = ?", (pid,))
    mv, hit = plan.replan("plan", "Pause ended", "mill desk")
    await push("plan")
    await push("alert", hit)
    return {"moved": len(mv)}


@app.post("/api/crush")
async def crush(b: dict):
    td = db.today().isoformat()
    t = float(b["t"])
    cp = db.one("select tcd from cap where d = ?", (td,))
    c = cp["tcd"] if cp else db.mill()["tcd"]
    ar = db.one("select coalesce(sum(t), 0) t from wb where farm in (select id from af) and d = ?", (td,))["t"]
    if t < 0 or t > c:
        raise HTTPException(400, f"Crushed today must be between 0 and today's capacity of {c:g} t")
    if t > ar:
        raise HTTPException(400, f"Crushed today can't be more than the {ar:g} t that has arrived")
    db.s("crushed_" + td, t)
    await push("desk")
    return {"ok": True}


@app.post("/api/wb")
async def weigh(b: dict):
    f = need(db.one("select * from af where id = ?", (int(b["farm"]),)), "No such farm")
    t = float(b["t"])
    if t <= 0:
        raise HTTPException(400, "Tonnes must be above zero")
    mx = max(float(db.g("tractor_t")), float(db.g("truck_t"))) * float(db.g("wb_tol", 1.5))
    if t > mx:
        raise HTTPException(400, f"One weighbridge entry can't be more than {mx:g} t")
    e = db.one("select tonnes from est where farm = ?", (f["id"],))
    tl = float(db.g("wb_tol", 1.5))
    got = db.one("select coalesce(sum(t), 0) t from wb where farm = ? and d >= ?", (f["id"], db.g("season_start")))["t"]
    if e and e["tonnes"] and got + t > e["tonnes"] * tl:
        raise HTTPException(400, f"This farm would reach {got + t:g} t, more than {tl:g} times its expected {e['tonnes']:g} t")
    td = db.today()
    frp = float(db.g("frp"))
    ht = float(db.g("ht"))
    dd = int(db.g("due_days"))
    with db.con() as c:
        wid = c.execute("insert into wb (farm, at, d, t) values (?,?,?,?)", (f["id"], db.ts(), td.isoformat(), t)).lastrowid
        c.execute(
            "insert into cpay (wb, farm, amt, due) values (?,?,?,?)",
            (wid, f["id"], round(t * (frp - ht)), (td + dt.timedelta(days=dd)).isoformat()),
        )
        db.alert(c, f["fr"], "wb", farm=f["id"], t=t)
    await push("desk")
    await push("alert", [f["fr"]])
    return {"id": wid}


@app.post("/api/cpay/{cid}/paid")
async def paid(cid: int):
    p = need(db.one("select c.*, f.fr from cpay c join af f on f.id = c.farm where c.id = ?", (cid,)))
    with db.con() as c:
        c.execute("update cpay set paid = ? where id = ?", (db.today().isoformat(), cid))
        db.alert(c, p["fr"], "paid", farm=p["farm"], amt=p["amt"])
    await push("alert", [p["fr"]])
    return {"ok": True}


@app.post("/api/cpay/farm/{fid}/paid")
async def paid_farm(fid: int):
    f = need(db.one("select fr from af where id = ?", (fid,)))
    rs = db.rows("select id, amt from cpay where farm = ? and paid is null", (fid,))
    with db.con() as c:
        for r in rs:
            c.execute("update cpay set paid = ? where id = ?", (db.today().isoformat(), r["id"]))
            db.alert(c, f["fr"], "paid", farm=fid, amt=r["amt"])
    await push("alert", [f["fr"]])
    await push("pay")
    return {"n": len(rs)}


@app.get("/api/plan")
def plan_days():
    cp = {r["d"]: r["tcd"] for r in db.rows("select d, tcd from cap")}
    ps = db.rows("select * from pauses where on_ = 1")
    m = db.mill()
    mp = (m["lat"], m["lon"])
    out = []
    for d in plan.days():
        rs = db.rows(
            "select s.farm, s.t pt, s.tr, s.tk, s.rd, coalesce(p.t, s.t) t, p.st, p.id pid, f.name, f.village, f.lat, f.lon, fr.name fname, e.stage from sched s join af f on f.id = s.farm join farmers fr on fr.id = f.fr join est e on e.farm = s.farm left join props p on p.id = s.pid where s.d = ? order by f.village, f.name",
            (d,),
        )
        c = cp.get(d, m["tcd"])
        aw = {r["farm"]: r["t"] for r in db.rows("select farm, sum(t) t from wb where farm in (select id from af) and d = ? group by farm", (d,))}
        ok = wt = pl = 0.0
        for r in rs:
            r["arr"] = round(aw.get(r["farm"], 0), 1)
            r["km"] = round(plan.km((r["lat"], r["lon"]), mp), 1) if r["lat"] is not None else None
            if r["st"] == "ok":
                ok += max(0.0, r["t"] - r["arr"])
            elif r["st"] == "wait":
                wt += max(0.0, r["t"] - r["arr"])
            else:
                pl += r["pt"]
        pf = {r["farm"] for r in rs}
        for fm, a in aw.items():
            if fm not in pf:
                x = db.one("select f.name, f.village, fr.name fname from af f join farmers fr on fr.id = f.fr where f.id = ?", (fm,))
                rs.append({"farm": fm, **x, "pt": 0, "t": 0, "tr": 0, "tk": 0, "rd": 0, "st": "off", "arr": round(a, 1), "km": None})
        ar = sum(aw.values())
        ex = sum(r["t"] or 0 for r in rs if r["st"] in ("ok", "wait"))
        nt = []
        for p in ps:
            if p["d1"] <= d <= p["d2"]:
                nt.append(("mill " + f"{p['pct']:g}%") if p["kind"] == "mill" else ("rain " + ", ".join(json.loads(p["vils"]))))
        out.append({
            "d": d, "cap": c, "arr": round(ar, 1), "ok": round(ok, 1), "wait": round(wt, 1), "ex": round(ex, 1),
            "pl": round(pl, 1), "t": round(ar + ok + wt, 1), "n": len(rs),
            "tr": sum(r["tr"] or 0 for r in rs), "tk": sum(r["tk"] or 0 for r in rs),
            "pct": round(100 * (ar + ok + wt) / c, 1) if c else 0, "note": nt, "farms": rs,
        })
    return {"days": out, "at": db.g("plan_ver"), "tcd": m["tcd"], "trc": float(db.g("tractor_t")), "tkc": float(db.g("truck_t"))}


@app.get("/api/farmers")
def farmers(q: str = "", flag: int = 0, lim: int = 200):
    rs = frows("order by f.id")
    qs = {r["farm"]: r for r in db.rows("select * from q")}
    sl = {r["farm"]: r["d"] for r in db.rows("select farm, min(d) d from sched group by farm")}
    od = {r["farm"] for r in db.rows("select farm from cpay where paid is null and due < ? and farm in (select id from af)", (db.today().isoformat(),))}
    mm = {r["fr"] for r in db.rows("select fr from mem where st = 'member'")}
    out = []
    ql = q.lower()
    for r in rs:
        if ql and ql not in (r["fname"] + " " + r["village"] + " " + r["name"]).lower():
            continue
        o = fobj(r, qs.get(r["id"]), sl.get(r["id"]))
        o["overdue"] = r["id"] in od
        o["member"] = r["fr"] in mm
        if flag and not (o["lng"] or o["overdue"]):
            continue
        out.append(o)
    out.sort(key=lambda o: o["pos"] or 10 ** 9)
    return {"n": len(out), "rows": out[:lim]}


@app.get("/api/impact")
def impact():
    m = db.mill()
    s0 = db.g("season_start")
    td = db.today().isoformat()
    sp = {r["d"]: r["t"] for r in db.rows("select d, sum(t) t from wb where farm in (select id from af) and d >= ? and d <= ? group by d", (s0, td))}
    cur = {"days": len(sp)}
    if sp:
        cur["range"] = f"{round(min(sp.values())):,} – {round(max(sp.values())):,} t"
        cur["idle"] = f"{round(sum(max(0, m['tcd'] - v) for v in sp.values())):,} t"
        ws = []
        for r in db.rows("select w.farm, min(w.d) d, e.since from wb w join est e on e.farm = w.farm join af f on f.id = w.farm group by w.farm"):
            if r["since"]:
                ws.append(max(0, (dt.date.fromisoformat(r["d"]) - dt.date.fromisoformat(r["since"])).days))
        cur["wait"] = f"{round(sum(ws) / len(ws), 1)} days" if ws else ""
    last = {k: db.g("last_sq_" + k, "") for k in ("range", "idle", "queue", "wait", "loss")}
    return {"cur": cur, "last": last, "series": [{"d": k, "t": v} for k, v in sorted(sp.items())], "tcd": m["tcd"]}


@app.get("/api/gangs")
def gangs(d: str | None = None):
    d = d or db.today().isoformat()
    gs, jbs, tkm, bkm, lds, psl = plan.gday(d)
    sh = []
    for g in gs:
        mn = [j for j in jbs if j["gang"] == g["id"]]
        if not mn:
            continue
        sl = [plan.hm(x) for x in sorted({l["slot"] for l in lds if l["gang"] == g["id"]})]
        pos = db.one("select lat, lon, at from gpos where gang = ? order by at desc limit 1", (g["id"],))
        sh.append({**g, "jobs": mn, "slots": sl, "t": round(sum(j["t"] for j in mn), 1), "km": round(sum(j["km"] for j in mn), 1), "pos": pos})
    return {"d": d, "total": len(gs), "working": len(sh), "t": round(sum(j["t"] for j in jbs), 1), "km": tkm, "km_base": bkm, "sheets": sh, "mill": db.mill()}


@app.post("/api/gangs")
async def add_gang(b: dict):
    gid = db.run(
        "insert into gangs (code, leader, phone, cap, village, lat, lon, mill) values (?,?,?,?,?,?,?,?)",
        (b["code"], b["leader"], b.get("phone", ""), float(b["cap"]), b["village"], float(b["lat"]), float(b["lon"]), db.mill()["id"]),
    )
    await push("gangs")
    return {"id": gid}


@app.post("/api/gangs/{gid}/pos")
async def gang_pos(gid: int, b: dict):
    db.run("insert into gpos values (?,?,?,?)", (gid, db.ts(), float(b["lat"]), float(b["lon"])))
    await push("gangs")
    return {"ok": True}


@app.get("/api/gate")
def gate(d: str | None = None):
    d = d or db.today().isoformat()
    _, _, _, _, lds, psl = plan.gday(d)
    m = db.mill()
    bs = {}
    for l in lds:
        bs.setdefault(l["slot"], []).append(l)
    arr = {}
    for r in db.rows("select at, t from wb where farm in (select id from af) and d = ?", (d,)):
        x = dt.datetime.fromisoformat(r["at"])
        k = (x.hour * 60 + x.minute) // m["slot_min"] * m["slot_min"]
        arr[k] = arr.get(k, 0) + r["t"]
    sl = [{"slot": plan.hm(k), "next": k >= 1440, "loads": len(v), "t": round(sum(l["t"] for l in v), 1), "arr": round(arr.get(k, 0), 1)} for k, v in sorted(bs.items())]
    return {"d": d, "slot_min": m["slot_min"], "slot_t": round(psl, 1), "slots": sl, "loads": len(lds)}


@app.get("/api/comm")
def comm():
    rs = db.rows("select q.*, f.name, f.village, fr.name fname, e.since from q join af f on f.id = q.farm join farmers fr on fr.id = f.fr join est e on e.farm = q.farm where q.wait is not null")
    ot = int(db.g("on_time"))
    ws = [r["wait"] for r in rs]
    od = db.rows("select c.*, f.name, fr.name fname from cpay c join af f on f.id = c.farm join farmers fr on fr.id = f.fr where c.paid is null and c.due < ?", (db.today().isoformat(),))
    m = db.mill()
    used = db.one("select sum(t) t from sched where farm in (select id from af) and d < ?", ((db.today() + dt.timedelta(days=7)).isoformat(),))["t"] or 0
    hl = db.rows("select avg(f.lat) la, avg(f.lon) lo from af f")
    return {
        "on_time": ot, "on_time_pct": round(100 * sum(1 for w in ws if w <= ot) / len(ws), 1) if ws else 100.0,
        "q": qstats(), "longest": sorted(rs, key=lambda r: -r["wait"])[:15],
        "overdue": len(od), "overdue_rs": round(sum(r["amt"] for r in od)), "overdue_rows": od[:50],
        "griev": griev_list(), "open": db.one("select count(*) n from griev where st = 'open'")["n"],
        "audit": db.rows("select a.*, f.name farm_name from audit a left join af f on f.id = a.farm where a.farm is null or f.id is not null order by a.id desc limit 200"),
        "counts": {r["kind"]: r["n"] for r in db.rows("select kind, count(*) n from audit where farm is null or farm in (select id from af) group by kind")},
        "mills": [{**m, "used7": round(100 * used / (m["tcd"] * 7), 1), "haul": round(plan.km((hl[0]["la"], hl[0]["lo"]), (m["lat"], m["lon"])), 1) if hl[0]["la"] else None}],
    }


@app.post("/api/griev")
async def add_griev(b: dict):
    fr = int(b.get("fr") or db.g("me"))
    need(db.one("select id from farmers where id = ?", (fr,)), "No such farmer")
    with db.con() as c:
        gid = c.execute(
            "insert into griev (fr, farm, cat, txt, at, st) values (?,?,?,?,?,?)",
            (fr, b.get("farm"), b.get("cat", "other"), str(b.get("txt", ""))[:1000], db.ts(), "open"),
        ).lastrowid
        db.alert(c, fr, "griev", id=gid)
    await push("griev")
    await push("alert", [fr])
    return {"id": gid}


def griev_list():
    return db.rows("select g.*, fr.name fname, fr.village from griev g join farmers fr on fr.id = g.fr order by g.id desc limit 100")


@app.get("/api/griev")
def griev():
    return griev_list()


@app.post("/api/griev/{gid}/reply")
async def reply(gid: int, b: dict):
    g = need(db.one("select * from griev where id = ?", (gid,)))
    st = b.get("st", "answered")
    with db.con() as c:
        c.execute("update griev set reply = ?, st = ? where id = ?", (b.get("txt", ""), st, gid))
        db.alert(c, g["fr"], "reply", id=gid, txt=b.get("txt", ""))
    await push("griev")
    await push("alert", [g["fr"]])
    return {"ok": True}


@app.get("/api/mills")
def mills(fr: int | None = None):
    fr = fr or db.g("me")
    out = []
    for m in db.rows("select * from mills order by id"):
        mm = db.one("select * from mem where fr = ? and mill = ?", (fr, m["id"]))
        f = db.one("select avg(lat) la, avg(lon) lo from af where fr = ?", (fr,))
        dk = round(plan.km((f["la"], f["lo"]), (m["lat"], m["lon"])), 1) if f and f["la"] else None
        out.append({**m, "km": dk, "mem": mm})
    return {"mills": out, "pay_on": bool(pay.keys()[0])}


@app.post("/api/pay/order")
def pay_order(b: dict):
    fr = int(b.get("fr") or db.g("me"))
    mid = int(b["mill"])
    if db.one("select * from mem where fr = ? and mill = ? and st = 'member'", (fr, mid)):
        raise HTTPException(409, "Already a member")
    o = pay.order(fr, mid)
    if not o:
        raise HTTPException(503, "Payments are not set up on this server")
    return o


@app.post("/api/pay/verify")
async def pay_verify(b: dict):
    if not pay.ok_sig(b.get("order"), b.get("pid"), b.get("sig")):
        raise HTTPException(400, "Payment could not be verified")
    t = need(pay.grant(b["order"], b["pid"]))
    await push("pay", [t["fr"]])
    await push("alert", [t["fr"]])
    return {"ok": True}


@app.post("/api/pay/hook")
async def pay_hook(r: Request):
    body = await r.body()
    if not pay.ok_hook(body, r.headers.get("X-Razorpay-Signature")):
        raise HTTPException(400, "Bad signature")
    ev = json.loads(body)
    if ev.get("event") in ("payment.captured", "order.paid"):
        p = ev["payload"]["payment"]["entity"]
        t = pay.grant(p["order_id"], p["id"])
        if t:
            await push("pay", [t["fr"]])
            await push("alert", [t["fr"]])
    return {"ok": True}


@app.post("/api/run/{w}")
async def run(w: str):
    if w == "score":
        n = await asyncio.to_thread(mat.score)
    elif w == "train":
        n = (await asyncio.to_thread(mat.train) or {}).get("n", 0)
    elif w == "plan":
        n = len((await asyncio.to_thread(plan.replan, "plan", "Plan run from the desk", "mill desk"))[0])
    elif w == "nightly":
        n = len(await asyncio.to_thread(jobs.nightly))
    elif w == "wx":
        n = await asyncio.to_thread(jobs.wx)
    elif w == "ndvi":
        if not os.environ.get("EE_PROJECT"):
            raise HTTPException(503, "Earth Engine is not set up on this server")
        n = await asyncio.to_thread(sat.ndvi)
    else:
        raise HTTPException(404, "Unknown job")
    await push("plan")
    await push("alert")
    return {"ok": True, "n": n}


@app.post("/api/reset")
async def reset():
    if not db.g("demo"):
        raise HTTPException(403, "Reset works only in demo mode")
    await asyncio.to_thread(seed.go)
    await push("plan")
    return {"ok": True}


if wb_dir.exists():
    app.mount("/", StaticFiles(directory=wb_dir, html=True), name="web")
