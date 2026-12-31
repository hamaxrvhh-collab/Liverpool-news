import json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor

def load(url, headers):
    r = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(r, timeout=20) as res:
        return json.load(res)

def get(path):
    return load("https://api.football-data.org/v4" + path,
                {"X-Auth-Token": os.environ["FOOTBALL_TOKEN"]})

def table(res):
    return next(x["table"] for x in res["standings"] if x["type"] == "TOTAL")

def fpl():
    return load("https://fantasy.premierleague.com/api/bootstrap-static/",
                {"User-Agent": "Mozilla/5.0"})

# all requests run at the same time
with ThreadPoolExecutor(4) as ex:
    pl = ex.submit(get, "/competitions/PL/standings")
    cl = ex.submit(get, "/competitions/CL/standings")
    matches = ex.submit(get, "/teams/64/matches")
    fantasy = ex.submit(fpl)

data = {"pl": table(pl.result()), "cl": table(cl.result()),
        "matches": matches.result()["matches"]}

try:
    f = fantasy.result()
    lfc = next(t["id"] for t in f["teams"] if t["name"] == "Liverpool")
    squad = [p for p in f["elements"] if p["team"] == lfc]
    data["injuries"] = [{k: p[k] for k in ("web_name", "status", "news", "chance_of_playing_next_round")}
                        for p in squad if p["status"] in ("i", "d", "s")]

    def top(key, players):
        rows = sorted((p for p in players if p[key] > 0), key=lambda p: -p[key])
        return [{"name": p["web_name"], "value": p[key]} for p in rows]

    data["stats"] = {
        "goals": top("goals_scored", squad),
        "assists": top("assists", squad),
        # element_type: 1 = goalkeeper, 2 = defender
        "clean_sheets": top("clean_sheets", [p for p in squad if p["element_type"] in (1, 2)]),
    }
except Exception as e:
    print("fantasy data failed:", e)

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
