from __future__ import annotations

import datetime
import re
import time
import unicodedata
from dataclasses import dataclass
from enum import Enum
from typing import Self

import httpx
from bs4 import BeautifulSoup

"""このファイルはスクレイピングで使う機能群を共通化している"""


class Fetch:
    def __init__(self, base_url: str, delay: float = 1.0):
        self.delay = delay
        self.base_url = base_url
        self._client: httpx.Client = None
        self.last_fetch_date: datetime = None

    # __enter__ と __exit__ を定義すると、自作クラスも with で使えるようになる
    def __enter__(self):  # withでインスタンス生成されたときに呼ばれれる
        # ここでクライアントを作ることでスクレイピング先ごとにインスタンスを使い回す
        self._client = httpx.Client(
            base_url=self.base_url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36"
            },  # User-Agent偽装
            follow_redirects=True,
            timeout=10.0,
        )
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):  # withを抜けるときに呼ばれる
        self._client.close()

    def _delay_sleep(self) -> None:
        if self.last_fetch_date is None:
            return
        next_fetch_date = self.last_fetch_date + datetime.timedelta(seconds=self.delay)
        sleep_seconds = (next_fetch_date - self.last_fetch_date).total_seconds()
        if sleep_seconds > 0:
            time.sleep(sleep_seconds)

    def get_soup(self, path: str) -> BeautifulSoup:
        self._delay_sleep()
        resp = self._client.get(path)
        self.last_fetch_date = datetime.datetime.now()
        resp.raise_for_status()  # 4xx, 5xx系エラーで即座に例外を発生させる
        return BeautifulSoup(resp.content, "lxml")


class DayType(Enum):
    code: int
    label: str

    MONDAY = (0, "月")
    TUESDAY = (1, "火")
    WEDNESDAY = (2, "水")
    THURSDAY = (3, "木")
    FRIDAY = (4, "金")
    SATURDAY = (5, "土")
    SUNDAY = (6, "日")
    HOLIDAY = (7, "祝日")
    BEFORE_HOLIDAY = (8, "祝前日")

    def __new__(cls, code: int, label: str) -> Self:
        obj = object.__new__(cls)
        obj._value_ = code  # Enumの本体値（逆引きや一意性チェックのキー）
        obj.code = code
        obj.label = label
        return obj


@dataclass(frozen=True, slots=True)
class OperatingTime:
    day_types: tuple[DayType, ...]
    start_time: time
    end_time: time
    closes_next_day: bool = False


# プログラムで使う定義を定数として書いた
WEEKDAYS: tuple[DayType, ...] = (
    DayType.MONDAY,
    DayType.TUESDAY,
    DayType.WEDNESDAY,
    DayType.THURSDAY,
    DayType.FRIDAY,
    DayType.SATURDAY,
    DayType.SUNDAY,
)  # 一週間とはなにか
ALL_DAY_TYPES: tuple[DayType, ...] = tuple(DayType)  # すべての日とはなにか
_DAY_TYPES_BY_LABEL_DESC: tuple[DayType, ...] = tuple(
    sorted(DayType, key=lambda d: len(d.label), reverse=True)
)  # ラベル文字数の降順に並べたタプル　最長文字列から検索する必要があるため　祝前日　と祝日を間違えないため

TIME_RE: re.Pattern[str] = re.compile(r"(\d{1,2}):(\d{2})")  # 時間の表現
_DAY_SPLIT_RE: re.Pattern[str] = re.compile(r"[・、,]")  # 日付の境目の表現
_TILDE_TRANSLATION = str.maketrans({"〜": "~", "∼": "~"})  # ~の統一のための変換表


def normalize_text(text: str) -> str:
    """全角英数字・記号を半角化し、波ダッシュ類を '~' に統一する。"""
    normalized = unicodedata.normalize("NFKC", text)
    # U+301C(〜) と U+223C(∼) は NFKC で変換されないため明示置換
    return normalized.translate(_TILDE_TRANSLATION).strip()


def match_day_type(text: str) -> DayType | None:
    """文字列に含まれる正しい DayType を返す。"""
    for day_type in _DAY_TYPES_BY_LABEL_DESC:
        if day_type.label in text:
            return day_type
    return None


def expand_day_range(start_text: str, end_text: str) -> tuple[DayType, ...]:
    """「月~金」などの入力に対しその範囲内の曜日を配列で返す、祝日系を含む範囲は拒否する。"""
    start = match_day_type(start_text)
    end = match_day_type(end_text)
    if start is None or end is None:
        raise ValueError(f"不明な曜日範囲です: {start_text!r}~{end_text!r}")
    if start not in WEEKDAYS or end not in WEEKDAYS:
        raise ValueError(
            f"月~日以外を含む範囲指定は展開できません: {start.label}~{end.label}"
        )

    # DayType.codeの変更に備えて
    start_idx = WEEKDAYS.index(start)
    end_idx = WEEKDAYS.index(end)

    if start_idx <= end_idx:
        return WEEKDAYS[start_idx : end_idx + 1]
    return WEEKDAYS[start_idx:] + WEEKDAYS[: end_idx + 1]


def parse_time(raw_time: str) -> tuple[datetime.time, bool]:
    """時刻文字列を (time, 翌日フラグ) に変換する。24時以降および「翌」表記に対応。"""
    normalized = normalize_text(raw_time)
    match = TIME_RE.search(normalized)
    if match is None:
        raise ValueError(f"時刻が見つかりません: {raw_time!r}")

    hour = int(match.group(1))
    minute = int(match.group(2))
    if not (0 <= minute <= 59):
        raise ValueError(f"分が範囲外です (0-59): {raw_time!r}")
    if not (0 <= hour <= 47):
        raise ValueError(f"時が範囲外です (0-47): {raw_time!r}")

    is_next_day = ("翌" in normalized) or (hour >= 24)
    return datetime.time(hour % 24, minute), is_next_day


def parse_time_range(raw_range: str) -> tuple[datetime.time, datetime.time, bool]:
    """'11:00~24:00' 形式を (開始時刻, 終了時刻, 翌日終了フラグ) に変換する。"""
    normalized = normalize_text(raw_range)
    parts = normalized.split("~", maxsplit=1)
    if len(parts) != 2:
        raise ValueError(f"時刻範囲の区切り '~' が見つかりません: {raw_range!r}")

    start_time, _ = parse_time(parts[0])
    end_time, end_is_next_day = parse_time(parts[1])
    closes_next_day = end_is_next_day or (end_time <= start_time)
    return start_time, end_time, closes_next_day
