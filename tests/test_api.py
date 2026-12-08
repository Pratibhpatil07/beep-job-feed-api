from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from jobfeed import api
from jobfeed.feed import is_fresher, load


@pytest.fixture
def client():
    with TestClient(api.app) as test_client:
        yield test_client


def test_default_response(client):
    response = client.get("/jobs")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/json"
    jobs = response.json()
    assert len(jobs) == 164
    assert all(is_fresher(job) for job in jobs)
    assert all(set(job) == {"id", "title", "company", "city", "experience", "posted_on", "url"}
               for job in jobs)
    dates = [job["posted_on"] for job in jobs]
    assert dates == sorted(dates, reverse=True)


def test_combined_query(client):
    response = client.get("/jobs", params={"city": "pUnE", "q": "aNaLySt"})
    assert response.status_code == 200
    assert response.json()
    assert all(job["city"] == "Pune" and "analyst" in job["title"].casefold()
               for job in response.json())


def test_alias_and_boolean_query(client):
    a = client.get("/jobs", params={"city": "BANGALORE", "fresher_only": "false"})
    b = client.get("/jobs", params={"city": "Bengaluru", "fresher_only": "false"})
    assert a.status_code == b.status_code == 200
    assert a.json() == b.json()
    assert any(not is_fresher(job) for job in a.json())
    assert len(client.get("/jobs?fresher_only=false").json()) == 231


def test_no_matches_and_invalid_boolean(client):
    response = client.get("/jobs?q=nonexistent-title")
    assert response.status_code == 200 and response.json() == []
    assert client.get("/jobs?fresher_only=invalid").status_code == 422


def test_docs_and_schema(client):
    assert client.get("/docs").status_code == 200
    schema = client.get("/openapi.json").json()
    assert "/jobs" in schema["paths"]
    assert schema["components"]["schemas"]["Job"]["required"]


def test_project_relative_path(client, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert client.get("/jobs").status_code == 200


def test_repeated_requests_preserve_loaded_data(client, monkeypatch):
    jobs = load(api.DATA_PATH)
    before = deepcopy(jobs)
    monkeypatch.setattr(api, "load", lambda path: jobs)
    first = client.get("/jobs").json()
    client.get("/jobs?city=Pune&q=analyst&fresher_only=false")
    assert client.get("/jobs").json() == first
    assert jobs == before


def test_empty_dataset(client, monkeypatch):
    monkeypatch.setattr(api, "load", lambda path: [])
    response = client.get("/jobs")
    assert response.status_code == 200 and response.json() == []
