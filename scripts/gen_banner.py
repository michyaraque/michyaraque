"""Generates the profile banner in dark and light variants.

The pixel grid on the right is a literal low-rank matrix: the sum of two
outer products (u1 v1^T + u2 v2^T), i.e. a rank-2 "LoRA update" drawn as pixels.
"""
import math, sys, os

out = sys.argv[1]

COLS, ROWS, CELL, GAP = 16, 8, 16, 4
STEP = CELL + GAP
GX, GY = 1136 - COLS * STEP + GAP, 76

u1 = [math.sin(0.55 * i + 0.4) for i in range(ROWS)]
v1 = [math.cos(0.38 * j) for j in range(COLS)]
u2 = [math.cos(0.9 * i + 1.1) for i in range(ROWS)]
v2 = [math.sin(0.6 * j + 2.0) for j in range(COLS)]
M = [[u1[i] * v1[j] + 0.6 * u2[i] * v2[j] for j in range(COLS)] for i in range(ROWS)]
peak = max(abs(x) for r in M for x in r)

THEMES = {
    "dark": dict(bg="#0b0f14", border="#1f2630", fg="#e8ecf1", muted="#8b96a5",
                 faint="#4a5463", accent="#7fd8b0", cell="#7fd8b0", neg="#e9a46a"),
    "light": dict(bg="#fbfaf7", border="#e6e2d9", fg="#15191f", muted="#5b6470",
                  faint="#a7adb6", accent="#1e7a56", cell="#1e7a56", neg="#b8641f"),
}

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'SFMono-Regular', 'Cascadia Code', Consolas, 'Liberation Mono', monospace"


def build(t):
    cells = []
    n = 0
    for i in range(ROWS):
        for j in range(COLS):
            val = M[i][j] / peak
            op = 0.10 + 0.85 * abs(val)
            color = t["cell"] if val >= 0 else t["neg"]
            x, y = GX + j * STEP, GY + i * STEP
            anim = ""
            if (i * 7 + j * 3) % 11 == 0:
                n += 1
                anim = f' class="p" style="animation-delay:{(n * 0.37) % 4:.2f}s"'
            cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" '
                         f'fill="{color}" fill-opacity="{op:.2f}"{anim}/>')
    cells = "\n    ".join(cells)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="320" viewBox="0 0 1200 320" role="img" aria-labelledby="t d">
  <title id="t">Michael Araque</title>
  <desc id="d">LLMs, LoRA fine-tuning and AI agents. The grid is a rank-2 matrix drawn as pixels.</desc>
  <style>
    .p {{ animation: pulse 4s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .25; }} }}
    .cur {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ .p, .cur {{ animation: none; }} }}
  </style>
  <rect x="0.5" y="0.5" width="1199" height="319" rx="18" fill="{t["bg"]}" stroke="{t["border"]}"/>

  <text x="64" y="92" font-family="{MONO}" font-size="15" letter-spacing="1.5" fill="{t["accent"]}">~/michyaraque</text>
  <text x="64" y="168" font-family="{SANS}" font-size="62" font-weight="600" letter-spacing="-1.5" fill="{t["fg"]}">Michael Araque</text>
  <text x="66" y="214" font-family="{SANS}" font-size="23" fill="{t["muted"]}">LLMs, LoRA fine-tuning and AI agents.</text>
  <text x="66" y="246" font-family="{SANS}" font-size="23" fill="{t["muted"]}">Rust and TypeScript for everything around them.</text>
  <text x="66" y="276" font-family="{MONO}" font-size="14" fill="{t["faint"]}">$ training adapters on a local GPU<tspan class="cur" fill="{t["accent"]}"> ▍</tspan></text>

  <g>
    {cells}
  </g>
  <text x="1136" y="270" text-anchor="end" font-family="{MONO}" font-size="14" fill="{t["faint"]}">ΔW = B·A   rank 2</text>
</svg>
'''


for name, theme in THEMES.items():
    with open(os.path.join(out, f"header-{name}.svg"), "w", encoding="utf-8") as f:
        f.write(build(theme))
print("ok")
