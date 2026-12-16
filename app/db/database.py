"""SQLite bootstrap for InstaKill. Uses the stdlib sqlite3 module (see R11)."""
import sqlite3
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
SOURCE_DB_PATH = PROJECT_ROOT / "instakill.db"
DB_PATH = PROJECT_ROOT / "instakill-mcp-demo.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS post (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES user(id),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    spam_status TEXT NOT NULL DEFAULT 'unchecked' CHECK (spam_status IN ('ok', 'spam', 'unchecked'))
);
    
CREATE TABLE IF NOT EXISTS follow (
    follower_id INTEGER NOT NULL REFERENCES user(id),
    followee_id INTEGER NOT NULL REFERENCES user(id),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (follower_id, followee_id)
);

CREATE TABLE IF NOT EXISTS "like" (
    user_id INTEGER NOT NULL REFERENCES user(id),
    post_id INTEGER NOT NULL REFERENCES post(id),
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (user_id, post_id)
);
"""


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Open the application database, or an explicit database for isolated replays."""
    conn = sqlite3.connect(db_path or DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    # Keep the original local database untouched when exposing the demo server.
    if not DB_PATH.exists() and SOURCE_DB_PATH.exists():
        shutil.copy2(SOURCE_DB_PATH, DB_PATH)

    with get_connection() as conn:
        conn.executescript(SCHEMA)
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(post)")}
        if "spam_status" not in columns:
            conn.execute("ALTER TABLE post ADD COLUMN spam_status TEXT NOT NULL DEFAULT 'unchecked'")


if __name__ == "__main__":
    init_db()
    print(f"Initialized database at {DB_PATH}")
