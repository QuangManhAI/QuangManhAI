"""Generate the animated SVGs used by README.md (standard library only).

Usage: python3 scripts/generate.py          header and tech stack -> assets/
       python3 scripts/generate.py live     commit skyline -> dist/

Every image comes in a -dark and a -light version; README.md picks one with
<picture>. The skyline is published to the `output` branch by GitHub Actions.
"""
import datetime as dt
import math
import random
import re
import sys
import urllib.request
from pathlib import Path
from types import SimpleNamespace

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
ROLES = [
    "AI Engineer: Document AI & Computer Vision",
    "Top 31 Olympic AI Việt Nam, UTH.NeuralChampions",
    "1st Prize, UTH Student Scientific Research",
    "Building LLM / RAG systems",
    "Restoring QR codes with a 2 MB model",
]


THEMES = {
    "dark": SimpleNamespace(
        bg=("#26040b", "#080103"), border="#5c0f1d", card="#1c0509", shade="#080103",
        text="#ffe3e3", muted="#cf7a84", number="#fff1f1", accent="#ff4d63",
        ramp=["#ff1f3d", "#ff3d50", "#ff6257"], name=["#fff1f1", "#fff1f1"], glitch=("#ff0033", "#ff9d6b"),
        glow="0 0 0 0 1  0 0 0 0 .08  0 0 0 0 .2  0 0 0 1 0", number_glow='filter="url(#glow)"',
        wire="#ff1f3d", wire_opacity=.22, node="#3a0812", lit="#ffd0cc", haze=.75,
        levels=["#2a0a11", "#7d1024", "#bd1531", "#f2213f", "#ff5c5c"], sweep=("#6b1524", "#ffe0dc"), sides=(.3, .5)),
    "light": SimpleNamespace(
        bg=("#ffffff", "#f7fbff"), border="#d5e3f7", card="#f5f9ff", shade="#0b2a5b",
        text="#10233f", muted="#56698a", number="#1d4ed8", accent="#1d4ed8",
        ramp=["#1d4ed8", "#2563eb", "#0ea5e9"], name=["#1e3a8a", "#2563eb", "#0ea5e9"], glitch=("#93c5fd", "#67e8f9"),
        glow="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 .3 0", number_glow="",
        wire="#7fa3d8", wire_opacity=.4, node="#ffffff", lit="#2563eb", haze=.35,
        levels=["#edf2fa", "#bcd6fd", "#7db0fb", "#3b82f6", "#1d4ed8"], sweep=("#cfe2ff", "#ffffff"), sides=(.12, .26)),
}


def mix(a, b, t):
    """Blend two #rrggbb colors; t=0 gives a, t=1 gives b."""
    pair = [(int(a[i:i + 2], 16), int(b[i:i + 2], 16)) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in pair)


