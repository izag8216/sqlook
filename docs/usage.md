# sqlook Usage Guide

## Installation

See [README.md](../README.md) for installation options.

## Basic Usage

### Opening a Database

```bash
sqlook open myapp.db
```

### Viewing Schema

```bash
sqlook schema myapp.db
sqlook schema myapp.db --show-indexes --show-foreign-keys
```

### Running Queries

```bash
sqlook query myapp.db "SELECT * FROM users WHERE active = 1"
sqlook query myapp.db "SELECT COUNT(*) FROM posts" --format json
```

### Exporting Data

```bash
sqlook export myapp.db --table users --format csv --output users.csv
sqlook export myapp.db --query "SELECT * FROM logs LIMIT 100" --format json
```

## TUI Mode

The TUI mode provides an interactive split-pane interface:

- Left panel: Database schema (tables, columns, types)
- Right panel: Query editor and results

### Keybindings

| Key | Action |
|-----|--------|
| `q` | Quit |
| `r` | Refresh schema |

## Exit Codes

- `0`: Success
- `1`: Error (invalid query, missing file, etc.)
