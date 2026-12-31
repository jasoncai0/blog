#!/usr/bin/env python3
"""构建后剥离私有文章正文：将 public/posts/<slug>.html 中的私有载荷移入 private-dist/，原文件仅保留零机密登录门禁壳。

用法:
  python3 scripts/extract-private.py --public public --out private-dist [--content content/posts]
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import re
import shutil
from pathlib import Path

PAYLOAD_RE = re.compile(
    r"<script\b[^>]*\bid=[\"']?__private_payload__[\"']?[^>]*>(.*?)</script>",
    re.S | re.I,
)


def is_private_front_matter(text: str) -> bool:
    lines = text.splitlines()
    if not lines or lines[0].lstrip("\ufeff").strip() != "---":
        return False
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if re.match(r"^private:\s*true\s*$", line.strip(), re.I):
            return True
    return False


def public_used_tags(content_dir: Path) -> set[str]:
    tags: set[str] = set()
    if not content_dir.is_dir():
        return tags
    for post in content_dir.rglob("*.md"):
        text = post.read_text(encoding="utf-8")
        if is_private_front_matter(text):
            continue
        inline_match = re.search(r"^tags:\s*\[(.*?)\]", text, re.M)
        if inline_match:
            tags.update(re.findall(r"[\"']([^\"']+)[\"']", inline_match.group(1)))
            continue
        block = re.search(r"^tags:\s*\n((?:\s+-\s+.+\n)+)", text, re.M)
        if block:
            tags.update(re.findall(r"-\s+(.+)", block.group(1)))
    return {t.strip().strip("'\"") for t in tags if t.strip()}


def extract_private(public_dir: Path, out_dir: Path, content_dir: Path | None = None) -> list[str]:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    posts_out = out_dir / "posts"
    posts_out.mkdir(parents=True, exist_ok=True)

    index_items: list[dict] = []
    posts_html_dir = public_dir / "posts"
    if posts_html_dir.is_dir():
        for html_path in sorted(posts_html_dir.glob("*.html")):
            raw = html_path.read_text(encoding="utf-8")
            match = PAYLOAD_RE.search(raw)
            if not match:
                continue
            payload_raw = match.group(1).strip()
            # hugo --minify 偶尔把 JSON 字符串外层再包引号或保持原样，兼容两种形式
            payload = json.loads(payload_raw)
            if isinstance(payload, str):
                payload = json.loads(payload)
            slug = payload["slug"]
            (posts_out / f"{slug}.json").write_text(
                json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            index_items.append(
                {
                    "slug": slug,
                    "title": payload.get("title", ""),
                    "date": payload.get("date", ""),
                    "iso_date": payload.get("iso_date", ""),
                    "updated": payload.get("updated") or payload.get("date", ""),
                    "iso_updated": payload.get("iso_updated") or payload.get("iso_date", ""),
                    "ts": payload.get("ts"),
                    "summary": payload.get("summary", ""),
                    "rel_permalink": payload.get("rel_permalink", f"/posts/{slug}.html"),
                    "tags": payload.get("tags") or [],
                    "tags_html": payload.get("tags_html", ""),
                }
            )
            scrubbed = PAYLOAD_RE.sub("", raw)
            html_path.write_text(scrubbed, encoding="utf-8")

    def sort_key(item: dict) -> tuple[float, str]:
        ts = item.get("ts")
        if isinstance(ts, (int, float)):
            return (float(ts), item.get("slug", ""))
        iso = item.get("iso_updated") or item.get("iso_date", "")
        try:
            return (datetime.fromisoformat(iso).timestamp(), item.get("slug", ""))
        except ValueError:
            return (0.0, item.get("slug", ""))

    index_items.sort(key=sort_key, reverse=True)
    (out_dir / "index.json").write_text(
        json.dumps({"posts": index_items}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # 若某个 tag 仅被私有文章使用，清理 Hugo 自动生成的空归档页
    if content_dir is not None and (public_dir / "tags").is_dir():
        keep_tags = public_used_tags(content_dir) | {"index"}
        for tag_html in list((public_dir / "tags").glob("*.html")):
            if tag_html.stem not in keep_tags:
                tag_html.unlink()
                tag_dir = public_dir / "tags" / tag_html.stem
                if tag_dir.is_dir():
                    shutil.rmtree(tag_dir)

    return [item["slug"] for item in index_items]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", type=Path, default=Path("public"))
    parser.add_argument("--out", type=Path, default=Path("private-dist"))
    parser.add_argument("--content", type=Path, default=Path("content/posts"))
    args = parser.parse_args()
    slugs = extract_private(args.public, args.out, args.content)
    print(f"OK: 已剥离 {len(slugs)} 篇私有文章 → {args.out}")


if __name__ == "__main__":
    main()
