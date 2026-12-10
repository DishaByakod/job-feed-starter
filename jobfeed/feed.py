"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PREFIXES = ("utm_",)
TRACKING_PARAMS = {"ref", "source", "fbclid", "gclid"}
DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=DEFAULT_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def canonical_url(url):
    """Lower-case scheme/host, drop tracking params, fragment and trailing slash."""
    p = urlsplit((url or "").strip())
    query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True)
             if not k.lower().startswith(TRACKING_PREFIXES) and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(query), ""))

def _key(job):
    fold = lambda s: " ".join(str(s).split()).casefold()
    return (fold(job["company"]), fold(job["title"]), normalize_city(job["city"]).casefold(),
            canonical_url(job.get("url", "")))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring
    case, city aliases and tracking params. Keeps the first copy."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

def fresher_feed(jobs):
    # Filter first, then dedupe, so a senior copy can never shadow a fresher post.
    return _clean([j for j in jobs if is_fresher(j)])

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned posts matching city (alias/case-insensitive) and a title substring, newest first."""
    out = fresher_feed(jobs) if fresher_only else _clean(jobs)
    if city and city.strip():
        want = normalize_city(city)
        out = [j for j in out if j["city"] == want]
    if role_contains and role_contains.strip():
        q = " ".join(role_contains.split()).casefold()
        out = [j for j in out if q in j["title"].casefold()]
    return sorted(out, key=lambda j: (j.get("posted_on") or "", j.get("id") or ""), reverse=True)
