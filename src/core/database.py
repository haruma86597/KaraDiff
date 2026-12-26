import functools
from pathlib import Path

from peewee import IntegrityError, OperationalError, SqliteDatabase

from core.peewee_models import (
    BasicPlan,
    Chain,
    Option,
    SpecialPlan,
    Store,
    database_proxy,
)

# スクリプト自身のディレクトリを基準に絶対パスを構築
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "karadiff.db"

database = SqliteDatabase(
    str(DB_PATH),
    pragmas={"foreign_keys": 1},
)
database_proxy.initialize(database)
ALL_MODELS = [
    Chain,
    Store,
    BasicPlan,
    SpecialPlan,
    Option,
]


class RepositoryError(Exception):
    """リポジトリ層の基底例外"""


class RecordNotFoundError(RepositoryError):
    """対象レコードが存在しない"""


class DuplicateRecordError(RepositoryError):
    """ユニーク制約違反"""


class DatabaseOperationError(RepositoryError):
    """ロックタイムアウトやその他のDB障害"""


def handle_db_errors(operation_name: str):
    """Peeweeの例外をドメイン例外へ変換するデコレータ"""

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except IntegrityError as e:
                raise DuplicateRecordError(
                    f"Integrity constraint violation during {operation_name}"
                ) from e
            except OperationalError as e:
                raise DatabaseOperationError(
                    f"Database error during {operation_name}"
                ) from e

        return wrapper

    return decorator
