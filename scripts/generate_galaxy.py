"""
Gera assets/galaxy-banner.svg: galáxia espiral em ASCII, colorida e girando,
com o nome por cima. Roda uma vez (python scripts/generate_galaxy.py); não
depende de API nenhuma.

Como a animação fica lisa:
- cada frame é a mesma nuvem de partículas girada um pouquinho;
- os frames fazem crossfade (dois sempre se misturando), então não há "salto";
- a galáxia tem simetria de 2 braços, então meia volta já fecha o loop.
"""

import math
import os
import random

OUT = os.environ.get("OUT", "assets/galaxy-banner.svg")
N = 90          # frames por meia volta
T = 30.0        # segundos por meia volta (volta inteira = 60s)

random.seed(11)
COLS, ROWS = 112, 40
CW, CH = 9.0, 12.6           # tamanho da célula (px)
FS = 14                      # fonte
VW, VH = 1100, 560           # viewBox
OX = (VW - COLS * CW) / 2    # origem da grade
OY = 34
cx, cy = COLS / 2, ROWS / 2 + 2
TILT, ROT, SCALE = 0.62, 0.35, 1.45

RAMP = " .:-=+*#%@"
PALETTE = ["#fffaf0", "#ffe3a3", "#ffc879", "#f3d9b0", "#cdb89a",
           "#a9c8ff", "#7fb0f5", "#5b93e6", "#3d6fc4"]


def color_idx(v, r):
    if r < 2.2 and v > 3:
        return 0
    if r < 3.5:
        return 1 if v > 1 else 2
    if r < 6:
        return 3 if v > 0.6 else 4
    if r < 10:
        return 5 if v > 0.4 else 6
    if r < 15:
        return 7
    return 8


# partículas fixas: (raio, ângulo, peso)
P = []
for arm in range(2):
    off = arm * math.pi
    for _ in range(12000):
        t = random.random() * 3.0 * math.pi
        r = 1.4 * math.exp(0.25 * t)
        a = t + off + random.gauss(0, 0.11)
        rr = r + random.gauss(0, 0.35 + r * 0.04)
        P.append((rr, a, 0.3 * math.exp(-r / 12)))
for _ in range(5000):   # disco difuso
    P.append((abs(random.gauss(0, 9)), random.random() * 6.2832, 0.02))
for _ in range(10000):  # bojo
    P.append((abs(random.gauss(0, 1.3)), random.random() * 6.2832, 0.5))


def frame(phi):
    g = [[0.0] * COLS for _ in range(ROWS)]
    rw = [[0.0] * COLS for _ in range(ROWS)]
    cr, sr = math.cos(ROT), math.sin(ROT)
    for r, a, w in P:
        a2 = a + phi
        px, py = r * math.cos(a2) * SCALE, r * math.sin(a2) * SCALE
        x = px * cr - py * sr
        y = (px * sr + py * cr) * TILT
        xi, yi = int(round(cx + x * 2.1)), int(round(cy + y))
        if 0 <= xi < COLS and 0 <= yi < ROWS:
            g[yi][xi] += w
            rw[yi][xi] += r * w
    lines = []
    for yi in range(ROWS):
        segs = []  # (classe ou None, texto)
        for xi in range(COLS):
            v = g[yi][xi]
            if v <= 0.04:
                ch, c = " ", None
            else:
                k = min(len(RAMP) - 1, int(math.log1p(v * 2) * 2.0) + 1)
                ch, c = RAMP[k], color_idx(v, rw[yi][xi] / v)
            if segs and segs[-1][0] == c:
                segs[-1][1] += ch
            else:
                segs.append([c, ch])
        if all(c is None for c, _ in segs):
            lines.append(None)
            continue
        # linha inteira com textLength => cada caractere cai exatamente na grade
        body = "".join(s if c is None else f'<tspan class="c{c}">{s}</tspan>' for c, s in segs)
        y = OY + yi * CH + CH * 0.8
        lines.append(f'<text x="{OX:.1f}" y="{y:.1f}" textLength="{COLS * CW:.0f}" lengthAdjust="spacing">{body}</text>')
    return lines


