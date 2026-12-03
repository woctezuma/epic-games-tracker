import fetch_mappings_for_today as fmft


def test_update_page_slugs_does_a_full_scan_on_full_scan_days(monkeypatch):
    monkeypatch.setattr(fmft, "is_full_scan_day", lambda: True)
    monkeypatch.setattr(fmft, "download_page_slugs", lambda **kwargs: ["full-scan-slug"])

    assert fmft.update_page_slugs() == ["full-scan-slug"]


def test_update_page_slugs_merges_recent_window_with_known_mappings(monkeypatch):
    monkeypatch.setattr(fmft, "is_full_scan_day", lambda: False)
    monkeypatch.setattr(
        fmft,
        "load_all_page_mappings",
        lambda: {"old-slug": "id-old", "another-old-slug": "id-2"},
    )

    def fake_download(include_dlc, *, sort_by_release_date=False, max_age_days=None):
        assert sort_by_release_date is True
        assert max_age_days == fmft.RECENT_WINDOW_IN_DAYS
        return ["new-slug"]

    monkeypatch.setattr(fmft, "download_page_slugs", fake_download)

    assert fmft.update_page_slugs() == ["another-old-slug", "new-slug", "old-slug"]


def test_update_page_slugs_does_not_write_any_cache_file(monkeypatch, tmp_path):
    monkeypatch.setattr(fmft, "is_full_scan_day", lambda: False)
    monkeypatch.setattr(fmft, "load_all_page_mappings", lambda: {})
    monkeypatch.setattr(fmft, "download_page_slugs", lambda **kwargs: ["new-slug"])
    monkeypatch.chdir(tmp_path)

    fmft.update_page_slugs()

    assert list(tmp_path.rglob("*.json")) == []
