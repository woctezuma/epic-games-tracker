from datetime import UTC, datetime, timedelta

import src.download_utils
from src.download_utils import (
    download_page_slugs,
    download_recent_page_slugs,
    parse_store_date,
)


def make_element(slug, release_date, viewable_date=None):
    return {
        "offerMappings": [{"pageSlug": slug}] if slug else None,
        "catalogNs": None,
        "productSlug": None,
        "urlSlug": slug,
        "releaseDate": release_date,
        "viewableDate": viewable_date,
    }


def make_store_data(elements, total=None):
    return {"paging": {"total": total if total is not None else len(elements)}, "elements": elements}


def test_parse_store_date():
    dt = parse_store_date("2026-10-31T00:00:00.000Z")
    assert dt == datetime(2026, 10, 31, tzinfo=UTC)


def test_full_scan_returns_empty_list_when_first_query_fails(monkeypatch):
    monkeypatch.setattr(src.download_utils, "to_store_data", lambda **kwargs: None)
    assert download_page_slugs() == []


def test_full_scan_collects_slugs_and_skips_failed_pages(monkeypatch):
    def fake_to_store_data(cursor, step, **kwargs):
        if cursor == 0:
            return make_store_data([], total=120)
        if cursor == 40:
            return None  # e.g. HTTP 403 on this page
        return make_store_data([make_element("game-c", None)])

    monkeypatch.setattr(src.download_utils, "to_store_data", fake_to_store_data)
    monkeypatch.setattr(src.download_utils.cloudscraper, "create_scraper", lambda: object())

    assert download_page_slugs() == ["game-c"]


def test_recent_scan_includes_coming_soon_and_stops_at_cutoff(monkeypatch):
    now = datetime(2026, 11, 28, tzinfo=UTC)
    future = (now + timedelta(days=30)).isoformat().replace("+00:00", "Z")
    recent = (now - timedelta(days=2)).isoformat().replace("+00:00", "Z")
    old = (now - timedelta(days=30)).isoformat().replace("+00:00", "Z")

    pages = [
        make_store_data(
            [
                make_element("coming-soon", future),
                make_element("new-game", recent),
                make_element("undated", None),
            ]
        ),
        make_store_data([make_element("too-old", old), make_element("other-new-game", recent)]),
    ]
    calls = {"n": 0}

    def fake_to_store_data(cursor, step, **kwargs):
        assert kwargs.get("sort_by") == "releaseDate"
        page = pages[calls["n"]]
        calls["n"] += 1
        return page

    monkeypatch.setattr(src.download_utils, "to_store_data", fake_to_store_data)
    monkeypatch.setattr(src.download_utils, "get_current_date", lambda: now)

    slugs = download_recent_page_slugs(scraper=object(), max_age_hours=7 * 24)

    # coming-soon and undated pages are kept; the scan stops at "too-old"
    assert slugs == ["coming-soon", "new-game", "undated"]
    assert calls["n"] == 2


def test_recent_scan_uses_viewable_date_for_cutoff(monkeypatch):
    now = datetime(2026, 11, 28, tzinfo=UTC)
    recent_viewable = (now - timedelta(hours=2)).isoformat().replace("+00:00", "Z")
    future_viewable = (now + timedelta(days=1)).isoformat().replace("+00:00", "Z")
    old_viewable = (now - timedelta(hours=27)).isoformat().replace("+00:00", "Z")
    recent_release = (now - timedelta(days=1)).isoformat().replace("+00:00", "Z")

    pages = [
        make_store_data(
            [
                make_element("new-visibility", "2099-01-01T00:00:00.000Z", recent_viewable),
                make_element("future-visibility", None, future_viewable),
                make_element("undated", None),
            ]
        ),
        make_store_data([make_element("too-old", recent_release, old_viewable)]),
    ]
    calls = {"n": 0}

    def fake_to_store_data(cursor, step, **kwargs):
        assert kwargs.get("sort_by") == "viewableDate"
        page = pages[calls["n"]]
        calls["n"] += 1
        return page

    monkeypatch.setattr(src.download_utils, "to_store_data", fake_to_store_data)
    monkeypatch.setattr(src.download_utils, "get_current_date", lambda: now)

    slugs = download_recent_page_slugs(scraper=object(), sort_by="viewableDate", max_age_hours=26)

    assert slugs == ["new-visibility", "future-visibility", "undated"]
    assert calls["n"] == 2


def test_recent_scan_stops_when_a_page_fails(monkeypatch):
    monkeypatch.setattr(src.download_utils, "to_store_data", lambda **kwargs: None)
    monkeypatch.setattr(src.download_utils, "get_current_date", lambda: datetime(2026, 11, 28, tzinfo=UTC))
    assert download_recent_page_slugs(scraper=object()) == []
