import hashlib
import hmac
import os

import httpx

import db


def keys():
    return os.environ.get("RZP_KEY_ID"), os.environ.get("RZP_KEY_SECRET")


def order(fr, mid):
    ki, ks = keys()
    if not ki or not ks:
        return None
    m = db.mill(mid)
    amt = int(round(m["fee"] * 100))
    r = httpx.post(
        "https://api.razorpay.com/v1/orders",
        auth=(ki, ks),
        json={"amount": amt, "currency": "INR", "receipt": f"m{mid}-f{fr}-{db.now().strftime('%Y%m%d%H%M%S')}", "notes": {"fr": fr, "mill": mid}},
        timeout=20,
    )
    r.raise_for_status()
    o = r.json()
    db.run(
        "insert into txn (fr, mill, oid, amt, st, at) values (?,?,?,?,?,?)",
        (fr, mid, o["id"], m["fee"], "created", db.ts()),
    )
    return {"key": ki, "order": o["id"], "amount": amt, "currency": "INR", "name": m["name"]}


def ok_sig(oid, pid, sg):
    _, ks = keys()
    if not ks:
        return False
    x = hmac.new(ks.encode(), f"{oid}|{pid}".encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(x, sg or "")


def ok_hook(body, sg):
    wk = os.environ.get("RZP_WEBHOOK_SECRET")
    if not wk:
        return False
    x = hmac.new(wk.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(x, sg or "")


def grant(oid, pid):
    t = db.one("select * from txn where oid = ?", (oid,))
    if not t:
        return None
    if t["st"] == "paid":
        return t
    with db.con() as c:
        c.execute("update txn set st = 'paid', pid = ? where oid = ?", (pid, oid))
        c.execute(
            "insert or replace into mem values (?,?,?,?,?,?)",
            (t["fr"], t["mill"], "member", t["amt"], db.today().isoformat(), pid),
        )
        m = c.execute("select name from mills where id = ?", (t["mill"],)).fetchone()
        db.alert(c, t["fr"], "mem", mill=m[0])
    return db.one("select * from txn where oid = ?", (oid,))
