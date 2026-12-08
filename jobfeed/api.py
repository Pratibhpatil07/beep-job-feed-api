"""Read-only HTTP adapter for the job feed."""
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
app = FastAPI(title="Beep Job Feed", description="Search fictional job posts.")


class Job(BaseModel):
    """A job returned by the feed."""

    id: str
    title: str
    company: str
    city: str
    experience: str
    posted_on: str
    url: str


@app.get("/jobs", response_model=list[Job])
def get_jobs(
    city: str | None = None,
    q: str | None = None,
    fresher_only: bool = True,
) -> list[dict[str, str]]:
    """Return unique jobs newest first; q matches part of the job title.

    City aliases and searches ignore case. Blank filters are ignored.
    Set fresher_only=false to include experienced roles.
    """
    return search(load(DATA_PATH), city=city, role_contains=q, fresher_only=fresher_only)
