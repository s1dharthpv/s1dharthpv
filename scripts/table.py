"""Check (or rewrite) the app cards in README.md against apps.json and the apps GitHub reports.

A README is plain text on `main`, so it cannot update itself. This keeps it honest instead:
    python3 scripts/table.py --check   # exit 1 and show the difference if the table is out of date
    python3 scripts/table.py --write   # rewrite the cards between the markers
"""
import difflib
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

import common  # noqa: E402

START, END = "<!-- apps:start -->", "<!-- apps:end -->"
README = common.ROOT / "README.md"


def badge(label, colour, logo=""):
    text = quote(label.replace("-", "--").replace("_", "__"), safe="")
    extra = f"&logo={logo}&logoColor=white" if logo else ""
    return f"https://img.shields.io/badge/{text}-{colour}?style=for-the-badge{extra}"


def card(a, wide):
    text = a.get("summary") or a.get("description") or "(description coming soon)"
    slug = a.get("marketplace", a["repo"])
    span = 'colspan="2"' if wide else 'width="50%"'
    lines = [
        f'<td {span} valign="top">',
        f'<h3 align="center">{escape(a["name"])}</h3>',
        '<p align="center">',
        f'<a href="https://cloud.frappe.io/marketplace/apps/{slug}"><img src="{badge("MARKETPLACE", "0089FF", "frappe")}" alt="{escape(a["name"])} on Frappe Marketplace"></a>',
        f'<a href="https://github.com/{a["owner"]}/{a["repo"]}"><img src="{badge("REPO", "181717", "github")}" alt="{escape(a["name"])} source code"></a>',
        "</p>",
        f"<p>{escape(text)}</p>",
    ]
    if a.get("compat"):
        lines.append(f'<p align="center"><img src="{badge(a["compat"], "30363D")}" alt="{escape(a["compat"])}"></p>')
    lines.append("</td>")
    return "\n".join(lines)


def render(apps):
    """Two cards a row. With an odd count the first card takes a full row."""
    rest, rows = list(apps), []
    if len(rest) % 2:
        rows.append([card(rest.pop(0), True)])
    rows += [[card(a, False) for a in rest[i:i + 2]] for i in range(0, len(rest), 2)]
    return "\n".join(["<table>"] + ["<tr>\n" + "\n".join(r) + "\n</tr>" for r in rows] + ["</table>"])


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--check"
    text = README.read_text()
    if START not in text or END not in text:
        raise SystemExit(f"README.md is missing the {START} / {END} markers")
    head, rest = text.split(START, 1)
    current, tail = rest.split(END, 1)
    wanted = "\n" + render(common.collect()) + "\n"
    if current == wanted:
        print("app cards are up to date")
        return
    if mode == "--write":
        README.write_text(head + START + wanted + END + tail)
        print("app cards rewritten")
        return
    print("app cards are out of date:")
    print("\n".join(difflib.unified_diff(current.strip().splitlines(), wanted.strip().splitlines(), "README", "expected", lineterm="")))
    raise SystemExit(1)


main()
