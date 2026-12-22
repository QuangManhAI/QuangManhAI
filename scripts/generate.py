"""Generate the animated SVGs used by README.md (standard library only).

Usage: python3 scripts/generate.py          header, highlights, tech stack -> assets/
       python3 scripts/generate.py live     commit skyline and log -> dist/

The live images are published to the `output` branch by GitHub Actions.
"""
import datetime as dt
import json
import math
import os
import random
import re
import sys
import urllib.request
from html import escape
from pathlib import Path

USER = "QuangManhAI"
ROOT = Path(__file__).resolve().parent.parent
TZ = dt.timezone(dt.timedelta(hours=7))  # Vietnam
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace"
W = 900

STACK = [
    ("ML / CV", ["Python", "PyTorch", "Transformers", "LoRA", "YOLO", "ONNX"]),
    ("DOC AI", ["PP-OCRv6", "VietOCR", "PaddleOCR-VL", "Qwen2.5-VL"]),
    ("LLM / RAG", ["Qdrant", "Embeddings", "Hybrid retrieval", "Groq"]),
    ("MLOPS", ["Docker", "FastAPI", "Airflow", "RabbitMQ", "MinIO", "GCP"]),
    ("ALSO", ["TypeScript", "Rust", "Solidity"]),
]
HIGHLIGHTS = [
    ("TOP 31", "Olympic AI Việt Nam", "Team UTH.NeuralChampions"),
    ("1ST PRIZE", "UTH Student Research", "& Innovation 2025–2026"),
    ("90.4%", "decode rate on scratched", "QR codes, 2 MB model"),
]
ROLES = [
    "AI Engineer: Document AI & Computer Vision",
    "Building LLM / RAG systems",
    "Restoring QR codes with a 2 MB model",
]


