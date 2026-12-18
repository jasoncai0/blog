#!/usr/bin/env python3
"""notesd — 博客的批注 / 阅读进度同步服务。

只用标准库（http.server + sqlite3），单进程、单文件、单库：

    GET    /api/summary                 首页要的全部计数与进度
    GET    /api/notes/<slug>            某篇文章的全部批注
    PUT    /api/notes/<slug>/<id>       新增或更新一条批注
    DELETE /api/notes/<slug>/<id>       删除一条批注（留墓碑，便于多端同步）
    GET    /api/progress                全部阅读进度
    PUT    /api/progress/<slug>         更新一篇的进度
    GET    /healthz                     探活

除 /healthz 与 /api/login 外，所有接口都要 `Authorization: Bearer <token>`；
数据按登录用户隔离，AI 任务与会话管理只对 admin 开放。

数据落在 --db 指定的 SQLite 文件里；每次写入都额外记一条 note_rev，
误改或被人乱写时可以按时间回滚。
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import re
import secrets
import queue
import sqlite3
import threading
import time
from collections import defaultdict, deque
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

SCHEMA_VERSION = 2
PBKDF2_ROUNDS = 120_000
TOKEN_TTL = 180 * 24 * 3600
USERNAME_RE = re.compile(r"^[A-Za-z0-9_-]{3,24}$")
MAX_BODY = 64 * 1024
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,79}$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{5,63}$")
SESSION_RE = re.compile(r"^[0-9a-zA-Z][0-9a-zA-Z-]{7,63}$")
WS_RE = re.compile(r"^/?[A-Za-z0-9][A-Za-z0-9._/-]{0,255}$")  # 允许绝对路径，bridge 直接当 cwd 用
QUESTION_RE = re.compile(r"[?？]|为什么|怎么|是不是|如何|能不能")
MAX_ATTEMPTS = 3
BUSY_MARK = "active write handle"  # dsh 的会话被别的进程占着时的错误片断
MAX_THREAD = 50
MAX_THREAD_TEXT = 4000
MAX_Q = 400
MAX_CONTEXT = 80

SCHEMA = """
CREATE TABLE IF NOT EXISTS notes (
  id      TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL DEFAULT 0,
  slug    TEXT NOT NULL,
  q       TEXT NOT NULL,
  pre     TEXT NOT NULL DEFAULT '',
  post    TEXT NOT NULL DEFAULT '',
  block   INTEGER NOT NULL DEFAULT 0,
  t       INTEGER NOT NULL DEFAULT 0,
  thread  TEXT NOT NULL,
  deleted INTEGER NOT NULL DEFAULT 0,
  updated INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS notes_user_slug ON notes(user_id, slug, deleted);
CREATE TABLE IF NOT EXISTS note_rev (
  seq     INTEGER PRIMARY KEY AUTOINCREMENT,
  note_id TEXT NOT NULL,
  slug    TEXT NOT NULL,
  action  TEXT NOT NULL,
  payload TEXT NOT NULL,
  at      INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS progress (
  user_id INTEGER NOT NULL DEFAULT 0,
  slug    TEXT NOT NULL,
  p       INTEGER NOT NULL,
  t       INTEGER NOT NULL,
  d       INTEGER NOT NULL,
  PRIMARY KEY (user_id, slug)
);
CREATE TABLE IF NOT EXISTS favorites (
  user_id INTEGER NOT NULL DEFAULT 0,
  slug    TEXT NOT NULL,
  t       INTEGER NOT NULL,
  updated INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (user_id, slug)
);
CREATE TABLE IF NOT EXISTS jobs (
  id         TEXT PRIMARY KEY,
  slug       TEXT NOT NULL,
  note_id    TEXT NOT NULL,
  session_id TEXT NOT NULL,
  kind       TEXT NOT NULL DEFAULT 'auto',
  prompt     TEXT NOT NULL DEFAULT '',
  status     TEXT NOT NULL DEFAULT 'pending',
  attempts   INTEGER NOT NULL DEFAULT 0,
  worker     TEXT NOT NULL DEFAULT '',
  claimed_at INTEGER NOT NULL DEFAULT 0,
  heartbeat  INTEGER NOT NULL DEFAULT 0,
  error      TEXT NOT NULL DEFAULT '',
  created    INTEGER NOT NULL DEFAULT 0,
  updated    INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS jobs_status ON jobs(status, created);
CREATE INDEX IF NOT EXISTS jobs_note ON jobs(note_id, status);
CREATE TABLE IF NOT EXISTS sessions (
  slug       TEXT PRIMARY KEY,
  session_id TEXT NOT NULL,
  workspace  TEXT NOT NULL DEFAULT '',
  title      TEXT NOT NULL DEFAULT '',
  updated    INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS users (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  username       TEXT NOT NULL,
  username_lower TEXT NOT NULL UNIQUE,
  pass_hash      TEXT NOT NULL,
  role           TEXT NOT NULL DEFAULT 'user',
  created        INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS auth_tokens (
  token_hash TEXT PRIMARY KEY,
  user_id    INTEGER NOT NULL,
  created    INTEGER NOT NULL DEFAULT 0,
  expires    INTEGER NOT NULL DEFAULT 0,
  name       TEXT NOT NULL DEFAULT 'browser'
);
CREATE INDEX IF NOT EXISTS auth_user ON auth_tokens(user_id);
"""


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ROUNDS)
    return f"pbkdf2${PBKDF2_ROUNDS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, rounds, salt_hex, hash_hex = stored.split("$")
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(rounds))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), hash_hex)


def token_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def job_summary(job: dict) -> dict:
    return {
        "id": job.get("id", ""),
        "status": job.get("status", ""),
        "attempts": job.get("attempts", 0),
        "error": job.get("error", ""),
    }


def now() -> int:
    return int(time.time() * 1000)


def latest_question(thread: list, fallback: str = "") -> str:
    """多轮时要答的是最新那层人写的话，不是 1 楼。"""
    for floor in reversed(thread or []):
        if floor.get("author") != "AI" and (floor.get("text") or "").strip():
            return floor["text"]
    return fallback


class Store:
    def __init__(self, path: str):
        self.path = path
        self._lock = threading.RLock()
        self.conn = sqlite3.connect(path, check_same_thread=False, timeout=10)
        self.conn.row_factory = sqlite3.Row
        self._subs: dict[str, list[queue.Queue]] = defaultdict(list)
        self._subs_lock = threading.Lock()
        self.conn.executescript(SCHEMA)
        # 老库的 jobs 没有 user_id：任务完成时要推到「主人:文章」频道，缺了就推丢。
        cols = {r["name"] for r in self.conn.execute("PRAGMA table_info(jobs)")}
        if "user_id" not in cols:
            self.conn.execute("ALTER TABLE jobs ADD COLUMN user_id INTEGER NOT NULL DEFAULT 0")
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        self.conn.commit()

    def close(self) -> None:
        with self._lock:
            self.conn.close()

    # ---- users & tokens ----
    def create_user(self, username: str, password: str, role: str = "user") -> dict | None:
        if not USERNAME_RE.match(username or ""):
            return None
        row = {
            "username": username,
            "username_lower": username.lower(),
            "pass_hash": hash_password(password),
            "role": role if role in ("user", "admin") else "user",
            "created": now(),
        }
        with self._lock:
            try:
                cur = self.conn.execute(
                    "INSERT INTO users (username, username_lower, pass_hash, role, created)"
                    " VALUES (?, ?, ?, ?, ?)",
                    (row["username"], row["username_lower"], row["pass_hash"], row["role"], row["created"]),
                )
            except sqlite3.IntegrityError:
                return None
            self.conn.commit()
        return {"id": cur.lastrowid, "username": username, "role": row["role"]}

    def user_by_name(self, username: str) -> sqlite3.Row | None:
        with self._lock:
            return self.conn.execute(
                "SELECT * FROM users WHERE username_lower = ?", ((username or "").lower(),)
            ).fetchone()

    def user_by_id(self, user_id: int) -> dict | None:
        with self._lock:
            row = self.conn.execute("SELECT id, username, role FROM users WHERE id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    def create_token(self, user_id: int, name: str = "browser", expires: int = 0) -> str:
        token = secrets.token_urlsafe(32)
        ttl = expires if expires > 0 else now() // 1000 + TOKEN_TTL
        with self._lock:
            self.conn.execute(
                "INSERT INTO auth_tokens (token_hash, user_id, created, expires, name) VALUES (?, ?, ?, ?, ?)",
                (token_hash(token), user_id, now(), ttl, name),
            )
            self.conn.commit()
        return token

    def user_for_token(self, token: str) -> dict | None:
        with self._lock:
            row = self.conn.execute(
                "SELECT u.id, u.username, u.role, a.expires FROM auth_tokens a"
                " JOIN users u ON u.id = a.user_id WHERE a.token_hash = ?",
                (token_hash(token),),
            ).fetchone()
            if row is None:
                return None
            if row["expires"] and row["expires"] <= now() // 1000:
                return None
            return {"id": row["id"], "username": row["username"], "role": row["role"]}

    def set_password(self, user_id: int, password: str) -> None:
        with self._lock:
            self.conn.execute(
                "UPDATE users SET pass_hash = ? WHERE id = ?", (hash_password(password), user_id)
            )
            self.conn.commit()

    def drop_other_tokens(self, user_id: int, keep_hash: str) -> None:
        """改密码后把别的设备踢下线，当前这台和 bridge 的长令牌保留。"""
        with self._lock:
            self.conn.execute(
                "DELETE FROM auth_tokens WHERE user_id = ? AND token_hash != ? AND name != 'bridge'",
                (user_id, keep_hash),
            )
            self.conn.commit()

    def drop_token(self, token: str) -> None:
        with self._lock:
            self.conn.execute("DELETE FROM auth_tokens WHERE token_hash = ?", (token_hash(token),))
            self.conn.commit()

    # ---- notes ----
    def note(self, user_id: int, slug: str, note_id: str) -> sqlite3.Row | None:
        with self._lock:
            return self.conn.execute(
                "SELECT * FROM notes WHERE user_id = ? AND slug = ? AND id = ?", (user_id, slug, note_id)
            ).fetchone()

    def notes_for(self, user_id: int, slug: str) -> list[sqlite3.Row]:
        with self._lock:
            return self.conn.execute(
                "SELECT * FROM notes WHERE user_id = ? AND slug = ? AND deleted = 0 ORDER BY t ASC",
                (user_id, slug),
            ).fetchall()

    def deleted_ids(self, user_id: int, slug: str) -> list[str]:
        with self._lock:
            return [
                row["id"]
                for row in self.conn.execute(
                    "SELECT id FROM notes WHERE user_id = ? AND slug = ? AND deleted = 1", (user_id, slug)
                )
            ]

    def counts(self, user_id: int) -> dict[str, int]:
        with self._lock:
            return {
                row["slug"]: row["n"]
                for row in self.conn.execute(
                    "SELECT slug, COUNT(*) AS n FROM notes WHERE user_id = ? AND deleted = 0 GROUP BY slug",
                    (user_id,),
                )
            }

    def put_note(self, user_id: int, slug: str, payload: dict) -> bool:
        with self._lock:
            # 楼层只增不减：别人（或 AI）追加的 2 楼以后，旧的整条 PUT 不能把它们抹掉。
            # 客户端只会改 1 楼，所以比现有短的 thread 一律补回尾巴。
            owned = self.conn.execute(
                "SELECT user_id, thread FROM notes WHERE id = ?", (payload["id"],)
            ).fetchone()
            if owned is not None and owned["user_id"] != user_id:
                return False
            row = owned
            thread = list(payload["thread"])
            if row is not None:
                old = json.loads(row["thread"])
                if len(old) > len(thread):
                    thread = thread + old[len(thread):]
                    payload = {**payload, "thread": thread}
            self.conn.execute(
                """INSERT INTO notes (id, user_id, slug, q, pre, post, block, t, thread, deleted, updated)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                   ON CONFLICT(id) DO UPDATE SET
                     slug = excluded.slug, q = excluded.q, pre = excluded.pre, post = excluded.post,
                     block = excluded.block, t = excluded.t, thread = excluded.thread,
                     deleted = 0, updated = excluded.updated""",
                (
                    payload["id"],
                    user_id,
                    slug,
                    payload["q"],
                    payload["pre"],
                    payload["post"],
                    payload["block"],
                    payload["t"],
                    json.dumps(thread, ensure_ascii=False),
                    now(),
                ),
            )
            self.rev(payload["id"], slug, "put", payload)
            self.conn.commit()
            return True

    def add_reply(self, user_id: int, slug: str, note_id: str, reply: dict) -> tuple[str, dict | None]:
        """把一条回复追加到楼层末尾。返回 (状态, 笔记)。"""
        with self._lock:
            row = self.conn.execute(
                "SELECT * FROM notes WHERE user_id = ? AND slug = ? AND id = ? AND deleted = 0",
                (user_id, slug, note_id),
            ).fetchone()
            if row is None:
                return "missing", None
            thread = json.loads(row["thread"])
            if len(thread) >= MAX_THREAD:
                return "full", None
            thread.append(reply)
            updated = now()
            self.conn.execute(
                "UPDATE notes SET thread = ?, updated = ? WHERE user_id = ? AND slug = ? AND id = ?",
                (json.dumps(thread, ensure_ascii=False), updated, user_id, slug, note_id),
            )
            self.rev(note_id, slug, "reply", reply)
            self.conn.commit()
            note = {
                "id": row["id"],
                "q": row["q"],
                "pre": row["pre"],
                "post": row["post"],
                "block": row["block"],
                "t": row["t"],
                "thread": thread,
                "updated": updated,
            }
        self.publish(f"note:{user_id}:{slug}", "note.updated", {"note": note})
        return "ok", note

    def delete_note(self, user_id: int, slug: str, note_id: str) -> bool:
        with self._lock:
            cur = self.conn.execute(
                "UPDATE notes SET deleted = 1, updated = ? WHERE user_id = ? AND slug = ? AND id = ? AND deleted = 0",
                (now(), user_id, slug, note_id),
            )
            if cur.rowcount:
                self.rev(note_id, slug, "delete", {"id": note_id})
            self.conn.commit()
            return bool(cur.rowcount)

    def rev(self, note_id: str, slug: str, action: str, payload: dict) -> None:
        self.conn.execute(
            "INSERT INTO note_rev (note_id, slug, action, payload, at) VALUES (?, ?, ?, ?, ?)",
            (note_id, slug, action, json.dumps(payload, ensure_ascii=False), now()),
        )

    # ---- progress ----
    def progress(self, user_id: int) -> dict[str, dict]:
        with self._lock:
            return {
                row["slug"]: {"p": row["p"], "t": row["t"], "d": bool(row["d"])}
                for row in self.conn.execute("SELECT * FROM progress WHERE user_id = ?", (user_id,))
            }

    def put_progress(self, user_id: int, slug: str, p: int, t: int, d: bool) -> dict:
        with self._lock:
            row = self.conn.execute(
                "SELECT p, t, d FROM progress WHERE user_id = ? AND slug = ?", (user_id, slug)
            ).fetchone()
            best_p = max(p, row["p"]) if row else p
            best_t = max(t, row["t"]) if row else t
            best_d = int(bool(d) or bool(row["d"]) if row else bool(d))
            self.conn.execute(
                """INSERT INTO progress (user_id, slug, p, t, d) VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(user_id, slug) DO UPDATE SET p = excluded.p, t = excluded.t, d = excluded.d""",
                (user_id, slug, best_p, best_t, best_d),
            )
            self.conn.commit()
            return {"p": best_p, "t": best_t, "d": bool(best_d)}


    # ---- favorites ----
    def favorites(self, user_id: int) -> dict[str, int]:
        with self._lock:
            return {
                row["slug"]: row["t"]
                for row in self.conn.execute("SELECT slug, t FROM favorites WHERE user_id = ?", (user_id,))
            }

    def put_favorite(self, user_id: int, slug: str, t: int) -> dict:
        with self._lock:
            self.conn.execute(
                """INSERT INTO favorites (user_id, slug, t, updated) VALUES (?, ?, ?, ?)
                   ON CONFLICT(user_id, slug) DO UPDATE SET t = excluded.t, updated = excluded.updated""",
                (user_id, slug, t, now()),
            )
            self.conn.commit()
            return {"slug": slug, "t": t}

    def delete_favorite(self, user_id: int, slug: str) -> bool:
        with self._lock:
            cur = self.conn.execute("DELETE FROM favorites WHERE user_id = ? AND slug = ?", (user_id, slug))
            self.conn.commit()
            return bool(cur.rowcount)

    # ---- events ----
    def subscribe(self, channel: str) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=100)
        with self._subs_lock:
            self._subs[channel].append(q)
        return q

    def unsubscribe(self, channel: str, q: queue.Queue) -> None:
        with self._subs_lock:
            if q in self._subs.get(channel, []):
                self._subs[channel].remove(q)

    def publish(self, channel: str, event: str, data: dict) -> None:
        with self._subs_lock:
            queues = list(self._subs.get(channel, []))
        for q in queues:
            try:
                q.put_nowait({"event": event, "data": data})
            except queue.Full:
                pass

    # ---- jobs ----
    def create_job(self, slug: str, note_id: str, session_id: str, prompt: str, kind: str, user_id: int = 0) -> dict:
        job_id = "job-" + os.urandom(6).hex()
        ts = now()
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT INTO jobs(id, slug, note_id, session_id, kind, prompt, status, created, updated, user_id) "
                "VALUES(?,?,?,?,?,?,'pending',?,?,?)",
                (job_id, slug, note_id, session_id, kind, prompt, ts, ts, user_id),
            )
        job = self.job(job_id) or {}
        self.publish("jobs", "job.created", job)
        self.publish(f"note:{user_id}:{slug}", "job.updated", {"note_id": note_id, "job": job_summary(job)})
        return job

    def job(self, job_id: str) -> dict | None:
        with self._lock:
            row = self.conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
            return dict(row) if row else None

    def active_job(self, note_id: str) -> dict | None:
        with self._lock:
            row = self.conn.execute(
                "SELECT * FROM jobs WHERE note_id=? AND status IN ('pending','running') ORDER BY created DESC LIMIT 1",
                (note_id,),
            ).fetchone()
            return dict(row) if row else None

    def latest_job(self, note_id: str) -> dict | None:
        with self._lock:
            row = self.conn.execute(
                "SELECT * FROM jobs WHERE note_id=? ORDER BY created DESC LIMIT 1", (note_id,)
            ).fetchone()
            return dict(row) if row else None

    def pending_jobs(self) -> list[dict]:
        with self._lock:
            rows = self.conn.execute(
                "SELECT * FROM jobs WHERE status='pending' ORDER BY created LIMIT 50"
            ).fetchall()
            return [dict(r) for r in rows]

    def claim_job(self, job_id: str, worker: str) -> dict | None:
        ts = now()
        with self._lock, self.conn:
            cur = self.conn.execute(
                "UPDATE jobs SET status='running', worker=?, attempts=attempts+1, claimed_at=?, "
                "heartbeat=?, updated=? WHERE id=? AND status='pending'",
                (worker, ts, ts, ts, job_id),
            )
            if cur.rowcount != 1:
                return None
        return self.job(job_id)

    def finish_job(self, job_id: str, ok: bool, error: str) -> dict | None:
        row = self.job(job_id)
        if row is None:
            return None
        attempts = row["attempts"]
        if ok:
            status, error = "done", ""
        elif BUSY_MARK in (error or ""):
            # 会话被桌面端占用是暂态，不是任务失败：退回队列，不消耗重试次数。
            status = "pending"
            attempts = max(0, attempts - 1)
        elif attempts >= MAX_ATTEMPTS:
            status = "blocked"
        else:
            status = "pending"
        with self._lock, self.conn:
            self.conn.execute(
                "UPDATE jobs SET status=?, error=?, attempts=?, updated=? WHERE id=?",
                (status, error, attempts, now(), job_id),
            )
        job = self.job(job_id)
        if job:
            self.publish("jobs", "job.updated", job)
            self.publish(
                f"note:{job.get('user_id', 0)}:{job['slug']}",
                "job.updated",
                {"note_id": job["note_id"], "job": job_summary(job)},
            )
        return job

    def upsert_session(self, slug: str, session_id: str, workspace: str, title: str) -> dict:
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT INTO sessions(slug, session_id, workspace, title, updated) VALUES(?,?,?,?,?) "
                "ON CONFLICT(slug) DO UPDATE SET session_id=excluded.session_id, "
                "workspace=excluded.workspace, title=excluded.title, updated=excluded.updated",
                (slug, session_id, workspace, title, now()),
            )
        return self.session_for(slug) or {}

    def session_for(self, slug: str) -> dict | None:
        with self._lock:
            row = self.conn.execute("SELECT * FROM sessions WHERE slug=?", (slug,)).fetchone()
            return dict(row) if row else None


class Limiter:
    """每个 IP 每分钟最多 120 次写、600 次读。"""

    def __init__(self) -> None:
        self.hits: dict[str, deque] = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, ip: str, write: bool) -> bool:
        return self.allow_n(ip, 120 if write else 600)

    def allow_login(self, ip: str) -> bool:
        return self.allow_n(ip, 10)

    def allow_n(self, ip: str, limit: int) -> bool:
        cutoff = time.time() - 60
        with self.lock:
            q = self.hits[ip]
            while q and q[0] < cutoff:
                q.popleft()
            if len(q) >= limit:
                return False
            q.append(time.time())
            return True


def clean_text(value, limit: int) -> str:
    if not isinstance(value, str):
        return ""
    return value.strip()[:limit]


def validate_note(raw: dict) -> dict | None:
    if not isinstance(raw, dict):
        return None
    note_id = raw.get("id")
    if not isinstance(note_id, str) or not ID_RE.match(note_id):
        return None
    q = clean_text(raw.get("q"), MAX_Q)
    if not q:
        return None
    block = raw.get("block")
    if not isinstance(block, int) or isinstance(block, bool) or block < 0:
        return None
    t = raw.get("t")
    if not isinstance(t, (int, float)) or isinstance(t, bool) or t <= 0:
        return None
    thread_raw = raw.get("thread")
    if not isinstance(thread_raw, list) or not 1 <= len(thread_raw) <= MAX_THREAD:
        return None
    thread = []
    for item in thread_raw:
        if not isinstance(item, dict):
            return None
        # 只划了高亮、还没写批注时 thread[0].text 是空串，这算合法数据。
        text = clean_text(item.get("text"), MAX_THREAD_TEXT)
        author = clean_text(item.get("author"), 20) or "我"
        thread.append({"author": author, "text": text, "t": int(item.get("t") or t)})
    return {
        "id": note_id,
        "q": q,
        "pre": clean_text(raw.get("pre"), MAX_CONTEXT),
        "post": clean_text(raw.get("post"), MAX_CONTEXT),
        "block": block,
        "t": int(t),
        "thread": thread,
    }


class Handler(BaseHTTPRequestHandler):
    store: Store
    limiter: Limiter
    login_limiter: Limiter
    private_dir: str = ""

    server_version = "notesd/1.0"

    def log_message(self, fmt: str, *args) -> None:  # 交给 journald，别刷 stderr
        pass

    # ---- helpers ----
    def send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def read_json(self) -> dict | None:
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return None
        if length <= 0 or length > MAX_BODY:
            return None
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

    def bearer(self) -> str:
        header = self.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return ""
        return header[7:].strip()

    def current_user(self) -> dict | None:
        token = self.bearer()
        return self.store.user_for_token(token) if token else None

    def require_admin(self) -> dict | None:
        user = self.current_user()
        if user is None:
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
            return None
        if user.get("role") != "admin":
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "admin only"})
            return None
        return user

    def require_root(self) -> dict | None:
        user = self.current_user()
        if user is None:
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
            return None
        if user.get("role") != "admin" or str(user.get("username") or "").lower() != "root":
            self.send_json(HTTPStatus.FORBIDDEN, {"error": "root only"})
            return None
        return user

    def read_private_json(self, rel_path: str) -> dict | None:
        if not self.private_dir:
            return None
        base = os.path.realpath(self.private_dir)
        if not os.path.isdir(base):
            return None
        target = os.path.realpath(os.path.join(base, rel_path))
        if not target.startswith(base + os.sep) or not os.path.isfile(target):
            return None
        try:
            with open(target, encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, json.JSONDecodeError):
            return None

    def require_user(self) -> dict | None:
        user = self.current_user()
        if user is None:
            self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
        return user

    def client_ip(self) -> str:
        return (self.headers.get("X-Forwarded-For") or self.client_address[0]).split(",")[0].strip()

    def split_path(self) -> list[str]:
        return [unquote(p) for p in urlparse(self.path).path.split("/") if p]

    # ---- verbs ----
    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        self.route(write=False)

    def do_PUT(self) -> None:  # noqa: N802
        self.route(write=True)

    def do_DELETE(self) -> None:  # noqa: N802
        self.route(write=True)

    def do_POST(self) -> None:  # noqa: N802
        self.route(write=True)

    def stream(self, channel: str) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Accel-Buffering", "no")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        q = self.store.subscribe(channel)
        try:
            self.wfile.write(b": connected\n\n")
            self.wfile.flush()
            while True:
                try:
                    ev = q.get(timeout=15)
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                    self.wfile.flush()
                    continue
                body = json.dumps(ev["data"], ensure_ascii=False)
                self.wfile.write(f"event: {ev['event']}\ndata: {body}\n\n".encode())
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            self.store.unsubscribe(channel, q)

    def note_bundle(self, user_id: int, slug: str) -> dict:
        notes = [
            {
                "id": row["id"],
                "q": row["q"],
                "pre": row["pre"],
                "post": row["post"],
                "block": row["block"],
                "t": row["t"],
                "thread": json.loads(row["thread"]),
                "updated": row["updated"],
                "job": job_summary(latest) if (latest := self.store.latest_job(row["id"])) else None,
            }
            for row in self.store.notes_for(user_id, slug)
        ]
        return {"notes": notes, "deleted": self.store.deleted_ids(user_id, slug)}

    def route(self, write: bool) -> None:
        if not self.limiter.allow(self.client_ip(), write):
            self.send_json(HTTPStatus.TOO_MANY_REQUESTS, {"error": "rate limited"})
            return
        parts = self.split_path()
        if parts and parts[0] == "api":
            parts = parts[1:]
        if not parts:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        if parts[0] == "healthz":
            self.send_json(HTTPStatus.OK, {"ok": True, "time": now()})
            return

        if parts[0] == "login" and self.command == "POST":
            if not self.login_limiter.allow_login(self.client_ip()):
                self.send_json(HTTPStatus.TOO_MANY_REQUESTS, {"error": "rate limited"})
                return
            body = self.read_json() or {}
            user = self.store.user_by_name(str(body.get("username") or ""))
            if user is None or not verify_password(str(body.get("password") or ""), user["pass_hash"]):
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "bad credentials"})
                return
            token = self.store.create_token(user["id"], "browser")
            self.send_json(HTTPStatus.OK, {
                "token": token,
                "user": {"id": user["id"], "username": user["username"], "role": user["role"]},
            })
            return

        if parts[0] == "logout" and self.command == "POST":
            token = self.bearer()
            if token:
                self.store.drop_token(token)
            self.send_json(HTTPStatus.NO_CONTENT, {})
            return

        if parts[0] == "me" and self.command == "GET":
            user = self.current_user()
            if user is None:
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
                return
            self.send_json(HTTPStatus.OK, {"user": user})
            return

        if parts[0] == "users" and self.command == "POST":
            user = self.current_user()
            if user is None:
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
                return
            if user["role"] != "admin":
                self.send_json(HTTPStatus.FORBIDDEN, {"error": "admin only"})
                return
            body = self.read_json() or {}
            username = str(body.get("username") or "").strip()
            password = str(body.get("password") or "")
            if not USERNAME_RE.match(username):
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad username"})
                return
            if len(password) < 8:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "password too short"})
                return
            created = self.store.create_user(username, password, "user")
            if created is None:
                self.send_json(HTTPStatus.CONFLICT, {"error": "username taken"})
                return
            self.send_json(HTTPStatus.OK, {"user": created})
            return

        if parts[0] == "password" and self.command == "POST":
            user = self.current_user()
            if user is None:
                self.send_json(HTTPStatus.UNAUTHORIZED, {"error": "login required"})
                return
            body = self.read_json() or {}
            old_password = str(body.get("old_password") or "")
            new_password = str(body.get("new_password") or "")
            row = self.store.user_by_name(user["username"])
            if row is None or not verify_password(old_password, row["pass_hash"]):
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "wrong password"})
                return
            if len(new_password) < 8:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "password too short"})
                return
            if new_password == old_password:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "password unchanged"})
                return
            self.store.set_password(user["id"], new_password)
            token = self.bearer()
            if token:
                self.store.drop_other_tokens(user["id"], token_hash(token))
            self.send_json(HTTPStatus.NO_CONTENT, {})
            return

        if parts[0] == "private" and self.command == "GET":
            if self.require_root() is None:
                return
            if len(parts) == 2 and parts[1] == "posts":
                data = self.read_private_json("index.json") or {"posts": []}
                self.send_json(HTTPStatus.OK, {"posts": data.get("posts", [])})
                return
            if len(parts) == 3 and parts[1] == "posts":
                slug = parts[2]
                if not SLUG_RE.match(slug):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad slug"})
                    return
                post = self.read_private_json(os.path.join("posts", f"{slug}.json"))
                if post is None:
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "no such private post"})
                    return
                self.send_json(HTTPStatus.OK, post)
                return
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        if parts[0] == "summary" and self.command == "GET":
            user = self.require_user()
            if user is None:
                return
            self.send_json(
                HTTPStatus.OK,
                {
                    "notes": self.store.counts(user["id"]),
                    "progress": self.store.progress(user["id"]),
                    "favorites": self.store.favorites(user["id"]),
                    "updated": now(),
                },
            )
            return

        if parts[0] == "progress":
            user = self.require_user()
            if user is None:
                return
            if self.command == "GET" and len(parts) == 1:
                self.send_json(HTTPStatus.OK, {"progress": self.store.progress(user["id"])})
                return
            if self.command == "PUT" and len(parts) == 2:
                slug = parts[1]
                if not SLUG_RE.match(slug):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad slug"})
                    return
                body = self.read_json()
                if body is None:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad json"})
                    return
                p = body.get("p")
                t = body.get("t")
                if not isinstance(p, (int, float)) or not isinstance(t, (int, float)):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad values"})
                    return
                p = max(0, min(100, int(p)))
                result = self.store.put_progress(user["id"], slug, p, int(t), bool(body.get("d")))
                self.send_json(HTTPStatus.OK, {"ok": True, **result})
                return
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        if parts[0] == "favorites":
            user = self.require_user()
            if user is None:
                return
            if self.command == "GET" and len(parts) == 1:
                self.send_json(HTTPStatus.OK, {"favorites": self.store.favorites(user["id"])})
                return
            if len(parts) == 2:
                slug = parts[1]
                if not SLUG_RE.match(slug):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad slug"})
                    return
                if self.command == "PUT":
                    body = self.read_json() or {}
                    t = body.get("t")
                    if not isinstance(t, (int, float)):
                        t = now()
                    self.send_json(
                        HTTPStatus.OK, {"ok": True, **self.store.put_favorite(user["id"], slug, int(t))}
                    )
                    return
                if self.command == "DELETE":
                    self.send_json(
                        HTTPStatus.OK, {"ok": True, "deleted": self.store.delete_favorite(user["id"], slug)}
                    )
                    return
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        if parts[0] == "jobs" and len(parts) == 2 and parts[1] == "stream" and self.command == "GET":
            if self.require_admin() is None:
                return
            self.stream("jobs")
            return

        if parts[0] == "jobs":
            if self.require_admin() is None:
                return
            if len(parts) == 1 and self.command == "GET":
                query = parse_qs(urlparse(self.path).query)
                status = (query.get("status") or ["pending"])[0]
                if status != "pending":
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "only status=pending"})
                    return
                self.send_json(HTTPStatus.OK, {"jobs": self.store.pending_jobs()})
                return
            if len(parts) == 3 and self.command == "POST" and parts[2] == "claim":
                body = self.read_json()
                if body is None:
                    body = {}
                worker = clean_text(body.get("worker"), 40) or "bridge"
                job = self.store.claim_job(parts[1], worker)
                if job is None:
                    self.send_json(HTTPStatus.CONFLICT, {"error": "not claimable"})
                    return
                self.send_json(HTTPStatus.OK, {"ok": True, "job": job})
                return
            if len(parts) == 3 and self.command == "POST" and parts[2] == "done":
                body = self.read_json()
                if body is None:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad json"})
                    return
                job = self.store.finish_job(parts[1], bool(body.get("ok")), clean_text(body.get("error"), 200))
                if job is None:
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "no such job"})
                    return
                self.send_json(HTTPStatus.OK, {"ok": True, "job": job})
                return
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        if parts[0] == "sessions" and len(parts) == 2:
            if self.require_admin() is None:
                return
            slug = parts[1]
            if not SLUG_RE.match(slug):
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad slug"})
                return
            if self.command == "GET":
                self.send_json(HTTPStatus.OK, {"session": self.store.session_for(slug)})
                return
            if self.command == "PUT":
                body = self.read_json()
                if body is None:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad json"})
                    return
                sid = body.get("session_id") or ""
                if not SESSION_RE.match(str(sid)):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad session id"})
                    return
                ws = str(body.get("workspace") or "")
                if ws and not WS_RE.match(ws):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad workspace"})
                    return
                title = clean_text(body.get("title"), 120)
                session = self.store.upsert_session(slug, str(sid), ws, title)
                self.send_json(HTTPStatus.OK, {"ok": True, "session": session})
                return
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        if parts[0] == "notes":
            user = self.require_user()
            if user is None:
                return
            if len(parts) == 1 and self.command == "GET":
                query = parse_qs(urlparse(self.path).query)
                raw = (query.get("slugs") or [""])[0]
                if raw:
                    # 批量取：首页要确认「本地有、服务端没有」的笔记，一篇文章一次请求太吵。
                    slugs = [item for item in raw.split(",") if item][:50]
                    if any(not SLUG_RE.match(slug) for slug in slugs):
                        self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad slug"})
                        return
                    self.send_json(
                        HTTPStatus.OK,
                        {"items": {slug: self.note_bundle(user["id"], slug) for slug in slugs}},
                    )
                    return
                self.send_json(HTTPStatus.OK, {"notes": self.store.counts(user["id"])})
                return
            if len(parts) == 3 and parts[2] == "stream" and self.command == "GET":
                slug = parts[1]
                if not SLUG_RE.match(slug):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad slug"})
                    return
                self.stream(f"note:{user['id']}:{slug}")
                return

            if len(parts) == 2 and self.command == "GET":
                slug = parts[1]
                if not SLUG_RE.match(slug):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad slug"})
                    return
                self.send_json(HTTPStatus.OK, self.note_bundle(user["id"], slug))
                return
            if len(parts) == 4 and parts[3] == "ask" and self.command == "POST":
                if self.require_admin() is None:
                    return
                slug, note_id = parts[1], parts[2]
                if not SLUG_RE.match(slug) or not ID_RE.match(note_id):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad path"})
                    return
                # 没绑会话也照答：bridge 会用文章正文自建一条会话，只是少了历史上下文。
                session = self.store.session_for(slug)
                if self.store.active_job(note_id):
                    self.send_json(HTTPStatus.CONFLICT, {"error": "already queued"})
                    return
                row = self.store.note(user["id"], slug, note_id)
                if row is None:
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "no such note"})
                    return
                prompt = latest_question(json.loads(row["thread"]), row["q"])
                body = self.read_json() or {}
                if body.get("auto") and not QUESTION_RE.search(prompt):
                    self.send_json(HTTPStatus.OK, {"ok": True, "triggered": False, "job": None})
                    return
                job = self.store.create_job(
                    slug,
                    note_id,
                    (session["session_id"] if session else ""),
                    prompt,
                    "auto" if body.get("auto") else "manual",
                    user["id"],
                )
                self.send_json(HTTPStatus.OK, {"ok": True, "triggered": True, "job": job})
                return

            if len(parts) == 4 and parts[3] == "replies" and self.command == "POST":
                slug, note_id = parts[1], parts[2]
                if not SLUG_RE.match(slug) or not ID_RE.match(note_id):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad path"})
                    return
                body = self.read_json()
                if body is None:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad json"})
                    return
                text = clean_text(body.get("text"), MAX_THREAD_TEXT).strip()
                if not text:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "empty reply"})
                    return
                reply = {
                    "author": clean_text(body.get("author"), 20) or "我",
                    "text": text,
                    "t": int(body.get("t") or now()),
                }
                if self.store.note(user["id"], slug, note_id) is None:
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "no such note"})
                    return
                status, note = self.store.add_reply(user["id"], slug, note_id, reply)
                if status == "missing":
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "no such note"})
                    return
                if status == "full":
                    self.send_json(HTTPStatus.CONFLICT, {"error": "thread full"})
                    return
                session = self.store.session_for(slug)
                job = None
                forced = bool(body.get("ask"))
                # AI 的回帖也走这个接口（bridge 用 Root 身份），它自己的话不能再排一轮，否则自问自答停不下来。
                if (
                    user.get("role") == "admin"
                    and reply["author"] != "AI"
                    and (forced or QUESTION_RE.search(reply["text"]))
                    and not self.store.active_job(note_id)
                ):
                    job = self.store.create_job(
                        slug,
                        note_id,
                        (session["session_id"] if session else ""),
                        reply["text"],
                        "manual" if forced else "auto",
                        user["id"],
                    )
                self.send_json(HTTPStatus.OK, {"ok": True, "note": note, "triggered": job is not None, "job": job})
                return

            if len(parts) == 3 and self.command == "PUT":
                slug, note_id = parts[1], parts[2]
                if not SLUG_RE.match(slug) or not ID_RE.match(note_id):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad path"})
                    return
                body = self.read_json()
                if body is None:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad json"})
                    return
                body["id"] = note_id
                note = validate_note(body)
                if note is None:
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "invalid note"})
                    return
                if not self.store.put_note(user["id"], slug, note):
                    self.send_json(HTTPStatus.NOT_FOUND, {"error": "no such note"})
                    return
                self.send_json(HTTPStatus.OK, {"ok": True, "note": note})
                return
            if len(parts) == 3 and self.command == "DELETE":
                slug, note_id = parts[1], parts[2]
                if not SLUG_RE.match(slug) or not ID_RE.match(note_id):
                    self.send_json(HTTPStatus.BAD_REQUEST, {"error": "bad path"})
                    return
                self.send_json(HTTPStatus.OK, {"ok": self.store.delete_note(user["id"], slug, note_id)})
                return
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})
            return

        self.send_json(HTTPStatus.NOT_FOUND, {"error": "not found"})


def main() -> None:
    parser = argparse.ArgumentParser(description="notesd")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8099)
    parser.add_argument("--db", default=os.environ.get("NOTES_DB", "notes.db"))
    parser.add_argument("--private-dir", default=os.environ.get("NOTES_PRIVATE_DIR", ""))
    args = parser.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.db)), exist_ok=True)
    Handler.store = Store(args.db)
    Handler.limiter = Limiter()
    Handler.login_limiter = Limiter()
    Handler.private_dir = args.private_dir or os.path.join(os.path.dirname(os.path.abspath(args.db)), "private")
    # 写权限现在跟账号走，不再读 NOTES_EDIT_KEY / BRIDGE_TOKEN。

    httpd = ThreadingHTTPServer((args.host, args.port), Handler)
    httpd.daemon_threads = True
    print(f"notesd listening on http://{args.host}:{args.port} db={args.db}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
        Handler.store.close()


if __name__ == "__main__":
    main()
