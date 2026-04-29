"""Textual-based TUI for sqlook."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from textual.app import App, ComposeResult
from textual.containers import HorizontalScroll, VerticalScroll
from textual.reactive import reactive
from textual.widgets import DataTable, Header, Static, TextLog

from .schema import ColumnInfo, TableInfo, get_schema, execute_query


class SchemaPanel(Static):
    """Left panel showing database schema."""

    def __init__(self, db_path: str, **kwargs):
        super().__init__(**kwargs)
        self.db_path = db_path
        self.schema_data = {}

    def compose(self) -> ComposeResult:
        yield Static("SCHEMA", id="schema-title")
        yield TextLog(id="schema-log", highlight=False, markup=False)

    def on_mount(self) -> None:
        self.refresh_schema()

    def refresh_schema(self) -> None:
        log = self.query_one("#schema-log", TextLog)
        log.clear()

        if not self.db_path:
            return

        try:
            conn = sqlite3.connect(self.db_path)
            self.schema_data = get_schema(conn, show_indexes=True, show_fk=True)
            conn.close()

            for table_name, table_info in self.schema_data["tables"].items():
                log.write_line(f"[bold cyan]{table_name}[/bold cyan] ({table_info.row_count} rows)")
                for col in table_info.columns:
                    pk = " [red]PK[/red]" if col.primary_key else ""
                    nn = " [yellow]NOT NULL[/yellow]" if col.not_null else ""
                    log.write_line(f"  {col.name}: {col.type}{pk}{nn}")
                log.write_line("")
        except Exception as e:
            log.write_line(f"[red]Error: {e}[/red]")


class QueryPanel(Static):
    """Right panel for query execution."""

    def __init__(self, db_path: str, **kwargs):
        super().__init__(**kwargs)
        self.db_path = db_path
        self.query_history: list[str] = []

    def compose(self) -> ComposeResult:
        yield Static("QUERY", id="query-title")
        yield TextLog(id="query-log", highlight=True, markup=True)
        yield Static("RESULTS", id="results-title")
        yield DataTable(id="results-table")

    def on_mount(self) -> None:
        self.query("SQLite Query Panel mounted")


class SqLookApp(App):
    """Main TUI application."""

    CSS = """
    Screen {
        background: $surface;
    }

    #main-container {
        layout: horizontal;
        height: 100%;
    }

    #schema-panel {
        width: 40%;
        border: solid $primary;
        padding: 1;
    }

    #query-panel {
        width: 60%;
        border: solid $accent;
        padding: 1;
    }

    #schema-title, #query-title, #results-title {
        text-style: bold;
        color: $accent;
        margin-bottom: 1;
    }

    DataTable {
        height: 1fr;
    }
    """

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh Schema"),
    ]

    def __init__(self, db_path: str):
        super().__init__()
        self.db_path = db_path

    def compose(self) -> ComposeResult:
        yield Header()
        with HorizontalScroll(id="main-container"):
            yield VerticalScroll(SchemaPanel(self.db_path, id="schema-panel"))
            yield VerticalScroll(QueryPanel(self.db_path, id="query-panel"))

    def action_refresh(self) -> None:
        schema_panel = self.query_one("#schema-panel", SchemaPanel)
        schema_panel.refresh_schema()


def run_tui(db_path: str) -> None:
    """Run the TUI application."""
    app = SqLookApp(db_path)
    app.run()
