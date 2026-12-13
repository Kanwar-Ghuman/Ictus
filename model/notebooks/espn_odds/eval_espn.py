import sys, numpy as np, pandas as pd
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from octagon.trading.names import same_name
S = sys.argv[1]
od = pd.read_parquet(f"{S}/espn_odds.parquet")
# provider preference: first non-live pre-fight provider per comp (lowest provider_id priority list)
od = od.dropna(subset=["home_close","away_close","home","away"])
od["pref"] = od.provider.map(lambda n: 0 if "ESPN BET" in n else (1 if "DraftKings" in n else 2))
od = od.sort_values(["comp_id","pref"]).drop_duplicates("comp_id")
print("providers", od.provider.value_counts().to_dict())
def attach(pred):
    pred = pred.copy(); pred["date"] = pd.to_datetime(pred["date"]).dt.strftime("%Y-%m-%d")
    by_date = {d: g for d, g in od.groupby("our_date")}
    cols = {k: [] for k in ["c1","c2","o1","o2"]}
    for r in pred.itertuples():
        hit = None
        for g in [by_date.get(r.date)]:
            if g is None: continue
            for o in g.itertuples():
                if same_name(o.home, r.f1_name) and same_name(o.away, r.f2_name): hit=(o.home_close,o.away_close,o.home_open,o.away_open)
                elif same_name(o.away, r.f1_name) and same_name(o.home, r.f2_name): hit=(o.away_close,o.home_close,o.away_open,o.home_open)
                if hit: break
        for k, v in zip(["c1","c2","o1","o2"], hit or (np.nan,)*4): cols[k].append(v)
    for k, v in cols.items(): pred["espn_"+k] = v
    q1, q2 = 1/pred.espn_c1, 1/pred.espn_c2; pred["pm_close"] = q1/(q1+q2)
    q1, q2 = 1/pred.espn_o1, 1/pred.espn_o2; pred["pm_open"] = q1/(q1+q2)
    return pred
valid = attach(pd.read_parquet("reports/predictions_valid.parquet"))
test = attach(pd.read_parquet("reports/predictions_test.parquet"))
valid.to_parquet(f"{S}/valid_espn.parquet"); test.to_parquet(f"{S}/test_espn.parquet")
print("valid matched", valid.pm_close.notna().sum(), "/", len(valid), " test matched", test.pm_close.notna().sum(), "/", len(test))
v = valid.dropna(subset=["pm_close","p_market"])
print("2023 overlap: corr betmma vs espn close", np.corrcoef(v.p_market, v.pm_close)[0,1].round(4), "n", len(v))
L = lambda p: logit(np.clip(np.asarray(p, float), 1e-6, 1-1e-6))
def ll(p, y): p=np.clip(p,1e-6,1-1e-6); return float(-np.mean(y*np.log(p)+(1-y)*np.log(1-p)))
def acc(p, y): return float(np.mean((np.asarray(p)>0.5)==(np.asarray(y)==1)))
t = test.dropna(subset=["pm_close","pm_open"]).copy(); t = t[t.label.isin([0,1])]
y = t.label.values
print("\nTEST 2024+ priced n", len(t))
for name, p in {"market_close": t.pm_close, "market_open": t.pm_open, "skill_blend": t.p_blend,
                "stack_1_0.29": expit(L(t.pm_close)+0.29*L(t.p_blend))}.items():
    ok = np.isfinite(p)
    print(f"  {name:14s} ll {ll(p[ok], y[ok]):.4f} acc {acc(p[ok], y[ok]):.3f} n {ok.sum()}")
# event-block bootstrap of stack - market
rng = np.random.default_rng(0); ev = t.date.values; uniq = np.unique(ev)
d = (lambda p,q: -(y*np.log(p)+(1-y)*np.log(1-p)) + (y*np.log(q)+(1-y)*np.log(1-q)))(
    np.clip(expit(L(t.pm_close)+0.29*L(t.p_blend)),1e-6,1-1e-6), np.clip(t.pm_close.values,1e-6,1-1e-6))
idx = {u: np.flatnonzero(ev==u) for u in uniq}
bs = [np.mean(np.concatenate([d[idx[u]] for u in rng.choice(uniq, len(uniq))])) for _ in range(2000)]
print(f"  stack minus market ll {d.mean():+.4f}  95% CI [{np.percentile(bs,2.5):+.4f}, {np.percentile(bs,97.5):+.4f}] (negative = stack better)")
# refit stack on 2024, test on 2025+
for split in ["2025-01-01"]:
    tr, te = t[t.date < split], t[t.date >= split]
    for feats, nm in [((lambda x: np.column_stack([L(x.pm_close), L(x.p_blend)])), "a,b"),
                      ((lambda x: np.column_stack([L(x.pm_close), L(x.p_blend), L(x.pm_close)-L(x.pm_open)])), "a,b,move")]:
        m = LogisticRegression(fit_intercept=False, C=1e6).fit(feats(tr), tr.label)
        p = m.predict_proba(feats(te))[:,1]
        print(f"  refit on <{split} ({nm}) coef {np.round(m.coef_[0],3)} -> test ll {ll(p, te.label.values):.4f} vs market {ll(te.pm_close.values, te.label.values):.4f} n {len(te)}")
# all priced 2022+ fit of a,b (pool valid betmma + test espn)
vv = valid.dropna(subset=["p_market"]); vv = vv[vv.label.isin([0,1])]
X = np.vstack([np.column_stack([L(vv.p_market), L(vv.p_blend)]), np.column_stack([L(t.pm_close), L(t.p_blend)])])
Y = np.concatenate([vv.label, t.label])
m = LogisticRegression(fit_intercept=False, C=1e6).fit(X, Y); print("  pooled 2022+ a,b:", np.round(m.coef_[0],3))
# favourite-longshot: bucket market close
t["bucket"] = pd.cut(t.pm_close.where(t.pm_close>=0.5, 1-t.pm_close), [0.5,0.6,0.7,0.8,0.9,1.0])
t["fav_won"] = np.where(t.pm_close>=0.5, t.label, 1-t.label); t["fav_p"] = np.maximum(t.pm_close, 1-t.pm_close)
print(t.groupby("bucket", observed=True).agg(n=("fav_won","size"), implied=("fav_p","mean"), won=("fav_won","mean")).round(3))
# line movement: did moves toward a fighter carry info beyond close?
mv = t.dropna(subset=["pm_open"]); mv = mv.assign(move=mv.pm_close-mv.pm_open)
big = mv[mv.move.abs()>=0.05]
print("  big moves (>=5pts) n", len(big), " mover won", acc(np.where(big.move>0, 0.9, 0.1), big.label), " close implied for mover", float(np.mean(np.where(big.move>0, big.pm_close, 1-big.pm_close))).__round__(3))