def svg(height, title, css, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
<radialGradient id="bg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#26040b"/><stop offset="1" stop-color="#080103"/></radialGradient>
<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="7"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 .08  0 0 0 0 .2  0 0 0 1 0" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
<clipPath id="card"><rect width="{W}" height="{height}" rx="16"/></clipPath>
</defs>
<style>
text{{font-family:{MONO}}}
.edge{{fill:none;stroke:#ff1f3d;stroke-width:2;stroke-dasharray:180 1200;animation:edge 7s linear infinite}}
@keyframes edge{{to{{stroke-dashoffset:-1380}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#card)"><rect width="{W}" height="{height}" fill="url(#bg)"/>
{body}
</g>
<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="15" fill="none" stroke="#5c0f1d" stroke-width="1.5"/>
<rect class="edge" x="1" y="1" width="{W - 2}" height="{height - 2}" rx="15" filter="url(#glow)"/>
</svg>
"""


def header():
    height = 300
    body = []
    # Perspective floor, scrolling towards the viewer.
    for i in range(-14, 15):
        body.append(f'<path d="M{450 + i * 22} 215L{450 + i * 120} 300" stroke="#ff1f3d" stroke-opacity=".22"/>')
    for i in range(6):
        body.append(f'<rect class="floor" style="animation-delay:{-i * .7:.1f}s" y="215" width="{W}" height="1.5" fill="#ff1f3d"/>')
    # Rising embers.
    rng = random.Random(7)
    for _ in range(26):
        body.append(
            f'<circle class="ember" cx="{rng.randint(10, 890)}" cy="300" r="{rng.uniform(.8, 2.2):.1f}" fill="#ff5a4d" '
            f'style="animation-duration:{rng.uniform(5, 11):.1f}s;animation-delay:{-rng.uniform(0, 11):.1f}s"/>')

    # Decorative QR: damaged modules come back as the scan line passes.
    n, s, qx, qy = 21, 8, 690, 46
    size = n * s
    whole, broken = [], []
    for r in range(n):
        for c in range(n):
            finder = next(((r - a, c - b) for a, b in ((0, 0), (0, 14), (14, 0)) if 0 <= r - a < 7 and 0 <= c - b < 7), None)
            if finder:
                ring = max(abs(finder[0] - 3), abs(finder[1] - 3))
                on = ring != 2
            else:
                on = not (r < 8 and (c < 8 or c > 12) or r > 12 and c < 8) and rng.random() < .48
            if on:
                damaged = not finder and rng.random() < .6
                (broken if damaged else whole).append((r, c))
    cell = lambda r, c, extra="": f'<rect x="{qx + c * s}" y="{qy + r * s}" width="{s - 1}" height="{s - 1}" rx="1.5" {extra}/>'
    body.append(f'<rect x="{qx - 14}" y="{qy - 14}" width="{size + 27}" height="{size + 27}" rx="10" fill="#0c0204" fill-opacity=".85" stroke="#7a1426"/>')
    body.append('<g fill="#ff2e4a">' + "".join(cell(*p) for p in whole) + "</g>")
    body.append('<g fill="#ff8a80">' + "".join(cell(r, c, f'class="fix" style="animation-delay:{r / n * 3:.2f}s"') for r, c in broken) + "</g>")
    body.append(f'<rect class="scan" x="{qx - 10}" y="{qy}" width="{size + 19}" height="3" rx="1.5" fill="#ffd0cc" filter="url(#glow)"/>')

    name = "MANH NHU PHAM QUANG"
    attrs = 'x="44" y="118" font-size="46" font-weight="800" textLength="590" lengthAdjust="spacingAndGlyphs"'
    body.append(f'<text x="46" y="62" font-size="14" fill="#ff7a7a" letter-spacing="3">&gt; whoami</text>')
    body.append(f'<text class="g1" {attrs} fill="#ff0033" aria-hidden="true">{name}</text>')
    body.append(f'<text class="g2" {attrs} fill="#ff9d6b" aria-hidden="true">{name}</text>')
    body.append(f'<text class="name" {attrs} fill="#fff1f1" filter="url(#glow)">{name}</text>')
    css_roles = ""
    slot = 100 / len(ROLES)
    total = 4 * len(ROLES)
    for i, role in enumerate(ROLES):
        width = len(role) * 11.4
        a = i * slot
        frames = [(a, 0), (a + slot * .4, 1), (a + slot * .85, 1), (a + slot * .97, 0)]
        if i:
            frames.insert(0, (0, 0))
        frames.append((100, 0))
        css_roles += f"@keyframes r{i}{{" + "".join(f"{p:.2f}%{{transform:scaleX({v})}}" for p, v in frames) + "}"
        # Resting state (reduced motion) shows only the first role.
        css_roles += f"#c{i} rect{{transform-origin:46px 0;transform:scaleX({int(i == 0)});animation:r{i} {total}s linear infinite}}"
        body.append(f'<clipPath id="c{i}"><rect x="46" y="140" width="{width + 6:.0f}" height="34"/></clipPath>')
        body.append(f'<g clip-path="url(#c{i})"><text x="46" y="163" font-size="19" fill="#ffb3b3" textLength="{width:.0f}">{role.replace("&", "&amp;")}</text>'
                    '</g>')
    css = """
.name{animation:flick 6s infinite}
@keyframes flick{0%,41%,43%,46%,48%,100%{opacity:1}42%,47%{opacity:.45}}
.g1{animation:g1 4s steps(1) infinite}.g2{animation:g2 4s steps(1) infinite}
@keyframes g1{0%,100%{transform:translate(0)}70%{transform:translate(-6px,2px)}73%{transform:translate(5px,-2px)}76%{transform:translate(0)}}
@keyframes g2{0%,100%{transform:translate(0)}70%{transform:translate(6px,-2px)}73%{transform:translate(-4px,3px)}76%{transform:translate(0)}}
.floor{animation:floor 4.2s cubic-bezier(.6,0,1,.6) infinite}
@keyframes floor{from{transform:translateY(0);opacity:.1}to{transform:translateY(86px);opacity:.8}}
.ember{opacity:0;animation:ember linear infinite}
@keyframes ember{0%{transform:translate(0,0);opacity:0}15%{opacity:.9}100%{transform:translate(35px,-300px);opacity:0}}
.scan{animation:scan 6s linear infinite}
@keyframes scan{0%{transform:translateY(0);opacity:1}50%{transform:translateY(%dpx);opacity:1}56%%,100%%{transform:translateY(%dpx);opacity:0}}
.fix{animation:fix 6s infinite backwards}
@keyframes fix{0%{opacity:.08}2%{opacity:1;fill:#fff}10%{opacity:1;fill:#ff8a80}48%{opacity:1}50%,100%{opacity:.08}}
""".replace("%dpx", f"{size}px").replace("%%", "%") + css_roles
    return svg(height, "Manh Nhu Pham Quang - AI Engineer", css, "\n".join(body))


def get_url(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as res:
        return res.read().decode()


def fetch_days():
    """Return [(date, count, level)] from the public contribution calendar."""
    page = get_url(f"https://github.com/users/{USER}/contributions")
    counts = {}
    for cell_id, text in re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>([^<]*)<', page):
        m = re.match(r"([\d,]+) contribution", text.strip())
        counts[cell_id] = int(m.group(1).replace(",", "")) if m else 0
    days = []
    for tag in re.findall(r"<td[^>]*data-date=[^>]*>", page):
        get = lambda k: re.search(rf'\b{k}="([^"]*)"', tag).group(1)
        days.append((dt.date.fromisoformat(get("data-date")), counts[get("id")], int(get("data-level"))))
    if len(days) < 350:
        raise SystemExit(f"Only parsed {len(days)} days; GitHub's markup may have changed")
    return sorted(days)


def fetch_log(limit=6):
    """Return the latest public commits as [(local time, repo, subject)]."""
    token = os.environ.get("GITHUB_TOKEN")
    data = json.loads(get_url(
        f"https://api.github.com/search/commits?q=author:{USER}+is:public&sort=author-date&order=desc&per_page=50",
        {"Authorization": f"Bearer {token}"} if token else None))
    log = []
    for item in data["items"]:
        subject = item["commit"]["message"].splitlines()[0]
        if item["repository"]["private"] or subject.startswith("Merge "):
            continue
        when = dt.datetime.fromisoformat(item["commit"]["author"]["date"].replace("Z", "+00:00")).astimezone(TZ)
        log.append((when, item["repository"]["name"], subject))
    if not log:
        raise SystemExit("No public commits returned")
    return log[:limit]


def streaks(days):
    best = run = 0
    for _, count, _ in days:
        run = run + 1 if count else 0
        best = max(best, run)
    # Today may simply not have a commit yet, so it does not break the streak.
    recent = days[:-1] if days[-1][1] == 0 else days
    current = 0
    for _, count, _ in reversed(recent):
        if not count:
            break
        current += 1
    return current, best


def commits(days):
    height, hx, hy, ox, oy = 450, 14, 4.5, 118, 118
    # top, left, right face per contribution level
    colors = [("#2a0a11", "#1a060a", "#12040a"), ("#7d1024", "#560a18", "#3c0711"), ("#bd1531", "#850e22", "#5e0a18"),
              ("#f2213f", "#b0142b", "#7f0e1f"), ("#ff5c5c", "#e01f3a", "#a81229")]
    peak = max(c for _, c, _ in days) or 1
    first = days[0][0]
    bars, glow, labels = [], [], []
    month = None
    for date, count, level in sorted(days, key=lambda d: ((d[0] - first).days // 7 + (d[0] - first).days % 7, d[0])):
        week, dow = divmod((date - first).days, 7)
        h = 3 + (78 * math.sqrt(count / peak) if count else 0)
        x, y = ox + (week - dow) * hx, oy + (week + dow) * hy
        w, d = hx * .88, hy * .88
        top, left, right = colors[level]
        faces = (f'<path fill="{left}" d="M{x - w:.1f} {y - h:.1f}L{x} {y + d - h:.1f}V{y + d:.1f}L{x - w:.1f} {y:.1f}Z"/>'
                 f'<path fill="{right}" d="M{x + w:.1f} {y - h:.1f}L{x} {y + d - h:.1f}V{y + d:.1f}L{x + w:.1f} {y:.1f}Z"/>')
        lid = f"M{x} {y - d - h:.1f}L{x + w:.1f} {y - h:.1f}L{x} {y + d - h:.1f}L{x - w:.1f} {y - h:.1f}Z"
        bars.append(f'<g class="bar" style="animation-delay:{week * .03:.2f}s">{faces}'
                    f'<path class="t{level}" style="animation-delay:{2 + (week + dow) * .05:.2f}s" fill="{top}" d="{lid}"/></g>')
        if level >= 2:
            glow.append(f'<path d="M{x - w:.1f} {y:.1f}V{y - h:.1f}L{x} {y - d - h:.1f}L{x + w:.1f} {y - h:.1f}V{y:.1f}L{x} {y + d:.1f}Z"/>')
    for week in range((days[-1][0] - first).days // 7 + 1):
        date = first + dt.timedelta(weeks=week)
        if date.month != month and week < 52:
            if month is not None or date.day <= 14:
                labels.append(f'<text x="{ox + (week - 7) * hx:.0f}" y="{oy + (week + 7) * hy + 12:.0f}" font-size="11" fill="#c9606c" text-anchor="middle">{date:%b}</text>')
            month = date.month

    current, best = streaks(days)
    top_day = max(days, key=lambda d: d[1])
    stat = lambda x, y, value, label: (
        f'<text x="{x}" y="{y}" font-size="34" font-weight="800" fill="#fff1f1" filter="url(#glow)">{value}</text>'
        f'<text x="{x}" y="{y + 20}" font-size="12" fill="#ff8a8a">{label}</text>')
    body = [
        f'<g class="pulse" fill="#ff1f3d" filter="url(#blur)">{"".join(glow)}</g>', *bars, *labels,
        stat(520, 62, f"{sum(c for _, c, _ in days):,}", "contributions, last year"),
        stat(735, 62, f"{top_day[1]}", f"best day, {top_day[0]:%b} {top_day[0].day}"),
        stat(40, 378, f"{current}d", "current streak"),
        stat(180, 378, f"{best}d", "longest streak"),
        stat(320, 378, f"{days[-1][1]}", f"on {days[-1][0]:%b} {days[-1][0].day}"),
        f'<text x="864" y="432" font-size="11" fill="#a34a56" text-anchor="end">updated {dt.datetime.now(TZ):%b %d, %H:%M} GMT+7</text>',
    ]
    css = """
.bar{animation:drop .7s cubic-bezier(.2,.9,.3,1.2) backwards}
@keyframes drop{from{transform:translateY(-90px);opacity:0}}
.pulse{opacity:.75;animation:fade 1.5s 1s backwards,pulse 3.5s 2.5s ease-in-out infinite}
@keyframes fade{from{opacity:0}}
@keyframes pulse{50%{opacity:.35}}
""" + "".join(
        f".t{i}{{animation:w{i} 6s linear infinite}}@keyframes w{i}{{0%,12%,100%{{fill:{c[0]}}}5%{{fill:{'#6b1524' if i == 0 else '#ffe0dc'}}}}}"
        for i, c in enumerate(colors))
    return svg(height, "GitHub contributions over the last year as a glowing 3D skyline", css, "\n".join(body))


def git_log(log):
    clip = lambda text, n: escape(text if len(text) <= n else text[:n - 1] + "\u2026")
    height = 82 + 30 * len(log)
    body = ['<text x="36" y="40" font-size="15" fill="#ff7a7a">$ git log --all --author=me<tspan class="cur" fill="#ff1f3d"> \u2588</tspan></text>']
    for i, (when, repo, subject) in enumerate(log):
        y = 78 + 30 * i
        body.append(
            f'<g class="row" style="animation-delay:{.4 + i * .25:.2f}s">'
            f'<rect class="hit" style="animation-delay:{2 + i * .5:.1f}s" x="24" y="{y - 20}" width="852" height="28" rx="6" fill="#ff1f3d"/>'
            f'<text y="{y}" font-size="13.5"><tspan x="36" fill="#c9606c">{when:%b %d %H:%M}</tspan>'
            f'<tspan x="150" fill="#ff4d63" font-weight="700">{clip(repo, 26)}</tspan>'
            f'<tspan x="382" fill="#ffe3e3">{clip(subject, 56)}</tspan></text></g>')
    css = """
.row{animation:row .5s ease-out backwards}@keyframes row{from{transform:translateX(-24px);opacity:0}}
.hit{opacity:0;animation:hit 6s infinite}@keyframes hit{0%,20%,100%{opacity:0}7%{opacity:.28}}
.cur{animation:cur 1s steps(1) infinite}@keyframes cur{50%{opacity:0}}
"""
    return svg(height, "Latest public commits", css, "\n".join(body))


def highlights():
    height, width = 170, 270
    body = []
    for i, (value, line1, line2) in enumerate(HIGHLIGHTS):
        x = 24 + i * (width + 21)
        cx = x + width / 2
        body.append(
            f'<rect x="{x}" y="22" width="{width}" height="126" rx="12" fill="#1c0509" stroke="#8f1a2e"/>'
            f'<rect class="lit" style="animation-delay:{i * 1.5}s" x="{x}" y="22" width="{width}" height="126" rx="12" fill="#ff1f3d" fill-opacity=".14" stroke="#ff4d63" stroke-width="2" filter="url(#glow)"/>'
            f'<text x="{cx}" y="76" font-size="38" font-weight="800" fill="#fff1f1" text-anchor="middle" filter="url(#glow)">{value}</text>'
            f'<text x="{cx}" y="106" font-size="14.5" fill="#ffb3b3" text-anchor="middle">{escape(line1)}</text>'
            f'<text x="{cx}" y="127" font-size="14.5" fill="#ffb3b3" text-anchor="middle">{escape(line2)}</text>')
    css = ".lit{opacity:0;animation:lit 4.5s ease-in-out infinite}@keyframes lit{0%,55%,100%{opacity:0}20%{opacity:1}}"
    return svg(height, "Highlights: " + "; ".join(escape(" ".join(h)) for h in HIGHLIGHTS), css, "\n".join(body))


def stack():
    row, height = 52, 40 + 52 * len(STACK)
    body, k = [], 0
    for i, (group, items) in enumerate(STACK):
        y = 24 + i * row
        body.append(f'<text x="36" y="{y + 25}" font-size="14" font-weight="700" fill="#ff4d63" letter-spacing="2">{group}</text>')
        x = 150
        for item in items:
            width = len(item) * 9.6 + 36
            body.append(
                f'<rect x="{x}" y="{y}" width="{width:.0f}" height="38" rx="8" fill="#1c0509" stroke="#8f1a2e"/>'
                f'<rect class="lit" style="animation-delay:{k * .35:.2f}s" x="{x}" y="{y}" width="{width:.0f}" height="38" rx="8" fill="#ff1f3d" fill-opacity=".18" stroke="#ff4d63" stroke-width="2" filter="url(#glow)"/>'
                f'<text x="{x + width / 2:.0f}" y="{y + 25}" font-size="16" fill="#ffe3e3" text-anchor="middle" textLength="{len(item) * 9.6:.0f}">{item}</text>')
            x += round(width) + 12
            k += 1
    css = f".lit{{opacity:0;animation:lit {k * .35:.2f}s ease-in-out infinite}}@keyframes lit{{0%,45%,100%{{opacity:0}}15%{{opacity:1}}}}"
    names = ", ".join(t for _, items in STACK for t in items)
    return svg(height, f"Tech stack: {names}", css, "\n".join(body))


if __name__ == "__main__":
    if sys.argv[1:] == ["live"]:
        out, images = ROOT / "dist", {"commits": commits(fetch_days()), "log": git_log(fetch_log())}
    else:
        out, images = ROOT / "assets", {"header": header(), "highlights": highlights(), "stack": stack()}
    out.mkdir(exist_ok=True)
    for name, content in images.items():
        (out / f"{name}.svg").write_text(content, encoding="utf-8")
        print(f"{out.name}/{name}.svg  {len(content) // 1024} KB")
