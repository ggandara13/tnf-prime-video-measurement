"""Google Trends helpers via pytrends."""
from __future__ import annotations

import time

import pandas as pd
from pytrends.request import TrendReq


def trends_window(terms, start, end, geo="US", retries=3, pause=12):
    """Pull Google Trends for a multi-term basket over a date window.

    A multi-term basket keeps the 0-100 scaling comparable across terms; do
    not mix a high-volume term (e.g. 'NFL') with low-volume ones or the
    low ones get crushed to zero.
    """
    pt = TrendReq(hl="en-US", tz=300)
    tf = f"{start} {end}"
    for k in range(retries):
        try:
            pt.build_payload(terms, timeframe=tf, geo=geo)
            df = pt.interest_over_time()
            if df is not None and not df.empty:
                return df.drop(columns=[c for c in ["isPartial"] if c in df.columns])
        except Exception as e:
            print(f"    retry {k+1}: {e}")
            time.sleep(pause)
    return None


def trends_by_region(term, start, end, geo="US", resolution="REGION"):
    """Geographic interest distribution for a single term."""
    pt = TrendReq(hl="en-US", tz=300)
    pt.build_payload([term], timeframe=f"{start} {end}", geo=geo)
    return pt.interest_by_region(resolution=resolution, inc_low_vol=True)
