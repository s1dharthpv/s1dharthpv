"""Fleet status dashboard: one tile per app with its latest tag, stars and how recently it was pushed.

Tiles are laid out five to a row and wrap, so any number of apps fits.
"""
import math
from datetime import datetime, timezone
from pathlib import Path

from common import THEMES

TW, TH, GAP, X0, PER_ROW = 208, 158, 16, 48, 5
HEADER = 78


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_one(c, apps, stamp):
    rows = (len(apps) + PER_ROW - 1) // PER_ROW
    total_w = X0 * 2 + PER_ROW * TW + (PER_ROW - 1) * GAP
    total_h = HEADER + rows * TH + (rows - 1) * GAP + 28
    css = [
        f".t{{fill:{c['text']}}} .m{{fill:{c['muted']}}}",
        "text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif}",
        ".v{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}",
        f".card{{fill:{c['card']};stroke:{c['stroke']};stroke-width:1.5}}",
        "@media (prefers-reduced-motion:no-preference){.led{animation:led 2.4s ease-in-out infinite}"
        "@keyframes led{0%,100%{opacity:1}50%{opacity:.35}}}",
    ]
    tiles = []
    for i, a in enumerate(apps):
        x = X0 + (i % PER_ROW) * (TW + GAP)
        y0 = HEADER + (i // PER_ROW) * (TH + GAP)
        accent = c[a["accent"]]
        led = c["led_ok"] if a["days"] <= 30 else c["led_mid"] if a["days"] <= 90 else c["grey"]
        led_class = "led" if a["days"] <= 30 else ""
        digits = str(a["stars"])
        scx, scy = x + TW - 18 - len(digits) * 9.5 - 12, y0 + 40
        pts = []
        for k in range(10):
            ang = math.radians(-90 + 36 * k)
            rad = 8 if k % 2 == 0 else 3.4
            pts.append(f"{scx + rad * math.cos(ang):.1f},{scy + rad * math.sin(ang):.1f}")
        star = (
            f'<polygon points="{" ".join(pts)}" fill="{c["muted"]}"/>'
            f'<text class="m" x="{x + TW - 18}" y="{y0 + 46}" font-size="16" font-weight="600" text-anchor="end">{digits}</text>'
        )
        version_size = 28 if len(a["version"]) <= 8 else 18
        name = a["name"] if len(a["name"]) <= 22 else a["name"][:21] + "..."
        name_size = 20 if len(name) <= 10 else 18 if len(name) <= 12 else 16 if len(name) <= 15 else 14
        tiles.append(
            f'<g><rect class="card" x="{x}" y="{y0}" width="{TW}" height="{TH}" rx="12"/>'
            f'<rect x="{x + 18}" y="{y0 + 16}" width="34" height="5" rx="2.5" fill="{accent}"/>'
            f'<text class="t" x="{x + 18}" y="{y0 + 46}" font-size="{name_size}" font-weight="700">{esc(name)}</text>'
            f'<text class="t v" x="{x + 18}" y="{y0 + 80}" font-size="{version_size}" font-weight="700">{esc(a["version"])}</text>'
            f'<text class="m" x="{x + 18}" y="{y0 + 99}" font-size="13">{esc(a["caption"])}</text>'
            f'<circle class="{led_class}" cx="{x + 22}" cy="{y0 + 122}" r="5" fill="{led}"/>'
            f'<text class="t" x="{x + 36}" y="{y0 + 127}" font-size="14">{esc(a["pushed"])}</text>'
            f'<text class="m" x="{x + 18}" y="{y0 + 148}" font-size="13">{esc(a["compat"])}</text>{star}</g>'
        )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {total_h}" width="{total_w}" height="{total_h}" role="img" aria-labelledby="title desc">
<title id="title">Fleet status</title>
<desc id="desc">One tile per app with its latest version, stars and how recently it was updated. Generated from the GitHub API on {stamp}.</desc>
<style>{''.join(css)}</style>
<text class="t" x="{X0 + 2}" y="48" font-size="24" font-weight="700">Fleet status</text>
<text class="m" x="{total_w - X0 - 2}" y="48" font-size="15" text-anchor="end">live from GitHub, updated {stamp}</text>
{''.join(tiles)}
</svg>
"""


def build(apps, outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    for name, palette in THEMES.items():
        (out / f"fleet-{name}.svg").write_text(build_one(palette, apps, stamp))
