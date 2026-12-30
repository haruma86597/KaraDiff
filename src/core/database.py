from contextlib import contextmanager

from peewee import SqliteDatabase

from core.peewee_models import (
    Chain,
    Option,
    OptionTarget,
    Plan,
    PlanDayType,
    PlanSpecialDate,
    PlanTarget,
    Store,
    database_proxy,
)

ALL_MODELS = [
    Chain,
    Store,
    Plan,
    PlanDayType,
    PlanTarget,
    PlanSpecialDate,
    Option,
    OptionTarget,
]


def init_db(db_path: str) -> SqliteDatabase:
    """毎回呼ぶべき等な初期化"""
    real_db = SqliteDatabase(
        db_path,  # テスト時なら ':memory:' を渡す
        pragmas={
            "foreign_keys": 1,
            "journal_mode": "wal",
            "busy_timeout": 5000,
        },
    )
    database_proxy.initialize(real_db)

    database_proxy.connect(reuse_if_open=True)  # すでに開いていいる場合再利用
    database_proxy.create_tables(
        ALL_MODELS, safe=True
    )  # safe=True で既存テーブルがあってもエラーにしない
    return database_proxy


@contextmanager
def db_session(db_path: str):
    """接続 → 初期化 → 処理実行 → 確実な切断 を1箇所で保証する"""
    db = init_db(db_path)
    try:
        yield db
    finally:
        if not db.is_closed():
            db.close()
