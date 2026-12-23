import test from "node:test";
import assert from "node:assert/strict";
import {
  DEFAULT_PAGE_SIZE,
  totalPages,
  clampPage,
  pageSlice,
  pageForIndex,
  visiblePageNumbers,
} from "../../assets/js/pagination-core.mjs";

test("totalPages handles zero, exact multiples, and remainders", () => {
  assert.equal(DEFAULT_PAGE_SIZE, 20);
  assert.equal(totalPages(0, 20), 1);
  assert.equal(totalPages(1, 20), 1);
  assert.equal(totalPages(20, 20), 1);
  assert.equal(totalPages(21, 20), 2);
  assert.equal(totalPages(207, 20), 11);
});

test("clampPage clamps invalid, negative, and out-of-range values", () => {
  assert.equal(clampPage(null, 5), 1);
  assert.equal(clampPage("abc", 5), 1);
  assert.equal(clampPage(0, 5), 1);
  assert.equal(clampPage(-3, 5), 1);
  assert.equal(clampPage("3", 5), 3);
  assert.equal(clampPage(99, 5), 5);
});

test("pageSlice returns valid [start, end) range", () => {
  assert.deepEqual(pageSlice(207, 1, 20), { page: 1, totalPages: 11, start: 0, end: 20 });
  assert.deepEqual(pageSlice(207, 2, 20), { page: 2, totalPages: 11, start: 20, end: 40 });
  assert.deepEqual(pageSlice(207, 11, 20), { page: 11, totalPages: 11, start: 200, end: 207 });
  assert.deepEqual(pageSlice(207, 99, 20), { page: 11, totalPages: 11, start: 200, end: 207 });
  assert.deepEqual(pageSlice(0, 1, 20), { page: 1, totalPages: 1, start: 0, end: 0 });
});

test("pageForIndex maps 0-based item index to 1-based page", () => {
  assert.equal(pageForIndex(0, 20), 1);
  assert.equal(pageForIndex(19, 20), 1);
  assert.equal(pageForIndex(20, 20), 2);
  assert.equal(pageForIndex(40, 20), 3);
});

test("visiblePageNumbers collapses middle gaps cleanly", () => {
  assert.deepEqual(visiblePageNumbers(1, 1), [1]);
  assert.deepEqual(visiblePageNumbers(3, 7), [1, 2, 3, 4, 5, 6, 7]);
  assert.deepEqual(visiblePageNumbers(1, 11), [1, 2, 3, 4, "...", 11]);
  assert.deepEqual(visiblePageNumbers(6, 11), [1, "...", 5, 6, 7, "...", 11]);
  assert.deepEqual(visiblePageNumbers(11, 11), [1, "...", 8, 9, 10, 11]);
  assert.deepEqual(visiblePageNumbers(4, 11), [1, 2, 3, 4, 5, "...", 11]);
});
