"""README に貼る SVG と README.md を作る。  python tools/build.py

見た目は https://alice3589.github.io/icon-portfolio/ に合わせている。
GitHub の README では Web フォントも CSS も使えないので、文字はすべて図形(パス)に変換して SVG に入れる。
草のカードだけは毎日変わるので tools/grass.py に分けてある。
作品・記録・文章を変えるときは、下の WORKS / RECORDS / INTRO などを書きかえて実行する。
必要なもの: pip install fonttools pillow
"""
import base64, io, math, random, urllib.request
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image

HERE = Path(__file__).parent
ROOT = HERE.parent
OUT = ROOT / "assets"
GF = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {
    "Quicksand": "quicksand/Quicksand%5Bwght%5D.ttf",
    "ZenMaru-Bold": "zenmarugothic/ZenMaruGothic-Bold.ttf",
    "ZenMaru-Medium": "zenmarugothic/ZenMaruGothic-Medium.ttf",
}
EN, BOLD, MED = FONTS

# ---- 中身 ----
NAME = "alice3589"
INTRO = ["ゲームの裏側をのぞく道具と、静かな画面をつくっています。",
         "RTA の練習ツール、タイマー、小さなゲームや 3D の景色まで。"]
CHIPS = [["Rust", "Java", "C++", "Python"], ["WebGL / three.js", "RTA"]]
QUOTE = ["ずっとかなえたかった夢が", "貴方を縛っていないだろうか"]
# ファイル名, 文字, 塗りつぶすか, リンク
BUTTONS = [
    ("btn-portfolio", "ポートフォリオを見る", True, "https://alice3589.github.io/icon-portfolio/"),
    ("btn-speedrun", "speedrun.com", False, "https://www.speedrun.com/users/alice_3589"),
]
# ファイル名, 名前, 説明(1行ずつ), 使ったもの, 絵柄, リンク
WORKS = [
    ("work-nier", "NieR 練習ツール", ["ワープや練習セーブの管理など、RTA の", "練習に使う機能をひとつにまとめたツール。"],
     "Rust / egui", "cup", "https://github.com/alice3589/nier-practice-rs"),
    ("work-devour", "DEVOUR Speedrun タイマー", ["speedrun.com のルールどおりに、自動で", "始まって自動で止まる、画面内のタイマー。"],
     "C++ / DLL", "timer", "https://github.com/alice3589/devour-speedrun-timer-native"),
    ("work-lol", "LoL レーン主導権判定", ["チャンピオンセレクト中に、どのレーンが", "序盤に強いかをひと目で出すアプリ。"],
     "Rust / egui", "bars", "https://github.com/alice3589/lol-lane-priority"),
    ("work-maou", "魔王討伐 RPG パック", ["Minecraft 1.20.1 Forge の mod 構成を、公式", "ランチャーに入れるインストーラー。"],
     "Minecraft / Forge", "blocks", "https://github.com/alice3589/mc-maou-rpg-pack"),
]
# ファイル名, 順位, 時間, 小数, 種目, 日付, リンク, リンク先の説明
RECORDS = [
    ("rta-fishing", "1位", "7:13", ".90", "Fishing / Mackerel", "2025年12月30日", "https://youtu.be/YByk1sNU4T4", "走りの動画を開く"),
    ("rta-reddots", "2位", "19:34", ".96", "Red Dots%", "2026年5月27日", "https://www.speedrun.com/na/runs/m38vvx6y", "speedrun.com の記録を開く"),
]
RECORDS_ASOF = "2026年12月"

# ---- 色(ポートフォリオの style.css と同じ) ----
DAY = dict(bg="#fbfcfd", ink="#232937", sub="#5f6776", wash="#8fa0ba", washL="#c9d4e3", washD="#56688a", card="#ffffff", line="#dde3ec", spk="#9aabc4")
NIGHT = dict(bg="#121722", ink="#e7ebf2", sub="#a1abbb", wash="#4a5a78", washL="#2a3448", washD="#26314a", card="#171d2a", line="#2c3446", spk="#c9d3e3")
MODES = {"day": DAY, "night": NIGHT}
W_, D_ = "#fff", "#3a3b40"
CARD, GAP = 410, 8  # カードの幅と、右に入れる余白(下にも6入れる。並んだときにくっつかないように)

