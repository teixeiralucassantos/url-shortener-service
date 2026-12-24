"""Store do encurtador: gera o codigo curto (base62 sobre um id
autoincremento), evita encurtar a mesma URL longa duas vezes, registra
clique a clique e expira links com TTL opcional.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable

from .base62 import encode

_SCHEMA = """
CREATE TABLE IF NOT EXISTS links (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    long_url TEXT UNIQUE NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT
);
CREATE TABLE IF NOT EXISTS clicks (
    code TEXT NOT NULL,
    clicked_at TEXT NOT NULL
);
"""


class LinkNotFoundError(KeyError):
    pass


class LinkExpiredError(KeyError):
    pass


@dataclass(frozen=True)
class ShortLink:
    code: str
    long_url: str
    created_at: datetime
    expires_at: datetime | None


class UrlShortenerStore:
    def __init__(self, db_path: str = ":memory:", clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)):
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()
        self._clock = clock

    def close(self) -> None:
        self._conn.close()

    def shorten(self, long_url: str, ttl_seconds: float | None = None) -> ShortLink:
        existing = self._conn.execute("SELECT * FROM links WHERE long_url = ?", (long_url,)).fetchone()
        if existing is not None:
            return self._row_to_link(existing)

        now = self._clock()
        expires_at = None
        if ttl_seconds is not None:
            from datetime import timedelta
            expires_at = now + timedelta(seconds=ttl_seconds)

        cursor = self._conn.execute(
            "INSERT INTO links (code, long_url, created_at, expires_at) VALUES ('', ?, ?, ?)",
            (long_url, now.isoformat(), expires_at.isoformat() if expires_at else None),
        )
        new_id = cursor.lastrowid
        code = encode(new_id)
        self._conn.execute("UPDATE links SET code = ? WHERE id = ?", (code, new_id))
        self._conn.commit()
        return ShortLink(code, long_url, now, expires_at)

    def resolve(self, code: str, record_click: bool = True) -> str:
        row = self._conn.execute("SELECT * FROM links WHERE code = ?", (code,)).fetchone()
        if row is None:
            raise LinkNotFoundError(code)
        link = self._row_to_link(row)
        if link.expires_at is not None and self._clock() >= link.expires_at:
            raise LinkExpiredError(code)
        if record_click:
            self._conn.execute("INSERT INTO clicks (code, clicked_at) VALUES (?, ?)", (code, self._clock().isoformat()))
            self._conn.commit()
        return link.long_url

    def click_count(self, code: str) -> int:
        row = self._conn.execute("SELECT COUNT(*) AS c FROM clicks WHERE code = ?", (code,)).fetchone()
        return row["c"]

    def _row_to_link(self, row: sqlite3.Row) -> ShortLink:
        return ShortLink(
            code=row["code"],
            long_url=row["long_url"],
            created_at=datetime.fromisoformat(row["created_at"]),
            expires_at=datetime.fromisoformat(row["expires_at"]) if row["expires_at"] else None,
        )
