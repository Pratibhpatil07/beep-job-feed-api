City aliases failed on mixed case; normalized whitespace and case before lookup.
Experience parsing selected the last number; changed it to use the numeric minimum.
Duplicate keys used raw text; normalized company/title whitespace and case, and canonicalized cities.
Retained the first duplicate record; URLs remain outside the identity key.
Added independently testable search with city/title/fresher filters and stable newest-first ordering.
Added FastAPI GET /jobs, Swagger UI, project-relative data loading and dependency/run instructions.
Dataset: 325 raw records; raw eligible 160 -> 224; unique records 266 -> 231; final feed 132 -> 164.
Preserved dedupe-before-filter behavior; 28 duplicate groups have conflicting eligibility.
Pinned dependencies, switched tests to HTTPX2 from Starlette's deprecated HTTPX fallback, and documented input limits; URL parsing and filter reordering were not adopted.
Original tests/dataset unchanged; 33 tests pass with warnings as errors; clean installation verified; frontend outside backend scope.
