"""Tests for schema module."""
from __future__ import annotations

import sqlite3
import tempfile
from pathlib import Path

import pytest

from sqlook.schema import (
    ColumnInfo,
    TableInfo,
    IndexInfo,
    ForeignKeyInfo,
    get_schema,
    execute_query,
)


@pytest.fixture
def test_db() -> str:
    """Create a temporary test database."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE posts (
            id INTEGER PRIMARY KEY,
            user_id INTEGER REFERENCES users(id),
            title TEXT NOT NULL,
            content TEXT
        )
    """)

    cursor.execute("CREATE INDEX idx_posts_user_id ON posts(user_id)")

    cursor.execute("INSERT INTO users (name, email) VALUES ('Alice', 'alice@example.com')")
    cursor.execute("INSERT INTO users (name, email) VALUES ('Bob', 'bob@example.com')")
    cursor.execute("INSERT INTO posts (user_id, title) VALUES (1, 'Hello World')")

    conn.commit()
    conn.close()

    yield db_path

    Path(db_path).unlink(missing_ok=True)


class TestGetSchema:
    """Tests for get_schema function."""

    def test_returns_tables(self, test_db: str):
        """Should return all tables."""
        conn = sqlite3.connect(test_db)
        schema = get_schema(conn)
        conn.close()

        assert "users" in schema["tables"]
        assert "posts" in schema["tables"]

    def test_includes_columns(self, test_db: str):
        """Should include column information."""
        conn = sqlite3.connect(test_db)
        schema = get_schema(conn)
        conn.close()

        users = schema["tables"]["users"]
        assert users.name == "users"
        assert len(users.columns) == 4

        col_names = {col.name for col in users.columns}
        assert "id" in col_names
        assert "name" in col_names
        assert "email" in col_names
        assert "created_at" in col_names

    def test_row_count(self, test_db: str):
        """Should include row counts."""
        conn = sqlite3.connect(test_db)
        schema = get_schema(conn)
        conn.close()

        assert schema["tables"]["users"].row_count == 2
        assert schema["tables"]["posts"].row_count == 1

    def test_show_indexes(self, test_db: str):
        """Should include indexes when requested."""
        conn = sqlite3.connect(test_db)
        schema = get_schema(conn, show_indexes=True)
        conn.close()

        assert len(schema["indexes"]) > 0
        idx_names = {idx.name for idx in schema["indexes"].values()}
        assert "idx_posts_user_id" in idx_names

    def test_show_foreign_keys(self, test_db: str):
        """Should include foreign keys when requested."""
        conn = sqlite3.connect(test_db)
        schema = get_schema(conn, show_fk=True)
        conn.close()

        assert "posts" in schema["foreign_keys"]
        fk = schema["foreign_keys"]["posts"][0]
        assert fk.table_name == "posts"
        assert fk.column == "user_id"
        assert fk.foreign_table == "users"
        assert fk.foreign_column == "id"


class TestExecuteQuery:
    """Tests for execute_query function."""

    def test_select_query(self, test_db: str):
        """Should return columns and rows for SELECT."""
        conn = sqlite3.connect(test_db)
        columns, rows, error = execute_query(conn, "SELECT * FROM users")
        conn.close()

        assert error is None
        assert columns == ["id", "name", "email", "created_at"]
        assert len(rows) == 2

    def test_error_handling(self, test_db: str):
        """Should return error message for invalid SQL."""
        conn = sqlite3.connect(test_db)
        columns, rows, error = execute_query(conn, "SELECT * FROM nonexistent")
        conn.close()

        assert error is not None
        assert "no such table" in error.lower()

    def test_no_results(self, test_db: str):
        """Should handle queries with no results."""
        conn = sqlite3.connect(test_db)
        columns, rows, error = execute_query(conn, "DELETE FROM users WHERE id = 999")
        conn.close()

        assert error is None
        assert columns == []
        assert rows == []