def stops(colors):
    return "".join(f'<stop offset="{i / (len(colors) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(colors))


def svg(t, height, title, css, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{title}">
<title>{title}</title>
<defs>
<radialGradient id="bg" cx="50%" cy="45%" r="75%">{stops(t.bg)}</radialGradient>
<linearGradient id="brand" gradientUnits="userSpaceOnUse" x1="40" x2="860" y1="0" y2="0">{stops(t.ramp)}</linearGradient>
<linearGradient id="name" gradientUnits="userSpaceOnUse" x1="44" x2="634" y1="0" y2="0">{stops(t.name)}</linearGradient>
<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="7"/><feColorMatrix values="{t.glow}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="9"/></filter>
<clipPath id="card"><rect width="{W}" height="{height}" rx="16"/></clipPath>
</defs>
<style>
text{{font-family:{MONO}}}
.edge{{fill:none;stroke:url(#brand);stroke-width:2.5;stroke-dasharray:180 1200;animation:edge 7s linear infinite}}
@keyframes edge{{to{{stroke-dashoffset:-1380}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<g clip-path="url(#card)"><rect width="{W}" height="{height}" fill="url(#bg)"/>
{body}
</g>
<rect x="1" y="1" width="{W - 2}" height="{height - 2}" rx="15" fill="none" stroke="{t.border}" stroke-width="1.5"/>
<rect class="edge" x="1" y="1" width="{W - 2}" height="{height - 2}" rx="15" filter="url(#glow)"/>
</svg>
"""


def header(t):
    height = 300
    body = []
    # Rising embers.
    rng = random.Random(7)
    for _ in range(26):
        body.append(
            f'<circle class="ember" cx="{rng.randint(10, 890)}" cy="300" r="{rng.uniform(.8, 2.2):.1f}" fill="{rng.choice(t.ramp)}" '
            f'style="animation-duration:{rng.uniform(5, 11):.1f}s;animation-delay:{-rng.uniform(0, 11):.1f}s"/>')

    # Neural network flowing under the name and fanning out on the right.
    # Each forward pass lights up one of the outputs in turn.
    outputs = ["CV", "OCR", "LLM"]
    step, cycle = .4, 4  # seconds per layer, seconds per pass
    layers = [[(x + rng.randint(-14, 14), y + rng.randint(-9, 9)) for y in (208, 240, 272)] for x in range(46, 600, 106)]
    layers.append([(690 + rng.randint(-10, 10), y) for y in (52, 104, 156, 208, 260)])
    layers.append([(806, y) for y in (84, 156, 228)])
    last = len(layers) - 1
    lines, pulses, nodes = [], [], []
    for i in range(last):
        for x1, y1 in layers[i]:
            for k, (x2, y2) in enumerate(layers[i + 1]):
                d = f"M{x1} {y1}L{x2} {y2}"
                lines.append(f'<path d="{d}"/>')
                if i == last - 1:
                    pulses.append(f'<path class="po" style="animation-delay:{k * cycle + i * step:.1f}s" pathLength="100" stroke="url(#brand)" d="{d}"/>')
                elif rng.random() < .6:
                    pulses.append(f'<path class="p" style="animation-delay:{i * step:.1f}s" pathLength="100" stroke="url(#brand)" d="{d}"/>')
    for i, layer in enumerate(layers):
        for k, (x, y) in enumerate(layer):
            out = i == last
            r = 9 if out else 5
            delay = max(0, i * step - .1) + (k * cycle if out else 0)
            nodes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{t.node}" stroke="{t.ramp[1]}" stroke-width="1.5"/>')
            lit = f'<circle cx="{x}" cy="{y}" r="{r * 2.2:.0f}" fill="{t.ramp[0]}" opacity=".3"/><circle cx="{x}" cy="{y}" r="{r}" fill="{t.lit}"/>'
            if out:
                label = f'<text x="{x + 20}" y="{y + 6}" font-size="18" font-weight="700" fill="%s">{outputs[k]}</text>'
                nodes.append(label % t.muted)
                lit += label % t.number
            nodes.append(f'<g class="{"no" if out else "n"}" style="animation-delay:{delay:.1f}s">{lit}</g>')
    body.append(f'<g stroke="{t.wire}" stroke-opacity="{t.wire_opacity}">{"".join(lines)}</g>')
    body.append(f'<g fill="none" stroke-width="2.5" filter="url(#glow)">{"".join(pulses)}</g>')
    body.extend(nodes)

    name = "MANH NHU PHAM QUANG"
    attrs = 'x="44" y="118" font-size="46" font-weight="800" textLength="590" lengthAdjust="spacingAndGlyphs"'
    body.append(f'<text x="46" y="62" font-size="14" fill="{t.accent}" letter-spacing="3">&gt; whoami</text>')
    body.append(f'<text class="g1" {attrs} fill="{t.glitch[0]}" aria-hidden="true">{name}</text>')
    body.append(f'<text class="g2" {attrs} fill="{t.glitch[1]}" aria-hidden="true">{name}</text>')
    body.append(f'<text class="name" {attrs} fill="url(#name)" filter="url(#glow)">{name}</text>')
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
        body.append(f'<g clip-path="url(#c{i})"><text x="46" y="163" font-size="19" fill="{t.text}" textLength="{width:.0f}">{role.replace("&", "&amp;")}</text>'
                    '</g>')
    css = """
.name{animation:flick 6s infinite}
@keyframes flick{0%,41%,43%,46%,48%,100%{opacity:1}42%,47%{opacity:.45}}
.g1{animation:g1 4s steps(1) infinite}.g2{animation:g2 4s steps(1) infinite}
@keyframes g1{0%,100%{transform:translate(0)}70%{transform:translate(-6px,2px)}73%{transform:translate(5px,-2px)}76%{transform:translate(0)}}
@keyframes g2{0%,100%{transform:translate(0)}70%{transform:translate(6px,-2px)}73%{transform:translate(-4px,3px)}76%{transform:translate(0)}}
.ember{opacity:0;animation:ember linear infinite}
@keyframes ember{0%{transform:translate(0,0);opacity:0}15%{opacity:.9}100%{transform:translate(35px,-300px);opacity:0}}
.p,.po{stroke-dasharray:25 200;stroke-dashoffset:26}
.p{animation:p 4s linear infinite}.po{animation:po 12s linear infinite}
@keyframes p{0%{stroke-dashoffset:26}12%,100%{stroke-dashoffset:-101}}
@keyframes po{0%{stroke-dashoffset:26}4%,100%{stroke-dashoffset:-101}}
.n,.no{opacity:0}.n{animation:n 4s infinite}.no{animation:no 12s infinite}
@keyframes n{0%,22%,100%{opacity:0}4%{opacity:1}}
@keyframes no{0%,18%,100%{opacity:0}2%,12%{opacity:1}}
""" + css_roles
    return svg(t, height, "Manh Nhu Pham Quang - AI Engineer", css, "\n".join(body))


def fetch_days():
    """Return [(date, count, level)] from the public contribution calendar."""
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as res:
        page = res.read().decode()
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


def commits(t, days):
    height, hx, hy, ox, oy = 450, 14, 4.5, 118, 118
    faces_by_level = [(c, mix(c, t.shade, t.sides[0]), mix(c, t.shade, t.sides[1])) for c in t.levels]
    peak = max(c for _, c, _ in days) or 1
    first = days[0][0]
    bars, glow, labels = [], [], []
    month = None
    for date, count, level in sorted(days, key=lambda d: ((d[0] - first).days // 7 + (d[0] - first).days % 7, d[0])):
        week, dow = divmod((date - first).days, 7)
        h = 3 + (78 * math.sqrt(count / peak) if count else 0)
        x, y = ox + (week - dow) * hx, oy + (week + dow) * hy
        w, d = hx * .88, hy * .88
        top, left, right = faces_by_level[level]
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
                labels.append(f'<text x="{ox + (week - 7) * hx:.0f}" y="{oy + (week + 7) * hy + 12:.0f}" font-size="11" fill="{t.muted}" text-anchor="middle">{date:%b}</text>')
            month = date.month

    current, best = streaks(days)
    top_day = max(days, key=lambda d: d[1])
    stat = lambda x, y, value, label: (
        f'<text x="{x}" y="{y}" font-size="34" font-weight="800" fill="{t.number}" {t.number_glow}>{value}</text>'
        f'<text x="{x}" y="{y + 20}" font-size="12" fill="{t.muted}">{label}</text>')
    body = [
        f'<g class="pulse" fill="{t.ramp[0]}" filter="url(#blur)">{"".join(glow)}</g>', *bars, *labels,
        stat(520, 62, f"{sum(c for _, c, _ in days):,}", "contributions, last year"),
        stat(735, 62, f"{top_day[1]}", f"best day, {top_day[0]:%b} {top_day[0].day}"),
        stat(40, 378, f"{current}d", "current streak"),
        stat(180, 378, f"{best}d", "longest streak"),
        stat(320, 378, f"{days[-1][1]}", f"on {days[-1][0]:%b} {days[-1][0].day}"),
        f'<text x="864" y="432" font-size="11" fill="{t.muted}" text-anchor="end">updated {dt.datetime.now(TZ):%b %d, %H:%M} GMT+7</text>',
    ]
    css = f"""
.bar{{animation:drop .7s cubic-bezier(.2,.9,.3,1.2) backwards}}
@keyframes drop{{from{{transform:translateY(-90px);opacity:0}}}}
.pulse{{opacity:{t.haze};animation:fade 1.5s 1s backwards,pulse 3.5s 2.5s ease-in-out infinite}}
@keyframes fade{{from{{opacity:0}}}}
@keyframes pulse{{50%{{opacity:{t.haze / 2:.2f}}}}}
""" + "".join(
        f".t{i}{{animation:w{i} 6s linear infinite}}@keyframes w{i}{{0%,12%,100%{{fill:{c}}}5%{{fill:{t.sweep[i > 0]}}}}}"
        for i, c in enumerate(t.levels))
    return svg(t, height, "GitHub contributions over the last year as a glowing 3D skyline", css, "\n".join(body))


def stack(t):
    row, height = 52, 40 + 52 * len(STACK)
    body, k = [], 0
    for i, (group, items) in enumerate(STACK):
        y = 24 + i * row
        body.append(f'<text x="36" y="{y + 25}" font-size="14" font-weight="700" fill="{t.accent}" letter-spacing="2">{group}</text>')
        x = 150
        for item in items:
            width = len(item) * 9.6 + 36
            body.append(
                f'<rect x="{x}" y="{y}" width="{width:.0f}" height="38" rx="8" fill="{t.card}" stroke="{mix(t.card, t.ramp[0], .45)}"/>'
                f'<rect class="lit" style="animation-delay:{k * .35:.2f}s" x="{x}" y="{y}" width="{width:.0f}" height="38" rx="8" fill="{t.ramp[0]}" fill-opacity=".18" stroke="{t.ramp[1]}" stroke-width="2" filter="url(#glow)"/>'
                f'<text x="{x + width / 2:.0f}" y="{y + 25}" font-size="16" fill="{t.text}" text-anchor="middle" textLength="{len(item) * 9.6:.0f}">{item}</text>')
            x += round(width) + 12
            k += 1
    css = f".lit{{opacity:0;animation:lit {k * .35:.2f}s ease-in-out infinite}}@keyframes lit{{0%,45%,100%{{opacity:0}}15%{{opacity:1}}}}"
    names = ", ".join(name for _, items in STACK for name in items)
    return svg(t, height, f"Tech stack: {names}", css, "\n".join(body))


if __name__ == "__main__":
    if sys.argv[1:] == ["live"]:
        days = fetch_days()
        out, images = ROOT / "dist", {"commits": lambda t: commits(t, days)}
    else:
        out, images = ROOT / "assets", {"header": header, "stack": stack}
    out.mkdir(exist_ok=True)
    for name, draw in images.items():
        for theme, t in THEMES.items():
            path = out / f"{name}-{theme}.svg"
            path.write_text(draw(t), encoding="utf-8")
            print(f"{out.name}/{path.name}  {path.stat().st_size // 1024} KB")
