// 分页纯逻辑：供首页与标签页的客户端分页复用，不依赖 DOM。

export const DEFAULT_PAGE_SIZE = 20;

export function totalPages(totalItems, pageSize = DEFAULT_PAGE_SIZE) {
  const n = Math.max(0, Number(totalItems) || 0);
  const size = Math.max(1, Number(pageSize) || DEFAULT_PAGE_SIZE);
  return Math.max(1, Math.ceil(n / size));
}

export function clampPage(rawPage, pages) {
  const max = Math.max(1, Number(pages) || 1);
  const parsed = Number.parseInt(String(rawPage ?? "1"), 10);
  if (!Number.isFinite(parsed) || parsed < 1) return 1;
  return Math.min(parsed, max);
}

export function pageSlice(totalItems, rawPage, pageSize = DEFAULT_PAGE_SIZE) {
  const total = Math.max(0, Number(totalItems) || 0);
  const size = Math.max(1, Number(pageSize) || DEFAULT_PAGE_SIZE);
  const pages = totalPages(total, size);
  const page = clampPage(rawPage, pages);
  const start = (page - 1) * size;
  const end = Math.min(total, start + size);
  return { page, totalPages: pages, start, end };
}

export function pageForIndex(index, pageSize = DEFAULT_PAGE_SIZE) {
  const idx = Math.max(0, Number(index) || 0);
  const size = Math.max(1, Number(pageSize) || DEFAULT_PAGE_SIZE);
  return Math.floor(idx / size) + 1;
}

/**
 * 生成紧凑页码序列（包含首尾页、当前页左右各 1 页，缺口 > 1 时插 "..."）。
 * 总页数 <= 7 时直接返回完整页码。
 */
export function visiblePageNumbers(current, pages) {
  const total = Math.max(1, Number(pages) || 1);
  const cur = clampPage(current, total);
  if (total <= 7) {
    return Array.from({ length: total }, (_, i) => i + 1);
  }
  const keep = new Set([1, total, cur - 1, cur, cur + 1]);
  if (cur <= 3) keep.add(2), keep.add(3), keep.add(4);
  if (cur >= total - 2) keep.add(total - 1), keep.add(total - 2), keep.add(total - 3);

  const sorted = [...keep].filter((p) => p >= 1 && p <= total).sort((a, b) => a - b);
  const out = [];
  for (let i = 0; i < sorted.length; i += 1) {
    const p = sorted[i];
    if (i > 0) {
      const gap = p - sorted[i - 1];
      if (gap === 2) out.push(sorted[i - 1] + 1);
      else if (gap > 2) out.push("...");
    }
    out.push(p);
  }
  return out;
}