_fonts = {}


def font(name):
    if name not in _fonts:
        p = HERE / "fonts" / f"{name}.ttf"
        if not p.exists():
            p.parent.mkdir(exist_ok=True)
            urllib.request.urlretrieve(GF + FONTS[name], p)
        f = TTFont(p)
        if "fvar" in f:
            f = instantiateVariableFont(f, {"wght": 700})
        _fonts[name] = (f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm)
    return _fonts[name]


def glyph(ch, x, y, size, name):
    gs, cmap, upm = font(name)
    g, k = gs[cmap[ord(ch)]], size / upm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
    return pen.getCommands(), g.width * k


def text(s, x, y, size, name=MED, track=0.0):
    """文字列をパスにして (d, 右端のx) を返す。y はベースライン"""
    d = []
    for ch in s:
        c, w = glyph(ch, x, y, size, name)
        d.append(c)
        x += w + track * size
    return "".join(d), x


def vtext(s, x, y, size, track=.12):
    """縦書き。x は列の左端、y は1文字目の上端"""
    d = []
    for i, ch in enumerate(s):
        o = .11 * size if ch in "っゃゅょぁぃぅぇぉ" else 0  # 小さい文字は右上に寄せる
        d.append(glyph(ch, x + o, y + size * .88 - o + i * size * (1 + track), size, MED)[0])
    return "".join(d)


def save(name, w, h, label, body, css=""):
    css = f"<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>" if css else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">{css}{body}</svg>\n')
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")
    print(f"{name}.svg {len(svg) // 1024}KB")


TW = "@keyframes tw{50%{opacity:.3;transform:scale(.6)}}.k{transform-box:fill-box;transform-origin:center;animation:tw 3.2s ease-in-out infinite}"
WC = ('<filter id="wc" x="-30%" y="-30%" width="160%" height="160%"><feTurbulence type="fractalNoise" baseFrequency=".011" numOctaves="3" seed="7"/>'
      '<feDisplacementMap in="SourceGraphic" scale="{}"/><feGaussianBlur stdDeviation="{}"/></filter>')


def plus(x, y, s, col, op=1.0, delay=0.0):
    return (f'<path class="k" style="animation-delay:-{delay:.1f}s" opacity="{op:.2f}" d="M{x - s:.1f} {y:.1f}h{2 * s:.1f}M{x:.1f} {y - s:.1f}v{2 * s:.1f}" '
            f'stroke="{col}" stroke-width="{s * .55:.1f}" stroke-linecap="round" fill="none"/>')


def dot(x, y, r, col, op=1.0, delay=0.0):
    return f'<circle class="k" style="animation-delay:-{delay:.1f}s" opacity="{op:.2f}" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}"/>'


def sparkles(w, h, n, seed, col, keep=(), size=1.0):
    """keep の四角を避けて、十字と点を散らす"""
    r, out, pts = random.Random(seed), [], []
    while len(pts) < n:
        x, y, k = r.uniform(14, w - 14), r.uniform(14, h - 14), r.random()
        if any(a < x < c and b < y < d for a, b, c, d in keep) or any(math.hypot(x - p, y - q) < 34 for p, q in pts):
            continue
        pts.append((x, y))
        op, dl = .45 + k * .5, r.uniform(0, 3.2)
        out.append(plus(x, y, (4 + k * 7) * size, col, op, dl) if k > .6 else dot(x, y, (1.4 + k * 4) * size, col, op, dl))
    return "".join(out)


def ellipses(c, items):
    col, op = dict(a=c["wash"], b=c["washL"], c=c["washD"]), dict(a=.62, b=.9, c=.28)
    return '<g filter="url(#wc)">' + "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{col[k]}" opacity="{op[k]}"/>' for k, x, y, rx, ry in items) + "</g>"


