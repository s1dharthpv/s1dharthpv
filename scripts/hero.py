"""Animated hero: ERPNext at the centre, the apps around it, data flowing outward.

Handles 1 to MAX_HERO_APPS apps, spaced evenly clockwise from the top in the order given. Pure SVG + CSS
(no scripts). Base styles are the still picture, so viewers with reduced motion see it without movement.
"""
import math
from pathlib import Path

from common import MAX_HERO_APPS, THEMES, count_word

W, H = 1200, 380
CX, CY, R = 905, 190, 128
CENTER_R = 46


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def label_pos(sin_a, cos_a, x, y):
    """Where the two label lines go, and how they anchor, so nothing crosses the ring or the name."""
    if abs(sin_a) < 0.25:  # near the top or bottom: centred above or below
        if cos_a > 0:
            return x, y - 38, y - 20, "middle"
        return x, y + 38, y + 56, "middle"
    if sin_a > 0:
        return x + 22, y - 2, y + 17, "start"
    return x - 22, y - 2, y + 17, "end"


def build_one(name, c, apps):
    shown = apps[:MAX_HERO_APPS]
    n = len(shown)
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
    parts = []
    for i, app in enumerate(shown):
        ang = math.radians(-90 + 360 * i / n)
        sin_a, cos_a = math.cos(ang), -math.sin(ang)  # sin_a: right is positive; cos_a: up is positive
        x, y = CX + R * math.cos(ang), CY + R * math.sin(ang)
        colour = c[app["accent"]]
        sx, sy = CX + (CENTER_R + 4) * math.cos(ang), CY + (CENTER_R + 4) * math.sin(ang)
        ex, ey = CX + (R - 16) * math.cos(ang), CY + (R - 16) * math.sin(ang)
        lx, y1, y2, anchor = label_pos(sin_a, cos_a, x, y)
        css.append(f"#halo{i}{{animation-delay:{round(i * 0.7, 1)}s}} #spoke{i}{{animation-delay:{round(i * 0.25, 2)}s}}")
        parts.append(
            f'<line id="spoke{i}" class="spoke" x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{colour}"/>'
            f'<circle id="halo{i}" class="halo" cx="{x:.1f}" cy="{y:.1f}" r="22" fill="{colour}" style="opacity:.22"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{colour}"/>'
            f'<text class="t" x="{lx:.1f}" y="{y1:.1f}" font-size="20" font-weight="600" text-anchor="{anchor}">{esc(app["name"])}</text>'
            f'<text class="m" x="{lx:.1f}" y="{y2:.1f}" font-size="16" text-anchor="{anchor}">{esc(app["stage"])}</text>'
        )
    total = len(apps)
    noun = "app" if total == 1 else "apps"
    more = (
        f'<text class="m" x="66" y="322" font-size="17">{n} shown here, all {total} in the dashboard below.</text>'
        if total > n
        else ""
    )
    desc = "ERPNext at the centre with " + ", ".join(f"{a['name']} ({a['stage']})" for a in shown) + " around it."
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">
<title id="title">Sidharth P V, Frappe / ERPNext developer</title>
<desc id="desc">{esc(desc)}</desc>
<style>{''.join(css)}</style>
<text class="t" x="64" y="160" font-size="64" font-weight="700">Sidharth P V</text>
<text class="m" x="66" y="210" font-size="30">Frappe / ERPNext developer</text>
<text class="m" x="66" y="256" font-size="22">{count_word(total)} {noun} around one ERPNext.</text>
<text class="m" x="66" y="292" font-size="20">Kochi, India</text>
{more}
<circle class="ring" cx="{CX}" cy="{CY}" r="{R}"/>
<circle class="pulse" cx="{CX}" cy="{CY}" r="{CENTER_R}"/>
{''.join(parts)}
<circle class="centre" cx="{CX}" cy="{CY}" r="{CENTER_R}"/>
<text class="t" x="{CX}" y="{CY + 7}" font-size="21" font-weight="700" text-anchor="middle">ERPNext</text>
</svg>
"""
    return svg


def build(apps, outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    for name, palette in THEMES.items():
        (out / f"hero-{name}.svg").write_text(build_one(name, palette, apps))
