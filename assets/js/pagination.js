// 首页与标签页的客户端分页：保留静态 HTML 完整性，兼容阅读状态过滤、私有文章注入与写作日历跳转。

import {
  DEFAULT_PAGE_SIZE,
  pageSlice,
  pageForIndex,
  visiblePageNumbers,
} from "./pagination-core.mjs";

let currentPage = 1;

function readPageFromUrl() {
  const params = new URLSearchParams(location.search);
  const raw = params.get("page");
  const parsed = Number.parseInt(raw || "1", 10);
  return Number.isFinite(parsed) && parsed >= 1 ? parsed : 1;
}

function writePageToUrl(page, push = false) {
  const url = new URL(location.href);
  if (page <= 1) url.searchParams.delete("page");
  else url.searchParams.set("page", String(page));
  if (url.href === location.href) return;
  if (push) history.pushState(null, "", url);
  else history.replaceState(null, "", url);
}

function getList() {
  return document.querySelector("ul.posts");
}

function getMatchedItems(list) {
  return [...list.querySelectorAll(":scope > li")].filter((li) => li.dataset.filterOut !== "1");
}

function ensureNav(list) {
  let nav = list.parentElement.querySelector("nav.pagination");
  if (!nav) {
    nav = document.createElement("nav");
    nav.className = "pagination";
    nav.setAttribute("aria-label", "文章分页");
    list.after(nav);
  }
  return nav;
}

function scrollToListTop(list) {
  const anchor = document.querySelector(".read-filter") || list;
  const top = anchor.getBoundingClientRect().top + window.scrollY - 24;
  window.scrollTo({ top: Math.max(0, top), behavior: "smooth" });
}

function renderPagination(options = {}) {
  const list = getList();
  if (!list) return;
  const { resetPage = false, scrollTop = false, pushHistory = false } = options;

  if (resetPage) currentPage = 1;

  const allItems = [...list.querySelectorAll(":scope > li")];
  const matched = getMatchedItems(list);
  const { page, totalPages, start, end } = pageSlice(matched.length, currentPage, DEFAULT_PAGE_SIZE);
  currentPage = page;

  const visibleSet = new Set(matched.slice(start, end));
  for (const li of allItems) {
    li.hidden = !visibleSet.has(li);
  }

  writePageToUrl(currentPage, pushHistory);

  const nav = ensureNav(list);
  if (totalPages <= 1) {
    nav.hidden = true;
    nav.replaceChildren();
    return;
  }

  nav.hidden = false;
  const frag = document.createDocumentFragment();

  const prev = document.createElement("button");
  prev.type = "button";
  prev.className = "page-btn page-prev";
  prev.textContent = "← 上一页";
  prev.disabled = currentPage <= 1;
  prev.dataset.page = String(Math.max(1, currentPage - 1));
  frag.append(prev);

  const pagesWrap = document.createElement("div");
  pagesWrap.className = "page-nums";
  for (const token of visiblePageNumbers(currentPage, totalPages)) {
    if (token === "...") {
      const gap = document.createElement("span");
      gap.className = "page-gap";
      gap.setAttribute("aria-hidden", "true");
      gap.textContent = "…";
      pagesWrap.append(gap);
      continue;
    }
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "page-btn page-num";
    btn.textContent = String(token);
    btn.dataset.page = String(token);
    if (token === currentPage) btn.setAttribute("aria-current", "page");
    pagesWrap.append(btn);
  }
  frag.append(pagesWrap);

  const next = document.createElement("button");
  next.type = "button";
  next.className = "page-btn page-next";
  next.textContent = "下一页 →";
  next.disabled = currentPage >= totalPages;
  next.dataset.page = String(Math.min(totalPages, currentPage + 1));
  frag.append(next);

  const info = document.createElement("span");
  info.className = "page-info";
  info.textContent = `第 ${currentPage} / ${totalPages} 页 · 共 ${matched.length} 篇`;
  frag.append(info);

  nav.replaceChildren(frag);

  if (scrollTop) scrollToListTop(list);
}

function revealPostItem(li) {
  const list = getList();
  if (!list || !li) return false;
  if (li.dataset.filterOut === "1") return false;
  const matched = getMatchedItems(list);
  const idx = matched.indexOf(li);
  if (idx === -1) return false;
  const targetPage = pageForIndex(idx, DEFAULT_PAGE_SIZE);
  if (targetPage !== currentPage || li.hidden) {
    currentPage = targetPage;
    renderPagination({ pushHistory: false, scrollTop: false });
  }
  return true;
}

function boot() {
  const list = getList();
  if (!list) return;
  currentPage = readPageFromUrl();
  const nav = ensureNav(list);
  nav.addEventListener("click", (event) => {
    const btn = event.target.closest("button[data-page]");
    if (!btn || btn.disabled) return;
    const next = Number.parseInt(btn.dataset.page, 10);
    if (!Number.isFinite(next) || next === currentPage) return;
    currentPage = next;
    renderPagination({ pushHistory: true, scrollTop: true });
  });

  window.addEventListener("popstate", () => {
    currentPage = readPageFromUrl();
    renderPagination({ pushHistory: false, scrollTop: false });
  });

  renderPagination({ pushHistory: false, scrollTop: false });
}

window.__paginatePosts = (opts) => renderPagination(opts);
window.__revealPostItem = (li) => revealPostItem(li);
window.__PAGE_SIZE = DEFAULT_PAGE_SIZE;

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", boot, { once: true });
} else {
  boot();
}
window.addEventListener("jasoncai:private-list-updated", () => {
  renderPagination({ pushHistory: false, scrollTop: false });
});
