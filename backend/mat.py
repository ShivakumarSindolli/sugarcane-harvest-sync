import datetime as dt
import math

import joblib
import numpy as np
import pandas as pd

import db

mp = db.rt / "models" / ("mat.joblib" if db.dp.stem == "cane" else db.dp.stem + ".joblib")
cls = ["Not ready", "Approaching", "Ready", "Over-mature"]


def lab(b, a):
    ok = float(db.g("brix_ok"))
    md = float(db.g("brix_mid"))
    old = float(db.g("old_age"))
    if b >= ok and a >= old:
        return "Over-mature"
    if b >= ok:
        return "Ready"
    if b >= md:
        return "Approaching"
    return "Not ready"


def rain30(vil, d):
    d0 = (d - dt.timedelta(days=30)).isoformat()
    r = db.one("select sum(rain) s, count(*) n from wx where village = ? and d > ? and d <= ?", (vil, d0, d.isoformat()))
    if not r or not r["n"]:
        return float("nan")
    return r["s"]


def nser(farm, d, tb="ndvi"):
    rs = db.rows(f"select d, v from {tb} where farm = ? and d <= ? order by d", (farm, d.isoformat()))
    return [(dt.date.fromisoformat(r["d"]), r["v"]) for r in rs]


def nfeat(sr, d):
    if not sr:
        return float("nan"), float("nan"), float("nan")
    ls = sr[-4:]
    v = ls[-1][1]
    if len(ls) >= 2:
        x = np.array([(p[0] - ls[0][0]).days for p in ls], dtype=float)
        y = np.array([p[1] for p in ls])
        sl = float(np.polyfit(x, y, 1)[0]) * 30 if x.max() > 0 else float("nan")
    else:
        sl = float("nan")
    pk = max(sr, key=lambda p: p[1])
    return v, sl, (d - pk[0]).days


def trend(sl, n=99):
    if n < int(db.g("min_ndvi", 3)) or sl is None or (isinstance(sl, float) and math.isnan(sl)):
        return "none"
    if sl > 0.02:
        return "rising"
    if sl < -0.02:
        return "falling"
    return "level"


def feats(f, d, tb="ndvi"):
    vs = [r["name"] for r in db.rows("select name from vars order by name")]
    ag = (d - dt.date.fromisoformat(f["pdate"])).days
    sr = nser(f["id"], d, tb)
    nv, sl, pk = nfeat(sr, d)
    x = {"age": ag, "rain": rain30(f["village"], d), "mon": d.month, "ndvi": nv, "slope": sl, "peak": pk}
    for v in vs:
        x["v_" + v] = 1 if f["variety"] == v else 0
    x["n"] = len(sr)
    return x


def xy():
    a = db.rows("select b.farm k, b.d bd, b.v bv, f.* from brix b join af f on f.id = b.farm")
    b = db.rows("select b.farm k, b.d bd, b.v bv, t.* from tbrix b join tfarm t on t.id = b.farm")
    xs, ys, gs, ds = [], [], [], []
    for rs, tb in ((a, "ndvi"), (b, "tndvi")):
        for r in rs:
            d = dt.date.fromisoformat(r["bd"])
            x = feats({**r, "id": r["k"]}, d, tb)
            xs.append(x)
            ys.append(lab(r["bv"], x["age"]))
            gs.append(tb + str(r["k"]))
            ds.append((tb + str(r["k"]), d, r["bv"]))
    if not xs:
        return None, None, None, None
    X = pd.DataFrame(xs).drop(columns=["n"])
    X = X.loc[:, X.notna().any()]
    ok = float(db.g("brix_ok"))
    df = pd.DataFrame(ds, columns=["g", "d", "v"])
    fr = df[df.v >= ok].groupby("g").d.min()
    dtr = pd.Series([max(0, (fr[g] - d).days) if g in fr.index else np.nan for g, d, _ in ds])
    return X, pd.Series(ys), dtr, pd.Series(gs)


def fit(X, y, dtr):
    from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
    clf = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0).fit(X, y)
    m = dtr.notna()
    rg = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, random_state=0).fit(X[m], dtr[m])
    return clf, rg


def test(X, y, gr):
    from sklearn.metrics import f1_score
    from sklearn.model_selection import GroupShuffleSplit
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.ensemble import HistGradientBoostingClassifier
    tr, te = next(GroupShuffleSplit(1, test_size=0.25, random_state=0).split(X, y, gr))
    c1 = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0).fit(X.iloc[tr], y.iloc[tr])
    b1 = DecisionTreeClassifier(max_depth=3, random_state=0).fit(X.iloc[tr][["age"]], y.iloc[tr])
    p1 = c1.predict(X.iloc[te])
    f1 = f1_score(y.iloc[te], p1, average="macro")
    f0 = f1_score(y.iloc[te], b1.predict(X.iloc[te][["age"]]), average="macro")
    return f1, f0, y.iloc[te], p1


