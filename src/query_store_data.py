import cloudscraper

from src.api import send_post_request_to_api

STORE_DATE_FIELDS = ("releaseDate", "viewableDate")


def get_params_to_query_store_data(cursor, step, include_dlc=False, *, sort_by=None):
    category_str = "" if include_dlc else 'category: "games/edition/base", '
    if sort_by is not None and sort_by not in STORE_DATE_FIELDS:
        raise ValueError(f"Unsupported store date field: {sort_by}")
    sort_str = "" if sort_by is None else f'sortBy: "{sort_by}", sortDir: "DESC", '

    query_str = "{Catalog {searchStore"
    query_str += f'({category_str}{sort_str}start: {cursor}, count: {step}) '
    query_str += "{"
    query_str += 'paging {total} elements {offerMappings {pageSlug} catalogNs {mappings(pageType: "productHome") {pageSlug}} productSlug urlSlug releaseDate viewableDate}'
    query_str += "}}}"

    params = {"query": query_str}

    return params


def to_store_data(cursor, step, scraper: cloudscraper.CloudScraper | None = None, *, include_dlc=False, sort_by=None, verbose=True):
    if scraper is None:
        scraper = cloudscraper.create_scraper()

    params = get_params_to_query_store_data(cursor, step, include_dlc, sort_by=sort_by)
    data = send_post_request_to_api(params, scraper=scraper, verbose=verbose)
    try:
        store_data = data["data"]["Catalog"]["searchStore"]
    except (TypeError, KeyError):
        store_data = None
    return store_data
