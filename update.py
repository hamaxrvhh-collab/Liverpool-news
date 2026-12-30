import json, os, urllib.request
def get(path):
    r = urllib.request.Request("https://api.football-data.org/v4" + path,
        headers={"X-Auth-Token": os.environ["FOOTBALL_TOKEN"]})
    return json.load(urllib.request.urlopen(r, timeout=30))
def table(code):
    s = get(f"/competitions/{code}/standings")["standings"]
    return next(x["table"] for x in s if x["type"] == "TOTAL")
data = {"pl": table("PL"), "cl": table("CL"),
        "matches": get("/teams/64/matches")["matches"]}
try:
    r = urllib.request.Request("https://fantasy.premierleague.com/api/bootstrap-static/",
        headers={"User-Agent": "Mozilla/5.0"})
    f = json.load(urllib.request.urlopen(r, timeout=30))
    lfc = next(t["id"] for t in f["teams"] if t["name"] == "Liverpool")
    data["injuries"] = [{k: p[k] for k in ("web_name", "status", "news", "chance_of_playing_next_round")}
        for p in f["elements"]
        if p["team"] == lfc and p["status"] in ("i", "d", "s")]
except Exception as e:
    print("injuries failed:", e)
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
