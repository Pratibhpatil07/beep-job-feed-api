# Beep Job Feed API

[![Tests](https://github.com/Pratibhpatil07/beep-job-feed-api/actions/workflows/tests.yml/badge.svg)](https://github.com/Pratibhpatil07/beep-job-feed-api/actions/workflows/tests.yml)

A read-only FastAPI service for searching 325 fictional job posts, with city,
title and fresher eligibility filters. No database is required.

## Live deployment

- [Swagger UI](https://beep-job-feed-api-ajjb.onrender.com/docs)
- [Live API](https://beep-job-feed-api-ajjb.onrender.com/jobs)
- [Search example: Pune analyst jobs](https://beep-job-feed-api-ajjb.onrender.com/jobs?city=Pune&q=analyst)

The Render free-tier service can have cold-start delays after inactivity; allow
the first request time to complete. The supplied jobs are fictional, not live
vacancies. Title search uses case-insensitive substring matching with whitespace
normalization, not semantic search.

## Run locally

From the repository root, create and activate a virtual environment (tested with Python 3.13.12):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest -q -p no:cacheprovider -W error
python -m uvicorn jobfeed.api:app --reload
```

For runtime dependencies alone, install `requirements.txt`. Development requirements
add pytest and HTTPX2 for FastAPI TestClient tests. Direct dependencies are pinned;
`constraints.txt` pins the tested transitive versions and is automatically applied
through `requirements.txt`. On macOS/Linux, activate with
`source .venv/bin/activate` instead of the PowerShell activation command.

Open Swagger UI at http://127.0.0.1:8000/docs or the schema at
http://127.0.0.1:8000/openapi.json. The server binds to localhost by default.
The API resolves `data/jobs.json` from its module location, independent of the
working directory; run the commands above from the project so Python can import it.

## Project structure

```text
job-feed-starter/
  .github/workflows/tests.yml  # Ubuntu CI: install, pip check, tests
  data/jobs.json               # Original fictional dataset
  jobfeed/
    __init__.py
    feed.py                   # Cleaning, eligibility, deduplication, search
    api.py                    # FastAPI GET /jobs and Swagger UI
  tests/                      # Original tests and added regression/API tests
  requirements.txt            # Runtime dependencies; includes constraints
  requirements-dev.txt        # Runtime plus test dependencies
  constraints.txt             # Tested dependency version pins
  ISSUE.md                    # Assessment requirements
  NOTES.md                    # Change notes (maximum 10 lines)
  README.md
```

## API contract

`GET /jobs` returns HTTP 200 with a JSON array of jobs, sorted by `posted_on`
descending. Every object contains string fields `id`, `title`, `company`, `city`,
`experience`, `posted_on`, and `url`. City names are canonicalized.

| Query parameter | Default | Meaning |
| --- | --- | --- |
| `city` | omitted | Exact city match after alias and whitespace normalization; ignores case |
| `q` | omitted | Literal partial title match; ignores case and normalizes whitespace |
| `fresher_only` | `true` | Accepts minimum experience of 0 or 1 years; use `false` to include all experience levels |

Filters combine with AND. Omitted, empty and whitespace-only string filters are
ignored. No matches return `[]`. Invalid boolean values return HTTP 422 with
FastAPI's validation detail. Aliases include Bangalore/Bengaluru, Gurgaon/Gurugram,
Delhi/New Delhi, and Navi Mumbai/Mumbai.

```powershell
curl.exe "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
curl.exe "http://127.0.0.1:8000/jobs?city=Bangalore&q=analyst&fresher_only=false"
curl.exe "http://127.0.0.1:8000/jobs?q=nonexistent-title"
```

The first request returns this complete response for the supplied dataset:

```json
[
  {
    "id": "J156",
    "title": "Data Analyst",
    "company": "Acme Labs",
    "city": "Pune",
    "experience": "0-2 yrs",
    "posted_on": "2026-11-13",
    "url": "https://jobs.example.com/156"
  }
]
```

The second returns two jobs with city `Bengaluru`; the third returns `[]`.
Unfiltered default search returns 164 jobs; disabling fresher filtering returns
231 unique jobs from 325 raw records (224 raw records are fresher-eligible).

## Implementation and trade-offs

`jobfeed/feed.py` contains independently callable business logic:
`search(jobs, city=None, role_contains=None, fresher_only=True)`.
It deduplicates, applies eligibility and search filters, copies matching records
with normalized cities, then sorts them. `jobfeed/api.py` only loads the data,
maps `q` to `role_contains`, and declares the response schema for validation/docs.
The JSON file is read on every request; no cache or shared mutable dataset exists.

The existing identity rule is normalized company + title + canonical city. It
ignores URL differences, including tracking parameters. The first record wins
before filtering or sorting, even if a later duplicate has a newer date or
different experience. There are 28 duplicate groups with conflicting eligibility;
filtering before deduplication would instead yield 176 fresher jobs. Separate
vacancies sharing that identity also collapse. Equal dates retain input order.

`posted_on` values are assumed to be valid zero-padded ISO `YYYY-MM-DD` date
strings, as in the supplied dataset. Date values are not independently validated;
sorting compares these strings. Search assumes the existing string-valued record
schema. Missing required fields, unreadable files and invalid JSON can cause
server errors; malformed values are not uniformly rejected.
Returned dictionaries are shallow copies, sufficient for the flat string schema.
Experience parsing supports the integer-year vocabulary present in the supplied
dataset, including its fresher/internship keywords. Fractional years and
month-based experience formats are outside the supported input contract.

For n records and m matching unique records, time is O(n + m log m) and additional
space is O(n), treating field lengths as bounded. Each HTTP request also reads and
parses the O(n) JSON file. This suits the supplied 325-record dataset; pagination,
indexes and persistent storage are not implemented.

## Verification

- 33 automated tests passed locally (3 original, 30 added) with warnings treated
  as errors. Coverage includes filters, aliases, duplicate policy, ordering, empty
  results, non-mutation, validation, docs and working-directory independence.
- `python -m pip check` found no dependency conflicts. An offline installation
  dry run confirmed the installed development requirements were satisfied.
- Recorded GitHub Actions result: passed on Ubuntu in 16 seconds. The workflow
  installs dependencies, runs `pip check`, and runs tests.
- Recorded deployment verification: local and deployed APIs returned HTTP 200
  and the same Pune Data Analyst record (`J156`) for `/jobs?city=Pune&q=analyst`.
  This is a historical result; a later connection attempt was unsuccessful.
- Local empty-result verification returned HTTP 200 with `[]`. A previous
  Uvicorn smoke test returned HTTP 200 for the Pune analyst query and `/docs`.

The pinned dependencies were also tested in a clean Windows/Python 3.13.12
environment. Tests use HTTPX2 instead of Starlette's deprecated HTTPX fallback.
Original tests and dataset are unchanged.
