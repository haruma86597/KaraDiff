import sqlite3
from pathlib import Path

DB_PATH = Path("data/karadiff.db")


def init_db(db_connect: sqlite3.Connection) -> None:
    db_connect.execute("PRAGMA foreign_keys = ON;")

    db_connect.execute("""
        CREATE TABLE chain (
            id INTEGER PRIMARY KEY,
            name VARCHAR(100) NOT NULL UNIQUE,
        )
        """)
    db_connect.execute("""
        CREATE TABLE store (
            id INTEGER PRIMARY KEY,
            chain_id INTEGER NOT NULL,
            name VARCHAR(100) NOT NULL,
            address VARCHAR(100),
            coord_x REAL,
            coord_Y REAL,
            FOREIGN KEY (user_id) REFERENCES chain(id)
                ON DELETE CASCADE
        )
        """)

    db_connect.execute("""
        CREATE TABLE basic_plan (
            id INTEGER PRIMARY KEY,
            store_id INTEGER NOT NULL,

            price INTEGER,-- 一人当たり
            recep_start_time TEXT,-- 受付開始時刻
            recep_end_time TEXT,-- 受付終了時刻
            max_usage_time INTEGER,-- 分
            guaranteed_usage_time INTEGER,-- 分
            free_time INTEGER DEFAULT NULL CHECK (free_time IN (0, 1)),
            unit_time INTEGER,-- 分
            set_drink_bar INTEGER DEFAULT NULL  CHECK (set_drink_bar IN (0, 1)),
            -- 対象の日条件
            mon_thu INTEGER DEFAULT NULL  CHECK (mon_thu IN (0, 1)),-- 月-木
            holiday INTEGER DEFAULT NULL  CHECK (holiday IN (0, 1)),
            sunday INTEGER DEFAULT NULL  CHECK (sunday  IN (0, 1)),
            saturday INTEGER DEFAULT NULL  CHECK (saturday IN (0, 1)),
            friday INTEGER DEFAULT NULL  CHECK (friday IN (0, 1)),
            before_holiday INTEGER DEFAULT NULL  CHECK (before_holiday IN (0, 1)),
            -- 対象の人
            e_students INTEGER DEFAULT NULL  CHECK (e_students IN (0, 1)), -- 小学生
            j_students INTEGER DEFAULT NULL  CHECK (j_students IN (0, 1)), -- 中学生
            h_students INTEGER DEFAULT NULL  CHECK (h_students IN (0, 1)), -- 高校生
            u_v_students INTEGER DEFAULT NULL  CHECK (u_v_students IN (0, 1)), -- 専門・大学生
            adult INTEGER DEFAULT NULL  CHECK (adult IN (0, 1)), -- 大人
            members_only INTEGER DEFAULT NULL  CHECK (members_only IN (0, 1)),

            must_order INTEGER DEFAULT NULL  CHECK (must_order IN (0, 1)),
            must_drink_bar INTEGER DEFAULT NULL  CHECK (must_drink_bar IN (0, 1)),

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (store_id) REFERENCES store(id)
                ON DELETE CASCADE
        )
    """)

    db_connect.execute("""
        CREATE TABLE option (
        id INTEGER PRIMARY KEY,
        store_id INTEGER NOT NULL,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (store_id) REFERENCES store(id)
            ON DELETE CASCADE
        )
    """)
