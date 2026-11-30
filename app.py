import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True)
class UserRecord:
    user_id: int
    username: str
    role: str


def init_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT NOT NULL, role TEXT NOT NULL)"
    )
    conn.executemany(
        "INSERT INTO users (id, username, role) VALUES (?, ?, ?)",
        [
            (1, "alice", "admin"),
            (2, "bob", "member"),
        ],
    )
    conn.commit()
    return conn


def find_user(conn: sqlite3.Connection, username: str) -> list[UserRecord]:
    # Vulnerável a SQL injection: interpolação direta da entrada do usuário
    query = f"SELECT id, username, role FROM users WHERE username = '{username}'"
    rows = conn.execute(query).fetchall()
    return [UserRecord(user_id=row[0], username=row[1], role=row[2]) for row in rows]
