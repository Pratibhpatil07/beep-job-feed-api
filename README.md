# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
The original three bugs are fixed. The backend track in `ISSUE.md` provides a
read-only FastAPI search service; no database is required.

## Run locally

From `job-feed-starter`, create and activate a virtual environment (Python 3.13.12 tested):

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
through `requirements.txt`. Tested versions: FastAPI 0.165.2, Starlette 1.10.0,
Uvicorn 0.56.0, pytest 9.2.0 and HTTPX2 2.18.1. Existing environments that still
contain the old test transport can remove its unused packages with
`python -m pip uninstall httpx httpcore certifi`. A fresh environment installs only
the supported HTTPX2 transport. On macOS/Linux, activate with
`source .venv/bin/activate` instead of the PowerShell activation command.

Open Swagger UI at http://127.0.0.1:8000/docs or the schema at
http://127.0.0.1:8000/openapi.json. The server binds to localhost by default.
The API resolves `data/jobs.json` from its module location, independent of the
working directory; run the commands above from the project so Python can import it.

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
different experience. This intentionally preserves the original feed policy.
There are 28 groups with conflicting eligibility; filtering before deduplication
would instead yield 176 fresher jobs. Separate vacancies sharing that identity
also collapse under the original rule. Equal dates retain input order.

`posted_on` values are assumed to be valid zero-padded ISO `YYYY-MM-DD` date
strings, as in the supplied dataset. Date values are not independently validated;
sorting compares these strings. Search assumes the existing string-valued record
schema. Missing required fields, unreadable files and invalid JSON can cause
server errors; malformed values are not uniformly rejected.
Returned dictionaries are shallow copies, sufficient for the flat string schema.
Experience parsing supports the integer-year vocabulary present in the supplied
dataset, including its fresher/internship keywords. Fractional years and
month-based experience formats are outside the supported input contract.
Deduplication preserves the first record and occurs before eligibility filtering.

For n records and m matching unique records, time is O(n + m log m) and additional
space is O(n), treating field lengths as bounded. Each HTTP request also reads and
parses the O(n) JSON file. This suits the supplied 325-record dataset; pagination,
indexes and persistent storage are outside this assessment's scope.

## Verification

The original three tests passed before backend changes. After implementation,
all 33 tests passed (3 original, 30 new); `pip check` found no dependency conflicts.
Separate search and API tests cover filters, aliases, duplicate policy, ordering,
empty results, non-mutation, validation, docs and working-directory independence.
A real Uvicorn smoke test returned HTTP 200 for `/jobs?city=Pune&q=analyst` and
`/docs`. Original tests and dataset are unchanged.

The same pinned set was installed and tested in a separate clean virtual
environment on Windows/Python 3.13.12. HTTPX2 replaces Starlette's deprecated
HTTPX fallback; all tests pass with warnings treated as errors, without warning
suppression. No existing application dependencies were upgraded. The API itself
does not use an HTTP client.
