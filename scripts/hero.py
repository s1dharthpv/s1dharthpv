"""Generate the animated hero for the GitHub profile (light and dark).

ERPNext sits at the centre; the five apps sit around it in lifecycle order, clockwise from the top:
go-live, daily entry, handover, shop floor, year end. Dashed lines flow outward from the centre and a
soft ring pulses. Pure SVG + CSS (no scripts). Base styles are the still picture, so viewers with
reduced motion see it without movement.

Usage: python3 scripts/hero.py assets
"""
import math
import sys
from pathlib import Path

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "assets")
W, H = 1200, 360
CX, CY, R = 905, 180, 128
CENTER_R = 46

APPS = [
    ("Launch Check", "go-live", "green"),
    ("Prefill", "daily entry", "violet"),
    ("Fieldbook", "handover", "amber"),
    ("Floorgraph", "shop floor", "orange"),
    ("Closeout", "year end", "blue"),
]

THEMES = {
    "light": dict(
        text="#1f2328", muted="#59636e", ring="#d0d7de", centre="#f6f8fa", centre_stroke="#0969da",
        green="#1a7f37", violet="#8250df", amber="#9a6700", orange="#bc4c00", blue="#0969da",
    ),
    "dark": dict(
        text="#e6edf3", muted="#9198a1", ring="#30363d", centre="#161b22", centre_stroke="#58a6ff",
        green="#3fb950", violet="#a371f7", amber="#d29922", orange="#f0883e", blue="#58a6ff",
    ),
}


def node_xy(i):
    ang = math.radians(-90 + 72 * i)
    return CX + R * math.cos(ang), CY + R * math.sin(ang), ang


def label_pos(i, x, y):
    """Where the two label lines go, and how they anchor, so nothing crosses the ring or the name."""
    if i == 0:  # top: above the node
        return x, y - 38, y - 20, "middle"
    if i in (1, 2):  # right side: text to the right
        return x + 22, y - 2, y + 17, "start"
    return x - 22, y - 2, y + 17, "end"  # left side: text to the left


def build(name, c):
    css = [
        f".t{{fill:{c['text']}}} .m{{fill:{c['muted']}}}",
        "text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif}",
        f".ring{{fill:none;stroke:{c['ring']};stroke-width:1.5;stroke-dasharray:2 7}}",
        f".centre{{fill:{c['centre']};stroke:{c['centre_stroke']};stroke-width:2.5}}",
        ".spoke{fill:none;stroke-width:2.2;stroke-linecap:round;stroke-dasharray:3 9;opacity:.85}",
        ".pulse{fill:none;stroke-width:2;opacity:0}",
        "@media (prefers-reduced-motion:no-preference){",
        ".spoke{animation:flow 1.6s linear infinite}",
        "@keyframes flow{to{stroke-dashoffset:-12}}",
        f".pulse{{stroke:{c['centre_stroke']};transform-origin:{CX}px {CY}px;animation:pulse 4.2s ease-out infinite}}",
        f"@keyframes pulse{{0%{{transform:scale(1);opacity:.55}}100%{{transform:scale({round((R + 18) / CENTER_R, 2)});opacity:0}}}}",
        ".halo{animation:halo 3.4s ease-in-out infinite}",
        "@keyframes halo{0%,100%{opacity:.18}50%{opacity:.42}}",
        "}",
    ]
    for i, (_n, _d, col) in enumerate(APPS):
        css.append(f".c{i}{{fill:{c[col]};stroke:{c[col]}}}")
        css.append(f"#halo{i}{{animation-delay:{round(i * 0.7, 1)}s}} #spoke{i}{{animation-delay:{round(i * 0.25, 2)}s}}")

    parts = []
    for i, (app, when, col) in enumerate(APPS):
        x, y, ang = node_xy(i)
        # spoke from the centre edge to just before the node
        sx, sy = CX + (CENTER_R + 4) * math.cos(ang), CY + (CENTER_R + 4) * math.sin(ang)
        ex, ey = CX + (R - 16) * math.cos(ang), CY + (R - 16) * math.sin(ang)
        lx, y1, y2, anchor = label_pos(i, x, y)
        parts.append(
            f'<line id="spoke{i}" class="spoke" x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{c[col]}"/>'
            f'<circle id="halo{i}" class="halo c{i}" cx="{x:.1f}" cy="{y:.1f}" r="22" style="stroke:none;opacity:.22"/>'
            f'<circle class="c{i}" cx="{x:.1f}" cy="{y:.1f}" r="11" style="stroke:none"/>'
            f'<text class="t" x="{lx:.1f}" y="{y1:.1f}" font-size="20" font-weight="600" text-anchor="{anchor}">{app}</text>'
            f'<text class="m" x="{lx:.1f}" y="{y2:.1f}" font-size="16" text-anchor="{anchor}">{when}</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">
<title id="title">Sidharth P V, Frappe / ERPNext developer</title>
<desc id="desc">ERPNext at the centre with five apps around it in lifecycle order: Launch Check at go-live, Prefill for daily entry, Fieldbook for handover, Floorgraph on the shop floor, Closeout at year end.</desc>
<style>{''.join(css)}</style>
<text class="t" x="64" y="150" font-size="64" font-weight="700">Sidharth P V</text>
<text class="m" x="66" y="200" font-size="30">Frappe / ERPNext developer</text>
<text class="m" x="66" y="246" font-size="22">Five apps around one ERPNext.</text>
<text class="m" x="66" y="282" font-size="20">Kochi, India</text>
<circle class="ring" cx="{CX}" cy="{CY}" r="{R}"/>
<circle class="pulse" cx="{CX}" cy="{CY}" r="{CENTER_R}"/>
{''.join(parts)}
<circle class="centre" cx="{CX}" cy="{CY}" r="{CENTER_R}"/>
<text class="t" x="{CX}" y="{CY + 7}" font-size="21" font-weight="700" text-anchor="middle">ERPNext</text>
</svg>
"""
    (OUT / f"hero-{name}.svg").write_text(svg)


OUT.mkdir(parents=True, exist_ok=True)
for theme_name, palette in THEMES.items():
    build(theme_name, palette)
print("hero ok")