def hero(mode, c):
    W, H, X, Y, R = 832, 400, 204, 204, 138
    b = io.BytesIO()
    Image.open(HERE / "icon.jpg").convert("RGB").resize((560, 560), Image.LANCZOS).save(b, "JPEG", quality=88)
    uri = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
    nm, nx = text(NAME, 404, 188, 82, EN, -.02)
    chips, y = "", 220
    for row in CHIPS:
        x = 406
        for s in row:
            d, e = text(s, x + 15, y + 25, 20, MED)
            chips += f'<rect x="{x}" y="{y}" width="{e - x + 15:.1f}" height="36" rx="18" fill="{c["bg"]}" fill-opacity=".55" stroke="{c["ink"]}" stroke-opacity=".45"/><path d="{d}" fill="{c["ink"]}"/>'
            x = e + 23
        y += 45
    n1 = '<ellipse cx="8" cy="26" rx="7" ry="5.2" transform="rotate(-20 8 26)"/><path d="M12.6 3h2.6c1.5 5 8 6.5 6.5 14-1-4.5-3.8-5.5-6.5-6.5V26h-2.6z"/>'
    n2 = '<ellipse cx="7" cy="26" rx="6.5" ry="5" transform="rotate(-20 7 26)"/><ellipse cx="26" cy="22" rx="6.5" ry="5" transform="rotate(-20 26 22)"/><path d="M11 6 32.6 2V22H30V7.3L13.6 10.3V26H11z"/>'
    notes = "".join(f'<g transform="translate({X + 28} {Y - 34}) scale(.75)"><g class="nt" style="animation-delay:{i * 1.2:.1f}s;--x:{dx}px;--r:{r}deg" fill="{W_ if i % 2 == 0 else c["washD"]}">{n2 if i % 2 else n1}</g></g>'
                    for i, (dx, r) in enumerate(((70, 14), (30, -10), (100, 22), (50, 4))))
    css = TW + ("@keyframes wv{from{transform:scale(1);opacity:.7}to{transform:scale(1.26);opacity:0}}.wv{transform-box:fill-box;transform-origin:center;opacity:0;animation:wv 3.2s ease-out infinite}"
                f"@keyframes sw{{0%,100%{{transform:rotate(-1.6deg)}}50%{{transform:rotate(1.6deg)}}}}.sw{{transform-origin:{X}px {Y}px;animation:sw 6s ease-in-out infinite}}"
                "@keyframes nt{0%{transform:translate(0,0) scale(.4);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),-170px) rotate(var(--r));opacity:0}}.nt{opacity:0;animation:nt 5.4s ease-out infinite}")
    ring = lambda r, o: f'<circle cx="{X}" cy="{Y}" r="{r}" fill="none" stroke="{c["ink"]}" stroke-opacity="{o}"/>'
    keep = [(X - 166, Y - 166, X + 166, Y + 166), (392, 108, nx + 16, 322)]
    save(f"hero-{mode}", W, H, NAME, f'''<defs>{WC.format(64, 4)}<clipPath id="cp"><circle cx="{X}" cy="{Y}" r="{R}"/></clipPath></defs>
{ellipses(c, [("b", 226, 214, 188, 152), ("a", 206, 186, 152, 128), ("c", 176, 236, 92, 66), ("b", 694, 74, 108, 44), ("a", 722, 62, 62, 27)])}
{sparkles(W, H, 20, 3589, c["spk"], keep)}
<circle cx="{X}" cy="{Y}" r="{R + 15}" fill="{c["bg"]}" fill-opacity=".35"/>{ring(R + 15, .55)}{ring(R + 9, .4)}
<circle class="wv" cx="{X}" cy="{Y}" r="{R + 15}" fill="none" stroke="{c["washD"]}"/><circle class="wv" style="animation-delay:1.6s" cx="{X}" cy="{Y}" r="{R + 15}" fill="none" stroke="{c["washD"]}"/>
<g class="sw"><image href="{uri}" x="{X - R}" y="{Y - R}" width="{2 * R}" height="{2 * R}" clip-path="url(#cp)"/></g>
{notes}
<path d="{nm}" fill="{c["ink"]}"/>{chips}''', css)


