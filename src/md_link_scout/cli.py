from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9\u4e00-\u9fff -]", "", title.lower()).strip().replace(" ", "-")

def anchors(text: str) -> set[str]:
    return {slug(m.group(1)) for m in re.finditer(r"^#+\s+(.+)$", text, re.M)}

def scan(root: Path) -> dict[str, list[str]]:
    broken: list[str] = []
    for md in root.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        local_anchors = anchors(text)
        for target in LINK.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            path_part, _, anchor = target.partition("#")
            dest = (md.parent / path_part).resolve() if path_part else md
            if path_part and not dest.exists():
                broken.append(f"{md}:{target}")
            elif anchor and path_part == "" and anchor not in local_anchors:
                broken.append(f"{md}:{target}")
    return {"broken": broken}

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="检查 Markdown 本地链接和锚点")
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args(argv)
    report = scan(Path(args.root))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["broken"] else 0

if __name__ == "__main__":
    raise SystemExit(main())
