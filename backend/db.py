import datetime as dt
import json
import os
import pathlib
import sqlite3
from zoneinfo import ZoneInfo

hd = pathlib.Path(__file__).resolve().parent
rt = hd.parent
dp = pathlib.Path(os.environ.get("CANE_DB", hd / "cane.db"))

sch = """
create table if not exists cfg (k text primary key, v text);
create table if not exists mills (id integer primary key, name text, lat real, lon real, tcd real, fee real, gate_open integer, slot_min integer, load_t real);
create table if not exists vars (name text primary key);
create table if not exists farmers (id integer primary key, name text, phone text, lang text, village text, demo integer default 0);
create table if not exists farms (id integer primary key, fr integer, name text, village text, survey text, crop text, variety text, ptype text, pdate text, irr text, yld real, mill integer, area real, geo text, lat real, lon real, field text, at text, demo integer default 0);
create view if not exists af as select * from farms where demo = 0;
create table if not exists fields (id text primary key, area real, ndvi real, score real, geo text, lat real, lon real);
create table if not exists ndvi (farm integer, d text, v real, primary key (farm, d));
create table if not exists brix (id integer primary key, farm integer, d text, v real, by text);
create table if not exists tfarm (id integer primary key, field text, variety text, pdate text, village text, geo text);
create table if not exists tndvi (farm integer, d text, v real, primary key (farm, d));
create table if not exists tbrix (id integer primary key, farm integer, d text, v real, by text);
create table if not exists wx (village text, d text, rain real, primary key (village, d));
create table if not exists est (farm integer primary key, d text, stage text, conf real, days integer, rf text, rt text, since text, tonnes real, trend text, mv text);
create table if not exists cap (mill integer, d text, tcd real, primary key (mill, d));
create table if not exists pauses (id integer primary key, kind text, mill integer, vils text, d1 text, d2 text, pct real, why text, on_ integer, at text);
create table if not exists sched (d text, farm integer, t real, tr integer, tk integer, rd integer, pid integer);
create table if not exists q (farm integer primary key, pos integer, exp text, inp integer, wait integer, lng integer);
create table if not exists props (id integer primary key, farm integer, d text, st text, at text, ans text, t real, tr integer, tk integer, rd integer);
create table if not exists fleet (d text primary key, tr integer, tk integer);
create table if not exists gangs (id integer primary key, code text, leader text, phone text, cap real, village text, lat real, lon real, mill integer);
create table if not exists gpos (gang integer, at text, lat real, lon real);
create table if not exists wb (id integer primary key, farm integer, at text, d text, t real);
create table if not exists cpay (id integer primary key, wb integer, farm integer, amt real, due text, paid text);
create table if not exists mem (fr integer, mill integer, st text, fee real, paid text, rcpt text, primary key (fr, mill));
create table if not exists txn (id integer primary key, fr integer, mill integer, oid text, pid text, amt real, st text, at text);
create table if not exists alerts (id integer primary key, fr integer, k text, vals text, at text, seen integer default 0);
create table if not exists griev (id integer primary key, fr integer, farm integer, cat text, txt text, at text, st text, reply text);
create table if not exists audit (id integer primary key, at text, kind text, farm integer, old text, new text, by text, why text);
create index if not exists ix_sched on sched (d);
create index if not exists ix_alerts on alerts (fr, id);
create index if not exists ix_farms on farms (fr);
create index if not exists ix_wb on wb (d);
"""


def con():
    c = sqlite3.connect(dp, timeout=30)
    c.row_factory = sqlite3.Row
    return c


def cols(c, t):
    return [r[1] for r in c.execute(f"pragma table_info({t})")]


def init():
    with con() as c:
        if "sched" in [r[0] for r in c.execute("select name from sqlite_master where type = 'table'")] and "tr" not in cols(c, "sched"):
            c.execute("drop table sched")
        c.executescript(sch)
        for k in ("t real", "tr integer", "tk integer", "rd integer"):
            if k.split()[0] not in cols(c, "props"):
                c.execute(f"alter table props add column {k}")
        if c.execute("select count(*) from cfg").fetchone()[0]:
            sd = json.loads((rt / "data" / "seed.json").read_text())["cfg"]
            for k, v in sd.items():
                c.execute("insert or ignore into cfg values (?, ?)", (k, json.dumps(v)))


def g(k, df=None):
    with con() as c:
        r = c.execute("select v from cfg where k = ?", (k,)).fetchone()
    if not r:
        return df
    v = r[0]
    try:
        return json.loads(v)
    except Exception:
        return v


def s(k, v):
    with con() as c:
        c.execute("insert or replace into cfg values (?, ?)", (k, json.dumps(v)))


def allcfg():
    with con() as c:
        rs = c.execute("select k, v from cfg").fetchall()
    out = {}
    for r in rs:
        try:
            out[r[0]] = json.loads(r[1])
        except Exception:
            out[r[0]] = r[1]
    return out


def tz():
    return ZoneInfo(os.environ.get("CANE_TZ", "Asia/Kolkata"))


def now():
    return dt.datetime.now(tz())


def today():
    x = os.environ.get("CANE_TODAY")
    if x:
        return dt.date.fromisoformat(x)
    return now().date()


def ts():
    return now().isoformat(timespec="seconds")


def rows(sql, a=()):
    with con() as c:
        return [dict(r) for r in c.execute(sql, a).fetchall()]


def one(sql, a=()):
    with con() as c:
        r = c.execute(sql, a).fetchone()
    return dict(r) if r else None


def run(sql, a=()):
    with con() as c:
        cr = c.execute(sql, a)
        return cr.lastrowid


def mill(mid=None):
    if mid is None:
        return one("select * from mills order by id limit 1")
    return one("select * from mills where id = ?", (mid,))


def alert(c, fr, k, **kw):
    c.execute("insert into alerts (fr, k, vals, at) values (?, ?, ?, ?)", (fr, k, json.dumps(kw), ts()))


def aud(c, kind, farm, old, new, by, why):
    c.execute(
        "insert into audit (at, kind, farm, old, new, by, why) values (?, ?, ?, ?, ?, ?, ?)",
        (ts(), kind, farm, old, new, by, why),
    )
