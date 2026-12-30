import re

from bs4 import BeautifulSoup

from scraper.base import (
    ALL_DAY_TYPES,
    TIME_RE,
    DayType,
    Fetch,
    OperatingTime,
    expand_day_range,
    match_day_type,
    normalize_text,
    parse_time_range,
)

CHAIN_ID = 1
_DAY_SPLIT_RE: re.Pattern[str] = re.compile(r"[・、,]")  # 日付の境目の表現
OPERATING_TIME_SELECTOR = ".right .explan .up dd:nth-of-type(4)"


def parse_day_types(raw_day_text: str) -> tuple[DayType, ...]:
    """曜日表記（例: '月~木・日・祝前日'）を順序維持・重複排除したタプルへ変換する。"""
    normalized = normalize_text(raw_day_text).strip("() ")
    if not normalized:
        raise ValueError("曜日文字列が空です")

    parsed: list[DayType] = []
    for token in _DAY_SPLIT_RE.split(normalized):
        token = token.strip()
        if not token:
            continue
        if "全日" in token:
            parsed.extend(ALL_DAY_TYPES)
        elif "~" in token:
            start_raw, end_raw = token.split("~", maxsplit=1)
            parsed.extend(expand_day_range(start_raw, end_raw))
        else:
            day_type = match_day_type(token)
            if day_type is None:
                if "祝" in token:  # 一部店舗で"祝日"ではなく"祝"と表示している
                    day_type = DayType(7)
                else:
                    raise ValueError(f"不明な曜日表記です: {token!r}")
            parsed.append(day_type)

    if not parsed:
        raise ValueError(f"曜日を抽出できませんでした: {raw_day_text!r}")
    return tuple(dict.fromkeys(parsed))


def extract_operating_time_lines(soup: BeautifulSoup) -> list[str]:
    """対象要素から時刻パターンを含む営業時間の行を抽出する。"""
    operating_time_tag = soup.select_one(OPERATING_TIME_SELECTOR)
    if operating_time_tag is None:
        return []

    raw_lines = operating_time_tag.get_text().splitlines()
    normalized_lines = (normalize_text(line) for line in raw_lines)
    return [line for line in normalized_lines if TIME_RE.search(line)]


def parse_operating_time_line(line: str) -> OperatingTime:
    """1行の営業時間文字列（例: '月～木）11:00～24:00'）を OperatingTime へ変換する。"""
    normalized = normalize_text(line)
    parts = normalized.split(")", maxsplit=1)
    if len(parts) != 2:
        raise ValueError(f"曜日と時刻の区切り ')' が見つかりません: {line!r}")

    day_part, time_part = parts
    start_time, end_time, closes_next_day = parse_time_range(time_part)
    return OperatingTime(
        day_types=parse_day_types(day_part),
        start_time=start_time,
        end_time=end_time,
        closes_next_day=closes_next_day,
    )


def get_shop_data(soup: BeautifulSoup):
    chain_id = CHAIN_ID
    print(chain_id)

    shop_title = soup.select_one(".shop_title dd")
    for span in shop_title.select("span"):
        span.decompose()
    name = shop_title.get_text(strip=True)
    print(name)

    info_box = soup.select_one(".right .explan .up")
    address_tag = info_box.select_one("dd:nth-of-type(2)")
    for i in address_tag.select("i"):
        i.decompose()
    address = address_tag.get_text(strip=True)
    print(address)


def get_operating_times(soup: BeautifulSoup) -> list[OperatingTime]:
    """ページ全体から営業時間のリストを取得して返す。"""
    return [
        parse_operating_time_line(line) for line in extract_operating_time_lines(soup)
    ]


def get_plan_data(soup: BeautifulSoup):
    operating_times = get_operating_times(shop_soup)


fetch = Fetch("https://www.takahasi.co.jp")

with fetch:
    soup = fetch.get_soup("/shop")

karaoke_urls: list[str] = []

for shop in soup.select(".shop_container"):
    a = shop.select_one(
        ".right .center p:nth-of-type(3) a[href]"
    )  # p:nth-of-type(3)上から3つ目のpを取る
    if a is None:
        continue
    karaoke_urls.append(str(a["href"]))

shop_soups: list[BeautifulSoup] = []
with fetch:
    for url in karaoke_urls:
        shop_soups.append(fetch.get_soup(url))
        # break  # テスト用　全店取得すると時間がかかる

for shop_soup in shop_soups:
    get_shop_data(shop_soup)
    get_plan_data(shop_soup)
