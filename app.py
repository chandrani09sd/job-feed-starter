"""Lightweight FastAPI app exposing the job feed API and demo UI."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "jobs.json"
INDEX_PATH = BASE_DIR / "index.html"

JOBS = load(str(DATA_PATH))

app = FastAPI(title="Fresher Job Feed")


@app.get("/")
def index():
    return FileResponse(INDEX_PATH)


@app.get("/jobs")
def get_jobs(
    city: Optional[str] = None,
    q: Optional[str] = None,
    fresher_only: bool = True,
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
