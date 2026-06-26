import asyncio
import os
import sqlite3
from functools import lru_cache
from pathlib import Path

DB_PATH_ENV_VAR = "REQUEST_LOG_DB_PATH"
LOGGING_DISABLED_ENV_VAR = "REQUEST_LOGGING_DISABLED"


@lru_cache(maxsize=1)
def is_logging_disabled() -> bool:
    """Return true when logging is explicitly disabled by environment variable."""
    raw_value = os.getenv(LOGGING_DISABLED_ENV_VAR, "true").strip().lower()
    return raw_value in {"1", "true", "yes", "on"}


@lru_cache(maxsize=1)
def get_db_path() -> Path:
    """Return DB path from env var, falling back to local default file."""
    configured_path = os.getenv(DB_PATH_ENV_VAR, "").strip()
    if configured_path:
        return Path(configured_path).expanduser().resolve()
    return Path(__file__).resolve().parent / "request_logs.db"


def init_db(db_path: Path | None = None) -> None:
    """Create required tables if they do not already exist."""
    db_path = db_path or get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS root_request_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                user_agent TEXT,
                ip_address TEXT,
                request_id TEXT,
                accept_language TEXT,
                method TEXT NOT NULL,
                path TEXT NOT NULL
            )
            """
        )
        conn.commit()


def _insert_root_request_log(
    user_agent: str,
    ip_address: str,
    request_id: str,
    accept_language: str,
    method: str,
    path: str,
    db_path: Path | None = None,
) -> None:
    db_path = db_path or get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO root_request_logs (
                user_agent,
                ip_address,
                request_id,
                accept_language,
                method,
                path
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_agent, ip_address, request_id, accept_language, method, path),
        )
        conn.commit()


async def log_root_request(
    user_agent: str,
    ip_address: str,
    request_id: str,
    accept_language: str,
    method: str,
    path: str,
) -> None:
    """Write a root request log row without blocking the event loop."""
    if is_logging_disabled():
        return
    await asyncio.to_thread(
        _insert_root_request_log,
        user_agent,
        ip_address,
        request_id,
        accept_language,
        method,
        path,
    )