def save(clf, rg, cols, f1, f0, n):
    mv = db.ts()
    bd = {"clf": clf, "rg": rg, "cols": list(cols), "mv": mv, "f1": round(f1, 3), "f1_base": round(f0, 3), "n": n}
    db.s("model", {"mv": mv, "f1": bd["f1"], "f1_base": bd["f1_base"], "n": n, "ok": bool(f1 >= f0), "cols": list(cols)})
    if f1 < f0:
        mp.unlink(missing_ok=True)
        return None
    mp.parent.mkdir(exist_ok=True)
    joblib.dump(bd, mp)
    return bd


def train():
    X, y, dtr, gr = xy()
    if X is None or len(X) < 50 or gr.nunique() < 4:
        return None
    f1, f0, _, _ = test(X, y, gr)
    clf, rg = fit(X, y, dtr)
    return save(clf, rg, X.columns, f1, f0, len(X))


def load():
    if not mp.exists():
        return train()
    return joblib.load(mp)


def byage(ag):
    old = float(db.g("old_age"))
    ra = float(db.g("ready_age", 330))
    na = float(db.g("near_age", 300))
    if ag >= old:
        s0 = "Over-mature"
    elif ag >= ra:
        s0 = "Ready"
    elif ag >= na:
        s0 = "Approaching"
    else:
        s0 = "Not ready"
    return s0, 0.5, max(0, ra - ag)


def score():
    bd = load()
    d = db.today()
    fs = db.rows("select * from af")
    if not fs:
        return 0
    old = {r["farm"]: r for r in db.rows("select * from est")}
    xs = [feats(f, d) for f in fs]
    X = pd.DataFrame(xs)
    yh = float(db.g("yield_ha"))
    out = []
    if bd:
        for c in bd["cols"]:
            if c not in X:
                X[c] = np.nan
        X = X[bd["cols"]]
        pr = bd["clf"].predict_proba(X)
        st = list(bd["clf"].classes_[pr.argmax(1)])
        cf = list(pr.max(1))
        dy = list(bd["rg"].predict(X).clip(0))
        mv = [bd["mv"]] * len(fs)
        if "ndvi" in bd["cols"]:
            for i, x in enumerate(xs):
                if x["n"] < int(db.g("min_ndvi", 3)):
                    st[i], cf[i], dy[i] = byage(x["age"])
                    mv[i] = "age"
    else:
        ba = [byage(x["age"]) for x in xs]
        st = [b[0] for b in ba]
        cf = [b[1] for b in ba]
        dy = [b[2] for b in ba]
        mv = ["age"] * len(fs)
    old_a = float(db.g("old_age"))
    for i, f in enumerate(fs):
        s0 = str(st[i])
        rdy = s0 in ("Ready", "Over-mature")
        d1 = 0 if rdy else max(1, int(round(dy[i])))
        ag = xs[i]["age"]
        d2 = max(7, int(old_a - ag)) if rdy else 60
        rf = d + dt.timedelta(days=d1)
        o = old.get(f["id"])
        since = None
        if rdy:
            since = o["since"] if o and o["since"] else d.isoformat()
        tn = f["yld"] or round((f["area"] or 0) * yh, 1)
        out.append((f["id"], d.isoformat(), s0, round(float(cf[i]), 2), d1, rf.isoformat(), (rf + dt.timedelta(days=d2)).isoformat(), since, tn, trend(xs[i]["slope"], xs[i]["n"]), mv[i]))
    with db.con() as c:
        c.executemany("insert or replace into est values (?,?,?,?,?,?,?,?,?,?,?)", out)
        for r in out:
            o = old.get(r[0])
            if r[2] in ("Ready", "Over-mature") and (not o or o["stage"] not in ("Ready", "Over-mature")):
                fr = c.execute("select fr from af where id = ?", (r[0],)).fetchone()
                if fr and o:
                    db.alert(c, fr[0], "ready", farm=r[0])
    return len(out)


def score_one(fid):
    f = db.one("select * from af where id = ?", (fid,))
    if not f:
        return
    bd = load()
    d = db.today()
    x = feats(f, d)
    X = pd.DataFrame([x])
    yh = float(db.g("yield_ha"))
    if bd:
        for c in bd["cols"]:
            if c not in X:
                X[c] = np.nan
        X = X[bd["cols"]]
        pr = bd["clf"].predict_proba(X)[0]
        s0 = str(bd["clf"].classes_[pr.argmax()])
        cf = float(pr.max())
        dy = float(bd["rg"].predict(X)[0])
        mv = bd["mv"]
        if "ndvi" in bd["cols"] and x["n"] < int(db.g("min_ndvi", 3)):
            s0, cf, dy = byage(x["age"])
            mv = "age"
    else:
        s0, cf, dy = byage(x["age"])
        mv = "age"
    rdy = s0 in ("Ready", "Over-mature")
    d1 = 0 if rdy else max(1, int(round(dy)))
    d2 = max(7, int(float(db.g("old_age")) - x["age"])) if rdy else 60
    rf = d + dt.timedelta(days=d1)
    tn = f["yld"] or round((f["area"] or 0) * yh, 1)
    db.run(
        "insert or replace into est values (?,?,?,?,?,?,?,?,?,?,?)",
        (fid, d.isoformat(), s0, round(cf, 2), d1, rf.isoformat(), (rf + dt.timedelta(days=d2)).isoformat(), d.isoformat() if rdy else None, tn, trend(x["slope"], x["n"]), mv),
    )
