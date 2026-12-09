"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    if not city:
        return ""
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def _canonical_url(url):
    if not url:
        return ""
    parts = urlsplit(url.strip())
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), "", ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + canonical URL)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            (j.get("company") or "").strip().lower(),
            (j.get("title") or "").strip().lower(),
            normalize_city(j.get("city")).lower(),
            _canonical_url(j.get("url")),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    fresher_jobs = [j for j in jobs if is_fresher(j)]
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(fresher_jobs)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter, dedupe, normalize cities, and sort jobs newest first."""
    candidates = [j for j in jobs if is_fresher(j)] if fresher_only else jobs
    results = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(candidates)]
    if city and city.strip():
        target_city = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == target_city]
    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        results = [j for j in results if needle in (j.get("title") or "").lower()]
    results.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return results
