"""Wikipedia daily pageviews via the REST API."""
from __future__ import annotations

from urllib.parse import quote

import pandas as pd
import requests


def wiki_pageviews(article, start, end):
    """Daily pageviews for a single article. Returns a pd.Series indexed by date."""
    s = pd.Timestamp(start).strftime("%Y%m%d")
    e = pd.Timestamp(end).strftime("%Y%m%d")
    url = (
        "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/"
        f"en.wikipedia.org/all-access/user/{quote(article, safe='')}/daily/{s}/{e}"
    )
    r = requests.get(
        url,
        headers={"User-Agent": "tnf-measurement/0.3"},
        timeout=30,
    )
    if r.status_code != 200:
        print(f"  wiki {article}: {r.status_code}")
        return None
    items = r.json().get("items", [])
    if not items:
        return None
    d = pd.DataFrame(items)
    d["date"] = pd.to_datetime(d["timestamp"].str[:8], format="%Y%m%d")
    return d.set_index("date")["views"].rename(article)
