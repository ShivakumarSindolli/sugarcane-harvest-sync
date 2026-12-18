import datetime as dt
import json
import math
import random
import sys

import db
import mat


def brx(ag, md, mx):
    b = 8 + (mx - 8) / (1 + math.exp(-(ag - md) / 35))
    if ag > md + 150:
        b -= (ag - md - 150) * 0.02
    return max(b, 7.0)


def brix():
    sd = json.loads((db.rt / "data" / "seed.json").read_text())["syn"]
    rg = random.Random(sd["seed"])
    t = db.today()
    rw = []
    up = []
    for f in db.rows("select * from tfarm order by id"):
        sr = mat.nser(f["id"], t, "tndvi")
        if len(sr) < 8:
            continue
        sm = []
        for i in range(len(sr)):
            w = [x[1] for x in sr[max(0, i - 1):i + 2]]
            sm.append((sr[i][0], sorted(w)[len(w) // 2]))
        pk = max(sm, key=lambda x: x[1])[0]
        md, mx = sd["vars"].get(f["variety"], [300, 22.0])
        pd = pk - dt.timedelta(days=sd["to_peak"] + rg.randint(-sd["pd_noise"], sd["pd_noise"]))
        up.append((pd.isoformat(), f["id"]))
        ds = [d for d, _ in sr if (d - pd).days >= sd["min_age"]]
        if not ds:
            continue
        st = max(1, len(ds) // sd["per_field"])
        for d in ds[::st][:sd["per_field"]]:
            _, sl, _ = mat.nfeat([x for x in sr if x[0] <= d], d)
            b = brx((d - pk).days + sd["to_peak"], md, mx)
            if sl == sl and sl > 0.02:
                b -= sd["rising"]
            b += rg.gauss(0, sd["noise"])
            rw.append((f["id"], d.isoformat(), round(max(b, 6.0), 1), "synthetic"))
    with db.con() as c:
        c.executemany("update tfarm set pdate = ? where id = ?", up)
        c.execute("delete from tbrix where by = 'synthetic'")
        c.executemany("insert into tbrix (farm, d, v, by) values (?,?,?,?)", rw)
    return len(rw), len(up)


if __name__ == "__main__":
    db.init()
    print("synthetic brix rows, training fields:", brix())
