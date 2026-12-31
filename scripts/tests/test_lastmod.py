#!/usr/bin/env python3
"""更新时间（lastmod）显示、回退与倒序排序测试。

用法:
  python3 scripts/tests/test_lastmod.py
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))


def run_check_tags_cases() -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location("check_tags", ROOT / "scripts" / "check-tags.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        vocab = tmp_path / "tags.yaml"
        vocab.write_text("agent:\n  name: Agent\n", encoding="utf-8")

        posts = tmp_path / "posts"
        # 1) 省略 lastmod：合法
        (posts / "first-post").mkdir(parents=True)
        (posts / "first-post" / "index.md").write_text(
            "---\ntitle: First\ndate: 2026-12-20T10:00:00+08:00\nsummary: s\ntags: [agent]\n---\n\nbody\n",
            encoding="utf-8",
        )
        # 2) 合法 lastmod >= date：合法
        (posts / "updated-post").mkdir(parents=True)
        (posts / "updated-post" / "index.md").write_text(
            "---\ntitle: Updated\ndate: 2026-12-20T10:00:00+08:00\nlastmod: 2026-12-31T10:30:00+08:00\nsummary: s\ntags: [agent]\n---\n\nbody\n",
            encoding="utf-8",
        )
        assert mod.check_tags(posts, vocab) == [], f"合法文章不应报错: {mod.check_tags(posts, vocab)}"

        # 3) lastmod 缺时分：报错
        (posts / "bad-fmt").mkdir(parents=True)
        (posts / "bad-fmt" / "index.md").write_text(
            "---\ntitle: BadFmt\ndate: 2026-12-20T10:00:00+08:00\nlastmod: 2026-12-31\nsummary: s\ntags: [agent]\n---\n\nbody\n",
            encoding="utf-8",
        )
        errs = mod.check_tags(posts, vocab)
        assert any("lastmod" in e and "缺少时分时间戳" in e for e in errs), f"未拦截缺时分 lastmod: {errs}"
        shutil.rmtree(posts / "bad-fmt")

        # 4) lastmod 早于 date：报错
        (posts / "bad-order").mkdir(parents=True)
        (posts / "bad-order" / "index.md").write_text(
            "---\ntitle: BadOrder\ndate: 2026-12-20T10:00:00+08:00\nlastmod: 2026-12-19T10:00:00+08:00\nsummary: s\ntags: [agent]\n---\n\nbody\n",
            encoding="utf-8",
        )
        errs = mod.check_tags(posts, vocab)
        assert any("早于发布时间" in e for e in errs), f"未拦截早于 date 的 lastmod: {errs}"


def run_hugo_lastmod_sort_case() -> None:
    """用临时覆盖层验证：老文章更新 lastmod 后排最前，首次文章 lastmod == date。"""
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp) / "site"
        site.mkdir()
        for name in ("hugo.toml", "layouts", "assets", "data", "archetypes", "static"):
            src = ROOT / name
            if src.is_dir():
                shutil.copytree(src, site / name)
            elif src.is_file():
                shutil.copy2(src, site / name)
        (site / "content" / "posts").mkdir(parents=True)
        (site / "content-private" / "posts").mkdir(parents=True)

        # 老文章，但 2026-12-31 更新过
        (site / "content" / "posts" / "old-updated").mkdir()
        (site / "content" / "posts" / "old-updated" / "index.md").write_text(
            "---\n"
            'title: "老文章已更新"\n'
            'date: "2026-10-01T09:00:00+08:00"\n'
            'lastmod: "2026-12-31T18:00:00+08:00"\n'
            'summary: "updated summary"\n'
            'tags: ["agent"]\n'
            "---\n\n## 第一节\n\n内容\n",
            encoding="utf-8",
        )
        # 首次发布文章，不写 lastmod，应自动等于 date
        (site / "content" / "posts" / "new-first").mkdir()
        (site / "content" / "posts" / "new-first" / "index.md").write_text(
            "---\n"
            'title: "新文章首次发布"\n'
            'date: "2026-12-30T12:00:00+08:00"\n'
            'summary: "first summary"\n'
            'tags: ["agent"]\n'
            "---\n\n## 第一节\n\n内容\n",
            encoding="utf-8",
        )

        out = site / "public"
        subprocess.run(
            ["hugo", "--source", str(site), "--destination", str(out), "--minify"],
            check=True,
            capture_output=True,
            text=True,
        )

        # 1) 首页排序：old-updated 排在 new-first 前面
        index_html = (out / "index.html").read_text(encoding="utf-8")
        li_matches = re.findall(
            r'<li[^>]*data-date="?([^"\s>]+)"?[^>]*data-updated="?([^"\s>]+)"?[^>]*data-ts="?(\d+)"?[^>]*data-progress-post="?([^"\s>]+)"?[^>]*>(.*?)</li>',
            index_html,
            re.S,
        )
        assert len(li_matches) == 2, f"首页条目数异常: {len(li_matches)}"
        first_pub, first_upd, first_ts, first_slug, first_body = li_matches[0]
        second_pub, second_upd, second_ts, second_slug, second_body = li_matches[1]
        assert first_slug == "old-updated", f"更新文章未排第一: {li_matches}"
        assert (first_pub, first_upd) == ("2026-10-01", "2026-12-31")
        assert int(first_ts) > int(second_ts)
        assert "发布 2026-10-01" in first_body, f"已更新条目应显示原发布日期: {first_body}"

        assert second_slug == "new-first"
        assert (second_pub, second_upd) == ("2026-12-30", "2026-12-30")
        assert "published-at" not in second_body, f"首次发布条目不应重复显示发布次行: {second_body}"

        # 2) 标签页排序一致
        tag_html = (out / "tags" / "agent.html").read_text(encoding="utf-8")
        assert tag_html.index("/posts/old-updated.html") < tag_html.index("/posts/new-first.html")

        # 3) RSS 排序一致
        rss_xml = (out / "rss.xml").read_text(encoding="utf-8")
        assert rss_xml.index("old-updated") < rss_xml.index("new-first")

        # 4) 文章详情页：均展示发布与更新时间；首次发布两者相同
        old_html = (out / "posts" / "old-updated.html").read_text(encoding="utf-8")
        assert "2026-10-01" in old_html and "2026-12-31" in old_html
        assert re.search(r"发布.*2026-10-01.*更新.*2026-12-31", old_html), "已更新文章详情页缺少发布/更新时间"

        new_html = (out / "posts" / "new-first.html").read_text(encoding="utf-8")
        assert re.search(r"发布.*2026-12-30.*更新.*2026-12-30", new_html), "首次发布文章详情页更新时间应与发布时间相同"


def main() -> None:
    run_check_tags_cases()
    run_hugo_lastmod_sort_case()
    print("OK: lastmod 校验、回退与倒序排序测试全部通过")


if __name__ == "__main__":
    main()
