"""Tiny job feed for freshers. Read data/jobs.json, normalize, deduplicate, and filter."""
import json
import re
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "delhi": "New Delhi",
    "new delhi": "New Delhi",
    "pune": "Pune",
    "mumbai": "Mumbai",
    "navi mumbai": "Navi Mumbai",
    "hyderabad": "Hyderabad",
    "remote": "Remote",
}

TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_url(raw_url):
    parsed = urlparse((raw_url or "").strip())
    clean_query = [
        (k, v)
        for k, v in parse_qsl(parsed.query, keep_blank_values=True)
        if k.lower() not in TRACKING_PARAMS
    ]
    return urlunparse(
        parsed._replace(query=urlencode(clean_query), fragment="")
    )


def normalize_title(title):
    return " ".join((title or "").strip().split()).title()


def normalize_city(city):
    cleaned = " ".join((city or "").strip().lower().split())
    if not cleaned:
        return ""
    return CITY_ALIASES.get(cleaned, cleaned.title())


def normalize_job(job):
    return {
        **job,
        "title": normalize_title(job.get("title", "")),
        "company": " ".join((job.get("company") or "").strip().split()),
        "city": normalize_city(job.get("city", "")),
        "experience": " ".join((job.get("experience") or "").strip().split()),
        "posted_on": (job.get("posted_on") or "").strip(),
        "url": normalize_url(job.get("url", "")),
    }


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove duplicate posts using canonical URL and normalized job fields."""
    seen_urls = set()
    seen_keys = set()
    out = []

    for j in jobs:
        url = j.get("url", "")
        key = (
            j.get("company", "").lower(),
            j.get("title", "").lower(),
            j.get("city", "").lower(),
            j.get("experience", "").lower(),
            j.get("posted_on", ""),
        )
        if (url and url in seen_urls) or key in seen_keys:
            continue

        if url:
            seen_urls.add(url)
        seen_keys.add(key)
        out.append(j)

    return out


def fresher_feed(jobs):
    normalized = [normalize_job(j) for j in jobs]
    unique = dedupe(normalized)
    return [j for j in unique if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    items = dedupe([normalize_job(j) for j in jobs])

    if fresher_only:
        items = [j for j in items if is_fresher(j)]

    if city and city.strip():
        target_city = normalize_city(city).lower()
        items = [j for j in items if j.get("city", "").lower() == target_city]

    if role_contains and role_contains.strip():
        needle = role_contains.strip().lower()
        items = [j for j in items if needle in j.get("title", "").lower()]

    return sorted(items, key=lambda j: j.get("posted_on", ""), reverse=True)