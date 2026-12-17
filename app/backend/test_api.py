import os
import pathlib
import tempfile

os.environ["CANE_DB"] = str(pathlib.Path(tempfile.mkdtemp()) / "test.db")

from fastapi.testclient import TestClient

import main

cl = TestClient(main.app)
cl.__enter__()


def test_plots():
    gj = cl.get("/plots").json()
    assert len(gj["features"]) == 1000
    p = gj["features"][0]["properties"]
    assert p["maturity"] in main.m.CLASSES and "brix_estimate" in p and len(p["ready_window"]) == 2
    x = cl.get(f"/plots/{p['plot_id']}").json()
    assert x["plot_id"] == p["plot_id"]
    assert cl.get("/plots/nope").status_code == 404


def test_schedule_fills_capacity():
    s = cl.get("/schedule").json()
    assert len(s["days"]) == 15
    assert all(d["tonnes"] <= d["capacity_tcd"] for d in s["days"])
    assert s["days"][0]["capacity_used_pct"] > 80


def test_proposal_flow():
    pid = cl.get("/schedule").json()["days"][3]["plots"][0]["plot_id"]
    b = cl.get("/stats").json()
    r = cl.post(f"/proposals/{pid}").json()
    assert r["status"] == "waiting"
    assert cl.get("/stats").json()["waiting"] == b["waiting"] + 1
    assert cl.post(f"/proposals/{r['id']}/respond", json={"accept": True}).json()["status"] == "accepted"
    fid = cl.get(f"/plots/{pid}").json()["farmer_id"]
    ks = [a["kind"] for a in cl.get(f"/alerts?farmer={fid}").json()]
    assert "accepted" in ks and "proposal" in ks


def test_farmer_demo():
    f = cl.get("/farmers/demo").json()
    assert f["plots"] and f["proposals"]
    assert len(cl.get("/farmers").json()) == 1000


def test_scan():
    pid = cl.get("/plots").json()["features"][0]["properties"]["plot_id"]
    r = cl.post("/scan", files={"photo": ("cane.jpg", b"fakejpeg", "image/jpeg")}, data={"plot_id": pid})
    assert r.status_code == 200 and r.json()["satellite_stage"]["maturity"]


def test_breakdown_replans():
    r = cl.post("/breakdown", json={}).json()
    assert r["moved"] > 0
    s = cl.get("/schedule").json()
    assert s["days"][0]["tonnes"] == 0
    fid = cl.get(f"/plots/{r['changes'][0]['plot_id']}").json()["farmer_id"]
    assert any(a["kind"] == "moved" for a in cl.get(f"/alerts?farmer={fid}").json())


def test_website_served():
    r = cl.get("/")
    assert r.status_code == 200 and "Cane harvest desk" in r.text


def test_fields_include_registered_plots():
    gj = cl.get("/fields").json()
    ps = [f["properties"] for f in gj["features"]]
    assert len(ps) > 1000
    assert all({"field_id", "area_ha", "ndvi_mean", "cane_score"} <= p.keys() for p in ps)
    rg = {p["plot_id"]: p["field_id"] for p in ps if p["plot_id"]}
    assert len(rg) == 1000
    sh = {f["properties"]["field_id"]: f["geometry"] for f in gj["features"]}
    for f in cl.get("/plots").json()["features"][:50]:
        assert f["geometry"] == sh[f["properties"]["field_id"]]
    rs = sum(p["cane_score"] for p in ps if p["plot_id"]) / len(rg)
    als = sum(p["cane_score"] for p in ps) / len(ps)
    assert rs > als


def test_impact_compares_status_quo_and_plan():
    r = cl.get("/impact").json()
    sq, ours = r["status_quo"]["kpis"], r["optimized"]["kpis"]
    assert len(r["status_quo"]["days"]) == len(r["optimized"]["days"]) == r["horizon_days"]
    assert ours["idle_capacity_t"] < sq["idle_capacity_t"]
    assert ours["overnight_queue_t"] < sq["overnight_queue_t"]
    assert ours["immature_cut_t"] == 0 and ours["sugar_loss_t"] <= sq["sugar_loss_t"]
    assert r["assumptions"]["recovery_loss_pct_points_per_week_after_ready"] > 0