def mark(kind):
    """カードの絵柄。中心が (160, 80) の 320x150 の絵"""
    if kind == "cup":
        return f'<rect x="146" y="10" width="26" height="52" rx="8" fill="{D_}"/><circle cx="160" cy="92" r="40" fill="{D_}"/><circle class="pulse" cx="160" cy="92" r="26" fill="#5a5b60" stroke="{W_}" stroke-width="5"/>'
    if kind == "timer":
        return f'<circle cx="160" cy="80" r="44" fill="none" stroke="{D_}" stroke-width="12"/><path class="spin" d="M160 36A44 44 0 0 1 200 98" fill="none" stroke="{W_}" stroke-width="12" stroke-linecap="round"/><rect x="150" y="20" width="20" height="10" rx="4" fill="{D_}"/>'
    if kind == "bars":
        return "".join(f'<rect class="eq" style="animation-delay:-{i * .55:.2f}s" x="{104 + i * 24}" y="{124 - h}" width="16" height="{h}" rx="6" fill="{W_ if i == 3 else D_}"/>' for i, h in enumerate((30, 62, 44, 84, 56)))
    return "".join(f'<rect{" class=hop" if i == 4 else ""} x="{118 + a * 30}" y="{36 + b * 30}" width="26" height="26" rx="4" fill="{W_ if i == 4 else D_}"/>'.replace("class=hop", 'class="hop"')
                   for i, (a, b) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (1, 2))))


# 4枚が同時に動くので、サイトよりゆっくりにしている
MARK_CSS = {
    "cup": "@keyframes p{50%{transform:scale(1.12)}}.pulse{transform-box:fill-box;transform-origin:center;animation:p 2s ease-in-out infinite}",
    "timer": "@keyframes s{to{transform:rotate(360deg)}}.spin{transform-origin:160px 80px;animation:s 6s linear infinite}",
    "bars": "@keyframes e{from{transform:scaleY(.4)}}.eq{transform-box:fill-box;transform-origin:50% 100%;animation:e 1.6s ease-in-out infinite alternate}",
    "blocks": "@keyframes h{0%,60%,100%{transform:none}30%{transform:translateY(-14px)}}.hop{animation:h 2.4s cubic-bezier(.3,0,.3,1) infinite}",
}


def work(i, fn, title, desc, tags, kind, url):
    W, H, A = CARD, 286, 140
    for mode, c in MODES.items():
        t, _ = text(title, 22, A + 38, 21, BOLD)
        ds = "".join(text(s, 22, A + 68 + j * 24, 15.5)[0] for j, s in enumerate(desc))
        tg, _ = text(tags, 22, A + 126, 14)
        sp = (plus(68 + i % 3 * 16, 38, 9, W_, 1, .4) + plus(340, 106 - i % 2 * 32, 7, W_, 1, 1.7) + dot(88, 112, 5, W_, 1, 2.3) + dot(364, 32, 3.5, W_, 1, 1.1))
        save(f"{fn}-{mode}", W + GAP, H + 6, title, f'''<defs><clipPath id="r"><rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18"/></clipPath></defs>
<g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{c["card"]}"/><rect width="{W}" height="{A}" fill="{c["wash"]}"/>{sp}<g transform="translate(57 -2) scale(.925)">{mark(kind)}</g></g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{c["line"]}"/>
<path d="{t}" fill="{c["ink"]}"/><path d="{ds}{tg}" fill="{c["sub"]}"/>''', TW + MARK_CSS[kind])


def record(i, fn, rank, time, frac, cat, date, *_):
    W, H = CARD, 210
    for mode, c in MODES.items():
        mid = "#6b7d9c" if mode == "day" else "#364260"
        t, x = text(time, 24, 130, 84, EN, -.03)
        f, fx = text(frac, x + 2, 130, 36, EN)
        rk, rx = text(rank, 40, 47, 17, BOLD)
        cd, _ = text(cat, 28, 164, 18, BOLD)
        dt, _ = text(date, 28, 188, 14)
        keep = [(0, 0, rx + 30, 70), (0, 50, fx + 14, 145), (0, 140, 215, H)]
        save(f"{fn}-{mode}", W + GAP, H + 6, f"{cat} {time}{frac} {rank}", f'''<defs><linearGradient id="g" x2=".35" y2="1"><stop stop-color="{c["washD"]}"/><stop offset="1" stop-color="{mid}"/></linearGradient></defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#g)"/>{sparkles(W, H, 8, 1934 + i, W_, keep, .8)}
<rect x="26" y="25" width="{rx - 12:.1f}" height="32" rx="16" fill="#fff"/><path d="{rk}" fill="#232937"/>
<path d="{t}{f}{cd}" fill="#fff"/><path d="{dt}" fill="#fff" opacity=".85"/>''', TW)


