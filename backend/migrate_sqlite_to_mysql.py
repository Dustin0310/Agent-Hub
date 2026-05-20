"""Migrate data from SQLite (agent_hub.db) to MySQL."""

import sqlite3
import pymysql
from datetime import datetime

SQLITE_PATH = "agent_hub.db"
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "root",
    "database": "agent_hub",
    "charset": "utf8mb4",
}

# Tables to migrate in order (respecting FK dependencies)
TABLES = [
    "llm_api_keys",
    "agent_templates",
    "agents",
    "conversations",
    "messages",
    "access_tokens",
    "knowledge_bases",
    "documents",
]


def get_sqlite_columns(conn, table):
    cursor = conn.execute(f"PRAGMA table_info([{table}])")
    return [row[1] for row in cursor.fetchall()]


def get_mysql_columns(conn, table):
    cursor = conn.cursor()
    cursor.execute(f"SHOW COLUMNS FROM `{table}`")
    return [row[0] for row in cursor.fetchall()]


def migrate():
    sqlite_conn = sqlite3.connect(SQLITE_PATH)
    sqlite_conn.row_factory = sqlite3.Row

    mysql_conn = pymysql.connect(**MYSQL_CONFIG)

    for table in TABLES:
        # Get columns from both databases
        sqlite_cols = get_sqlite_columns(sqlite_conn, table)
        mysql_cols = get_mysql_columns(mysql_conn, table)

        # Use intersection of columns (in case of schema differences)
        common_cols = [c for c in sqlite_cols if c in mysql_cols]
        if not common_cols:
            print(f"  SKIP {table}: no common columns")
            continue

        # Read from SQLite
        col_list = ", ".join(f"[{c}]" for c in common_cols)
        rows = sqlite_conn.execute(f"SELECT {col_list} FROM [{table}]").fetchall()

        if not rows:
            print(f"  {table}: 0 rows (empty)")
            continue

        # Insert into MySQL
        mysql_col_list = ", ".join(f"`{c}`" for c in common_cols)
        placeholders = ", ".join(["%s"] * len(common_cols))

        # Use INSERT ... ON DUPLICATE KEY UPDATE for idempotency
        update_clause = ", ".join(
            f"`{c}` = VALUES(`{c}`)" for c in common_cols if c != "id"
        )
        sql = f"INSERT INTO `{table}` ({mysql_col_list}) VALUES ({placeholders})"
        if update_clause:
            sql += f" ON DUPLICATE KEY UPDATE {update_clause}"

        mysql_cursor = mysql_conn.cursor()
        inserted = 0
        for row in rows:
            values = []
            for c in common_cols:
                v = row[c]
                # Handle datetime strings
                if isinstance(v, str) and v and c.endswith("_at"):
                    try:
                        v = datetime.fromisoformat(v)
                    except (ValueError, TypeError):
                        pass
                values.append(v)
            try:
                mysql_cursor.execute(sql, values)
                inserted += 1
            except Exception as e:
                print(f"  ERROR inserting into {table}: {e}")
                print(f"    Row: {dict(row)}")

        mysql_conn.commit()
        print(f"  {table}: {inserted} rows migrated")

    sqlite_conn.close()
    mysql_conn.close()
    print("\nMigration complete!")


if __name__ == "__main__":
    migrate()
