#!/usr/bin/env python3
import sqlite3
from pathlib import Path

from request_logging_db import get_db_path, init_db


def _shorten(value: str | None, max_len: int = 80) -> str:
    if not value:
        return ""
    text = str(value)
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def fetch_recent_logs(conn: sqlite3.Connection, limit: int = 10) -> list[sqlite3.Row]:
    cursor = conn.execute(
        """
        SELECT
            id,
            created_at,
            method,
            path,
            ip_address,
            request_id,
            accept_language,
            user_agent
        FROM root_request_logs
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    )
    return cursor.fetchall()


def fetch_visit_counts(conn: sqlite3.Connection) -> tuple[int, int]:
    day_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM root_request_logs
        WHERE created_at >= datetime('now', '-1 day')
        """
    ).fetchone()[0]

    week_count = conn.execute(
        """
        SELECT COUNT(*)
        FROM root_request_logs
        WHERE created_at >= datetime('now', '-7 day')
        """
    ).fetchone()[0]

    return day_count, week_count


def main() -> None:
    db_path = get_db_path()

    # Ensure the database and table exist before querying.
    init_db(db_path)

    with _connect(db_path) as conn:
        recent_logs = fetch_recent_logs(conn, limit=10)
        visits_24h, visits_7d = fetch_visit_counts(conn)

    print(f"Database: {db_path}")
    print("Most recent 10 logs:")
    if not recent_logs:
        print("  (no logs found)")
    else:
        for row in recent_logs:
            print(
                "  "
                f"id={row['id']} "
                f"ts={row['created_at']} "
                f"method={row['method']} "
                f"path={row['path']} "
                f"ip={_shorten(row['ip_address'], 45)} "
                f"request_id={_shorten(row['request_id'], 48)} "
                f"accept_language={_shorten(row['accept_language'], 40)} "
                f"user_agent={_shorten(row['user_agent'], 100)}"
            )

    print("Visit totals:")
    print(f"  past 24 hours: {visits_24h}")
    print(f"  past 7 days: {visits_7d}")


if __name__ == "__main__":
    main()
