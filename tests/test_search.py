from jobfeed.feed import load, search, fresher_feed, dedupe, is_fresher, normalize_city

JOBS = load()

def test_search_city_alias_and_query():
    res = search(JOBS, city="bangalore", role_contains="FRONTEND")
    assert res and all(j["city"] == "Bengaluru" and "frontend" in j["title"].lower() for j in res)
    assert all(is_fresher(j) for j in res)

def test_search_sorted_newest_first():
    dates = [j["posted_on"] for j in search(JOBS)]
    assert dates == sorted(dates, reverse=True)

def test_search_no_filters_equals_feed():
    assert len(search(JOBS)) == len(fresher_feed(JOBS))
    assert len(search(JOBS, fresher_only=False)) >= len(search(JOBS))

def test_dedupe_keeps_different_posts_with_same_title():
    a = {"company": "Acme", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme", "title": "Data Analyst", "city": "Pune", "url": "https://x/2"}
    assert len(dedupe([a, b])) == 2

def test_dedupe_city_alias():
    a = {"company": "Acme", "title": "Analyst", "city": "Bangalore", "url": "https://x/1"}
    b = {"company": "Acme", "title": "Analyst", "city": "bengaluru", "url": "https://x/1/?utm_medium=x"}
    assert len(dedupe([a, b])) == 1

def test_senior_copy_does_not_hide_fresher_post():
    senior = {"company": "A", "title": "T", "city": "Pune", "url": "https://x/1", "experience": "5+ years"}
    fresher = dict(senior, experience="Fresher")
    assert len(fresher_feed([senior, fresher])) == 1

def test_feed_has_no_duplicates():
    feed = fresher_feed(JOBS)
    assert len(dedupe(feed)) == len(feed)
    assert {normalize_city(j["city"]) for j in feed} == {j["city"] for j in feed}
