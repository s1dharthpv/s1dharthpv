"""Check (or rewrite) the apps table in README.md against apps.json and the apps GitHub reports.

A README is plain text on `main`, so it cannot update itself. This keeps it honest instead:
    python3 scripts/table.py --check   # exit 1 and show the difference if the table is out of date
    python3 scripts/table.py --write   # rewrite the table between the markers
"""
import difflib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import common  # noqa: E402

START, END = "<!-- apps:start -->", "<!-- apps:end -->"
README = common.ROOT / "README.md"


def render(apps):
    rows = ["| App | What it does | Links |", "|---|---|---|"]
    for a in apps:
        text = a.get("summary") or a.get("description") or "(description coming soon)"
        slug = a.get("marketplace", a["repo"])
        rows.append(
            f"| {a['name']} | {text} | [Repo](https://github.com/{a['owner']}/{a['repo']}) / "
            f"[Marketplace](https://cloud.frappe.io/marketplace/apps/{slug}) |"
        )
    return "\n".join(rows)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--check"
    text = README.read_text()
    if START not in text or END not in text:
        raise SystemExit(f"README.md is missing the {START} / {END} markers")
    head, rest = text.split(START, 1)
    current, tail = rest.split(END, 1)
    wanted = "\n" + render(common.collect()) + "\n"
    if current == wanted:
        print("apps table is up to date")
        return
    if mode == "--write":
        README.write_text(head + START + wanted + END + tail)
        print("apps table rewritten")
        return
    print("apps table is out of date:")
    print("\n".join(difflib.unified_diff(current.strip().splitlines(), wanted.strip().splitlines(), "README", "expected", lineterm="")))
    raise SystemExit(1)


main()
