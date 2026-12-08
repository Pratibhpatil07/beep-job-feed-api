from copy import deepcopy

import pytest

from jobfeed.feed import search


@pytest.fixture
def jobs():
    return [
        dict(id="a", company="Acme", title="Data Analyst", city="Pune",
             experience="0-2 yrs", posted_on="2026-11-01", url="https://x/a"),
        dict(id="b", company="Beta", title="Senior Analyst", city="Bangalore",
             experience="5+ years", posted_on="2026-11-03", url="https://x/b"),
        dict(id="c", company="Gamma", title="Backend Engineer", city="Bengaluru",
             experience="1-3 years", posted_on="2026-11-02", url="https://x/c"),
        dict(id="d", company="Delta", title="Business Analyst", city="PUNE",
             experience="Fresher", posted_on="2026-11-02", url="https://x/d"),
    ]


def ids(results):
    return [job["id"] for job in results]


def test_default_freshers_and_newest_first(jobs):
    assert ids(search(jobs)) == ["c", "d", "a"]


def test_city_filter(jobs):
    assert ids(search(jobs, city=" pUnE ")) == ["d", "a"]


@pytest.mark.parametrize("city", ["Bangalore", " BENGALURU ", "bangalore"])
def test_city_alias(city, jobs):
    result = search(jobs, city=city, fresher_only=False)
    assert ids(result) == ["b", "c"]
    assert {job["city"] for job in result} == {"Bengaluru"}


def test_partial_title_and_combined_filters(jobs):
    assert ids(search(jobs, role_contains="aNaL")) == ["d", "a"]
    assert ids(search(jobs, city="pune", role_contains=" DATA   ana ")) == ["a"]
    assert search(jobs, role_contains=".*") == []  # Literal, not regex.


def test_empty_and_no_matches(jobs):
    assert search([]) == []
    assert search(jobs, city="Unknown") == []
    assert search(jobs, role_contains="Doctor") == []
    assert search(jobs, city="Bengaluru", role_contains="data") == []


def test_disable_fresher_filter(jobs):
    assert ids(search(jobs, fresher_only=False)) == ["b", "c", "d", "a"]


def test_duplicates_keep_first_before_filtering(jobs):
    duplicate = dict(jobs[0], id="duplicate", company=" ACME ",
                     title="DATA  ANALYST", city=" pune ",
                     posted_on="2026-11-30", url="https://x/a?utm_source=feed")
    assert ids(search([*jobs, duplicate])) == ["c", "d", "a"]
    experienced_first = dict(jobs[0], experience="5+ years")
    assert search([experienced_first, jobs[0]]) == []


def test_blank_filters_and_equal_date_order(jobs):
    assert ids(search(jobs, city="  ", role_contains="\t")) == ["c", "d", "a"]


def test_repeated_search_does_not_mutate(jobs):
    before = deepcopy(jobs)
    first = search(jobs)
    assert first == search(iter(jobs))
    assert jobs == before
    first[0]["title"] = "Changed"
    assert jobs == before
    assert ids(search(jobs)) == ["c", "d", "a"]
