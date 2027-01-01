from __future__ import annotations
from collections import deque
from pathlib import Path
import json
import sqlite3
import time
import numpy as np


class MemoryStore:
    """Hybrid memory: short working memory in RAM + durable SQLite episodes/transitions."""
    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path, self.working = db_path, deque(maxlen=24)
        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("""CREATE TABLE IF NOT EXISTS episodes (
                id INTEGER PRIMARY KEY AUTOINCREMENT, created_at REAL NOT NULL, tick INTEGER NOT NULL,
                action TEXT NOT NULL, reward REAL NOT NULL, detail_json TEXT NOT NULL,
                salience REAL NOT NULL DEFAULT 1.0)""")
            conn.execute("""CREATE TABLE IF NOT EXISTS agent_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)""")
            conn.execute("""CREATE TABLE IF NOT EXISTS transitions (
                id INTEGER PRIMARY KEY AUTOINCREMENT, created_at REAL NOT NULL, state_json TEXT NOT NULL,
                action INTEGER NOT NULL, reward REAL NOT NULL, next_state_json TEXT NOT NULL, done INTEGER NOT NULL)""")

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15)
        conn.execute("PRAGMA busy_timeout=15000")
        return conn

    def remember(self, tick: int, action: str, reward: float, detail: dict) -> None:
        self.working.append({"tick": tick, "action": action, "reward": reward, "detail": detail})
        with self._connect() as conn:
            conn.execute("INSERT INTO episodes(created_at,tick,action,reward,detail_json,salience) VALUES(?,?,?,?,?,?)",
                         (time.time(), tick, action, reward, json.dumps(detail), min(3.0, 1.0+max(0.0, reward))))

    def remember_transition(self, state: np.ndarray, action: int, reward: float,
                            next_state: np.ndarray, done: bool, capacity: int = 5000) -> None:
        with self._connect() as conn:
            conn.execute("INSERT INTO transitions(created_at,state_json,action,reward,next_state_json,done) VALUES(?,?,?,?,?,?)",
                         (time.time(), json.dumps(np.asarray(state, dtype=np.float32).tolist()), int(action),
                          float(reward), json.dumps(np.asarray(next_state, dtype=np.float32).tolist()), int(done)))
            conn.execute("DELETE FROM transitions WHERE id NOT IN (SELECT id FROM transitions ORDER BY id DESC LIMIT ?)", (capacity,))

    def load_transitions(self, limit: int = 5000) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT state_json,action,reward,next_state_json,done FROM transitions ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        rows.reverse()
        return [{"state": np.asarray(json.loads(r[0]), dtype=np.float32), "action": int(r[1]),
                 "reward": float(r[2]), "next_state": np.asarray(json.loads(r[3]), dtype=np.float32),
                 "done": bool(r[4])} for r in rows]

    def recent(self, limit: int = 12) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT tick,action,reward,detail_json,salience FROM episodes ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [{"tick": r[0], "action": r[1], "reward": r[2], "detail": json.loads(r[3]), "salience": r[4]} for r in rows]

    def stats(self) -> dict:
        with self._connect() as conn:
            total, discoveries, avg = conn.execute("SELECT COUNT(*), SUM(CASE WHEN json_extract(detail_json,'$.new_discovery') THEN 1 ELSE 0 END), AVG(reward) FROM episodes").fetchone()
            count = conn.execute("SELECT COUNT(*) FROM transitions").fetchone()[0]
        return {"episodes": total or 0, "discoveries": discoveries or 0, "average_reward": avg or 0.0, "stored_transitions": count or 0}

    def save_meta(self, key: str, value: dict) -> None:
        with self._connect() as conn:
            conn.execute("INSERT INTO agent_meta(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, json.dumps(value)))

    def load_meta(self, key: str) -> dict | None:
        with self._connect() as conn:
            row = conn.execute("SELECT value FROM agent_meta WHERE key=?", (key,)).fetchone()
        return json.loads(row[0]) if row else None
