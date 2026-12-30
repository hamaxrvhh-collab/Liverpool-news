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
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False)
