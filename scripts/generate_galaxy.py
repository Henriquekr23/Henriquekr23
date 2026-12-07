"""
Gera assets/galaxy-banner.svg: galáxia espiral em ASCII, colorida e girando,
com o nome por cima. Roda uma vez (python scripts/generate_galaxy.py); não
depende de API nenhuma.

Como a animação fica lisa:
- cada frame é a mesma nuvem de partículas girada um pouquinho;
- a troca de quadros é em CSS, com fusão contínua e no máximo 2 quadros visíveis;
- a galáxia tem simetria de 2 braços, então meia volta já fecha o loop.
"""

import math
import os
import random

OUT = os.environ.get("OUT", "assets/galaxy-banner.svg")
N = 160         # quadros por meia volta (~5 por segundo)
T = 30.0        # segundos por meia volta (volta inteira = 60s)

random.seed(11)
COLS, ROWS = 112, 40
CW, CH = 9.0, 12.6           # tamanho da célula (px)
FS = 15                      # 15px * 0.6em (monoespaçada) = 9px = CW                      # fonte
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
            if v <= 0.06:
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
        # cada trecho começa na sua coluna exata (x), sem textLength: bem mais leve de desenhar
        parts, col = [], 0
        for c, s in segs:
            if c is not None:
                parts.append(f'<tspan x="{OX + col * CW:.0f}" class="c{c}">{s}</tspan>')
            col += len(s)
        y = OY + yi * CH + CH * 0.8
        lines.append(f'<text y="{y:.0f}">{"".join(parts)}</text>')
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
</defs>''')
    o.append(f'''<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace;font-size:{FS}px;white-space:pre}}
{"".join(f".c{i}{{fill:{c}}}" for i, c in enumerate(PALETTE))}
.f{{opacity:0;animation:xf {T}s linear infinite}}
@keyframes xf{{0%{{opacity:0}}{100 / N:.4f}%{{opacity:1}}{200 / N:.4f}%{{opacity:1}}{200 / N + 0.0001:.4f}%{{opacity:0}}100%{{opacity:0}}}}
.s{{animation:tw steps(1) infinite}}
@keyframes tw{{0%{{opacity:.15}}25%{{opacity:.5}}50%{{opacity:1}}75%{{opacity:.5}}}}
.h{{animation:hl 10s steps(1) infinite}}
@keyframes hl{{0%{{opacity:.7}}25%{{opacity:.85}}50%{{opacity:1}}75%{{opacity:.85}}}}
.shoot{{opacity:0;animation:shoot 9s ease-in infinite}}
@keyframes shoot{{0%{{opacity:0;transform:translate(0,0)}}2%{{opacity:1}}9%{{opacity:0;transform:translate(-420px,190px)}}100%{{opacity:0;transform:translate(-420px,190px)}}}}
.g1{{animation:gl1 3.2s steps(1) infinite}}
.g2{{animation:gl2 3.2s steps(1) infinite}}
@keyframes gl1{{0%{{transform:translate(-2px,0)}}92%{{transform:translate(-6px,1px)}}95%{{transform:translate(3px,-1px)}}}}
@keyframes gl2{{0%{{transform:translate(2px,0)}}92%{{transform:translate(6px,-1px)}}95%{{transform:translate(-3px,1px)}}}}
.title{{font-size:58px;font-weight:700;letter-spacing:6px}}
.sub{{font-size:17px;letter-spacing:7px;fill:#9cc8ff}}
</style>''')
    o.append('<g>')
    o.append('<rect width="100%" height="100%" rx="16" fill="url(#bg)"/>')
    for _ in range(170):
        x, y = rnd.uniform(6, VW - 6), rnd.uniform(6, VH - 6)
        ch = rnd.choice(["."] * 5 + ["·", "+", "*", "✦"])
        c = rnd.choice(["#ffffff", "#cfe0ff", "#ffe9c4", "#dfe8ff"])
        fs, du, de = rnd.choice([8, 9, 10, 12]), rnd.uniform(1.2, 4.5), -rnd.uniform(0, 4)
        if _ < 45:
            o.append(f'<text class="s" x="{x:.0f}" y="{y:.0f}" fill="{c}" style="font-size:{fs}px;animation-duration:{du * 2:.2f}s;animation-delay:{de:.2f}s">{ch}</text>')
        else:
            o.append(f'<text x="{x:.0f}" y="{y:.0f}" fill="{c}" opacity="{rnd.uniform(.25, .8):.2f}" style="font-size:{fs}px">{ch}</text>')
    gx, gy = OX + cx * CW, OY + cy * CH
    rx, ry = COLS * CW * 0.42, ROWS * CH * 0.4
    o.append(f'<ellipse class="h" cx="{gx:.0f}" cy="{gy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#halo)"/>')
    # Cada quadro é um grupo que só existe na tela durante o seu passo.
    # A troca é feita em CSS: o navegador só redesenha quando algo muda de verdade,
    # então entre uma troca e outra a galáxia não custa nada.
    # Cada quadro surge por cima do anterior ao longo de um passo inteiro (fusão contínua)
    # e some de uma vez quando o próximo já está 100% visível: nunca mais de 2 na tela.
    for i in range(N):
        o.append(f'<g class="f" style="animation-delay:{i * T / N - T:.3f}s">')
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
    for col, op, sgn in (("#ff6b4a", .5, -1), ("#4fc3ff", .55, 1)):
        o.append(f'<text class="title {"g1" if sgn < 0 else "g2"}" x="50%" y="{ty}" text-anchor="middle" fill="{col}" opacity="{op}">{name}</text>')
    o.append(f'<text class="title" x="50%" y="{ty}" text-anchor="middle" fill="none" stroke="#9fd0ff" stroke-width="6" stroke-opacity=".12" stroke-linejoin="round">{name}</text>')
    o.append(f'<text class="title" x="50%" y="{ty}" text-anchor="middle" fill="#f2f7ff">{name}</text>')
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
