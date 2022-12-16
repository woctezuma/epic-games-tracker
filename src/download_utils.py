import copy
from datetime import datetime, timedelta

import cloudscraper

from src.achievement_support_utils import supports_achievements
from src.page_mapping_utils import get_sandbox_id, get_updated_date
from src.query_achievement_support import to_achievement_support
from src.query_page_mapping import to_page_mapping
from src.query_store_data import to_store_data
from src.store_data_utils import (
    get_page_slug,
    get_page_slugs,
    get_total_num_store_elements,
    is_a_relevant_page_slug,
)
from src.time_utils import get_current_date

MAX_STEP_SIZE = 40
DEFAULT_MAX_AGE_IN_DAYS = 14
MAX_NUM_PAGES = 250  # safety bound when scanning the catalog sorted by release date


def download_page_slugs(include_dlc=False, *, sort_by_release_date=False, max_age_days=DEFAULT_MAX_AGE_IN_DAYS):
    scraper = cloudscraper.create_scraper()

    if sort_by_release_date:
        return download_recent_page_slugs(
            scraper=scraper,
            include_dlc=include_dlc,
            max_age_days=max_age_days,
        )

    dummy_store_data = to_store_data(cursor=0, step=1, scraper=scraper, include_dlc=include_dlc)
    if dummy_store_data is None:
        print('Warning: the store catalog could not be fetched (e.g. HTTP 403). Skipping the page slug download.')
        return []
    num_elements = get_total_num_store_elements(dummy_store_data)

    page_slugs = []

    for cursor in range(0, num_elements, MAX_STEP_SIZE):
        print(f'Cursor = {cursor}')
        store_data = to_store_data(
            cursor=cursor,
            step=MAX_STEP_SIZE,
            scraper=scraper,
            include_dlc=include_dlc,
        )
        if store_data is None:
            print(f'Warning: no store data for cursor = {cursor}. Skipping this page.')
            continue
        page_slugs += get_page_slugs(store_data)

    return page_slugs


def parse_release_date(date_as_str):
    return datetime.fromisoformat(date_as_str)


def download_recent_page_slugs(*, scraper, include_dlc=False, max_age_days=DEFAULT_MAX_AGE_IN_DAYS):
    now = get_current_date()
    cutoff_date = now - timedelta(days=max_age_days)

    page_slugs = []

    # The catalog is sorted by release date, descending: not-yet-released
    # ("coming soon") pages come first, then recently released ones. Both are
    # new store pages worth tracking, so we collect everything until we reach
    # a game released more than max_age_days ago.
    for cursor in range(0, MAX_NUM_PAGES * MAX_STEP_SIZE, MAX_STEP_SIZE):
        store_data = to_store_data(
            cursor=cursor,
            step=MAX_STEP_SIZE,
            scraper=scraper,
            include_dlc=include_dlc,
            sort_by_release_date=True,
        )
        if store_data is None:
            print(f'Warning: no store data for cursor = {cursor}. Stopping the scan.')
            break

        elements = store_data.get('elements') or []
        if len(elements) == 0:
            break

        stop = False
        for store_element in elements:
            release_date_as_str = store_element.get('releaseDate')
            if release_date_as_str is not None:
                release_date = parse_release_date(release_date_as_str)
                if release_date < cutoff_date:
                    stop = True
                    break
            page_slug = get_page_slug(store_element)
            if is_a_relevant_page_slug(page_slug):
                page_slugs.append(page_slug)

        if stop:
            break

    return page_slugs


def download_page_mappings(page_slugs, known_page_mappings=None):
    if known_page_mappings is None:
        known_page_mappings = {}

    scraper = cloudscraper.create_scraper()

    page_mappings = copy.deepcopy(known_page_mappings)
    num_slugs = len(page_slugs)

    for i, slug in enumerate(sorted(page_slugs), start=1):
        print(f'[{i}/{num_slugs}] {slug}')

        if slug not in page_mappings:
            mapping_data = to_page_mapping(slug, scraper=scraper)
            if mapping_data is not None:
                page_mappings[slug] = get_sandbox_id(mapping_data)

    return page_mappings


def download_updated_dates(page_slugs, known_updated_dates=None):
    if known_updated_dates is None:
        known_updated_dates = dict()

    updated_dates = known_updated_dates
    num_slugs = len(page_slugs)

    for i, slug in enumerate(sorted(page_slugs), start=1):
        print(f'[{i}/{num_slugs}] {slug}')

        if slug not in updated_dates:
            mapping_data = to_page_mapping(slug)
            if mapping_data is not None:
                updated_dates[slug] = get_updated_date(mapping_data)

    return updated_dates


def download_achievement_support_to_filter_page_mappings(
    page_mappings,
    known_support=None,
):
    if known_support is None:
        known_support = {}

    support = copy.deepcopy(known_support)
    num_slugs = len(page_mappings)

    achievement_support_dict = {}

    for i, slug in enumerate(sorted(page_mappings, key=lambda x: (len(x), x)), start=1):
        print(f'[{i}/{num_slugs}] {slug}')

        if slug not in support:
            sandbox_id = page_mappings[slug]

            if sandbox_id not in achievement_support_dict:
                achievement_support_dict[sandbox_id] = to_achievement_support(sandbox_id)

            achievement_data = achievement_support_dict[sandbox_id]

            if supports_achievements(achievement_data):
                support[slug] = sandbox_id

    return support
