"""licencesort sort FILE, or licencesort demo"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .model import HERE, sort

BROAD_NAME = {"open": "OPEN USE", "share back": "SHARE BACK", "limits": "LIMITS ON USE", "other": "OTHER AGREEMENT"}
NOTE = "This is a first sorting, not legal advice. Read the licence, and ask a lawyer when it matters."


def show(r: dict) -> str:
    n = r["nearest"]
    lines = [f"{BROAD_NAME[r['broad']]}: {r['means']}" + ("" if r["sure"] else "  (NOT SURE, read it yourself)"),
             "kind: " + (f"{r['kind']}, because the text is almost the same as {n['name']}" if r["known"] else ", ".join(f"{k} {v:.0%}" for k, v in r["chances"].items()))]
    lines += ["because it says:"] + [f"  - {s if len(s) < 230 else s[:225] + ' ...'}" + (f"\n    [{'; '.join(c)}]" if c else "") for s, c in r["why"]]
    lines.append(f"closest known licence: {n['name']} ({n['kind']}), about {n['shared']:.0%} of the wording shared")
    return "\n".join(lines)


def demo(out: Path) -> str:
    from .page import page

    d = json.loads((HERE / "example.json").read_text())["licences"]
    got = [sort(x["text"]) for x in d]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(d, got, json.loads((HERE / "results.json").read_text())))
    return "\n\n".join(["Made-up licences:", *(f"== {x['title']}\n{show(r)}" for x, r in zip(d, got)), NOTE, f"Page written to {out}"])


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="licencesort", description="Read an unusual software licence and say what kind it is.")
    sub = p.add_subparsers(dest="do", required=True)
    s = sub.add_parser("sort", help="sort one licence text (use - for standard input)")
    s.add_argument("file")
    s.add_argument("--json", action="store_true")
    d = sub.add_parser("demo", help="sort made-up licences and write demo/index.html")
    d.add_argument("--out", default="demo/index.html")
    a = p.parse_args(argv)
    if a.do == "demo":
        print(demo(Path(a.out)))
        return 0
    try:
        r = sort(sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError) as e:
        print(f"licencesort: {e}", file=sys.stderr)
        return 2
    print(json.dumps(r, ensure_ascii=False) if a.json else show(r) + "\n" + NOTE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
