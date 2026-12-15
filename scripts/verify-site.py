#!/usr/bin/env python3
"""发布前/后的站点完整性与私有文章零泄漏校验。

用法:
  python3 scripts/verify-site.py --public public [--baseline FILE] [--base-url URL]
  python3 scripts/verify-site.py --public public --update-baseline   # 内容有意改动后刷新基线
有任何问题即退出码 1；notes（新文章、已删文章）只是提示，不阻断。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockstats  # noqa: E402

DEFAULT_BASELINE = Path("docs/baseline/local.json")
DEFAULT_VOCAB = Path("data/tags.yaml")
DEFAULT_CONTENT = Path("content/posts")
DEFAULT_PRIVATE_CONTENT = Path("content-private/posts")
DEFAULT_PRIVATE_DIST = Path("private-dist")


def vocab_keys(path: Path) -> list[str]:
    keys = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^([a-z0-9][a-z0-9-]*):", line)
        if match:
            keys.append(match.group(1))
    return keys


def parse_post_meta(md_path: Path) -> tuple[bool, str, set[str]]:
    """返回 (is_private, title, tags)。"""
    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    front_lines: list[str] = []
    if lines and lines[0].lstrip("\ufeff").strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                front_lines = lines[1:idx]
                break
    front_text = "\n".join(front_lines)
    is_priv = bool(re.search(r"^private:\s*true\s*$", front_text, re.M | re.I))
    title = ""
    title_match = re.search(r"^title:\s*(.+)$", front_text, re.M)
    if title_match:
        title = title_match.group(1).strip().strip("'\"")

    tags: set[str] = set()
    inline_match = re.search(r"^tags:\s*\[(.*?)\]", front_text, re.M)
    if inline_match:
        tags.update(re.findall(r"[\"']([^\"']+)[\"']", inline_match.group(1)))
    else:
        block = re.search(r"^tags:\s*\n((?:\s+-\s+.+(?:\n|$))+)", front_text, re.M)
        if block:
            tags.update(re.findall(r"-\s+(.+)", block.group(1)))
    clean_tags = {t.strip().strip("'\"") for t in tags if t.strip()}
    return is_priv, title, clean_tags


def collect_posts(content: Path, private_content: Path | None = None) -> tuple[dict[str, str], dict[str, str], set[str]]:
    """返回 (public_posts{slug:title}, private_posts{slug:title}, public_used_tags)。"""
    pub_posts: dict[str, str] = {}
    priv_posts: dict[str, str] = {}
    pub_tags: set[str] = set()
    dirs = [content]
    if private_content is not None and private_content.is_dir():
        dirs.append(private_content)
    for d in dirs:
        if not d.is_dir():
            continue
        for md in sorted(d.rglob("index.md")):
            slug = md.parent.name
            is_priv, title, tags = parse_post_meta(md)
            if is_priv or (private_content is not None and d == private_content):
                priv_posts[slug] = title
            else:
                pub_posts[slug] = title
                pub_tags.update(tags)
    return pub_posts, priv_posts, pub_tags


def used_tags(content: Path) -> set[str]:
    """公开文章里实际写到的 tag —— 只有它们才会有公开归档页。"""
    _, _, pub_tags = collect_posts(content, None)
    return pub_tags


def is_private_shell(html_path: Path) -> bool:
    text = html_path.read_text(encoding="utf-8", errors="ignore")
    return "data-private-gate" in text


def update_baseline(public: Path, path: Path) -> dict:
    data = {
        html.stem: blockstats.blockstats(html)
        for html in sorted((public / "posts").glob("*.html"))
        if not is_private_shell(html)
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False, sort_keys=True) + "\n",
                    encoding="utf-8")
    return data


def verify_private_zero_leak(
    public: Path,
    priv_posts: dict[str, str],
    private_dist: Path | None,
) -> list[str]:
    errors: list[str] = []
    if not priv_posts:
        return errors

    public_surfaces: list[tuple[str, str]] = []
    for rel in ("index.html", "rss.xml", "sitemap.xml"):
        fp = public / rel
        if fp.exists():
            public_surfaces.append((rel, fp.read_text(encoding="utf-8", errors="ignore")))
    if (public / "tags").is_dir():
        for tf in sorted((public / "tags").glob("*.html")):
            public_surfaces.append((f"tags/{tf.name}", tf.read_text(encoding="utf-8", errors="ignore")))

    dist_index_slugs: set[str] = set()
    if private_dist is not None:
        idx_file = private_dist / "index.json"
        if not idx_file.exists():
            errors.append(f"FAIL: 缺少私有索引 {idx_file}（请先运行 scripts/extract-private.py）")
        else:
            idx_data = json.loads(idx_file.read_text(encoding="utf-8"))
            dist_index_slugs = {item.get("slug", "") for item in idx_data.get("posts", [])}

    for slug, title in sorted(priv_posts.items()):
        shell_path = public / "posts" / f"{slug}.html"
        if shell_path.exists():
            shell_html = shell_path.read_text(encoding="utf-8", errors="ignore")
            if "data-private-gate" not in shell_html:
                errors.append(f"FAIL: 私有文章 {slug}.html 缺少门禁壳 data-private-gate")
            if "__private_payload__" in shell_html:
                errors.append(f"FAIL: 私有文章 {slug}.html 仍残留 __private_payload__ 明文（未跑 extract-private.py）")
            if "post-body" in shell_html:
                errors.append(f"FAIL: 私有文章 {slug}.html 泄露了 post-body 正文容器")
            if len(title) >= 4 and title in shell_html:
                errors.append(f"FAIL: 私有文章 {slug}.html 泄露了真实标题 `{title}`")

        for surface_name, surface_text in public_surfaces:
            if f"/posts/{slug}.html" in surface_text:
                errors.append(f"FAIL: 公开页面 {surface_name} 泄露了私有文章链接 /posts/{slug}.html")
            if len(title) >= 4 and title in surface_text:
                errors.append(f"FAIL: 公开页面 {surface_name} 泄露了私有文章标题 `{title}`")

        if private_dist is not None:
            bundle = private_dist / "posts" / f"{slug}.json"
            if not bundle.exists():
                errors.append(f"FAIL: 缺少私有载荷文件 {bundle}")
            else:
                payload = json.loads(bundle.read_text(encoding="utf-8"))
                if not payload.get("body_html"):
                    errors.append(f"FAIL: 私有载荷 {bundle} 的 body_html 为空")
            if slug not in dist_index_slugs:
                errors.append(f"FAIL: 私有索引未收录 {slug}")

    return errors


def verify_site(public: Path, baseline: dict, base_url: str | None = None,
                vocab: Path = DEFAULT_VOCAB, content: Path = DEFAULT_CONTENT,
                notes: list[str] | None = None,
                private_content: Path | None = DEFAULT_PRIVATE_CONTENT,
                private_dist: Path | None = DEFAULT_PRIVATE_DIST) -> list[str]:
    errors: list[str] = []
    note = notes.append if notes is not None else (lambda _message: None)
    posts_dir = public / "posts"
    produced = {p.stem for p in posts_dir.glob("*.html")} if posts_dir.is_dir() else set()
    pub_posts, priv_posts, pub_tags = collect_posts(content, private_content)
    documented = set(pub_posts) | set(priv_posts)

    # 内容里有的文章必须真被构建出来（私有文章产出脱敏门禁壳）
    for slug in sorted(documented - produced):
        errors.append(f"FAIL: 文章没有产出 {slug}.html")

    public_produced = produced - set(priv_posts)

    # 基线里的每一篇公开文章都要保持结构不变；集合变化只提示，不阻断
    for slug, expected in sorted(baseline.items()):
        if not isinstance(expected, dict) or slug in priv_posts:
            continue
        html = posts_dir / f"{slug}.html"
        if slug not in public_produced:
            note(f"NOTE: 基线里的 {slug} 已不存在（确认删除后跑 --update-baseline）")
            continue
        actual = blockstats.blockstats(html)
        for key, want in expected.items():
            if actual.get(key) != want:
                errors.append(
                    f"FAIL: {slug} 的 {key} 期望 {want}，实际 {actual.get(key)}"
                    "（有意改动就 --update-baseline）")
    for slug in sorted(public_produced - set(baseline)):
        note(f"NOTE: 新文章 {slug} 还没进基线（--update-baseline 记录它）")

    if vocab.exists():
        keys = set(vocab_keys(vocab))
        tag_files = {p.stem for p in (public / "tags").glob("*.html")} if (public / "tags").is_dir() else set()
        for tag in sorted(pub_tags):
            if tag not in tag_files:
                errors.append(f"FAIL: 缺少 tags 归档页 {tag}.html")
        if "index" not in tag_files:
            errors.append("FAIL: 缺少 tags 索引页 tags/index.html")
        for name in sorted(tag_files - keys - {"index"}):
            errors.append(f"FAIL: tags 多出词表外的归档页 {name}.html")
    else:
        errors.append(f"FAIL: 找不到 tag 词表 {vocab}")

    rss = public / "rss.xml"
    if not rss.exists():
        errors.append("FAIL: 缺少 rss.xml")
    else:
        text = rss.read_text(encoding="utf-8")
        items = len(re.findall(r"<item>", text))
        if items != len(public_produced):
            errors.append(f"FAIL: rss 条目数 {items} != 公开文章数 {len(public_produced)}")
        if items and "<category>" not in text:
            errors.append("FAIL: rss 条目缺少 category")

    sitemap = public / "sitemap.xml"
    if not sitemap.exists():
        errors.append("FAIL: 缺少 sitemap.xml")
    elif base_url:
        urls = re.findall(r"<loc>(.*?)</loc>", sitemap.read_text(encoding="utf-8"))
        for url in urls:
            try:
                request = urllib.request.Request(url, method="HEAD")
                with urllib.request.urlopen(request, timeout=10) as response:
                    if response.status != 200:
                        errors.append(f"FAIL: {url} 返回 {response.status}")
            except Exception as exc:  # noqa: BLE001 - 校验脚本，任何异常都算失败
                errors.append(f"FAIL: {url} 不可达（{exc}）")

    errors.extend(verify_private_zero_leak(public, priv_posts, private_dist if priv_posts else None))
    return errors


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--public", type=Path, default=Path("public"))
    parser.add_argument("--baseline", type=Path, default=DEFAULT_BASELINE)
    parser.add_argument("--vocab", type=Path, default=DEFAULT_VOCAB)
    parser.add_argument("--content", type=Path, default=DEFAULT_CONTENT)
    parser.add_argument("--private-content", type=Path, default=DEFAULT_PRIVATE_CONTENT)
    parser.add_argument("--private-dist", type=Path, default=DEFAULT_PRIVATE_DIST)
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args()

    if args.update_baseline:
        data = update_baseline(args.public, args.baseline)
        print(f"OK: 基线已更新 {args.baseline}（{len(data)} 篇）")
        return

    baseline = json.loads(args.baseline.read_text(encoding="utf-8")) if args.baseline.exists() else {}
    if not baseline:
        print(f"FAIL: 基线为空或不存在 {args.baseline}", file=sys.stderr)
        sys.exit(1)

    notes: list[str] = []
    errors = verify_site(
        args.public,
        baseline,
        args.base_url,
        args.vocab,
        args.content,
        notes,
        args.private_content,
        args.private_dist,
    )
    for message in notes:
        print(message)
    for error in errors:
        print(error)
    if errors:
        print(f"{len(errors)} 项失败")
        sys.exit(1)
    print(f"OK: {len(baseline)} 篇基线、{len(vocab_keys(args.vocab))} 个 tag、rss/sitemap 齐全")


if __name__ == "__main__":
    main()
