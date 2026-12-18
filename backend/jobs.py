import asyncio
import datetime as dt
import os

import httpx

import db
import mat
import plan
import sat

subs = set()


async def bc(m):
    for w in list(subs):
        try:
            await w.send_json(m)
        except Exception:
            subs.discard(w)


def vils():
    return db.rows("select village v, avg(lat) lat, avg(lon) lon from af group by village")


def wx():
    n = 0
    with httpx.Client(timeout=20) as h:
        for v in vils():
            r = h.get("https://api.open-meteo.com/v1/forecast", params={
                "latitude": round(v["lat"], 4), "longitude": round(v["lon"], 4),
                "daily": "precipitation_sum", "past_days": 31, "forecast_days": 3, "timezone": "Asia/Kolkata",
            })
            r.raise_for_status()
            dd = r.json()["daily"]
            with db.con() as c:
                c.executemany("insert or replace into wx values (?,?,?)", [
                    (v["v"], d, p or 0) for d, p in zip(dd["time"], dd["precipitation_sum"])
                ])
            n += 1
    db.s("wx_at", db.ts())
    return n


def rain_hint():
    t = db.today()
    mm = float(db.g("rain_mm", 10))
    rs = db.rows(
        "select village, d, rain from wx where d >= ? and d <= ? and rain >= ? order by d",
        (t.isoformat(), (t + dt.timedelta(days=2)).isoformat(), mm),
    )
    return rs


def nightly():
    mat.score()
    mv, hit = plan.replan("plan", "Nightly plan from the maturity model and fair queue")
    tm = (db.today() + dt.timedelta(days=1)).isoformat()
    plan.gang_alerts(tm)
    db.s("night_at", db.today().isoformat())
    return mv


async def loop():
    hr = None
    while True:
        try:
            n = db.now()
            if os.environ.get("CANE_WX", "1") == "1" and hr != n.hour:
                hr = n.hour
                try:
                    await asyncio.to_thread(wx)
                except Exception as e:
                    db.s("wx_err", str(e)[:200])
            if os.environ.get("EE_PROJECT"):
                la = db.g("ndvi_at")
                if not la or (n - dt.datetime.fromisoformat(la)).days >= 5:
                    try:
                        await asyncio.to_thread(sat.ndvi)
                    except Exception as e:
                        db.s("ndvi_err", str(e)[:200])
            if db.g("night_at") != db.today().isoformat() and n.hour >= int(db.g("night_hour")):
                await asyncio.to_thread(nightly)
                await bc({"t": "plan"})
                await bc({"t": "alert"})
        except Exception as e:
            db.s("job_err", str(e)[:200])
        await asyncio.sleep(60)
