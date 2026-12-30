import sqlite3
from contextlib import closing
from pathlib import Path

from core import Repository

# スクリプト自身のディレクトリを基準に絶対パスを構築
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "karadiff.db"

with closing(sqlite3.connect(DB_PATH)) as conn, conn:
    conn.execute("PRAGMA foreign_keys = ON;")
    Repository.init_db(conn)
    print("DB初期化成功")
