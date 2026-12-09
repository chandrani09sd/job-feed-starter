# job-feed-starter

**Live Demo:** https://job-feed-starter-cyan.vercel.app/  
**Live API:** https://job-feed-starter-cyan.vercel.app/jobs?city=Pune&q=analyst

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, exposed via FastAPI (`app.py`) and `index.html`.

Run tests: `pip install -r requirements.txt && pytest -q`  
Run locally: `uvicorn app:app --reload`
- Demo UI: `http://127.0.0.1:8000/`
- JSON API: `http://127.0.0.1:8000/jobs?city=Pune&q=analyst` (supports `city`, `q`, and `fresher_only=true|false`, sorted newest first)
