# sqlook

[![header](https://raw.githubusercontent.com/izag8216/sqlook/main/docs/header.svg)](https://github.com/izag8216/sqlook)

SQLite インタラクティブブラウザ — スキーマ表示、クエリ、エクスポートのためのTUIツール。

## 特徴

- **-split-pane TUI**: 左パネルはデータベーススキーマ、右パネルはクエリ用
- **スキーマ可視化**: テーブル、列、型、インデックス、外部キー
- **クエリエディタ**: シンタックスハイライトと自動補完
- **エクスポート**: CSV、JSON、Markdown出力形式
- **複数データベース**: データベース間の開閉と切り替え

## インストール

### pipの場合

```bash
pip install sqlook
```

### uvの場合

```bash
uv add sqlook
```

### gitの場合

```bash
git clone https://github.com/izag8216/sqlook.git
cd sqlook
pip install -e .
```

## クイックスタート

### インタラクティブTUIモード

```bash
sqlook open database.db
```

### スキーマ検査

```bash
sqlook schema database.db --show-indexes --show-foreign-keys
```

### クエリ実行

```bash
sqlook query database.db "SELECT * FROM users LIMIT 10" --format csv
```

### データエクスポート

```bash
sqlook export database.db --table users --format json --output users.json
sqlook export database.db --query "SELECT * FROM logs WHERE created_at > '2026-01-01'" --format markdown
```

## コマンド

| コマンド | 説明 |
|---------|------|
| `sqlook open <db>` | TUIモードでデータベースを開く |
| `sqlook schema <db>` | スキーマを表示（テーブル、列、型） |
| `sqlook query <db> "<sql>"` | SQLクエリを実行 |
| `sqlook export <db>` | テーブルまたはクエリ結果をエクスポート |

## オプション

### スキーマオプション

- `--show-indexes`: データベースインデックスを表示
- `--show-foreign-keys`: 外部キー関係を表示

### クERYオプション

- `--format`: 出力形式 (`table`, `csv`, `json`)

### エクスポートオプション

- `--table`: 特定のテーブルをエクスポート
- `--query`: カスタムクエリ結果をエクスポート
- `--format`: エクスポート形式 (`csv`, `json`, `markdown`)
- `--output`, `-o`: 出力ファイルパス

## 必要条件

- Python 3.10+
- textual >= 0.50.0
- click >= 8.1.0

## ライセンス

MIT License - [LICENSE](LICENSE) 参照
