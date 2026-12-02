import json, os, random, sys, urllib.request
from datetime import date, timedelta

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"})
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [[(d["date"], d["contributionCount"], LEVELS[d["contributionLevel"]]) for d in w["contributionDays"]] for w in cal["weeks"]]

def demo():
    random.seed(3)
    start = date.today() - timedelta(days=364 + date.today().isoweekday() % 7)
    weeks = []
    for w in range(53):
        wk = []
        for d in range(7):
            day = start + timedelta(days=w * 7 + d)
            if day > date.today(): break
            c = random.choice([0] * 8 + [1, 2, 3, 5, 8]) if w > 40 else random.choice([0] * 20 + [1, 2])
            lv = 0 if c == 0 else 1 if c < 2 else 2 if c < 4 else 3 if c < 6 else 4
            wk.append((day.isoformat(), c, lv))
        weeks.append(wk)
    return weeks

def render(weeks):
    CELL, GAP, PAD = 14, 4, 6
    W = PAD * 2 + len(weeks) * (CELL + GAP) - GAP
    H = PAD * 2 + 7 * (CELL + GAP) - GAP
    ink = "#FFFFFF"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'''<style>
.c{{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .35s cubic-bezier(.3,1.8,.5,1) forwards}}
@keyframes pop{{from{{opacity:0;transform:scale(0) rotate(-25deg)}}to{{opacity:1;transform:none}}}}
.hot{{animation:pop .35s cubic-bezier(.3,1.8,.5,1) forwards,pulse 1.6s ease-in-out infinite 3s}}
@keyframes pulse{{50%{{transform:scale(1.18)}}}}
</style>
<defs>
<pattern id="d1" width="4" height="4" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".8" fill="{ink}"/></pattern>
<pattern id="d2" width="3" height="3" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1" fill="{ink}"/></pattern>
<pattern id="d3" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="2.2" height="4" fill="{ink}"/></pattern>
</defs>''']
    fills = {1: "url(#d1)", 2: "url(#d2)", 3: "url(#d3)", 4: ink}
    for i, w in enumerate(weeks):
        for d, (dt, c, lv) in enumerate(w):
            x, y = PAD + i * (CELL + GAP), PAD + d * (CELL + GAP)
            st = f"animation-delay:{i*0.035 + d*0.01:.2f}s"
            if lv == 0:
                out.append(f'<rect class="c" style="{st}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="none" stroke="{ink}" stroke-opacity=".16"/>')
            else:
                cls = "c hot" if lv == 4 else "c"
                out.append(f'<rect class="{cls}" style="{st}" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{fills[lv]}" stroke="{ink}" stroke-width="1.6"><title>{dt}: {c}</title></rect>')
    out.append("</svg>")
    return "\n".join(out)

if __name__ == "__main__":
    weeks = demo() if "--demo" in sys.argv else fetch(sys.argv[1], os.environ["GITHUB_TOKEN"])
    open("manga-contrib.svg", "w", encoding="utf-8").write(render(weeks))
    print("ok")