def button(fn, s, solid, url):
    for mode, c in MODES.items():
        d, e = text(s, 26, 29.5, 16, BOLD)
        w = round(e + 26)
        save(f"{fn}-{mode}", w, 46, s, f'<rect x=".5" y=".5" width="{w - 1}" height="45" rx="22.5" fill="{c["ink"] if solid else "none"}" stroke="{c["ink"]}"/><path d="{d}" fill="{c["bg"] if solid else c["ink"]}"/>')


def heading(fn, s):
    for mode, c in MODES.items():
        d, e = text(s, 0, 33, 30, BOLD)
        x = round(e + 18)
        save(f"{fn}-{mode}", x + 170, 44, s, f'<path d="{d}" fill="{c["ink"]}"/><path d="M{x} 22.5h128" stroke="{c["ink"]}" stroke-opacity=".35"/>{plus(x + 150, 22, 7, c["spk"], 1, .5)}', TW)


def quote():
    W, H, s = 420, 450, 23
    for mode, c in MODES.items():
        a, b = vtext(QUOTE[0], 222, 64, s), vtext(QUOTE[1], 172, 64 + s * 1.2, s)
        save(f"quote-{mode}", W, H, "".join(QUOTE), f'''<defs>{WC.format(56, 4)}</defs>
{ellipses(c, [("b", 226, 232, 160, 184), ("a", 250, 204, 76, 100)])}
{sparkles(W, H, 8, 11, c["spk"], [(150, 20, 270, 440)], .8)}<path d="{a}{b}" fill="{c["ink"]}"/>''', TW)


def pic(fn, alt, width=None):
    w = f' width="{width}"' if width else ""
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{fn}-night.svg">'
            f'<img src="assets/{fn}-day.svg"{w} alt="{alt}"></picture>')


def readme():
    chips = "、".join(s for r in CHIPS for s in r)
    L = ["<!-- このファイルは tools/build.py が作っています。直すときは build.py のほうを書きかえてください -->", "",
         pic("hero", f"{NAME}。{chips}", 832), "", '<p align="center">', "  " + "<br>\n  ".join(INTRO), "</p>", "", '<p align="center">']
    L += [f'  <a href="{u}">{pic(fn, s)}</a>' for fn, s, _, u in BUTTONS]
    L += ["</p>", "", "### " + pic("h-works", "作品"), ""]
    L += [f'<a href="{u}">{pic(fn, t + "。" + "".join(d) + " " + g, CARD + GAP)}</a>' for fn, t, d, g, _, u in WORKS]
    L += ["", "### " + pic("h-rta", "NieR:Automata の RTA"), ""]
    L += [f'<a href="{u}">{pic(fn, f"{cat} {t}{f}、{rk}。{date}。{ua}", CARD + GAP)}</a>' for fn, rk, t, f, cat, date, u, ua in RECORDS]
    L += ["", f"<sub>順位は{RECORDS_ASOF}時点。</sub>", "", "### " + pic("h-grass", "この1年"), "",
          f'<a href="https://github.com/{NAME}?tab=repositories">{pic("grass", "この1年のコントリビューションの図", 832)}</a>', "", '<p align="center">', "  " + pic("quote", "".join(QUOTE)), "</p>", ""]
    (ROOT / "README.md").write_text("\n".join(L), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for m, c in MODES.items():
        hero(m, c)
    for b in BUTTONS:
        button(*b)
    heading("h-works", "作品")
    heading("h-rta", "NieR:Automata の RTA")
    heading("h-grass", "この1年")
    for i, w in enumerate(WORKS):
        work(i, *w)
    for i, r in enumerate(RECORDS):
        record(i, *r)
    quote()
    readme()
