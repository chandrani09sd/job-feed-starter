import pytest
from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import is_fresher, search

SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "bangalore",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://example.com/1",
    },
    {
        "id": "1-dup",
        "title": "DATA ANALYST",
        "company": "Acme Labs",
        "city": "Bengaluru",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://example.com/1?utm_source=feed",
    },
    {
        "id": "2",
        "title": "Junior Data Analyst",
        "company": "Kite Finance",
        "city": "PUNE",
        "experience": "1-3 years",
        "posted_on": "2026-11-25",
        "url": "https://example.com/2",
    },
    {
        "id": "3",
        "title": "Backend Engineer",
        "company": "Orbit Retail",
        "city": "Delhi",
        "experience": "5+ years",
        "posted_on": "2026-11-28",
        "url": "https://example.com/3",
    },
    {
        "id": "4",
        "title": "Backend Engineer",
        "company": "Orbit Retail",
        "city": "New Delhi",
        "experience": "Fresher",
        "posted_on": "2026-11-20",
        "url": "https://example.com/4",
    },
    {
        "id": "5",
        "title": "Frontend Developer",
        "company": "Quanta AI",
        "city": "Navi Mumbai",
        "experience": "Internship",
        "posted_on": "2026-11-15",
        "url": "https://example.com/5",
    },
]


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_search_city_alias_and_whitespace():
    results = search(SAMPLE_JOBS, city="  bangalore  ")
    assert len(results) == 1
    assert results[0]["id"] == "1"
    assert results[0]["city"] == "Bengaluru"

    delhi = search(SAMPLE_JOBS, city="delhi")
    assert len(delhi) == 1
    assert delhi[0]["id"] == "4"
    assert delhi[0]["city"] == "New Delhi"


def test_search_role_contains_case_and_whitespace():
    results = search(SAMPLE_JOBS, role_contains="  ANALYST ")
    assert [j["id"] for j in results] == ["2", "1"]


def test_search_fresher_only_flag():
    fresher = search(SAMPLE_JOBS, city="New Delhi", fresher_only=True)
    assert [j["id"] for j in fresher] == ["4"]

    all_jobs = search(SAMPLE_JOBS, city="New Delhi", fresher_only=False)
    assert [j["id"] for j in all_jobs] == ["3", "4"]


def test_search_empty_and_none_params_and_sort_order():
    default = search(SAMPLE_JOBS)
    blank = search(SAMPLE_JOBS, city="   ", role_contains="")
    none_params = search(SAMPLE_JOBS, city=None, role_contains=None)

    assert [j["id"] for j in default] == ["2", "4", "5", "1"]
    assert default == blank == none_params
    dates = [j["posted_on"] for j in default]
    assert dates == sorted(dates, reverse=True)


def test_api_jobs_filtered_and_sorted(client):
    res = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert res.status_code == 200
    jobs = res.json()
    assert len(jobs) > 0
    assert all(j["city"] == "Pune" for j in jobs)
    assert all("analyst" in j["title"].lower() for j in jobs)
    assert all(is_fresher(j) for j in jobs)
    dates = [j["posted_on"] for j in jobs]
    assert dates == sorted(dates, reverse=True)


def test_api_jobs_fresher_only_false(client):
    res_fresher = client.get("/jobs")
    res_all = client.get("/jobs", params={"fresher_only": "false"})
    assert res_fresher.status_code == 200
    assert res_all.status_code == 200
    assert len(res_all.json()) > len(res_fresher.json())
    assert len(res_all.json()) == 300


def test_api_jobs_empty_match(client):
    res = client.get("/jobs", params={"city": "Atlantis", "q": "astronaut"})
    assert res.status_code == 200
    assert res.json() == []


def test_api_root_returns_html(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "Fresher Job Feed" in res.text
