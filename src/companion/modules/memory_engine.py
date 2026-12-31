"""Memory Engine — Phase 7: SQLite-backed persistent memory.

Responsibilities (Module 6 per PRD §15.2):
- Store and retrieve conversation history across sessions.
- Store personal facts, project notes, and task reminders.
- Inject relevant memory context into AI prompts.
- Provide CRUD API for the UI's memory management panel.

Schema:
  conversations  — per-session message log (role, content, timestamp, session_id)
  memory_items   — named facts (category, key, value, timestamp, pinned)
    Categories: personal | project | task | preference | general

Design decisions (TD-012):
- Pure stdlib sqlite3 — no ORM, zero extra dependencies.
- DB file: data/memory.db  (gitignored).
- Thread-safe: a single sqlite3 connection with check_same_thread=False, protected
  by a threading.Lock so background (AI/voice) threads and the Qt main thread can
  all call the API safely.
- Context injection: get_context_for_prompt() returns the last N conversation turns
  plus relevant pinned memory items as a formatted string for the AI system prompt.
- All public methods return plain Python dicts/lists so the UI layer needs no
  sqlite3 knowledge.
"""

from __future__ import annotations

import logging
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger("companion.memory_engine")

DB_PATH = Path(__file__).resolve().parents[3] / "data" / "memory.db"
SCHEMA_VERSION = 1


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------

_SCHEMA_SQL = """
PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

CREATE TABLE IF NOT EXISTS schema_version (
    version  INTEGER PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS conversations (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT    NOT NULL,
    role       TEXT    NOT NULL CHECK(role IN ('user','assistant','system')),
    content    TEXT    NOT NULL,
    timestamp  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S','now'))
);

CREATE TABLE IF NOT EXISTS memory_items (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    category   TEXT    NOT NULL CHECK(category IN
                   ('personal','project','task','preference','general')),
    key        TEXT    NOT NULL,
    value      TEXT    NOT NULL,
    pinned     INTEGER NOT NULL DEFAULT 0,
    timestamp  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%S','now')),
    UNIQUE(category, key)
);

CREATE INDEX IF NOT EXISTS idx_conversations_session
    ON conversations(session_id, timestamp);
CREATE INDEX IF NOT EXISTS idx_memory_category
    ON memory_items(category, pinned);
"""


# ---------------------------------------------------------------------------
# MemoryEngine
# ---------------------------------------------------------------------------

