"""Build the hero and fleet dashboard SVGs into OUTPUT_DIR.

Usage:
    python3 scripts/build.py OUTPUT_DIR            # live data from GitHub
    python3 scripts/build.py OUTPUT_DIR --demo N   # N synthetic apps, to preview a layout
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import common  # noqa: E402
import fleet  # noqa: E402
import hero  # noqa: E402


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    out = args[0]
    if "--demo" in args:
        apps = common.demo(int(args[args.index("--demo") + 1]))
    else:
        apps = common.collect()
    hero.build(apps, out)
    fleet.build(apps, out)
    print(f"built {len(apps)} apps:")
    for a in apps:
        print(f"  {a['name']:<14} {a['version']:<14} {a['caption']:<11} {a['stars']} stars, {a['pushed']}, stage={a['stage']}, accent={a['accent']}")
    if len(apps) > common.MAX_HERO_APPS:
        print(f"note: the hero shows the first {common.MAX_HERO_APPS}; the dashboard shows all {len(apps)}")


main()
