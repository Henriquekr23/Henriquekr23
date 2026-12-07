"""
Gera assets/about.svg: painel "About me" no tema da galáxia, com um planeta
em ASCII girando à esquerda e um terminal que digita as informações à direita.
Edite LINES e rode: python scripts/generate_about.py
"""

import math
import os

OUT = os.environ.get("OUT", "assets/about.svg")

LINES = [
    ("cmd", "whoami"),
    ("key", "name", "Henrique Kümmel"),
    ("key", "role", "Software Developer @ Polícia Federal"),
    ("key", "study", "Computer Science @ Universidade Católica de Brasília"),
    ("key", "stack", "Python · Oracle APEX · PL/SQL · Docker · Linux"),
    ("key", "mission", "always exploring new tech and improving my craft"),
    ("key", "orbit", "fascinated by the universe and its galaxies"),
    ("cmd", "ping --socials"),
]

W, H = 860, 270
FONT = 'ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono","DejaVu Sans Mono",monospace'
RAMP = " .:-=+*#%@"


def planet_frames(n=36, cols=40, rows=17):
    SX, SY = 9.6, 6.4  # raio em colunas/linhas (células são mais altas que largas)
    """Planeta com anel, iluminado de lado, com faixas que giram."""
    frames = []
    for f in range(n):
        spin = 2 * math.pi * f / n
        grid = [[(" ", None)] * cols for _ in range(rows)]
        # anel (atrás e na frente)
        ring = {}
        for k in range(900):
            a = 2 * math.pi * k / 900
            for rr in (1.5, 1.68):
                x, y = rr * math.cos(a), rr * math.sin(a) * 0.28
                x, y = x * math.cos(-0.3) - y * math.sin(-0.3), x * math.sin(-0.3) + y * math.cos(-0.3)
                xi, yi = int(round(cols / 2 + x * SX)), int(round(rows / 2 + y * SY))
                if 0 <= xi < cols and 0 <= yi < rows:
                    ring[(xi, yi)] = (math.sin(a) > 0)  # True = frente
        for yi in range(rows):
            for xi in range(cols):
                nx, ny = (xi - cols / 2 + 0.5) / SX, (yi - rows / 2 + 0.5) / SY
                d = nx * nx + ny * ny
                on_ring = (xi, yi) in ring
                if d <= 1:
                    nz = math.sqrt(1 - d)
                    light = max(0, -0.55 * nx - 0.35 * ny + 0.75 * nz)
                    lon = math.atan2(nx, nz) + spin
                    band = 0.5 + 0.5 * math.sin(ny * 9 + math.sin(lon * 2) * 0.8)
                    v = (0.22 + 0.78 * light) * (0.6 + 0.4 * band)
                    ch = RAMP[min(9, max(1, int(v * 9.5)))]
                    col = "a" if band > 0.6 else "b"
                    if on_ring and ring[(xi, yi)]:
                        ch, col = "-", "r"
                    grid[yi][xi] = (ch, col)
                elif on_ring:
                    grid[yi][xi] = ("-" if abs(ny) > 0.05 else "=", "r")
        frames.append(grid)
    return frames


def main():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">']
    o.append('''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1a33"/><stop offset="1" stop-color="#02050b"/></linearGradient>
<radialGradient id="pglow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#ffd98a" stop-opacity=".16"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>
</defs>''')
    n, T = 36, 9.0
    fade = 100 / n
    o.append(f'''<style>
text{{font-family:{FONT};white-space:pre}}
.p{{font-size:11.5px}} .a{{fill:#e9d3a2}} .b{{fill:#c79a5e}} .r{{fill:#d8c69a}}
.f{{opacity:0;animation:xf {T}s linear infinite}}
@keyframes xf{{0%{{opacity:0}}{0.35 * fade:.3f}%{{opacity:1}}{fade:.3f}%{{opacity:1}}{1.35 * fade:.3f}%{{opacity:0}}100%{{opacity:0}}}}
.ln{{font-size:13.5px;opacity:0;animation:in .4s ease-out forwards}}
@keyframes in{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:none}}}}
.cur{{animation:bl 1s steps(1) infinite}}
@keyframes bl{{50%{{opacity:0}}}}
</style>''')
    o.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/>')
    for k in range(50):
        o.append(f'<circle cx="{(k * 137) % W}" cy="{(k * 59) % H}" r=".6" fill="#fff" opacity="{0.1 + (k % 4) * 0.08:.2f}"/>')
    # janela de terminal
    o.append(f'<rect x="0" y="0" width="{W}" height="30" rx="14" fill="#07101f"/><rect x="0" y="16" width="{W}" height="14" fill="#07101f"/>')
    for i, c in enumerate(["#ff5f57", "#febc2e", "#28c840"]):
        o.append(f'<circle cx="{20 + i * 18}" cy="15" r="5.5" fill="{c}"/>')
    o.append(f'<text x="{W / 2}" y="19" text-anchor="middle" font-size="12" fill="#5a7099">henrique@galaxy:~ — about.sh</text>')
    # planeta
    cols, rows = 40, 17
    cw, ch, px, py = 7.0, 12.0, 22, 42
    o.append(f'<ellipse cx="{px + cols * cw / 2}" cy="{py + rows * ch / 2}" rx="150" ry="110" fill="url(#pglow)"/>')
    for i, grid in enumerate(planet_frames(n, cols, rows)):
        o.append(f'<g class="f p" style="animation-delay:{i * T / n - T:.3f}s">')
        for yi, row in enumerate(grid):
            segs = []
            for c, cl in row:
                if segs and segs[-1][0] == cl:
                    segs[-1][1] += c
                else:
                    segs.append([cl, c])
            if all(cl is None for cl, _ in segs):
                continue
            body = "".join(s if cl is None else f'<tspan class="{cl}">{s}</tspan>' for cl, s in segs)
            o.append(f'<text x="{px}" y="{py + yi * ch + 10:.0f}" textLength="{cols * cw:.0f}" lengthAdjust="spacing">{body}</text>')
        o.append('</g>')
    # terminal
    x0, y = 330, 66
    for i, ln in enumerate(LINES):
        d = 0.3 + i * 0.35
        if ln[0] == "cmd":
            if i:
                y += 6
            o.append(f'<text class="ln" x="{x0}" y="{y}" style="animation-delay:{d:.2f}s"><tspan fill="#4fc3ff">❯</tspan> <tspan fill="#f2f7ff">{ln[1]}</tspan></text>')
        else:
            o.append(f'<text class="ln" x="{x0}" y="{y}" style="animation-delay:{d:.2f}s"><tspan fill="#6ea8ff">{ln[1]:<8}</tspan><tspan fill="#3d5577">: </tspan><tspan fill="#e6eefc">{ln[2]}</tspan></text>')
        y += 23
    last = 0.3 + len(LINES) * 0.35
    o.append(f'<text class="ln" x="{x0 + 132}" y="{y - 23}" style="animation-delay:{last:.2f}s"><tspan class="cur" fill="#f2f7ff">█</tspan></text>')
    o.append(f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="#1b2a4a"/>')
    o.append('</svg>')
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(o))
    print(OUT, os.path.getsize(OUT) // 1024, "KB")


if __name__ == "__main__":
    main()