class MemoryEngine:
    """SQLite-backed memory store with thread-safe read/write access.

    Usage::
        mem = MemoryEngine()
        mem.start()                              # opens / creates DB

        mem.add_message("sess-1", "user", "hi")
        mem.add_message("sess-1", "assistant", "hello!")

        mem.set_memory("personal", "user_name", "Shubh")
        mem.set_memory("project", "current", "AI Companion")

        ctx = mem.get_context_for_prompt("sess-1")  # inject into AI prompt
        history = mem.get_conversation("sess-1")     # list of dicts
        items = mem.list_memory(category="personal")
        mem.delete_memory(item_id=1)
        mem.clear_conversation("sess-1")
        mem.stop()
    """

    def __init__(self, config=None, db_path: Path | None = None) -> None:
        self._config = config
        self._db_path = db_path or DB_PATH
        self._conn: sqlite3.Connection | None = None
        self._lock = threading.Lock()
        self._session_id: str = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Open (or create) the SQLite database and apply schema."""
        if self._conn is not None:
            return
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(
            str(self._db_path),
            check_same_thread=False,
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.executescript(_SCHEMA_SQL)
            # Record schema version if not present
            cur = self._conn.execute("SELECT version FROM schema_version")
            if cur.fetchone() is None:
                self._conn.execute(
                    "INSERT INTO schema_version (version) VALUES (?)",
                    (SCHEMA_VERSION,),
                )
            self._conn.commit()
        logger.info("Memory DB opened: %s (session %s)", self._db_path, self._session_id)

    def stop(self) -> None:
        with self._lock:
            if self._conn:
                self._conn.close()
                self._conn = None
                logger.info("Memory DB closed.")

    # ------------------------------------------------------------------
    # Conversation history
    # ------------------------------------------------------------------

    def add_message(self, session_id: str, role: str, content: str) -> None:
        """Append a message to the conversation log."""
        if not content.strip():
            return
        with self._lock:
            self._conn.execute(
                "INSERT INTO conversations (session_id, role, content) VALUES (?,?,?)",
                (session_id, role, content),
            )
            self._conn.commit()

    def get_conversation(
        self,
        session_id: str,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """Return the last *limit* messages for a session, oldest first."""
        with self._lock:
            cur = self._conn.execute(
                """SELECT id, session_id, role, content, timestamp
                   FROM conversations
                   WHERE session_id = ?
                   ORDER BY id DESC LIMIT ?""",
                (session_id, limit),
            )
            rows = cur.fetchall()
        return [dict(r) for r in reversed(rows)]

    def get_all_sessions(self) -> list[str]:
        """Return distinct session IDs ordered by most recent activity."""
        with self._lock:
            cur = self._conn.execute(
                "SELECT DISTINCT session_id FROM conversations ORDER BY id DESC"
            )
            return [r[0] for r in cur.fetchall()]

    def clear_conversation(self, session_id: str) -> int:
        """Delete all messages in a session. Returns number of rows deleted."""
        with self._lock:
            cur = self._conn.execute(
                "DELETE FROM conversations WHERE session_id = ?", (session_id,)
            )
            self._conn.commit()
        logger.info("Cleared %d messages from session %s.", cur.rowcount, session_id)
        return cur.rowcount

    def clear_all_conversations(self) -> int:
        with self._lock:
            cur = self._conn.execute("DELETE FROM conversations")
            self._conn.commit()
        logger.info("Cleared all %d conversation messages.", cur.rowcount)
        return cur.rowcount

    # ------------------------------------------------------------------
    # Memory items
    # ------------------------------------------------------------------

    def set_memory(
        self,
        category: str,
        key: str,
        value: str,
        pinned: bool = False,
    ) -> int:
        """Insert or update a memory item. Returns the item id."""
        with self._lock:
            self._conn.execute(
                """INSERT INTO memory_items (category, key, value, pinned)
                   VALUES (?, ?, ?, ?)
                   ON CONFLICT(category, key) DO UPDATE SET
                       value   = excluded.value,
                       pinned  = excluded.pinned,
                       timestamp = strftime('%Y-%m-%dT%H:%M:%S','now')""",
                (category, key, value, int(pinned)),
            )
            self._conn.commit()
            cur = self._conn.execute(
                "SELECT id FROM memory_items WHERE category=? AND key=?",
                (category, key),
            )
            return cur.fetchone()[0]

    def get_memory(self, category: str, key: str) -> dict[str, Any] | None:
        """Return a single memory item or None."""
        with self._lock:
            cur = self._conn.execute(
                "SELECT * FROM memory_items WHERE category=? AND key=?",
                (category, key),
            )
            row = cur.fetchone()
        return dict(row) if row else None

    def list_memory(
        self,
        category: str | None = None,
        pinned_only: bool = False,
    ) -> list[dict[str, Any]]:
        """Return memory items, optionally filtered by category or pinned flag."""
        clauses: list[str] = []
        params: list[Any] = []
        if category:
            clauses.append("category = ?")
            params.append(category)
        if pinned_only:
            clauses.append("pinned = 1")
        where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        with self._lock:
            cur = self._conn.execute(
                f"SELECT * FROM memory_items {where} ORDER BY category, key",
                params,
            )
            return [dict(r) for r in cur.fetchall()]

    def delete_memory(self, item_id: int) -> bool:
        """Delete a memory item by id. Returns True if found and deleted."""
        with self._lock:
            cur = self._conn.execute(
                "DELETE FROM memory_items WHERE id = ?", (item_id,)
            )
            self._conn.commit()
        return cur.rowcount > 0

    def clear_memory(self, category: str | None = None) -> int:
        """Delete all memory items, optionally in a specific category."""
        with self._lock:
            if category:
                cur = self._conn.execute(
                    "DELETE FROM memory_items WHERE category = ?", (category,)
                )
            else:
                cur = self._conn.execute("DELETE FROM memory_items")
            self._conn.commit()
        logger.info("Cleared %d memory items (category=%s).", cur.rowcount, category)
        return cur.rowcount

    def pin_memory(self, item_id: int, pinned: bool = True) -> bool:
        with self._lock:
            cur = self._conn.execute(
                "UPDATE memory_items SET pinned=? WHERE id=?",
                (int(pinned), item_id),
            )
            self._conn.commit()
        return cur.rowcount > 0

    # ------------------------------------------------------------------
    # Context injection for AI prompts
    # ------------------------------------------------------------------

    def get_context_for_prompt(
        self,
        session_id: str,
        recent_turns: int = 6,
    ) -> str:
        """Build a context string to prepend to the AI system prompt.

        Includes:
        - Pinned memory items (always included).
        - The last *recent_turns* user+assistant pairs from this session.
        """
        lines: list[str] = []

        # Pinned memory facts
        pinned = self.list_memory(pinned_only=True)
        if pinned:
            lines.append("=== Known facts about the user ===")
            for item in pinned:
                lines.append(f"[{item['category']}] {item['key']}: {item['value']}")
            lines.append("")

        # Recent conversation snippet (for continuity across restarts)
        history = self.get_conversation(session_id, limit=recent_turns * 2)
        if history:
            lines.append("=== Recent conversation (previous session) ===")
            for msg in history:
                prefix = "User" if msg["role"] == "user" else "Companion"
                lines.append(f"{prefix}: {msg['content'][:200]}")
            lines.append("")

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def session_id(self) -> str:
        return self._session_id

    @property
    def db_path(self) -> Path:
        return self._db_path
