# scripts/migrate.py
import os, glob
import pymysql

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://root:pwd@127.0.0.1:3306/db")
# 解析成 pymysql 參數（略）。或直接寫死下面四項：
conn = pymysql.connect(host="127.0.0.1", user="root", password="pwd", database="db", charset="utf8mb4", autocommit=True)

with conn.cursor() as cur:
    cur.execute("""
        CREATE TABLE IF NOT EXISTS schema_version(
          id INT AUTO_INCREMENT PRIMARY KEY,
          version VARCHAR(50) NOT NULL,
          applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """)
    cur.execute("SELECT version FROM schema_version")
    applied = {row[0] for row in cur.fetchall()}

    files = sorted(glob.glob(os.path.join(os.path.dirname(__file__), "..", "migrations", "*.sql")))
    for path in files:
        version = os.path.splitext(os.path.basename(path))[0]  # 001_init
        if version in applied:
            continue
        sql = open(path, "r", encoding="utf-8").read()
        print(f"Applying {version} ...")
        for statement in [s.strip() for s in sql.split(";") if s.strip()]:
            cur.execute(statement)
        cur.execute("INSERT INTO schema_version(version) VALUES (%s)", (version,))
        print(f"Applied {version}")
