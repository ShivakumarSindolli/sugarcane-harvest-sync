import os
import pathlib
import tempfile

os.environ["CANE_DB"] = str(pathlib.Path(tempfile.mkdtemp()) / "t.db")
os.environ["CANE_JOBS"] = "0"
os.environ["CANE_DEMO"] = "0"

from fastapi.testclient import TestClient

import db
import main

cl = TestClient(main.app)
cl.__enter__()


def sq(x, y):
    return {"type": "Polygon", "coordinates": [[[x, y], [x + 0.001, y], [x + 0.001, y + 0.001], [x, y + 0.001], [x, y]]]}


for i in range(100):
    cl.post("/api/farms", json={"name": f"tota {i}", "village": ["Konnur", "Gokak"][i % 2], "variety": "Co 86032", "pdate": "2025-12-01", "geo": sq(74.80 + i % 10 * 0.003, 16.10 + i // 10 * 0.003)})
cl.put("/api/fleet", json={"tr": 150, "tk": 60})
for i in range(4):
    cl.post("/api/gangs", json={"code": f"T-{i}", "leader": f"lead {i}", "cap": 30, "village": "Konnur", "lat": 16.11 + i * 0.01, "lon": 74.81})


def test_me():
    r = cl.get("/api/me").json()
    assert r["fr"] and r["demo"] == 0


def test_sample_farms_ignored():
    import plan
    fr = cl.get("/api/me").json()["fr"]
    fid = db.run("insert into farms (fr, name, village, pdate, area, lat, lon, demo) values (?,?,?,?,?,?,?,1)", (fr, "sample", "Konnur", "2025-01-01", 5, 16.1, 74.8))
    db.run("insert into est (farm, d, stage, conf, days, tonnes) values (?,?,?,?,?,?)", (fid, db.today().isoformat(), "Ready", 1, 0, 500))
    plan.replan("plan", "test", "test")
    assert not db.one("select farm from sched where farm = ?", (fid,))
    assert all(f["properties"]["id"] != fid for f in cl.get("/api/farms").json()["features"])
    assert db.one("select id from farms where id = ?", (fid,))


def test_plan_under_cap():
    p = cl.get("/api/plan").json()
    assert len(p["days"]) == db.g("horizon")
    assert all(d["t"] <= d["cap"] + 0.01 for d in p["days"])
    assert p["days"][1]["pct"] > 50


def test_farmer_view():
    fr = cl.get("/api/me").json()["fr"]
    f = cl.get(f"/api/farmer/{fr}").json()
    assert f["farms"] and f["mem"][0]["st"] == "member"
    assert any(x["prop"] for x in f["farms"])


def test_answer_reject_replans():
    fr = cl.get("/api/me").json()["fr"]
    p = [x["prop"] for x in cl.get(f"/api/farmer/{fr}").json()["farms"] if x["prop"]][0]
    r = cl.post(f"/api/props/{p['id']}/ans", json={"ok": False}).json()
    assert r["st"] == "no"
    ks = [a["k"] for a in cl.get(f"/api/alerts?fr={fr}").json()]
    assert "no" in ks
    s = db.one("select d from sched where farm = ?", (p["farm"],))
    assert not s or s["d"] != p["d"]


def test_mill_pause():
    r = cl.post("/api/pause", json={"kind": "mill", "pct": 0, "why": "repairs"}).json()
    assert r["moved"] > 0
    assert cl.get("/api/plan").json()["days"][0]["t"] == 0
    pid = cl.get("/api/desk").json()["pauses"][0]["id"]
    cl.post(f"/api/pause/{pid}/end")
    d0 = cl.get("/api/plan").json()["days"][0]
    assert d0["cap"] == db.mill()["tcd"]
    assert not db.one("select 1 from props where st = 'wait' and d = ? and id not in (select pid from sched where pid is not null)", (db.today().isoformat(),))


def test_rain_pause():
    v = cl.get("/api/desk").json()["vils"][0]
    cl.post("/api/pause", json={"kind": "rain", "vils": [v], "d1": db.today().isoformat()})
    d0 = cl.get("/api/plan").json()["days"][0]
    assert all(f["village"] != v for f in d0["farms"])


def test_register_farm():
    g = {"type": "Polygon", "coordinates": [[[74.80, 16.10], [74.801, 16.10], [74.801, 16.101], [74.80, 16.101], [74.80, 16.10]]]}
    r = cl.post("/api/farms", json={"name": "Test tota", "village": "Konnur", "variety": "Co 86032", "pdate": "2026-01-10", "geo": g}).json()
    assert r["id"] and 0.5 < r["area"] < 2 and r["stage"]


def test_weighbridge_and_pay():
    d = cl.get("/api/desk").json()
    f = d["farms"][0]
    cl.post("/api/wb", json={"farm": f["farm"], "t": 12.5})
    d2 = cl.get("/api/desk").json()
    assert d2["arrived"] >= 12.5
    c = db.one("select id from cpay order by id desc")
    assert cl.post(f"/api/cpay/{c['id']}/paid").status_code == 200


def test_gangs_and_gate():
    g = cl.get("/api/gangs").json()
    assert g["working"] > 0 and g["km"] <= g["km_base"]
    s = cl.get("/api/gate").json()
    assert all(x["t"] <= s["slot_t"] + 0.1 for x in s["slots"])


def test_griev_and_comm():
    r = cl.post("/api/griev", json={"cat": "payment", "txt": "late"}).json()
    cl.post(f"/api/griev/{r['id']}/reply", json={"txt": "checking", "st": "answered"})
    c = cl.get("/api/comm").json()
    assert c["griev"][0]["reply"] == "checking" and c["audit"]


def test_pay_off():
    m = cl.get("/api/mills").json()
    assert m["mills"][0]["mem"]["st"] == "member"
    assert cl.post("/api/pay/order", json={"mill": 1}).status_code == 409


def test_cfg():
    cl.put("/api/cfg", json={"wait_cap": 55})
    assert cl.get("/api/cfg").json()["cfg"]["wait_cap"] == 55


def test_fields_bbox():
    r = cl.get("/api/fields?b=16.0,74.7,16.3,75.2&reg=0").json()
    assert r["features"] and all(not f["properties"]["farm"] for f in r["features"])


def test_web():
    assert cl.get("/").status_code == 200


def test_alert_seen_one():
    fr = cl.get("/api/me").json()["fr"]
    a = cl.get(f"/api/alerts?fr={fr}").json()[0]
    cl.post(f"/api/alerts/{a['id']}/seen")
    b = [x for x in cl.get(f"/api/alerts?fr={fr}").json() if x["id"] == a["id"]][0]
    assert b["seen"] == 1


def test_no_cut_before_ready():
    with db.con() as c:
        r = c.execute("select e.farm from est e join sched s on s.farm = e.farm where s.d = ? limit 1", (db.today().isoformat(),)).fetchone()
        c.execute("update est set stage = 'Approaching', days = 5 where farm = ?", (r[0],))
        c.execute("insert into props (farm, d, st, at) values (?,?,?,?)", (r[0], db.today().isoformat(), "ok", db.ts()))
    import plan
    plan.replan("plan", "test", "test")
    s = db.one("select d from sched where farm = ?", (r[0],))
    import datetime as dt
    assert s is None or s["d"] >= (db.today() + dt.timedelta(days=5)).isoformat()


def test_weighbridge_limits():
    d = cl.get("/api/desk").json()
    f = d["farms"][0]["farm"]
    assert cl.post("/api/wb", json={"farm": f, "t": 10000}).status_code == 400
    assert cl.post("/api/crush", json={"t": 10 ** 6}).status_code == 400


def test_delivered_farm_not_replanned():
    import plan
    td = db.today().isoformat()
    r = db.one("select s.farm, e.tonnes from sched s join est e on e.farm = s.farm where s.d > ? limit 1", (td,))
    db.run("insert into wb (farm, at, d, t) values (?,?,?,?)", (r["farm"], db.ts(), td, r["tonnes"]))
    plan.replan("plan", "test", "test")
    assert all(x["d"] <= td for x in db.rows("select d from sched where farm = ?", (r["farm"],)))


def test_proposal_tonnes_from_vehicles():
    p = [d for d in cl.get("/api/plan").json()["days"] if any(x["st"] in ("wait", "ok") for x in d["farms"])][0]
    f = [x for x in p["farms"] if x["st"] in ("wait", "ok")][0]
    c = cl.get("/api/cfg").json()["cfg"]
    assert abs(f["t"] - min(f["pt"], f["tr"] * f["rd"] * c["tractor_t"] + f["tk"] * f["rd"] * c["truck_t"])) < 0.2
    assert p["t"] == round(p["arr"] + p["ok"] + p["wait"], 1)


def test_big_farm_split_over_days():
    rs = db.rows("select farm, count(*) n, max(t) mx from sched group by farm having n > 1")
    fd = db.g("cut_tph") * db.g("work_h")
    assert rs and all(r["mx"] <= fd + 0.1 for r in rs)
    ds = [r["d"] for r in db.rows("select d from sched where farm = ? order by d", (rs[0]["farm"],))]
    assert len(ds) == len(set(ds))


def test_fleet_limits_and_reject_frees():
    import plan
    cl.put("/api/fleet", json={"tr": 3, "tk": 1})
    td = db.today().isoformat()
    u = db.one("select sum(tr) tr, sum(tk) tk from sched where d = ? and pid in (select id from props where st = 'wait')", (td,))
    f = cl.get("/api/fleet").json()
    assert f["used_tr"] <= 3 or u["tr"] is None
    cl.put("/api/fleet", json={"tr": 150, "tk": 60})
    p = db.one("select p.* from props p join sched s on s.pid = p.id where p.st = 'wait' and p.d = ? limit 1", (td,))
    b = cl.get("/api/fleet").json()
    cl.post(f"/api/props/{p['id']}/ans", json={"ok": False})
    a = cl.get("/api/fleet").json()
    assert not db.one("select 1 from sched where farm = ? and d = ?", (p["farm"], td))
    assert db.one("select 1 from sched where farm = ? and d > ?", (p["farm"], td))
    assert a["t"] >= b["t"] - p["t"] - 0.1


def test_manual_proposal_with_vehicles():
    fid = db.one("select farm from sched order by d desc limit 1")["farm"]
    d = db.one("select max(d) d from sched")["d"]
    x = cl.get(f"/api/props/{fid}/calc?d={d}&tr=1&tk=1").json()
    assert x["t"] == round(min(x["rd"] * (x["trc"] + x["tkc"]), x["fd"], x["rem"]), 1)
    r = cl.post(f"/api/props/{fid}", json={"d": d, "tr": 1, "tk": 1})
    assert r.status_code == 200
    p = db.one("select * from props where id = ?", (r.json()["id"],))
    assert p["t"] == x["t"] and p["tr"] == 1 and p["tk"] == 1
    assert cl.post(f"/api/props/{fid}", json={"d": d, "tr": 999}).status_code == 400
