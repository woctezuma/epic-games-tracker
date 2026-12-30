import re
from datetime import UTC, datetime

from src.time_utils import (
    get_current_date_as_str,
    get_fname_for_specific_day,
    get_folder_name_for_specific_day,
    is_full_scan_day,
    is_full_scan_time,
)


def test_folder_name_for_specific_day():
    date = datetime(2025, 7, 3, tzinfo=UTC)
    assert get_folder_name_for_specific_day(date) == "data/2025/07"


def test_fname_for_specific_day():
    date = datetime(2025, 12, 31, tzinfo=UTC)
    assert get_fname_for_specific_day(date) == "data/2025/12/31.json"


def test_current_date_as_str_format():
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", get_current_date_as_str())


def test_is_full_scan_day():
    monday = datetime(2026, 11, 30, tzinfo=UTC)  # 2026-11-30 is a Monday
    tuesday = datetime(2026, 12, 1, tzinfo=UTC)
    assert monday.weekday() == 0
    assert is_full_scan_day(monday) is True
    assert is_full_scan_day(tuesday) is False
    assert isinstance(is_full_scan_day(), bool)


def test_is_full_scan_time_only_at_monday_midnight():
    monday_midnight = datetime(2026, 11, 30, 0, tzinfo=UTC)
    monday_later = datetime(2026, 11, 30, 1, tzinfo=UTC)
    tuesday_midnight = datetime(2026, 12, 1, 0, tzinfo=UTC)

    assert is_full_scan_time(monday_midnight) is True
    assert is_full_scan_time(monday_later) is False
    assert is_full_scan_time(tuesday_midnight) is False
    assert isinstance(is_full_scan_time(), bool)
