"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from collections.abc import Iterable

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Keep the first post per normalized company + title + canonical city."""
    seen, out = set(), []
    for j in jobs:
        k = (
            " ".join(j["company"].split()).casefold(),
            " ".join(j["title"].split()).casefold(),
            normalize_city(j["city"]).casefold(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(
    jobs: Iterable[dict[str, str]],
    city: str | None = None,
    role_contains: str | None = None,
    fresher_only: bool = True,
) -> list[dict[str, str]]:
    """Search first-wins unique jobs; return copies sorted by ISO date descending.

    Blank filters are ignored. City matching is exact after alias normalization;
    title matching is a literal substring with normalized whitespace and case.
    Equal dates retain input order. Required fields follow data/jobs.json.
    """
    city_key = normalize_city(city).casefold() if city else ""
    role_key = " ".join(role_contains.split()).casefold() if role_contains else ""
    results = []
    for job in dedupe(jobs):
        canonical_city = normalize_city(job["city"])
        if fresher_only and not is_fresher(job):
            continue
        if city_key and canonical_city.casefold() != city_key:
            continue
        if role_key and role_key not in " ".join(job["title"].split()).casefold():
            continue
        results.append(dict(job, city=canonical_city))
    return sorted(results, key=lambda job: job["posted_on"], reverse=True)