def test_fair_queue_positions():
    q = cl.get("/queue").json()
    ps = [r["position"] for r in q["queue"]]
    assert sorted(ps) == list(range(1, 1001))
    f = q["fairness"]
    assert 0 <= f["gini"] < 1 and f["max_wait_days"] >= f["avg_wait_days"]
    fm = cl.get("/farmers/demo").json()
    assert fm["queue"]["position"] >= 1 and fm["queue"]["expected_date"]
    rw = cl.get("/farmers").json()[0]
    assert {"queue_position", "expected_date", "payment_status", "payment_overdue"} <= rw.keys()


def test_gangs_and_gate_slots():
    d = cl.get("/schedule").json()["days"][1]["date"]
    g = cl.get(f"/gangs?date={d}").json()
    assert g["gangs_working"] > 0 and g["km_total"] < g["km_unplanned_baseline"]
    sh = g["sheets"][0]
    assert sh["sms"]["en"].startswith("Gang") and "ಟನ್" in sh["sms"]["kn"]
    s = cl.get(f"/gate-slots?date={d}").json()
    assert all(x["tonnes"] <= s["slot_capacity_t"] + 0.1 for x in s["slots"])
    assert s["without_slots"]["peak_tractors_waiting"] > s["with_slots"]["max_loads_per_slot"]
    assert cl.get("/gangs?date=2030-01-01").status_code == 400


def test_rain_pauses_village():
    v = cl.get("/rain").json()["villages"][0]
    r = cl.post("/rain", json={"villages": [v], "days": 2}).json()
    assert r["moved"] > 0
    t0 = cl.get("/schedule").json()["days"][0]
    assert all(p["village"] != v for p in t0["plots"])
    fid = cl.get(f"/plots/{r['changes'][0]['plot_id']}").json()["farmer_id"]
    assert any(a["kind"] == "rain" for a in cl.get(f"/alerts?farmer={fid}").json())
    assert any(a["kind"] == "rain" for a in cl.get("/audit").json())
    assert cl.post("/rain", json={"villages": ["Atlantis"]}).status_code == 404


def test_grievance_and_regulator():
    r = cl.post("/grievances", json={"farmer_id": "F001", "category": "delay", "text": "Cane ready 6 weeks"})
    assert r.status_code == 200
    assert cl.post("/grievances", json={"farmer_id": "nobody"}).status_code == 404
    reg = cl.get("/regulator").json()
    assert any(g["id"] == r.json()["id"] for g in reg["grievances"])
    assert 0 <= reg["on_time_pct"] <= 100 and reg["longest_waits"]
    assert len(reg["mills"]["balanced"]) == 3 and reg["audit"]
    nr = max(m["utilisation_pct"] for m in reg["mills"]["nearest"]) - min(m["utilisation_pct"] for m in reg["mills"]["nearest"])
    bl = max(m["utilisation_pct"] for m in reg["mills"]["balanced"]) - min(m["utilisation_pct"] for m in reg["mills"]["balanced"])
    assert bl < nr


def test_reject_replans_and_audits():
    pid = cl.get("/schedule").json()["days"][5]["plots"][0]["plot_id"]
    pr = cl.post(f"/proposals/{pid}").json()
    r = cl.post(f"/proposals/{pr['id']}/respond", json={"accept": False}).json()
    assert r["status"] == "rejected"
    assert cl.get(f"/plots/{pr['plot_id']}").json()["suggested_slot"] != pr["slot"]
    assert any(a["kind"] == "replanned" and a["plot_id"] == pr["plot_id"] for a in cl.get("/audit").json())


def test_payments():
    p = cl.get("/payments").json()
    assert p["counts"].get("paid", 0) > 0 and p["overdue"] > 0
    assert all(d["days_since_cut"] > p["due_days"] for d in p["deliveries"] if d["overdue"])
    f = cl.get("/farmers/demo").json()
    assert f["payments"] and all(x["amount_rs"] > 0 for x in f["payments"])
