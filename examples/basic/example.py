#!/usr/bin/env python3
"""Basic example of using sqlook as a library."""
from sqlook.schema import get_schema, execute_query
import sqlite3

db_path = "example.db"

conn = sqlite3.connect(db_path)

schema = get_schema(conn, show_indexes=True, show_fk=True)
print("Tables:", list(schema["tables"].keys()))

columns, rows, error = execute_query(conn, "SELECT * FROM sqlite_master LIMIT 5")
print("Query results:", columns, rows)

conn.close()
