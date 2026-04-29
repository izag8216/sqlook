# sqlook

[![header](https://raw.githubusercontent.com/izag8216/sqlook/main/docs/header.svg)](https://github.com/izag8216/sqlook)

SQLite Interactive Browser — TUI for schema display, query, and export.

## Features

- **Split-pane TUI**: Left panel shows database schema, right panel for queries
- **Schema Visualization**: Tables, columns, types, indexes, foreign keys
- **Query Editor**: Syntax highlighting and auto-completion
- **Export**: CSV, JSON, and Markdown output formats
- **Multiple Databases**: Open and switch between databases

## Installation

### Via pip

```bash
pip install sqlook
```

### Via uv

```bash
uv add sqlook
```

### Via git

```bash
git clone https://github.com/izag8216/sqlook.git
cd sqlook
pip install -e .
```

## Quick Start

### Interactive TUI Mode

```bash
sqlook open database.db
```

### Schema Inspection

```bash
sqlook schema database.db --show-indexes --show-foreign-keys
```

### Query Execution

```bash
sqlook query database.db "SELECT * FROM users LIMIT 10" --format csv
```

### Export Data

```bash
sqlook export database.db --table users --format json --output users.json
sqlook export database.db --query "SELECT * FROM logs WHERE created_at > '2026-01-01'" --format markdown
```

## Commands

| Command | Description |
|---------|-------------|
| `sqlook open <db>` | Open database in TUI mode |
| `sqlook schema <db>` | Display schema (tables, columns, types) |
| `sqlook query <db> "<sql>"` | Execute SQL query |
| `sqlook export <db>` | Export table or query results |

## Options

### Schema Options

- `--show-indexes`: Display database indexes
- `--show-foreign-keys`: Display foreign key relationships

### Query Options

- `--format`: Output format (`table`, `csv`, `json`)

### Export Options

- `--table`: Export specific table
- `--query`: Export custom query results
- `--format`: Export format (`csv`, `json`, `markdown`)
- `--output`, `-o`: Output file path

## Requirements

- Python 3.10+
- textual >= 0.50.0
- click >= 8.1.0

## License

MIT License - see [LICENSE](LICENSE)
