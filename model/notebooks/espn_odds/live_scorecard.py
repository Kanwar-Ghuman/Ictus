import glob, sqlite3, numpy as np, pandas as pd
from scipy.special import expit, logit
from octagon.trading.names import same_name
conn = sqlite3.connect("data/ufc.db")
fights = pd.read_sql("select date, fighter1, fighter2, winner from fights where date>='2026-01-01'", conn)
# UFC 335 results (Dec 12) from ESPN, not yet in the DB
ufc335 = {("Roque Conceição","Nilson Rojas"):"f1",("Angela Hill","Shanelle Dyer"):"f1",("Malcolm Wellmaker","John Yannis"):"f2",
("Jacqueline Cavalcanti","Michelle Montague"):"f2",("Quentin Pasley","Junior Tafa"):"f2",("Chris Gutierrez","Cody Haddon"):"f2",
("Kyler Phillips","Ethyn Ewing"):"f2",("Damian Pinas","Christopher Ewert"):"f1",("King Green","Jared Gordon"):"f2",
("Brandon Moreno","Charles Johnson"):"f1",("Alex Pereira","Sergei Pavlovich"):"f1",("Charles Oliveira","Diego Lopes"):"f2"}
rows = []
for f in sorted(glob.glob("reports/card_predictions_*.parquet")):
    d = pd.read_parquet(f)
    for r in d.itertuples():
        y = None
        if (r.f1_name, r.f2_name) in ufc335 and str(r.date)[:10] == "2026-12-12":
            y = 1.0 if ufc335[(r.f1_name, r.f2_name)] == "f1" else 0.0
        else:
            day = fights[fights.date == str(r.date)[:10]]
            for g in day.itertuples():
                if same_name(g.fighter1, r.f1_name) and same_name(g.fighter2, r.f2_name):
                    y = {"fighter1":1.0,"fighter2":0.0}.get(g.winner)
                elif same_name(g.fighter1, r.f2_name) and same_name(g.fighter2, r.f1_name):
                    y = {"fighter1":0.0,"fighter2":1.0}.get(g.winner)
        rows.append(dict(card=f.split("card_predictions_")[1][:-8], date=str(r.date)[:10], f1=r.f1_name, f2=r.f2_name,
                         n1=getattr(r,"f1_ufc_fights",np.nan), n2=getattr(r,"f2_ufc_fights",np.nan), p_skill=getattr(r,"p_skill",np.nan), p_market=getattr(r,"p_market",np.nan), p_shipped=r.p_f1_wins, y=y))
df = pd.DataFrame(rows)
df.to_parquet("reports/live_2026_scored.parquet")
s = df.dropna(subset=["y","p_market","p_skill"])
print("cards", df.card.nunique(), "bouts", len(df), "scored+priced", len(s))
def ll(p, y): p=np.clip(p,1e-6,1-1e-6); return -np.mean(y*np.log(p)+(1-y)*np.log(1-p))
def acc(p,y): return np.mean((p>0.5)==(y==1))
s = s.assign(p_stack=expit(logit(np.clip(s.p_market,1e-6,1-1e-6))+0.29*logit(np.clip(s.p_skill,1e-6,1-1e-6))))
for c in ["p_market","p_skill","p_shipped","p_stack"]:
    print(f"{c:10s} logloss {ll(s[c],s.y):.4f} acc {acc(s[c],s.y):.3f}")
vet = s[(s.n1>0)&(s.n2>0)]
print("veterans n", len(vet))
for c in ["p_market","p_skill","p_stack"]:
    print(f"  {c:10s} logloss {ll(vet[c],vet.y):.4f} acc {acc(vet[c],vet.y):.3f}")
dis = s[(s.p_skill-0.5)*(s.p_market-0.5)<0]
print("disagree n", len(dis), "skill right", acc(dis.p_skill, dis.y).round(3))
