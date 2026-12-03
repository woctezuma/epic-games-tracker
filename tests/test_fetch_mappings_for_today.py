import fetch_mappings_for_today as fmft
from src.json_utils import save_json


def test_update_page_slugs_does_a_full_scan_on_full_scan_days(tmp_path, monkeypatch):
    monkeypatch.setattr(fmft, "PAGE_SLUGS_FNAME", str(tmp_path / "page_slugs.json"))
    monkeypatch.setattr(fmft, "is_full_scan_day", lambda: True)
    monkeypatch.setattr(fmft, "download_page_slugs", lambda **kwargs: ["full-scan-slug"])

    assert fmft.update_page_slugs() == ["full-scan-slug"]


def test_update_page_slugs_merges_recent_window_with_cache(tmp_path, monkeypatch):
    fname = tmp_path / "page_slugs.json"
    save_json(["old-slug"], fname, prettify=True)

    monkeypatch.setattr(fmft, "PAGE_SLUGS_FNAME", str(fname))
    monkeypatch.setattr(fmft, "is_full_scan_day", lambda: False)

    def fake_download(include_dlc, *, sort_by_release_date=False, max_age_days=None):
        assert sort_by_release_date is True
        assert max_age_days == fmft.RECENT_WINDOW_IN_DAYS
        return ["new-slug"]

    monkeypatch.setattr(fmft, "download_page_slugs", fake_download)

    assert fmft.update_page_slugs() == ["new-slug", "old-slug"]


def test_update_page_slugs_does_a_full_scan_when_cache_is_missing(tmp_path, monkeypatch):
    monkeypatch.setattr(fmft, "PAGE_SLUGS_FNAME", str(tmp_path / "missing.json"))
    monkeypatch.setattr(fmft, "is_full_scan_day", lambda: False)
    monkeypatch.setattr(fmft, "download_page_slugs", lambda **kwargs: ["slug-a"])

    assert fmft.update_page_slugs() == ["slug-a"]
