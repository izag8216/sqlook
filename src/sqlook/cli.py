"""CLI interface for sqlook."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from .schema import get_schema, execute_query
from .tui import run_tui


@click.group()
@click.version_option(version="0.1.0")
def main():
    """sqlook -- SQLite Interactive Browser."""
    pass


@main.command()
@click.argument("database", type=click.Path(exists=True))
def open(database: str):
    """Open database in TUI mode."""
    run_tui(database)


@main.command()
@click.argument("database", type=click.Path(exists=True))
@click.option("--show-indexes", is_flag=True, help="Show indexes")
@click.option("--show-foreign-keys", is_flag=True, help="Show foreign keys")
def schema(database: str, show_indexes: bool, show_foreign_keys: bool):
    """Display database schema."""
    import sqlite3

    conn = sqlite3.connect(database)
    data = get_schema(conn, show_indexes=show_indexes, show_foreign_keys=show_foreign_keys)
    conn.close()

    for table_name, table_info in data["tables"].items():
        click.echo(f"\n[ {table_name} ] ({table_info.row_count} rows)")
        for col in table_info.columns:
            pk = " PK" if col.primary_key else ""
            nn = " NOT NULL" if col.not_null else ""
            default = f" DEFAULT={col.default_value}" if col.default_value else ""
            click.echo(f"  {col.name}: {col.type}{pk}{nn}{default}")

    if data["indexes"]:
        click.echo("\n--- Indexes ---")
        for idx_name, idx_info in data["indexes"].items():
            unique = "UNIQUE " if idx_info.unique else ""
            click.echo(f"  {idx_name} on {idx_info.table_name}({', '.join(idx_info.columns)}) [{unique}]")

    if data["foreign_keys"]:
        click.echo("\n--- Foreign Keys ---")
        for table_name, fks in data["foreign_keys"].items():
            for fk in fks:
                click.echo(f"  {table_name}.{fk.column} -> {fk.foreign_table}.{fk.foreign_column}")


@main.command()
@click.argument("database", type=click.Path(exists=True))
@click.argument("query")
@click.option("--format", "fmt", type=click.Choice(["table", "csv", "json"]), default="table", help="Output format")
def query(database: str, query: str, fmt: str):
    """Execute a query."""
    import sqlite3

    conn = sqlite3.connect(database)
    columns, rows, error = execute_query(conn, query)
    conn.close()

    if error:
        click.echo(f"Error: {error}", err=True)
        sys.exit(1)

    if not columns:
        click.echo("Query executed successfully. No results.")
        return

    if fmt == "json":
        result = [dict(zip(columns, row)) for row in rows]
        click.echo(json.dumps(result, indent=2, default=str))
    elif fmt == "csv":
        import csv
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(columns)
        writer.writerows(rows)
        click.echo(output.getvalue())
    else:
        from rich.console import Console
        from rich.table import Table
        table = Table(show_header=True, header_style="bold magenta")
        for col in columns:
            table.add_column(col)
        for row in rows:
            table.add_row(*[str(v) for v in row])
        console = Console()
        console.print(table)


@main.command()
@click.argument("database", type=click.Path(exists=True))
@click.option("--table", help="Export specific table")
@click.option("--query", help="Export query results")
@click.option("--format", "fmt", type=click.Choice(["csv", "json", "markdown"]), default="json", help="Export format")
@click.option("--output", "-o", type=click.Path(), help="Output file (stdout if not specified)")
def export(database: str, table: str | None, query: str | None, fmt: str, output: str | None):
    """Export database table or query results."""
    import sqlite3

    if not table and not query:
        click.echo("Error: Must specify either --table or --query", err=True)
        sys.exit(1)

    conn = sqlite3.connect(database)

    if table:
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM \"{table}\"")
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()
    else:
        columns, rows, error = execute_query(conn, query)
        if error:
            click.echo(f"Error: {error}", err=True)
            conn.close()
            sys.exit(1)

    conn.close()

    if fmt == "json":
        result = [dict(zip(columns, row)) for row in rows]
        content = json.dumps(result, indent=2, default=str)
    elif fmt == "csv":
        import csv
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(columns)
        writer.writerows(rows)
        content = output.getvalue()
    else:
        lines = [" | ".join(columns), " | ".join(["---"] * len(columns))]
        for row in rows:
            lines.append(" | ".join(str(v) for v in row))
        content = "\n".join(lines)

    if output:
        Path(output).write_text(content)
        click.echo(f"Exported to {output}")
    else:
        click.echo(content)


if __name__ == "__main__":
    main()
