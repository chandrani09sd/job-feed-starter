# job-feed-starter

A lightweight Python fresher job feed and FastAPI service that cleans, deduplicates, normalizes, and searches `data/jobs.json` (325 fictional posts).

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## Run the API & Demo UI

```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```

- Demo UI: `http://127.0.0.1:8000/`
- JSON API: `http://127.0.0.1:8000/jobs?city=Pune&q=analyst` (supports `city`, `q`, and `fresher_only=true|false`, sorted newest first)
