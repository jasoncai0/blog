#!/usr/bin/env python3
"""私有文章（仅 Root 可见）的端到端浏览器测试。

先跑构建与剥离：
  hugo --minify --cleanDestinationDir && python3 scripts/extract-private.py
再跑：
  python3 scripts/tests/test_private_posts.py
"""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))
import notesd  # noqa: E402

AUTH_KEY = "jasoncai:auth:v1"
SLUG = "voicecursor-final-interview-qa"
SECRET_PHRASE = "初声科技"


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def wait_for(url: str, timeout: float = 15.0) -> None:
    import urllib.request

    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=1)
            return
        except Exception:  # noqa: BLE001
            time.sleep(0.2)
    raise RuntimeError(f"服务未启动: {url}")


def login_as(page, base: str, username: str, password: str) -> None:
    page.goto(base)
    page.click(".account-btn")
    page.fill(".auth-dialog input[name=username]", username)
    page.fill(".auth-dialog input[name=password]", password)
    page.click(".auth-dialog button[type=submit]")
    page.wait_for_function(
        f"() => Boolean(JSON.parse(localStorage.getItem({AUTH_KEY!r}) || 'null'))",
        timeout=10000,
    )
    page.wait_for_load_state("load")


def main() -> None:
    public_dir = ROOT / "public"
    private_dist = ROOT / "private-dist"
    assert (public_dir / "posts" / f"{SLUG}.html").exists(), "请先构建并运行 extract-private.py"
    assert (private_dist / "posts" / f"{SLUG}.json").exists(), "缺少 private-dist 载荷"

    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "notes.db")
        notesd.Handler.store = notesd.Store(db)
        notesd.Handler.limiter = notesd.Limiter()
        notesd.Handler.login_limiter = notesd.Limiter()
        notesd.Handler.private_dir = str(private_dist)
        notesd.Handler.store.create_user("Root", "root-pass-1", "admin")
        notesd.Handler.store.create_user("Alice", "alice-pass", "user")

        api_server = ThreadingHTTPServer(("127.0.0.1", 0), notesd.Handler)
        api_port = api_server.server_address[1]
        api_url = f"http://127.0.0.1:{api_port}/api"
        threading.Thread(target=api_server.serve_forever, daemon=True).start()

        web_port = free_port()
        web = subprocess.Popen(
            [sys.executable, "-m", "http.server", str(web_port), "--bind", "127.0.0.1", "--directory", str(public_dir)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        base = f"http://127.0.0.1:{web_port}"
        try:
            wait_for(base)
            with sync_playwright() as pw:
                browser = pw.chromium.launch()

                # 1) 访客：首页不显示私有文章、不请求 /api/private；直达文章页显示门禁且零泄密
                ctx_guest = browser.new_context(viewport={"width": 1280, "height": 900})
                ctx_guest.add_init_script(f"window.__NOTES_API__ = {api_url!r};")
                page = ctx_guest.new_page()
                seen_reqs: list[str] = []
                page.on("request", lambda r: seen_reqs.append(r.url) if "/api/" in r.url else None)
                page.goto(base)
                page.wait_for_timeout(600)
                assert SECRET_PHRASE not in page.content(), "访客首页泄露私有标题"
                assert not [u for u in seen_reqs if "/api/private" in u], f"访客不应请求私有接口: {seen_reqs}"

                seen_reqs.clear()
                page.goto(f"{base}/tags/industry.html")
                page.wait_for_timeout(600)
                assert SECRET_PHRASE not in page.content(), "访客标签页泄露私有标题"
                assert not [u for u in seen_reqs if "/api/private" in u], f"访客标签页不应请求私有接口: {seen_reqs}"

                page.goto(f"{base}/posts/{SLUG}.html")
                page.wait_for_selector(".private-login-btn:not([hidden])")
                assert "仅 Root 用户登录后可查看" in page.locator(".private-gate-msg").inner_text()
                assert SECRET_PHRASE not in page.content(), "访客文章页泄露私有正文"
                ctx_guest.close()

                # 2) 普通已登录用户（Alice）：首页不可见，直达文章页 403 被拒
                ctx_user = browser.new_context(viewport={"width": 1280, "height": 900})
                ctx_user.add_init_script(f"window.__NOTES_API__ = {api_url!r};")
                page_u = ctx_user.new_page()
                login_as(page_u, base, "Alice", "alice-pass")
                page_u.wait_for_timeout(600)
                assert SECRET_PHRASE not in page_u.content(), "普通用户首页不应看到私有文章"

                page_u.goto(f"{base}/tags/industry.html")
                page_u.wait_for_timeout(600)
                assert SECRET_PHRASE not in page_u.content(), "普通用户标签页不应看到私有文章"

                page_u.goto(f"{base}/posts/{SLUG}.html")
                page_u.wait_for_function(
                    "() => document.querySelector('.private-gate-msg')?.innerText.includes('无查看权限')"
                )
                assert SECRET_PHRASE not in page_u.content(), "普通用户文章页泄露私有正文"
                ctx_user.close()

                # 3) Root 用户：在门禁页直接点登录 → 自动渲染完整正文、目录、折叠与收藏；回首页可见「私有」条目
                ctx_root = browser.new_context(viewport={"width": 1280, "height": 900})
                ctx_root.add_init_script(f"window.__NOTES_API__ = {api_url!r};")
                page_r = ctx_root.new_page()
                errors: list[str] = []
                page_r.on("pageerror", lambda e: errors.append(str(e)))
                page_r.goto(f"{base}/posts/{SLUG}.html")
                page_r.wait_for_selector(".private-login-btn")
                page_r.click(".private-login-btn")
                page_r.fill(".auth-dialog input[name=username]", "Root")
                page_r.fill(".auth-dialog input[name=password]", "root-pass-1")
                page_r.click(".auth-dialog button[type=submit]")

                page_r.wait_for_selector(".post-body[data-progress-post]", timeout=10000)
                assert SECRET_PHRASE in page_r.locator("h1").inner_text()
                assert page_r.locator("aside.rail-article nav.toc a").count() >= 5, "TOC 未正常挂载"
                assert page_r.locator(".post-body .fold-toggle").count() >= 5, "段落折叠按钮未挂载"
                assert page_r.locator(".post-meta .fav-btn").count() == 1, "收藏按钮未挂载"
                assert "Q12" in page_r.locator(".post-body").inner_text()

                page_r.goto(base)
                page_r.wait_for_selector(
                    f'ul.posts li[data-progress-post="{SLUG}"]',
                    state="attached",
                    timeout=10000,
                )
                item_text = page_r.locator(f'ul.posts li[data-progress-post="{SLUG}"]').text_content() or ""
                assert SECRET_PHRASE in item_text and "私有" in item_text
                # 同日公开与私有文章必须按精确时间戳（data-ts）降序排列
                home_ts = page_r.evaluate(
                    "() => [...document.querySelectorAll('ul.posts > li')].map(li => ({slug: li.dataset.progressPost, date: li.dataset.date, ts: Number(li.dataset.ts)}))"
                )
                assert all(item["ts"] > 0 for item in home_ts), f"存在缺少 data-ts 的条目: {home_ts[:5]}"
                for prev_item, cur_item in zip(home_ts, home_ts[1:]):
                    assert prev_item["ts"] >= cur_item["ts"], f"首页排序乱序: {prev_item} 排在 {cur_item} 前"
                # 2026-12-23 23:00 的私有文章必须排在同日 12:20 公开文章之前
                slugs_order = [item["slug"] for item in home_ts]
                if "yibotu-final-interview-questions" in slugs_order and "asset-llm-wiki-system-architecture" in slugs_order:
                    assert slugs_order.index("yibotu-final-interview-questions") < slugs_order.index("asset-llm-wiki-system-architecture"), (
                        f"同日私有文章未按时分排在公开文章之前: {slugs_order[:5]}"
                    )
                page_r.wait_for_function(
                    "() => Number(document.querySelector('nav.tag-cloud a.tag-chip[href=\"/tags/industry.html\"] .count')?.textContent || 0) > 1"
                )

                page_r.goto(f"{base}/tags/industry.html")
                page_r.wait_for_selector(
                    f'ul.posts li[data-progress-post="{SLUG}"]',
                    state="attached",
                    timeout=10000,
                )
                assert SECRET_PHRASE in (page_r.locator("ul.posts").text_content() or ""), "Root 标签页未注入私有文章"
                tag_ts = page_r.evaluate(
                    "() => [...document.querySelectorAll('ul.posts > li')].map(li => Number(li.dataset.ts))"
                )
                assert all(ts > 0 for ts in tag_ts), f"标签页存在缺少 data-ts 的条目: {tag_ts[:5]}"
                assert tag_ts == sorted(tag_ts, reverse=True), f"标签页排序乱序: {tag_ts}"
                tag_list_count = page_r.locator("ul.posts li").count()
                assert page_r.locator("[data-tag-count]").inner_text() == str(tag_list_count), "标签页计数未同步"

                page_r.goto(f"{base}/tags/index.html")
                page_r.wait_for_function(
                    "() => Number(document.querySelector('nav.tag-cloud a.tag-chip[href=\"/tags/industry.html\"] .count')?.textContent || 0) > 1"
                )
                assert not errors, f"页面脚本报错: {errors}"
                ctx_root.close()

                browser.close()
            print("OK: 私有文章端到端测试全部通过（访客零泄漏 / 普通用户 403 / Root 完整可见）")
        finally:
            web.terminate()
            web.wait()
            api_server.shutdown()
            api_server.server_close()
            notesd.Handler.store.close()


if __name__ == "__main__":
    main()
