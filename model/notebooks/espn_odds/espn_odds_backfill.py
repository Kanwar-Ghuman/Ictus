"""Pull ESPN pre-fight open/close moneylines for UFC events since 2023 into a parquet."""
import json, sqlite3, sys, time
import requests
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
DB, OUT = sys.argv[1], sys.argv[2]

def get(url, tries=3):
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=20)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            if i == tries - 1:
                print("FAIL", url, e, file=sys.stderr); return None
            time.sleep(1 + i * 2)

conn = sqlite3.connect(DB)
dates = [r[0] for r in conn.execute("select distinct date from events where date >= '2023-01-01' order by date")]
# ESPN scoreboard is UTC: query day and day+1
comps = {}
for d in dates:
    for off in (0, 1):
        day = (date.fromisoformat(d) + timedelta(days=off)).strftime("%Y%m%d")
        sb = get(f"https://site.api.espn.com/apis/site/v2/sports/mma/ufc/scoreboard?dates={day}")
        for ev in (sb or {}).get("events", []):
            for c in ev.get("competitions", []):
                cs = c.get("competitors", [])
                if len(cs) != 2: continue
                ids = {str(x["id"]): x["athlete"]["displayName"] for x in cs if x.get("athlete")}
                comps[c["id"]] = dict(event_id=ev["id"], comp_id=c["id"], our_date=d, espn_date=c.get("date"),
                                      event_name=ev.get("name"), ids=json.dumps(ids))
    print(d, len(comps), flush=True)

def odds(rec):
    o = get(f"https://sports.core.api.espn.com/v2/sports/mma/leagues/ufc/events/{rec['event_id']}/competitions/{rec['comp_id']}/odds")
    rows = []
    for it in (o or {}).get("items", []):
        name = it.get("provider", {}).get("name", "")
        if "live" in name.lower(): continue
        def ml(side, when):
            try: return it[side + "AthleteOdds"][when]["moneyLine"]["decimal"]
            except (KeyError, TypeError): return None
        def who(side):
            ref = ((it.get(side + "AthleteOdds") or {}).get("athlete") or {}).get("$ref", "")
            aid = ref.split("/athletes/")[-1].split("?")[0] if "/athletes/" in ref else None
            return json.loads(rec["ids"]).get(aid)
        rows.append(dict(rec, home=who("home"), away=who("away"), provider=name, provider_id=it.get("provider", {}).get("id"),
                         home_open=ml("home", "open"), away_open=ml("away", "open"),
                         home_close=ml("home", "close"), away_close=ml("away", "close")))
    return rows

with ThreadPoolExecutor(6) as ex:
    out = [r for rows in ex.map(odds, comps.values()) for r in rows]
df = pd.DataFrame(out)
df.to_parquet(OUT)
print("competitions", len(comps), "odds rows", len(df))
print(df.groupby("provider").size())
