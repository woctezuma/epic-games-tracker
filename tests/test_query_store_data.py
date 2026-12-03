from src.query_store_data import get_params_to_query_store_data


def test_query_contains_category_filter_by_default():
    params = get_params_to_query_store_data(0, 40)
    assert 'category: "games/edition/base"' in params["query"]
    assert "sortBy" not in params["query"]
    assert "releaseDate" in params["query"]


def test_query_includes_dlc_when_requested():
    params = get_params_to_query_store_data(0, 40, include_dlc=True)
    assert "category" not in params["query"]


def test_query_sorted_by_release_date_when_requested():
    params = get_params_to_query_store_data(80, 40, sort_by_release_date=True)
    assert 'sortBy: "releaseDate", sortDir: "DESC"' in params["query"]
    assert "start: 80, count: 40" in params["query"]
