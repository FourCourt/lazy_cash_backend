import os
import pymysql
from pathlib import Path

# DB 連線環境變數（依需要覆蓋）
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASS = os.getenv("DB_PASS", "")
DB_NAME = os.getenv("DB_NAME", "your_db")

# 此檔位於 app/scripts/ → 指向 app/migrations
APP_DIR = Path(__file__).resolve().parents[1]
MIGRATIONS_DIR = APP_DIR / "migrations"

conn = pymysql.connect(
    host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASS,
    database=DB_NAME, charset="utf8mb4", autocommit=True,
)

with conn.cursor() as cur:
    # 1) 先確保 schema_version 存在，避免首次回滾報錯
    cur.execute("""
        CREATE TABLE IF NOT EXISTS schema_version (
            id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
            version VARCHAR(64) NOT NULL,
            applied_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (id),
            UNIQUE KEY uq_schema_version_version (version)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    # 2) 取最新版本
    cur.execute("SELECT version FROM schema_version ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    if not row:
        print("[rollback] nothing to rollback")
        raise SystemExit(0)

    version = row[0]
    down_file = MIGRATIONS_DIR / f"{version}_down.sql"
    if not down_file.exists():
        print(f"[rollback] down file not found: {down_file}")
        raise SystemExit(1)

    print(f"[rollback] Rolling back {version} ...")
    sql = down_file.read_text(encoding="utf-8")
    # 簡單斷句（足以應付目前 migrations）
    for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
        cur.execute(stmt)

    cur.execute("DELETE FROM schema_version WHERE version=%s", (version,))
    print(f"[rollback] Rolled back {version}")