def main():
    rnd = random.Random(5)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {VW} {VH}" width="{VW}" height="{VH}">']
    o.append('''<defs>
<radialGradient id="bg" cx="50%" cy="58%" r="75%"><stop offset="0" stop-color="#0f2140"/><stop offset=".5" stop-color="#07101f"/><stop offset="1" stop-color="#02050b"/></radialGradient>
<radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".38"/><stop offset=".35" stop-color="#4f8cff" stop-opacity=".14"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
<radialGradient id="veil" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#02050b" stop-opacity=".78"/><stop offset=".6" stop-color="#02050b" stop-opacity=".45"/><stop offset="1" stop-color="#02050b" stop-opacity="0"/></radialGradient>
<linearGradient id="tail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".95"/></linearGradient>
<linearGradient id="line" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4fa3ff" stop-opacity="0"/><stop offset=".5" stop-color="#9fd0ff"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></linearGradient>
<clipPath id="frame"><rect width="100%" height="100%" rx="16"/></clipPath>
<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>''')
    fade = 100 / N
    o.append(f'''<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace;font-size:{FS}px;white-space:pre}}
{"".join(f".c{i}{{fill:{c}}}" for i, c in enumerate(PALETTE))}
.f{{opacity:0;animation:xf {T}s linear infinite}}
@keyframes xf{{0%{{opacity:0}}{fade:.4f}%{{opacity:1}}{2 * fade:.4f}%{{opacity:1}}{3 * fade:.4f}%{{opacity:0}}100%{{opacity:0}}}}
.s{{animation:tw ease-in-out infinite alternate}}
@keyframes tw{{from{{opacity:.12}}to{{opacity:1}}}}
.h{{animation:pulse 5s ease-in-out infinite alternate;transform-origin:center;transform-box:fill-box}}
@keyframes pulse{{from{{opacity:.65;transform:scale(.94)}}to{{opacity:1;transform:scale(1.06)}}}}
.shoot{{animation:shoot 9s ease-in infinite;opacity:0}}
@keyframes shoot{{0%{{transform:translate(0,0);opacity:0}}2%{{opacity:1}}9%{{transform:translate(-420px,190px);opacity:0}}100%{{opacity:0;transform:translate(-420px,190px)}}}}
.title{{font-size:58px;font-weight:700;letter-spacing:6px}}
.g1{{animation:gl1 3.2s steps(1) infinite}}
.g2{{animation:gl2 3.2s steps(1) infinite}}
@keyframes gl1{{0%,100%{{transform:translate(-2px,0)}}92%{{transform:translate(-6px,1px)}}95%{{transform:translate(3px,-1px)}}}}
@keyframes gl2{{0%,100%{{transform:translate(2px,0)}}92%{{transform:translate(6px,-1px)}}95%{{transform:translate(-3px,1px)}}}}
.sub{{font-size:17px;letter-spacing:7px;fill:#9cc8ff}}
</style>''')
    o.append('<g clip-path="url(#frame)">')
    o.append('<rect width="100%" height="100%" fill="url(#bg)"/>')
    for _ in range(170):
        x, y = rnd.uniform(6, VW - 6), rnd.uniform(6, VH - 6)
        ch = rnd.choice(["."] * 5 + ["·", "+", "*", "✦"])
        c = rnd.choice(["#ffffff", "#cfe0ff", "#ffe9c4", "#dfe8ff"])
        o.append(f'<text class="s" x="{x:.0f}" y="{y:.0f}" fill="{c}" style="font-size:{rnd.choice([8, 9, 10, 12])}px;'
                 f'animation-duration:{rnd.uniform(1.2, 4.5):.2f}s;animation-delay:{-rnd.uniform(0, 4):.2f}s">{ch}</text>')
    gx, gy = OX + cx * CW, OY + cy * CH
    o.append(f'<ellipse class="h" cx="{gx:.0f}" cy="{gy:.0f}" rx="{COLS * CW * 0.42:.0f}" ry="{ROWS * CH * 0.4:.0f}" fill="url(#halo)"/>')
    for i in range(N):
        delay = i * T / N - T
        o.append(f'<g class="f" style="animation-delay:{delay:.3f}s">')
        o.extend(l for l in frame(-math.pi * i / N) if l)
        o.append('</g>')
    # estrelas cadentes
    for sx, sy, d in [(VW - 60, 40, 0), (VW - 300, 20, -4.5)]:
        o.append(f'<g class="shoot" style="animation-delay:{d}s"><line x1="{sx}" y1="{sy}" x2="{sx + 110}" y2="{sy - 50}" '
                 f'stroke="url(#tail)" stroke-width="1.6" transform="rotate(180 {sx} {sy})"/><circle cx="{sx}" cy="{sy}" r="2" fill="#fff"/></g>')
    # nome por cima
    ty = 92
    o.append(f'<ellipse cx="{VW / 2}" cy="{ty - 10}" rx="420" ry="80" fill="url(#veil)"/>')
    name = "HENRIQUE KÜMMEL"
    o.append(f'<text class="title g1" x="50%" y="{ty}" text-anchor="middle" fill="#ff6b4a" opacity=".5">{name}</text>')
    o.append(f'<text class="title g2" x="50%" y="{ty}" text-anchor="middle" fill="#4fc3ff" opacity=".55">{name}</text>')
    o.append(f'<text class="title" x="50%" y="{ty}" text-anchor="middle" fill="#f2f7ff" filter="url(#glow)">{name}</text>')
    o.append(f'<text class="sub" x="50%" y="{ty + 34}" text-anchor="middle">SOFTWARE DEVELOPER</text>')
    o.append(f'<rect x="{VW / 2 - 190}" y="{ty + 48}" width="380" height="1.5" fill="url(#line)"/>')
    o.append('</g>')
    o.append(f'<rect x=".5" y=".5" width="{VW - 1}" height="{VH - 1}" rx="16" fill="none" stroke="#1b2a4a"/>')
    o.append('</svg>')
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    print(OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
