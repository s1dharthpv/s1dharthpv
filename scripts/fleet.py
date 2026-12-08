"""Generate the "Fleet status" dashboard for the GitHub profile (light and dark).

One tile per app: latest tag (or the version in code when no tag exists), stars and how recently it was
pushed. Data comes from GitHub's own API through the `gh` CLI, so no third-party service is involved.
If any call fails the script exits with an error instead of drawing wrong numbers.

Usage: python3 scripts/fleet.py OUTPUT_DIR
"""
import base64
import math
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

OWNER = "s1dharthpv"
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "out")

# (repo, display name, supported versions, accent, path of the file holding __version__)
APPS = [
    ("launch_check", "Launch Check", "ERPNext v16", "green", "launch_check/__init__.py"),
    ("prefill", "Prefill", "Frappe v16", "violet", "prefill/__init__.py"),
    ("fieldbook", "Fieldbook", "Frappe and ERPNext v15, v16", "amber", "fieldbook/__init__.py"),
    ("floorgraph", "Floorgraph", "ERPNext v15, v16", "orange", "floorgraph/__init__.py"),
    ("closeout", "Closeout", "ERPNext v16", "blue", "closeout/__init__.py"),
]

THEMES = {
    "light": dict(
        text="#1f2328", muted="#59636e", card="#f6f8fa", stroke="#d0d7de", grey="#afb8c1",
        green="#1a7f37", violet="#8250df", amber="#9a6700", orange="#bc4c00", blue="#0969da", led_ok="#1a7f37", led_mid="#9a6700",
    ),
    "dark": dict(
        text="#e6edf3", muted="#9198a1", card="#161b22", stroke="#30363d", grey="#484f58",
        green="#3fb950", violet="#a371f7", amber="#d29922", orange="#f0883e", blue="#58a6ff", led_ok="#3fb950", led_mid="#d29922",
    ),
}


def gh(path):
    res = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f"gh api {path} failed: {res.stderr.strip()}")
    return json.loads(res.stdout)


def code_version(repo, path):
    data = gh(f"repos/{OWNER}/{repo}/contents/{path}")
    text = base64.b64decode(data["content"]).decode()
    m = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', text)
    if not m:
        raise SystemExit(f"no __version__ in {repo}/{path}")
    return "v" + m.group(1)


def ago(iso):
    then = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    days = (datetime.now(timezone.utc) - then).days
    if days < 1:
        return "pushed today", days
    if days < 60:
        return f"pushed {days}d ago", days
    return f"pushed {days // 30}mo ago", days


def collect():
    rows = []
    for repo, name, compat, accent, version_path in APPS:
        info = gh(f"repos/{OWNER}/{repo}")
        tags = gh(f"repos/{OWNER}/{repo}/tags")
        if tags:
            version, caption = tags[0]["name"], "latest tag"
        else:
            version, caption = code_version(repo, version_path), "in code"
        pushed, days = ago(info["pushed_at"])
        rows.append(dict(name=name, compat=compat, accent=accent, version=version, caption=caption,
                         stars=info["stargazers_count"], pushed=pushed, days=days))
    return rows


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build(theme, c, rows, stamp):
    TW, TH, GAP, X0, Y0 = 208, 158, 16, 48, 78
    css = [
        f".t{{fill:{c['text']}}} .m{{fill:{c['muted']}}}",
        "text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif}",
        ".v{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace}",
        f".card{{fill:{c['card']};stroke:{c['stroke']};stroke-width:1.5}}",
        "@media (prefers-reduced-motion:no-preference){.led{animation:led 2.4s ease-in-out infinite}"
        "@keyframes led{0%,100%{opacity:1}50%{opacity:.35}}}",
    ]
    tiles = []
    for i, r in enumerate(rows):
        x = X0 + i * (TW + GAP)
        accent = c[r["accent"]]
        led = c["led_ok"] if r["days"] <= 30 else c["led_mid"] if r["days"] <= 90 else c["grey"]
        led_class = "led" if r["days"] <= 30 else ""
        # small star icon + count, top right of the tile
        digits = str(r["stars"])
        scx, scy = x + TW - 18 - len(digits) * 9.5 - 12, Y0 + 40
        pts = []
        for k in range(10):
            ang = math.radians(-90 + 36 * k)
            rad = 8 if k % 2 == 0 else 3.4
            pts.append(f"{scx + rad * math.cos(ang):.1f},{scy + rad * math.sin(ang):.1f}")
        star = (
            f'<polygon points="{" ".join(pts)}" fill="{c["muted"]}"/>'
            f'<text class="m" x="{x + TW - 18}" y="{Y0 + 46}" font-size="16" font-weight="600" text-anchor="end">{digits}</text>'
        )
        tiles.append(
            f'<g><rect class="card" x="{x}" y="{Y0}" width="{TW}" height="{TH}" rx="12"/>'
            f'<rect x="{x + 18}" y="{Y0 + 16}" width="34" height="5" rx="2.5" fill="{accent}"/>'
            f'<text class="t" x="{x + 18}" y="{Y0 + 46}" font-size="20" font-weight="700">{esc(r["name"])}</text>'
            f'<text class="t v" x="{x + 18}" y="{Y0 + 80}" font-size="28" font-weight="700">{esc(r["version"])}</text>'
            f'<text class="m" x="{x + 18}" y="{Y0 + 99}" font-size="13">{esc(r["caption"])}</text>'
            f'<circle class="{led_class}" cx="{x + 22}" cy="{Y0 + 122}" r="5" fill="{led}"/>'
            f'<text class="t" x="{x + 36}" y="{Y0 + 127}" font-size="14">{esc(r["pushed"])}</text>'
            f'<text class="m" x="{x + 18}" y="{Y0 + 148}" font-size="13">{esc(r["compat"])}</text>{star}</g>'
        )
    total_w = X0 * 2 + 5 * TW + 4 * GAP
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} {Y0 + TH + 28}" width="{total_w}" height="{Y0 + TH + 28}" role="img" aria-labelledby="title desc">
<title id="title">Fleet status</title>
<desc id="desc">One tile per app with its latest version, stars and how recently it was updated. Generated from the GitHub API on {stamp}.</desc>
<style>{''.join(css)}</style>
<text class="t" x="{X0 + 2}" y="48" font-size="24" font-weight="700">Fleet status</text>
<text class="m" x="{total_w - X0 - 2}" y="48" font-size="15" text-anchor="end">live from GitHub, updated {stamp}</text>
{''.join(tiles)}
</svg>
"""
    (OUT / f"fleet-{theme}.svg").write_text(svg)


rows = collect()
stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
OUT.mkdir(parents=True, exist_ok=True)
for theme_name, palette in THEMES.items():
    build(theme_name, palette, rows, stamp)
print("fleet ok:", ", ".join(f"{r['name']} {r['version']} ({r['caption']}), {r['stars']} stars, {r['pushed']}" for r in rows))
