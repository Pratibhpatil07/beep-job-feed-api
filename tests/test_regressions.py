"""Focused regressions for the original cleaning rules and duplicate policy."""
from copy import deepcopy

import pytest

from jobfeed.feed import dedupe, is_fresher, min_years, normalize_city, search


@pytest.mark.parametrize(
    "experience, expected",
    [
        ("2-10", 2),
        ("10-2", 2),
        ("  FRESHER  ", 0),
        ("\tINTERNSHIP\n", 0),
        ("Not specified", None),
        (" \t ", None),
    ],
)
def test_experience_numeric_minimum_and_keywords(experience, expected):
    assert min_years(experience) == expected
    assert is_fresher({"experience": experience}) is (
        expected is not None and expected <= 1
    )


@pytest.mark.parametrize(
    "alias, canonical",
    [
        (" \tGURGAON ", "Gurugram"),
        (" dElHi\n", "New Delhi"),
        (" NAVI\t  MUMBAI ", "Mumbai"),
    ],
)
def test_alias_families_match_in_both_directions(alias, canonical):
    assert normalize_city(alias) == canonical
    assert normalize_city(canonical) == canonical
    job = dict(id="first", company="Acme", title="Analyst", city=alias,
               experience="Fresher", posted_on="2026-11-01", url="https://x/1")
    normalized = dict(job, city=canonical)
    assert search([job], city=canonical) == [normalized]
    assert search([normalized], city=alias) == [normalized]


@pytest.mark.parametrize(
    "first_experience, second_experience, eligible",
    [("5+ years", "Fresher", False), ("Fresher", "5+ years", True)],
)
def test_conflicting_duplicates_retain_first_record(
    first_experience, second_experience, eligible
):
    first = dict(id="first", company="Acme  Labs", title="Data Analyst",
                 city=" Delhi ", experience=first_experience,
                 posted_on="2026-11-01", url="https://x/1")
    second = dict(first, id="second", company=" ACME LABS ",
                  title="DATA\tANALYST", city="NEW DELHI",
                  experience=second_experience, posted_on="2026-11-30",
                  url="https://x/1?utm_source=feed")
    jobs = [first, second]
    before = deepcopy(jobs)
    unique = dedupe(jobs)
    assert len(unique) == 1 and unique[0] is first
    normalized_first = dict(first, city="New Delhi")
    assert search(jobs, fresher_only=False) == [normalized_first]
    assert search(jobs) == ([normalized_first] if eligible else [])
    assert jobs == before
