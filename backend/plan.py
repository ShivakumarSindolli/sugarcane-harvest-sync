import datetime as dt
import json
import math
import random

import db

pri = {"Over-mature": 0, "Ready": 1, "Approaching": 2, "Not ready": 3}


def km(a, b):
    x1, y1, x2, y2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((x2 - x1) / 2) ** 2 + math.cos(x1) * math.cos(x2) * math.sin((y2 - y1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def gini(vs):
    v = sorted(x for x in vs if x is not None)
    n = len(v)
    if n == 0 or sum(v) == 0:
        return 0.0
    c = sum((i + 1) * x for i, x in enumerate(v))
    return round((2 * c) / (n * sum(v)) - (n + 1) / n, 3)


def days():
    t0 = db.today()
    h = int(db.g("horizon"))
    return [(t0 + dt.timedelta(days=i)).isoformat() for i in range(h)]


def caps(c, ml, ds):
    ps = c.execute("select * from pauses where kind = 'mill' and on_ = 1 and mill = ?", (ml["id"],)).fetchall()
    out = {}
    for d in ds:
        t = ml["tcd"]
        for p in ps:
            if p["d1"] <= d <= p["d2"]:
                t = min(t, ml["tcd"] * p["pct"] / 100)
        out[d] = t
    c.execute("delete from cap where mill = ?", (ml["id"],))
    c.executemany("insert into cap values (?,?,?)", [(ml["id"], d, t) for d, t in out.items()])
    return out


def rains(c, ds):
    out = set()
    for p in c.execute("select * from pauses where kind = 'rain' and on_ = 1").fetchall():
        for v in json.loads(p["vils"]):
            for d in ds:
                if p["d1"] <= d <= p["d2"]:
                    out.add((v, d))
    return out


def wd(e, t0):
    if not e["since"]:
        return 0
    return max(0, (t0 - dt.date.fromisoformat(e["since"])).days)


def key(e, t0, h, cap):
    w = wd(e, t0)
    dl = cap - w
    u = dl < h
    return (0 if u else 1, max(dl, 0) if u else 0, pri[e["stage"]], -w, -e["conf"])


def fleet(c, ds):
    rs = c.execute("select * from fleet order by d").fetchall()
    out = {}
    for d in ds:
        tr = int(db.g("fleet_tr", 0))
        tk = int(db.g("fleet_tk", 0))
        for r in rs:
            if r["d"] <= d:
                tr, tk = r["tr"], r["tk"]
        out[d] = [tr, tk]
    return out


def rounds(k):
    v = float(db.g("truck_kmh"))
    wh = float(db.g("work_h"))
    lh = float(db.g("load_h"))
    return max(1, int(wh // (2 * k / v + lh)))


def build(c):
    ml = db.mill()
    mp = (ml["lat"], ml["lon"])
    ds = days()
    t0 = db.today()
    td = ds[0]
    h = len(ds)
    cp = caps(c, ml, ds)
    fl = fleet(c, ds)
    us = {d: 0.0 for d in ds}
    vu = {d: [0, 0] for d in ds}
    rn = rains(c, ds)
    wc = int(db.g("wait_cap"))
    trc = float(db.g("tractor_t"))
    tkc = float(db.g("truck_t"))
    fd = float(db.g("cut_tph")) * float(db.g("work_h"))
    rj = {(r["farm"], r["d"]) for r in c.execute("select farm, d from props where st = 'no'")}
    dw = {r["farm"] for r in c.execute(
        "select w.farm from wb w join est e on e.farm = w.farm join af f on f.id = w.farm where w.d >= ? group by w.farm, e.tonnes having sum(w.t) >= e.tonnes * 0.95",
        (db.g("season_start"),),
    )}
    es = {r["farm"]: dict(r) for r in c.execute(
        "select e.*, f.village, f.mill, f.lat, f.lon from est e join af f on f.id = e.farm"
    )}
    got = {r["farm"]: r["t"] for r in c.execute("select farm, sum(t) t from wb where d >= ? and d < ? group by farm", (db.g("season_start"), td))}
    rem = {k: max(0.0, e["tonnes"] - got.get(k, 0)) for k, e in es.items()}
    rd = {k: rounds(km((e["lat"], e["lon"]), mp)) if e["lat"] is not None else 1 for k, e in es.items()}
    out = []
    dn = {}
    hd = set()

    def ok(fm, d):
        return d in cp and (es[fm]["village"], d) not in rn and (fm, d) not in rj

    def add(fm, d, t, tr, tk, r, pid=None):
        us[d] += t
        vu[d][0] += tr
        vu[d][1] += tk
        rem[fm] = max(0.0, rem[fm] - t)
        out.append((d, fm, round(t, 1), tr, tk, r, pid))
        hd.add((fm, d))
        dn[fm] = max(dn.get(fm, d), d)

    def haul(fm, d):
        want = min(rem[fm], fd, cp[d] - us[d])
        if want < 0.5:
            return None
        r = rd[fm]
        ftr = fl[d][0] - vu[d][0]
        ftk = fl[d][1] - vu[d][1]
        tr = max(0, min(ftr, math.ceil(want / (r * trc))))
        tk = 0
        if tr * r * trc < want:
            tk = max(0, min(ftk, math.ceil((want - tr * r * trc) / (r * tkc))))
        t = min(want, tr * r * trc + tk * r * tkc)
        if t < 0.5:
            return None
        return t, tr, tk, min(r, math.ceil(t / (tr * trc + tk * tkc) - 1e-9))

    def can(e):
        return e["stage"] in ("Ready", "Over-mature") or e["days"] < h

    def ripe(fm, d):
        return d in cp and ds.index(d) >= es[fm]["days"]

    def put(fm, i, first):
        for d in ds[i:]:
            if rem[fm] < 0.5:
                break
            if not ok(fm, d):
                continue
            x = haul(fm, d)
            if not x:
                if first:
                    return False
                continue
            add(fm, d, *x)
            first = False
        return not first

    for st in ("ok", "wait"):
        for p in c.execute("select * from props where st = ? and d >= ? order by d, id", (st, td)).fetchall():
            fm = p["farm"]
            d = p["d"]
            if fm not in es or (fm, d) in hd or not ok(fm, d):
                continue
            if fm in dw and d != td:
                continue
            if not ripe(fm, d):
                continue
            if p["t"] is None:
                x = haul(fm, d)
                if not x:
                    continue
                add(fm, d, *x, pid=p["id"])
                c.execute("update props set t = ?, tr = ?, tk = ?, rd = ? where id = ?", (round(x[0], 1), x[1], x[2], x[3], p["id"]))
                continue
            t = min(p["t"], rem[fm]) if d != td else p["t"]
            if us[d] + t > cp[d] + 0.01 or vu[d][0] + (p["tr"] or 0) > fl[d][0] or vu[d][1] + (p["tk"] or 0) > fl[d][1]:
                continue
            if t < 0.5:
                continue
            add(fm, d, t, p["tr"] or 0, p["tk"] or 0, p["rd"] or rd[fm], pid=p["id"])
    for fm in sorted(dn, key=lambda x: dn[x]):
        if fm not in dw and rem[fm] >= 0.5:
            put(fm, ds.index(dn[fm]) + 1, False)
    el = [e for e in es.values() if e["farm"] not in dn and e["farm"] not in dw and can(e)]
    el.sort(key=lambda e: key(e, t0, h, wc))
    for e in el:
        for i in range(min(e["days"], h), h):
            if not ok(e["farm"], ds[i]):
                continue
            if put(e["farm"], i, True):
                break
    out.sort(key=lambda x: (x[0], x[1]))
    c.execute("delete from sched")
    c.executemany("insert into sched values (?,?,?,?,?,?,?)", out)
    queue(c, {k: v for k, v in es.items() if k not in dw or k in dn}, out, t0)
    return out


def queue(c, es, sc, t0):
    ml = db.mill()
    h = int(db.g("horizon"))
    lw = int(db.g("long_wait"))
    rs = []
    pos = 0
    ins = set()
    for x in sc:
        d, fm = x[0], x[1]
        if fm in ins:
            continue
        pos += 1
        ins.add(fm)
        rs.append([fm, pos, d, 1])
    rest = [e for e in es.values() if e["farm"] not in ins]
    rest.sort(key=lambda e: (e["rf"], pri[e["stage"]]))
    dy = t0 + dt.timedelta(days=h)
    us = 0.0
    for e in rest:
        pos += 1
        r = dt.date.fromisoformat(e["rf"])
        if r > dy:
            dy = r
            us = 0.0
        if us + e["tonnes"] > ml["tcd"]:
            dy += dt.timedelta(days=1)
            us = 0.0
        us += e["tonnes"]
        rs.append([e["farm"], pos, dy.isoformat(), 0])
    out = []
    for fm, p, d, i in rs:
        e = es[fm]
        w = None
        if e["since"]:
            w = max(0, (dt.date.fromisoformat(d) - dt.date.fromisoformat(e["since"])).days)
        out.append((fm, p, d, i, w, 1 if w is not None and w >= lw else 0))
    c.execute("delete from q")
    c.executemany("insert into q values (?,?,?,?,?,?)", out)


def replan(kind, why, by="system"):
    with db.con() as c:
        bf = {}
        for r in c.execute("select farm, min(d) d from sched group by farm"):
            bf[r["farm"]] = r["d"]
        sc = build(c)
        af = {}
        for x in sc:
            af.setdefault(x[1], x[0])
        fr = {r["id"]: (r["fr"], r["village"]) for r in c.execute("select id, fr, village from af")}
        mv = []
        hit = set()
        ak = {"mill": "mill", "rain": "rain"}.get(kind, "moved")
        for fm in sorted((set(bf) | set(af)) & set(fr)):
            o = bf.get(fm)
            n = af.get(fm)
            if o == n:
                continue
            f, v = fr[fm]
            if o:
                db.alert(c, f, ak, farm=fm, old=o, new=n, village=v)
                hit.add(f)
            db.aud(c, kind, fm, o, n, by, why)
            mv.append({"farm": fm, "from": o, "to": n})
        kp = {x[6] for x in sc if x[6]}
        td = db.today().isoformat()
        for p in c.execute("select id from props where st in ('wait', 'ok') and d >= ?", (td,)).fetchall():
            if p["id"] not in kp:
                c.execute("update props set st = 'moved' where id = ?", (p["id"],))
        pd = int(db.g("propose_days"))
        lim = (db.today() + dt.timedelta(days=pd)).isoformat()
        for d, fm, t, tr, tk, r, pid in sc:
            if pid or d > lim or fm not in fr:
                continue
            np = c.execute("insert into props (farm, d, st, at, t, tr, tk, rd) values (?,?,?,?,?,?,?,?)", (fm, d, "wait", db.ts(), t, tr, tk, r)).lastrowid
            c.execute("update sched set pid = ? where farm = ? and d = ?", (np, fm, d))
            db.alert(c, fr[fm][0], "prop", farm=fm, d=d, t=t, tr=tr, tk=tk, rd=r)
            hit.add(fr[fm][0])
        if kind == "plan":
            db.aud(c, "plan", None, None, None, by, why)
    db.s("plan_ver", db.ts())
    return mv, sorted(hit)


def gday(d):
    ml = db.mill()
    pl = db.rows(
        "select f.id, f.village, s.t, f.lat, f.lon, fr.name fname from sched s join af f on f.id = s.farm join farmers fr on fr.id = f.fr where s.d = ?",
        (d,),
    )
    gs = db.rows("select * from gangs where mill = ? order by id", (ml["id"],))
    left = {g["id"]: g["cap"] for g in gs}
    at = {g["id"]: (g["lat"], g["lon"]) for g in gs}
    home = dict(at)
    jbs = []
    tkm = 0.0
    for p in sorted(pl, key=lambda x: (x["village"], x["id"])):
        lf = p["t"]
        pt = (p["lat"], p["lon"])
        while lf > 0.05:
            op = [g for g in left if left[g] > 0.05]
            if not op:
                break
            g = min(op, key=lambda x: km(at[x], pt))
            tk = min(left[g], lf)
            dk = km(at[g], pt)
            tkm += dk
            jbs.append({"gang": g, "farm": p["id"], "village": p["village"], "fname": p["fname"], "t": round(tk, 1), "km": round(dk, 1), "lat": p["lat"], "lon": p["lon"]})
            left[g] -= tk
            lf -= tk
            at[g] = pt
    r = random.Random(d)
    og = list(home)
    r.shuffle(og)
    rl = {g["id"]: g["cap"] for g in gs}
    rp = dict(home)
    bkm = 0.0
    gi = 0
    for p in sorted(pl, key=lambda x: x["id"]):
        lf = p["t"]
        while lf > 0.05 and gi < len(og):
            g = og[gi]
            tk = min(rl[g], lf)
            bkm += km(rp[g], (p["lat"], p["lon"]))
            rp[g] = (p["lat"], p["lon"])
            rl[g] -= tk
            lf -= tk
            if rl[g] <= 0.05:
                gi += 1
    lt = ml["load_t"]
    sm = ml["slot_min"]
    psl = ml["tcd"] / (24 * 60 / sm)
    sp = float(db.g("truck_kmh"))
    ct = float(db.g("cut_tph"))
    mp = (ml["lat"], ml["lon"])
    lds = []
    ck = {}
    for j in jbs:
        n = max(1, math.ceil(j["t"] / lt))
        for k in range(n):
            t = min(lt, j["t"] - k * lt)
            st = ck.get(j["gang"], 6 * 60)
            rd = st + t / ct * 60
            ck[j["gang"]] = rd
            lds.append({**j, "t": round(t, 1), "rd": rd, "mkm": round(km((j["lat"], j["lon"]), mp), 1)})
    lds.sort(key=lambda l: l["rd"] + l["mkm"] / sp * 60)
    su = {}
    out = []
    for i, l in enumerate(lds):
        el = l["rd"] + l["mkm"] / sp * 60
        s = max(ml["gate_open"], int(el // sm) * sm)
        while su.get(s, 0) + l["t"] > psl + 0.01:
            s += sm
        su[s] = su.get(s, 0) + l["t"]
        out.append({**l, "load": i + 1, "slot": s})
    return gs, jbs, round(tkm, 1), round(bkm, 1), out, psl


def hm(m):
    d = int(m) // (24 * 60)
    m = int(m) % (24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}" + (f" +{d}" if d else "")


def gang_alerts(d):
    gs, jbs, _, _, _, _ = gday(d)
    gm = {g["id"]: g for g in gs}
    with db.con() as c:
        dn = set()
        for j in jbs:
            if j["farm"] in dn:
                continue
            dn.add(j["farm"])
            f = c.execute("select fr from af where id = ?", (j["farm"],)).fetchone()
            g = gm[j["gang"]]
            db.alert(c, f[0], "gang", farm=j["farm"], gang=g["code"], leader=g["leader"], d=d)
