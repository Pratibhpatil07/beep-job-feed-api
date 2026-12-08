City aliases failed on mixed case; normalize whitespace and case before lookup.
Experience parsing selected the last number; select the numeric minimum instead.
Duplicate keys used raw text; normalize company/title whitespace and case, and canonicalize cities.
Keep the first original duplicate record; URLs remain outside the documented identity key.
Added independently testable search with city/title/fresher filters and stable newest-first ordering.
Added FastAPI GET /jobs, Swagger UI, project-relative data loading and dependency/run instructions.
Dataset: 325 raw records; raw eligible 160 -> 224; unique records 266 -> 231; final feed 132 -> 164.
Preserved dedupe-before-filter behavior; 28 duplicate groups have conflicting eligibility.
Pinned tested dependencies, replaced deprecated HTTPX with HTTPX2, clarified input contract; no URL parsing or filter reordering.
Original tests/dataset unchanged; 33 tests pass with warnings as errors; clean installation verified; frontend deferred.
