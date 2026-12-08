"""Shared data and palette for the profile generators.

Apps come from two places: `apps.json` (order, labels, table text) and any public, non-fork,
non-archived repo of the owner that carries the topic named in `apps.json`. A discovered repo that is
not in the file still appears, with neutral defaults, so tagging a repo is enough.

Every GitHub call goes through the `gh` CLI. If a call fails the generators stop with an error rather
than drawing wrong numbers.
"""
import base64
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_HERO_APPS = 8
ACCENTS = ["green", "violet", "amber", "orange", "blue", "teal", "pink", "red"]
WORDS = ["Zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]

THEMES = {
    "light": dict(
        text="#1f2328", muted="#59636e", card="#f6f8fa", stroke="#d0d7de", ring="#d0d7de", grey="#afb8c1",
        centre="#f6f8fa", centre_stroke="#0969da", led_ok="#1a7f37", led_mid="#9a6700",
        green="#1a7f37", violet="#8250df", amber="#9a6700", orange="#bc4c00", blue="#0969da",
        teal="#1b7c83", pink="#bf3989", red="#cf222e",
    ),
    "dark": dict(
        text="#e6edf3", muted="#9198a1", card="#161b22", stroke="#30363d", ring="#30363d", grey="#484f58",
        centre="#161b22", centre_stroke="#58a6ff", led_ok="#3fb950", led_mid="#d29922",
        green="#3fb950", violet="#a371f7", amber="#d29922", orange="#f0883e", blue="#58a6ff",
        teal="#39c5cf", pink="#f778ba", red="#ff7b72",
    ),
}


def gh(path):
    res = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    if res.returncode != 0:
        raise SystemExit(f"gh api {path} failed: {res.stderr.strip()}")
    return json.loads(res.stdout)


def load_config():
    return json.loads((ROOT / "apps.json").read_text())


def title(repo):
    return re.sub(r"[_-]+", " ", repo).title()


def ago(iso):
    then = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    days = (datetime.now(timezone.utc) - then).days
    if days < 1:
        return "pushed today", days
    if days < 60:
        return f"pushed {days}d ago", days
    return f"pushed {days // 30}mo ago", days


def discover(owner, topic):
    """Public, non-fork, non-archived repos of the owner that carry the topic."""
    repos = gh(f"users/{owner}/repos?per_page=100&type=owner")
    return [r["name"] for r in repos if topic in r.get("topics", []) and not r["fork"] and not r["archived"]]


def code_version(owner, repo, path):
    try:
        data = gh(f"repos/{owner}/{repo}/contents/{path}")
    except SystemExit:
        return None
    m = re.search(r'__version__\s*=\s*["\']([^"\']+)["\']', base64.b64decode(data["content"]).decode())
    return "v" + m.group(1) if m else None


def collect():
    """Return the app list with live data, in display order."""
    cfg = load_config()
    owner = cfg["owner"]
    entries = [dict(a) for a in cfg["apps"]]
    known = {a["repo"] for a in entries}
    for repo in discover(owner, cfg["topic"]):
        if repo not in known:
            entries.append(dict(repo=repo, name=title(repo), stage="new", compat="", summary=None))

    used = {a["accent"] for a in entries if a.get("accent")}
    spare = [c for c in ACCENTS if c not in used] or ACCENTS
    k = 0
    for a in entries:
        if not a.get("accent"):
            a["accent"] = spare[k % len(spare)]
            k += 1

    for a in entries:
        info = gh(f"repos/{owner}/{a['repo']}")
        tags = gh(f"repos/{owner}/{a['repo']}/tags")
        if tags:
            a["version"], a["caption"] = tags[0]["name"], "latest tag"
        else:
            path = a.get("version_file") or f"{a['repo'].replace('-', '_')}/__init__.py"
            code = code_version(owner, a["repo"], path)
            a["version"], a["caption"] = (code, "in code") if code else ("no release yet", "")
        a["stars"] = info["stargazers_count"]
        a["pushed"], a["days"] = ago(info["pushed_at"])
        a["description"] = info.get("description") or ""
        a["owner"] = owner
    return entries


def demo(n):
    """Synthetic apps, only for previewing layouts with a different number of apps."""
    stages = ["go-live", "daily entry", "handover", "shop floor", "year end", "audit", "reports", "sync"]
    out = []
    for i in range(n):
        out.append(dict(
            repo=f"demo_{i}", name=f"Demo App {i + 1}", stage=stages[i % len(stages)], compat="ERPNext v16",
            accent=ACCENTS[i % len(ACCENTS)], version=f"v0.{i + 1}.0", caption="latest tag",
            stars=i * 3, pushed="pushed today" if i % 2 == 0 else "pushed 40d ago", days=0 if i % 2 == 0 else 40,
            description="", summary="", owner="demo",
        ))
    return out


def count_word(n):
    return WORDS[n] if n < len(WORDS) else str(n)
