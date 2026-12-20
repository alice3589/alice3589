"""GitHub の草(この1年のコントリビューション)を、README と同じ見た目の SVG にする。  python tools/grass.py

.github/workflows/grass.yml が毎日動かす。手元では gh コマンドのログインを使う。
何もない日は小さな点、多い日ほど大きい点になり、いちばん多い段階の日は十字のキラキラになる。
"""
import json, os, subprocess, urllib.request
from build import BOLD, EN, MED, MODES, NAME, TW, W_, plus, save, text

QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date weekday contributionLevel}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch():
    token = os.environ.get("GITHUB_TOKEN") or subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": QUERY, "variables": {"u": NAME}}).encode(),
                                 {"Authorization": f"bearer {token}", "User-Agent": "profile-readme"})
    d = json.load(urllib.request.urlopen(req, timeout=30))
    if d.get("errors"):
        raise SystemExit(d["errors"])
    return d["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def mark(lv, x, y, delay=0.0):
    if lv == 4:
        return plus(x, y, 5.4, W_, 1, delay)
    r, o = ((1.5, .34), (2.7, .62), (3.7, .8), (4.7, .95))[lv]
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" opacity="{o}"/>'


def draw(cal):
    W, H, X, Y = 832, 250, 34, 122
    weeks = cal["weeks"]
    step = (W - X * 2) / (len(weeks) - 1)
    n, nx = text(str(cal["totalContributions"]), 26, 66, 52, EN, -.03)
    lb, _ = text("この1年のコントリビューション", nx + 12, 65, 17, BOLD)
    months, cells, last, last_x = "", "", None, -99
    for i, w in enumerate(weeks):
        x = X + i * step
        days = w["contributionDays"]
        m = int(days[0]["date"][5:7])
        if m != last:
            # 左端の月が数日しかないときは、次の月の文字と重なるので書かない
            soon = any(int(v["contributionDays"][0]["date"][5:7]) != m for v in weeks[i + 1:i + 3])
            if x - last_x > 34 and not (i == 0 and soon) and x < W - X - 18:
                months += text(f"{m}月", x - 4, 102, 13.5, MED)[0]
                last_x = x
            last = m
        for d in days:
            cells += mark(LEVEL[d["contributionLevel"]], x, Y + d["weekday"] * 16, (i * 7 + d["weekday"]) * .37 % 3.2)
    a, ax = text("少ない", 634, 65, 13.5, MED)
    legend = "".join(mark(lv, ax + 14 + lv * 17, 60) for lv in range(5))
    b, _ = text("多い", ax + 14 + 5 * 17, 65, 13.5, MED)
    for mode, c in MODES.items():
        mid = "#6b7d9c" if mode == "day" else "#364260"
        save(f"grass-{mode}", W, H, f"この1年のコントリビューション {cal['totalContributions']}件", f'''<defs><linearGradient id="g" x2=".35" y2="1"><stop stop-color="{c["washD"]}"/><stop offset="1" stop-color="{mid}"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#g)"/><path d="{n}{lb}" fill="#fff"/><path d="{months}{a}{b}" fill="#fff" opacity=".85"/>{legend}{cells}''', TW)


if __name__ == "__main__":
    draw(fetch())
