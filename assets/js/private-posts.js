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
    const pubDate = post.date || "";
    const updDate = post.updated || pubDate;
    const pubSpan = document.createElement("span");
    pubSpan.className = "meta-published";
    pubSpan.textContent = `发布 ${pubDate}`;
    const sepSpan = document.createElement("span");
    sepSpan.className = "meta-sep";
    sepSpan.setAttribute("aria-hidden", "true");
    sepSpan.textContent = "·";
    const updSpan = document.createElement("span");
    updSpan.className = "meta-updated";
    updSpan.textContent = `更新 ${updDate}`;
    const badge = document.createElement("span");
    badge.className = "private-badge";
    badge.textContent = "私有 · 仅 Root 可见";
    meta.append(pubSpan, sepSpan, updSpan, " ", badge);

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

let privatePostsPromise = null;

function loadPrivatePosts() {
  const me = current();
  const tk = token();
  if (!isRootUser(me) || !tk) return Promise.resolve([]);

  const api = window.__NOTES_API__ || "/api";
  if (!privatePostsPromise) {
    privatePostsPromise = fetch(`${api}/private/posts`, {
      headers: { Accept: "application/json", Authorization: `Bearer ${tk}` },
    })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => (Array.isArray(data?.posts) ? data.posts : []))
      .catch(() => []);
  }
  return privatePostsPromise;
}

function postTags(post) {
  if (Array.isArray(post.tags) && post.tags.length) return post.tags.map((tag) => String(tag));
  const tmp = document.createElement("div");
  tmp.innerHTML = post.tags_html || "";
  return [...tmp.querySelectorAll("a.tag-chip")]
    .map((chip) => {
      const match = (chip.getAttribute("href") || "").match(/\/tags\/([^/]+)\.html$/);
      return match ? decodeURIComponent(match[1]) : "";
    })
    .filter(Boolean);
}

function parseTimestamp(value) {
  if (typeof value === "number" && Number.isFinite(value)) return value;
  const text = String(value || "").trim();
  if (!text) return Number.NaN;
  if (/^-?\d+$/.test(text)) return Number(text);
  const ms = Date.parse(text);
  return Number.isFinite(ms) ? Math.floor(ms / 1000) : Number.NaN;
}

function itemTimestamp(li) {
  const fromTs = parseTimestamp(li.dataset.ts);
  if (Number.isFinite(fromTs)) return fromTs;
  return parseTimestamp(li.dataset.updated || li.dataset.date);
}

function makePrivateListItem(post) {
  const pubDate = post.date || "";
  const updDate = post.updated || pubDate;
  const li = document.createElement("li");
  li.dataset.date = pubDate;
  li.dataset.updated = updDate;
  const ts = parseTimestamp(post.ts ?? post.iso_updated ?? post.updated ?? post.iso_date ?? post.date);
  if (Number.isFinite(ts)) li.dataset.ts = String(ts);
  li.dataset.progressPost = post.slug;
  li.dataset.private = "1";

  const datesWrap = document.createElement("div");
  datesWrap.className = "post-dates";
  const timeEl = document.createElement("time");
  if (post.iso_updated || post.iso_date) {
    timeEl.setAttribute("datetime", post.iso_updated || post.iso_date);
  }
  timeEl.title = `发布 ${pubDate} · 更新 ${updDate}`;
  timeEl.textContent = updDate;
  datesWrap.append(timeEl);
  if (updDate && pubDate && updDate !== pubDate) {
    const pubEl = document.createElement("span");
    pubEl.className = "published-at";
    pubEl.textContent = `发布 ${pubDate}`;
    datesWrap.append(pubEl);
  }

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
  li.append(datesWrap, entry);
  return li;
}

function insertByDate(list, li) {
  const siblings = [...list.querySelectorAll("li[data-date]")];
  const targetTs = itemTimestamp(li);
  const targetKey = li.dataset.updated || li.dataset.date || "";
  const before = siblings.find((item) => {
    const itemTs = itemTimestamp(item);
    if (Number.isFinite(targetTs) && Number.isFinite(itemTs) && itemTs !== targetTs) {
      return itemTs < targetTs;
    }
    return (item.dataset.updated || item.dataset.date || "") < targetKey;
  });
  if (before) list.insertBefore(li, before);
  else list.append(li);
}

function injectPrivateHomeList(list, posts) {
  for (const post of posts) {
    if (!post.slug || list.querySelector(`li[data-progress-post="${CSS.escape(post.slug)}"]`)) continue;
    insertByDate(list, makePrivateListItem(post));
  }
  window.dispatchEvent(new CustomEvent("jasoncai:private-list-updated"));
}

function injectPrivateTagList(list, posts) {
  const term = list.dataset.tagTerm;
  if (!term) return;
  let added = 0;
  for (const post of posts) {
    if (!postTags(post).includes(term)) continue;
    if (!post.slug || list.querySelector(`li[data-progress-post="${CSS.escape(post.slug)}"]`)) continue;
    insertByDate(list, makePrivateListItem(post));
    added += 1;
  }
  const count = document.querySelector("[data-tag-count]");
  if (count) count.textContent = String(list.querySelectorAll("li").length);
  if (added) window.dispatchEvent(new CustomEvent("jasoncai:private-list-updated"));
}

function augmentTagCloudCounts(posts) {
  if (!posts.length) return;
  const additions = new Map();
  for (const post of posts) {
    for (const tag of postTags(post)) additions.set(tag, (additions.get(tag) || 0) + 1);
  }
  for (const chip of document.querySelectorAll("nav.tag-cloud a.tag-chip")) {
    if (chip.dataset.privateCountApplied) continue;
    const match = (chip.getAttribute("href") || "").match(/\/tags\/([^/]+)\.html$/);
    if (!match) continue;
    const add = additions.get(decodeURIComponent(match[1])) || 0;
    if (!add) continue;
    const count = chip.querySelector(".count");
    if (!count) continue;
    count.textContent = String((Number(count.textContent) || 0) + add);
    chip.dataset.privateCountApplied = "1";
  }
}

async function boot() {
  const shell = document.querySelector("[data-private-shell]");
  if (shell) {
    hydratePrivateArticle(shell);
    return;
  }
  const tagList = document.querySelector("ul.posts[data-tag-term]");
  const homeList = document.querySelector("ul.posts");
  const isHomeList = Boolean(homeList && document.querySelector(".read-filter"));
  if (!tagList && !isHomeList && !document.querySelector("nav.tag-cloud")) return;

  const posts = await loadPrivatePosts();
  if (!posts.length) return;
  if (tagList) injectPrivateTagList(tagList, posts);
  if (isHomeList) injectPrivateHomeList(homeList, posts);
  augmentTagCloudCounts(posts);
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", boot, { once: true });
} else {
  boot();
}
