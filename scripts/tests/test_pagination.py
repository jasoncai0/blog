#!/usr/bin/env python3
"""分页功能的浏览器测试（首页与标签页）。

先 `hugo --minify`，再跑：`python3 scripts/tests/test_pagination.py`。
"""

import json
import math
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

from playwright.sync_api import sync_playwright

PAGE_SIZE = 20
READ_KEY = "jasoncai:read:v2:guest"


def wait_for_server(url, timeout=15.0):
    deadline = time.time() + timeout
    last = None
    while time.time() < deadline:
        try:
            urllib.request.urlopen(url, timeout=1)
            return
        except urllib.error.HTTPError:
            return
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(0.2)
    raise RuntimeError(f"服务器没起来: {url}: {last}")


def visible_slugs(page):
    return page.evaluate(
        "() => [...document.querySelectorAll('ul.posts > li')]"
        ".filter(li => !li.hidden)"
        ".map(li => li.dataset.progressPost || li.querySelector('a')?.getAttribute('href') || '')"
    )


def test_home_default_page_one(page, base):
    page.goto(base + "/")
    page.wait_for_selector("nav.pagination:not([hidden])")
    total = page.locator("ul.posts > li").count()
    assert total > PAGE_SIZE, f"首页需要超过 {PAGE_SIZE} 篇才能测分页"
    slugs = visible_slugs(page)
    assert len(slugs) == PAGE_SIZE, f"第 1 页应显示 {PAGE_SIZE} 篇，实际 {len(slugs)}"
    assert page.locator("nav.pagination .page-prev").is_disabled()
    assert not page.locator("nav.pagination .page-next").is_disabled()
    pages = math.ceil(total / PAGE_SIZE)
    assert f"第 1 / {pages} 页" in page.locator("nav.pagination .page-info").text_content()
    assert f"共 {total} 篇" in page.locator("nav.pagination .page-info").text_content()


def test_home_next_prev_and_history(page, base):
    page.goto(base + "/")
    page.wait_for_selector("nav.pagination:not([hidden])")
    page1 = visible_slugs(page)

    page.click("nav.pagination .page-next")
    page.wait_for_timeout(150)
    assert "page=2" in page.url
    page2 = visible_slugs(page)
    assert len(page2) == PAGE_SIZE
    assert set(page1).isdisjoint(set(page2)), "第 1 页与第 2 页文章不应重叠"
    assert not page.locator("nav.pagination .page-prev").is_disabled()

    page.go_back()
    page.wait_for_timeout(150)
    assert "page=" not in page.url
    assert visible_slugs(page) == page1, "浏览器后退应回到第 1 页"


def test_home_deep_link_and_clamp(page, base):
    page.goto(base + "/?page=2")
    page.wait_for_selector("nav.pagination:not([hidden])")
    assert page.locator('nav.pagination button[aria-current="page"]').text_content().strip() == "2"

    total = page.locator("ul.posts > li").count()
    last_page = math.ceil(total / PAGE_SIZE)
    page.goto(base + "/?page=999")
    page.wait_for_selector("nav.pagination:not([hidden])")
    assert page.locator('nav.pagination button[aria-current="page"]').text_content().strip() == str(last_page)
    assert len(visible_slugs(page)) == total - (last_page - 1) * PAGE_SIZE


def test_filter_resets_page_and_hides_single_page_nav(context, base):
    payload = {"hello": {"p": 100, "t": int(time.time() * 1000), "d": True}}
    context.add_init_script(
        f"localStorage.setItem({json.dumps(READ_KEY)}, {json.dumps(json.dumps(payload))});"
    )
    page = context.new_page()
    page.goto(base + "/?page=2")
    page.wait_for_selector("nav.pagination:not([hidden])")
    page.click('.read-filter button[data-read="done"]')
    page.wait_for_timeout(150)
    assert "page=" not in page.url
    assert "read=done" in page.url
    assert visible_slugs(page) == ["hello"]
    assert page.locator("nav.pagination").is_hidden(), "只有 1 页时应隐藏分页栏"


def test_tag_page_pagination(page, base):
    page.goto(base + "/tags/agent.html")
    total = page.locator("ul.posts > li").count()
    if total > PAGE_SIZE:
        page.wait_for_selector("nav.pagination:not([hidden])")
        assert len(visible_slugs(page)) == PAGE_SIZE
        page.click("nav.pagination .page-next")
        page.wait_for_timeout(150)
        assert "page=2" in page.url


def test_no_js_shows_all_posts(browser, base):
    ctx = browser.new_context(java_script_enabled=False)
    page = ctx.new_page()
    page.goto(base + "/")
    total = page.locator("ul.posts > li").count()
    assert total > PAGE_SIZE
    assert page.locator("ul.posts > li:visible").count() == total
    assert page.locator("nav.pagination").count() == 0
    ctx.close()


def main():
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--directory", "public"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    base = f"http://127.0.0.1:{port}"
    try:
        wait_for_server(base)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            tests = [
                ("test_home_default_page_one", lambda: test_home_default_page_one(browser.new_page(), base)),
                ("test_home_next_prev_and_history", lambda: test_home_next_prev_and_history(browser.new_page(), base)),
                ("test_home_deep_link_and_clamp", lambda: test_home_deep_link_and_clamp(browser.new_page(), base)),
                (
                    "test_filter_resets_page_and_hides_single_page_nav",
                    lambda: test_filter_resets_page_and_hides_single_page_nav(browser.new_context(), base),
                ),
                ("test_tag_page_pagination", lambda: test_tag_page_pagination(browser.new_page(), base)),
                ("test_no_js_shows_all_posts", lambda: test_no_js_shows_all_posts(browser, base)),
            ]
            failed = 0
            for name, fn in tests:
                try:
                    fn()
                    print(f"ok   {name}")
                except Exception as exc:  # noqa: BLE001
                    failed += 1
                    print(f"FAIL {name}: {exc}")
            browser.close()
            sys.exit(1 if failed else 0)
    finally:
        proc.terminate()
        proc.wait(timeout=5)


if __name__ == "__main__":
    main()
