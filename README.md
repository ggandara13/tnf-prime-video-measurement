# TNF × Prime Video — Measurement Framework

> Can we measure whether Thursday Night Football lifts public attention to Prime Video, with no broadcast tag to follow?

A proof of concept on **public data**: an event-study design applied to 60 TNF games (2022–2025) to detect untagged broadcast effects on consumer attention. Three independent signals — Google Trends, Wikipedia pageviews, and LLM-enriched Reddit conversation — triangulate the result.

**Headline finding (proxy data, not official reporting):**

| Signal | Effect |
|---|---|
| Google Trends — "Thursday Night Football" lift | **+15.6** per game (event detection) |
| Google Trends — "Prime Video" lift, day +1 | **+5.3** (vs +1.1 game-day) |
| Google × Wikipedia agreement | **r = 0.93** |
| CUPED variance reduction (pre-period) | **−63%** |

The day-after asymmetry is the core finding: Prime Video brand search peaks the day **after** each game with no anticipation rise — a signature consistent with reaction to the broadcast, not anticipation.

## What this measures (and what it doesn't)

**It measures:** incremental consumer attention around each game; lift with confidence intervals; agreement across two independent public signals.

**It does not:** estimate sign-ups, revenue, or watch-time; assign person-level attribution; replace MMM; make causal claims on subscriptions.

The framework is designed so the public proxies can be swapped for first-party signals (sign-ups, streaming starts) without changing the design — making it directly applicable to other untagged premium-sports buys (NBA, NASCAR).

## Repo structure

```
tnf-prime-video-measurement/
├── notebooks/
│   ├── 00_data_collection.ipynb     ESPN schedule, Google Trends, Wikipedia pageviews
│   ├── 01_reddit_scraping.ipynb     Reddit pull via Arctic Shift (no API key)
│   ├── 02_llm_enrichment.ipynb      Two-pass LLM labeling of Reddit posts
│   ├── 03_event_study_model.ipynb   Event study + CUPED
│   └── 04_characterization.ipynb    Reddit-based "what kind of attention" analysis
├── src/
│   ├── reddit.py                    Arctic Shift / PullPush helpers
│   ├── trends.py                    Google Trends helpers
│   ├── wiki.py                      Wikipedia pageviews helpers
│   └── measurement.py               Event study + CUPED
├── data/                            Raw + processed data (gitignored except schedule)
├── outputs/                         Figures, tables, model artifacts (gitignored)
├── docs/                            Method writeup
└── app/                             Streamlit dashboard (placeholder)
```

## How to reproduce

```bash
# 1. Clone
git clone https://github.com/ggandara13/tnf-prime-video-measurement.git
cd tnf-prime-video-measurement

# 2. Set up environment (Python 3.10+)
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Run notebooks in order
jupyter lab notebooks/

# 4. (Optional, for LLM enrichment) set Anthropic API key
export ANTHROPIC_API_KEY=...
```

Notebooks are designed to run top-to-bottom. The Reddit pull (`01`) is resumable — if it dies mid-run, re-execute the cell and it picks up from per-game pickle caches in `reddit_cache/`.

## Data sources

| Source | What | Why |
|---|---|---|
| ESPN scoreboard API | Game schedule | Authoritative kickoff times |
| Google Trends (`pytrends`) | Daily search interest, 3 terms | Curiosity signal |
| Wikipedia REST API | Daily pageviews, 3 articles | Independent active-information-seeking signal |
| Arctic Shift | Reddit submissions | Conversation signal, no API key required |

## Method, briefly

- **Event study** with relative-time indicators (days −3 to +3) per game
- **Game fixed effects**; standard errors clustered by game
- **CUPED variance reduction** using pre-period covariates (−63% variance, mean unchanged)
- **Thanksgiving sensitivity** check (lift stable when excluded)
- **Reddit characterization** via two-pass LLM labeling (post → AWARENESS / ACCESS / EXPERIENCE / NFL_ONLY)

Full method in [`docs/methodology.md`](docs/methodology.md).

## Caveats

- Public proxies — search and pageviews — stand in for attention, not for sign-ups or revenue.
- Google Trends interest is a 0–100 index per query basket, not a percentage.
- The TNF-search lift is partly mechanical (the search term *is* the event); the Prime Video day-after lift is the finding worth standing behind.
- Reddit population is not representative of the searching population; Reddit characterization is directional, not a decomposition of the search lift.

## Author

**Gerardo Gandara** — Senior Data Scientist. Proof of concept on public data; not official reporting.

## License

MIT — see [LICENSE](LICENSE).
