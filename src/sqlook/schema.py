"""SQLite schema and query utilities."""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ColumnInfo:
    """Information about a database column."""
    name: str
    type: str
    not_null: bool
    default_value: str | None
    primary_key: bool


@dataclass
class TableInfo:
    """Information about a database table."""
    name: str
    columns: list[ColumnInfo] = field(default_factory=list)
    row_count: int = 0


@dataclass
class IndexInfo:
    """Information about a database index."""
    name: str
    table_name: str
    columns: list[str]
    unique: bool


@dataclass
class ForeignKeyInfo:
    """Information about a foreign key."""
    table_name: str
    column: str
    foreign_table: str
    foreign_column: str


def get_schema(conn: sqlite3.Connection, show_indexes: bool = False, show_fk: bool = False) -> dict[str, Any]:
    """Get complete database schema."""
    cursor = conn.cursor()

    tables = {}
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")
    for (table_name,) in cursor.fetchall():
        tables[table_name] = TableInfo(name=table_name)

        cursor.execute(f"PRAGMA table_info('{table_name}')")
        for row in cursor.fetchall():
            col = ColumnInfo(
                name=row[1],
                type=row[2] or "BLOB",
                not_null=bool(row[3]),
                default_value=row[4],
                primary_key=bool(row[5]),
            )
            tables[table_name].columns.append(col)

        cursor.execute(f"SELECT COUNT(*) FROM \"{table_name}\"")
        tables[table_name].row_count = cursor.fetchone()[0]

    indexes = {}
    if show_indexes:
        cursor.execute("SELECT name, tbl_name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'")
        for row in cursor.fetchall():
            idx_name, tbl_name = row
            cursor.execute(f"PRAGMA index_info('{idx_name}')")
            idx_cols = [col[2] for col in cursor.fetchall()]
            cursor.execute(f"PRAGMA index_list('{tbl_name}')")
            is_unique = any(r[2] == idx_name and r[3] for r in cursor.fetchall())
            indexes[idx_name] = IndexInfo(name=idx_name, table_name=tbl_name, columns=idx_cols, unique=is_unique)

    foreign_keys = {}
    if show_fk:
        for table_name in tables:
            cursor.execute(f"PRAGMA foreign_key_list('{table_name}')")
            for row in cursor.fetchall():
                fk = ForeignKeyInfo(
                    table_name=table_name,
                    column=row[3],
                    foreign_table=row[2],
                    foreign_column=row[4],
                )
                if table_name not in foreign_keys:
                    foreign_keys[table_name] = []
                foreign_keys[table_name].append(fk)

    return {
        "tables": tables,
        "indexes": indexes if show_indexes else {},
        "foreign_keys": foreign_keys if show_fk else {},
    }


def execute_query(conn: sqlite3.Connection, query: str) -> tuple[list[str], list[tuple], str | None]:
    """Execute a query and return results."""
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        if cursor.description:
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            return columns, rows, None
        return [], [], None
    except sqlite3.Error as e:
        return [], [], str(e)
