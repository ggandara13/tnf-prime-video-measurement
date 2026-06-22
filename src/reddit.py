"""Reddit data collection via Arctic Shift (primary) and PullPush (fallback).

No Reddit API credentials required. Functions are pulled from notebook 01 so they
can be imported into notebooks 02 (enrichment) and 04 (characterization).
"""
from __future__ import annotations

import pickle
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
import pytz

ARCTIC_BASE   = "https://arctic-shift.photon-reddit.com/api"
PULLPUSH_BASE = "https://api.pullpush.io/reddit/search/submission"
UA = {"User-Agent": "tnf-measurement/0.3 (research)"}

CORE_SUBS = ["nfl", "PrimeVideo", "cordcutters", "fantasyfootball", "Amazon"]

TEAM_SUBS = {
    "DAL": "cowboys",          "PHI": "eagles",
    "WSH": "Commanders",       "GB":  "GreenBayPackers",
    "MIA": "miamidolphins",    "BUF": "buffalobills",
    "SEA": "Seahawks",         "ARI": "AZCardinals",
    "SF":  "49ers",            "LAR": "LosAngelesRams",
    "NYG": "NYGiants",         "PIT": "steelers",
    "CIN": "bengals",          "MIN": "minnesotavikings",
    "LAC": "Chargers",         "BAL": "ravens",
    "LV":  "raiders",          "DEN": "DenverBroncos",
    "NYJ": "nyjets",           "NE":  "Patriots",
    "HOU": "Texans",           "DET": "detroitlions",
    "ATL": "falcons",          "TB":  "buccaneers",
    "KC":  "KansasCityChiefs", "CLE": "Browns",
    "IND": "Colts",            "NO":  "Saints",
    "CHI": "CHIBears",         "CAR": "panthers",
    "TEN": "Tennesseetitans",  "JAX": "Jaguars",
}


def arctic_search(subreddit, after_utc, before_utc,
                  page_size=100, max_pages=50, sleep_s=0.5):
    """Paginate Arctic Shift /posts/search by (sub, window). No keyword filter."""
    out, cursor = [], after_utc
    with httpx.Client(timeout=30.0, headers=UA) as s:
        for _ in range(max_pages):
            params = {
                "subreddit":  subreddit,
                "after":      cursor,
                "before":     before_utc,
                "limit":      page_size,
                "sort":       "asc",
                "sort_type":  "created_utc",
            }
            try:
                r = s.get(f"{ARCTIC_BASE}/posts/search", params=params)
                r.raise_for_status()
            except httpx.HTTPError as e:
                print(f"    arctic {subreddit}: {e}")
                break
            batch = r.json().get("data", [])
            if not batch:
                break
            out.extend(batch)
            new_cursor = batch[-1].get("created_utc", cursor) + 1
            if new_cursor <= cursor or len(batch) < page_size:
                break
            cursor = new_cursor
            time.sleep(sleep_s)
    return out


def pullpush_search(subreddit, after_utc, before_utc, size=100, sleep_s=1.0):
    """Per-sub fallback when Arctic Shift returns empty."""
    params = {
        "subreddit": subreddit,
        "after":     after_utc,
        "before":    before_utc,
        "size":      size,
        "sort":      "asc",
        "sort_type": "created_utc",
    }
    try:
        r = httpx.get(PULLPUSH_BASE, params=params, timeout=30.0, headers=UA)
        r.raise_for_status()
        data = r.json().get("data", [])
    except httpx.HTTPError as e:
        print(f"    pullpush {subreddit}: {e}")
        data = []
    time.sleep(sleep_s)
    return data


def normalize(posts, game_id, game_dt_utc, source):
    rows = []
    for p in posts:
        rows.append({
            "game_id":           game_id,
            "game_datetime_utc": game_dt_utc,
            "source":            source,
            "id":                p.get("id"),
            "subreddit":         p.get("subreddit"),
            "title":             p.get("title")    or "",
            "selftext":          p.get("selftext") or "",
            "score":             p.get("score"),
            "num_comments":      p.get("num_comments"),
            "created_utc":       p.get("created_utc"),
            "permalink":         p.get("permalink"),
            "author":            p.get("author"),
        })
    return rows


def collect_game(game_id, game_dt_utc, away, home,
                 pre_hours=72, post_hours=48, verbose=True):
    """Arctic primary, PullPush per-sub fallback. +/-5-day window."""
    after_utc  = int((game_dt_utc - timedelta(hours=pre_hours)).timestamp())
    before_utc = int((game_dt_utc + timedelta(hours=post_hours)).timestamp())

    team_subs = [s for s in (TEAM_SUBS.get(away), TEAM_SUBS.get(home)) if s]
    target_subs = CORE_SUBS + team_subs

    rows = []
    for sub in target_subs:
        posts = arctic_search(sub, after_utc, before_utc)
        n_arctic = len(posts)
        if posts:
            rows.extend(normalize(posts, game_id, game_dt_utc, "arctic_shift"))

        n_pullpush = 0
        if not posts:
            fb = pullpush_search(sub, after_utc, before_utc)
            n_pullpush = len(fb)
            if fb:
                rows.extend(normalize(fb, game_id, game_dt_utc, "pullpush"))

        if verbose:
            print(f"    {sub:24s}  arctic={n_arctic:4d}  pullpush={n_pullpush:4d}")
    return rows


def tnf_kickoff_utc(d):
    """8:15 PM US/Eastern on game date, in UTC. Handles EDT/EST."""
    eastern = pytz.timezone("US/Eastern")
    local = eastern.localize(datetime(d.year, d.month, d.day, 20, 15))
    return local.astimezone(timezone.utc)


def collect_with_cache(game_row, cache_dir):
    """Resumable wrapper. Returns (rows, was_cached)."""
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(exist_ok=True)
    cache_file = cache_dir / f"{game_row['game_id']}.pkl"
    if cache_file.exists():
        with open(cache_file, "rb") as f:
            return pickle.load(f), True
    rows = collect_game(
        game_row["game_id"],
        game_row["datetime_utc"],
        game_row["away"],
        game_row["home"],
    )
    with open(cache_file, "wb") as f:
        pickle.dump(rows, f)
    return rows, False
