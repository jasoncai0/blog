// 私有文章客户端挂载：仅 Root 用户登录后向 /api/private/* 拉取私有列表与正文。
// 静态产物里不含任何私有标题、摘要或正文，未登录或非 Root 访问一律服务端拦截。

import { current, token } from "./auth.js";

const isRootUser = (me) => Boolean(me && me.role === "admin" && String(me.username || "").toLowerCase() === "root");

function openLoginDialog() {
  const btn = document.querySelector(".account-bar .account-btn");
  if (btn) btn.click();
}

async function hydratePrivateArticle(shell) {
  const slug = shell.dataset.privateShell;
  const gate = shell.querySelector("[data-private-gate]");
  const msg = gate?.querySelector(".private-gate-msg");
  const actions = gate?.querySelector(".private-gate-actions");
  const loginBtn = gate?.querySelector(".private-login-btn");
  loginBtn?.addEventListener("click", openLoginDialog);

  const me = current();
  const tk = token();
  if (!me || !tk) {
    if (msg) msg.textContent = "本文为私有文档，仅 Root 用户登录后可查看。";
    if (actions) actions.hidden = false;
    return;
  }

  const api = window.__NOTES_API__ || "/api";
  try {
    const res = await fetch(`${api}/private/posts/${encodeURIComponent(slug)}`, {
      headers: { Accept: "application/json", Authorization: `Bearer ${tk}` },
    });
    if (res.status === 401) {
      if (msg) msg.textContent = "登录已过期，请重新使用 Root 账号登录。";
      if (actions) actions.hidden = false;
      return;
    }
    if (res.status === 403) {
      if (msg) msg.textContent = `当前账号（${me.username}）无查看权限，本文仅对 Root 用户开放。`;
      if (actions) actions.hidden = true;
      return;
    }
    if (res.status === 404) {
      if (msg) msg.textContent = "未找到该私有文档。";
      if (actions) actions.hidden = true;
      return;
    }
    if (!res.ok) throw new Error(`HTTP ${res.status}`);

    const post = await res.json();
    document.title = `${post.title} · Jason Cai`;

    const wrapper = document.createElement("div");
    wrapper.className = post.has_toc ? "layout" : "layout layout-narrow";

    if (post.has_toc && post.toc_html) {
      const tocTmp = document.createElement("div");
      tocTmp.innerHTML = post.toc_html;
      if (tocTmp.firstElementChild) wrapper.append(tocTmp.firstElementChild);
    }

    const mainCol = document.createElement("div");
    mainCol.className = "main-col";

    const back = document.createElement("p");
    back.className = "back";
    back.innerHTML = '<a href="/">← 返回首页</a>';

    const h1 = document.createElement("h1");
    h1.textContent = post.title || slug;

    const meta = document.createElement("p");
    meta.className = "post-meta";
    const dateSpan = document.createElement("span");
    dateSpan.textContent = post.date || "";
    const badge = document.createElement("span");
    badge.className = "private-badge";
    badge.textContent = "私有 · 仅 Root 可见";
    meta.append(dateSpan, " ", badge);

    mainCol.append(back, h1, meta);

    if (post.source_session_html) {
      const srcTmp = document.createElement("div");
      srcTmp.innerHTML = post.source_session_html;
      if (srcTmp.firstElementChild) mainCol.append(srcTmp.firstElementChild);
    }
    if (post.tags_html) {
      const tagsTmp = document.createElement("div");
      tagsTmp.innerHTML = post.tags_html;
      if (tagsTmp.firstElementChild) mainCol.append(tagsTmp.firstElementChild);
    }

    const body = document.createElement("div");
    body.className = "post-body";
    body.dataset.progressPost = slug;
    body.innerHTML = post.body_html || "";

    const noteListInline = document.createElement("div");
    noteListInline.className = "note-list";
    noteListInline.dataset.empty = "1";

    mainCol.append(body, noteListInline);
    wrapper.append(mainCol);

    if (post.has_toc) {
      const aside = document.createElement("aside");
      aside.className = "rail rail-notes";
      aside.setAttribute("aria-label", "本文笔记");
      aside.innerHTML = '<div class="note-list" data-empty="1"></div>';
      wrapper.append(aside);
    }

    shell.replaceWith(wrapper);
    window.dispatchEvent(new CustomEvent("jasoncai:private-hydrated", { detail: { slug } }));

    if (location.hash) {
      let targetId = location.hash.slice(1);
      try {
        targetId = decodeURIComponent(targetId);
      } catch {
        /* keep raw */
      }
      document.getElementById(targetId)?.scrollIntoView();
    }
  } catch {
    if (msg) msg.textContent = "加载私有文档失败，请刷新重试。";
  }
}

async function injectPrivateHomeList(list) {
  const me = current();
  const tk = token();
  if (!isRootUser(me) || !tk) return;

  const api = window.__NOTES_API__ || "/api";
  try {
    const res = await fetch(`${api}/private/posts`, {
      headers: { Accept: "application/json", Authorization: `Bearer ${tk}` },
    });
    if (!res.ok) return;
    const data = await res.json();
    const posts = Array.isArray(data?.posts) ? data.posts : [];
    if (!posts.length) return;

    for (const post of posts) {
      if (!post.slug || list.querySelector(`li[data-progress-post="${CSS.escape(post.slug)}"]`)) continue;
      const li = document.createElement("li");
      li.dataset.date = post.date || "";
      li.dataset.progressPost = post.slug;
      li.dataset.private = "1";

      const timeEl = document.createElement("time");
      timeEl.textContent = post.date || "";

      const entry = document.createElement("div");
      entry.className = "entry";

      const link = document.createElement("a");
      link.href = post.rel_permalink || `/posts/${post.slug}.html`;
      link.textContent = post.title || post.slug;

      const badge = document.createElement("span");
      badge.className = "private-badge";
      badge.title = "仅 Root 用户可见";
      badge.textContent = "私有";

      const summary = document.createElement("p");
      summary.className = "summary";
      summary.textContent = post.summary || "";

      const foot = document.createElement("div");
      foot.className = "post-foot";
      if (post.tags_html) {
        const tmp = document.createElement("div");
        tmp.innerHTML = post.tags_html;
        if (tmp.firstElementChild) foot.append(tmp.firstElementChild);
      }
      const readMark = document.createElement("span");
      readMark.className = "read-mark";
      readMark.hidden = true;
      const noteMark = document.createElement("span");
      noteMark.className = "note-mark";
      foot.append(readMark, noteMark);

      entry.append(link, " ", badge, summary, foot);
      li.append(timeEl, entry);

      const siblings = [...list.querySelectorAll("li[data-date]")];
      const before = siblings.find((item) => (item.dataset.date || "") < (post.date || ""));
      if (before) list.insertBefore(li, before);
      else list.append(li);
    }

    window.dispatchEvent(new CustomEvent("jasoncai:private-list-updated"));
  } catch {
    /* 网络异常时静默降级，不影响公开首页 */
  }
}

function boot() {
  const shell = document.querySelector("[data-private-shell]");
  if (shell) {
    hydratePrivateArticle(shell);
    return;
  }
  const homeList = document.querySelector("ul.posts");
  if (homeList && document.querySelector(".read-filter")) {
    injectPrivateHomeList(homeList);
  }
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", boot, { once: true });
} else {
  boot();
}
