# TNF × Prime Video — Measurement Framework

> Can we measure whether Thursday Night Football lifts public attention to Prime Video, with no broadcast tag to follow?

A proof of concept on **public data**: an event-study design applied to 60 TNF games (2022–2025) to detect untagged broadcast effects on consumer attention. Three independent signals — Google Trends, Wikipedia pageviews, and LLM-enriched Reddit conversation — triangulate the result.

**Headline finding (proxy data, not official reporting):**

| Signal | Effect |
|---|---|
| Google Trends — "Thursday Night Football" lift | **+15.6** per game (event detection) |
| Google Trends — "Prime Video" lift, day +1 | **+5.3** (vs +1.1 game-day) |
| Google × Wikipedia agreement | **r = 0.93** |
| CUPED variance reduction (pre-period, TNF series) | **−63%** |

The day-after asymmetry is the core finding: Prime Video brand search peaks the day **after** each game with no anticipation rise — a signature consistent with reaction to the broadcast, not anticipation.

**Units note:** all headline numbers are Google Trends interest **index points (0–100), not percentages.**

## What this measures (and what it doesn't)

**It measures:** incremental consumer attention around each game; lift with confidence intervals; agreement across two independent public signals.

**It does not:** estimate sign-ups, revenue, or watch-time; assign person-level attribution; replace MMM; make causal claims on subscriptions.

The framework is designed so the public proxies can be swapped for first-party signals (sign-ups, streaming starts) without changing the design — making it directly applicable to other untagged premium-sports buys (NBA, NASCAR).

## Locked framing decisions

These are stated up-front because the most common failure mode for this kind of measurement deck is overclaim:

- **Hero finding** is the Prime Video day-after lift (**+5.3**). TNF (+15.6) is the **sanity check** — it proves the design detects the event, but it is partly mechanical (the search term *is* the event).
- **Triangulation (r = 0.93)** is a **robustness check**, not a finding — a plain Pearson correlation between two independent sources, not a model output.
- **CUPED 63%** is the variance reduction on the **TNF series**, using the **pre-period covariate**. On the Prime Video series CUPED is weak (~0–4%).
- **Units are index points, not percentages.**
- Language: *"the broadcast / the game"*, never *"the buy"* — there is no media buy in public data.
- No monetary claims, no sign-up estimates, no platform-vision hype.

## Why 60 games, not 68

The Trends + Wikipedia window each season runs **Sept 1 – Dec 15** (kept narrow to preserve daily granularity from Google Trends). Eight TNF games are played **after Dec 15** and fall outside the search-data window:

| Season | Game | Date |
|---|---|---|
| 2022 | JAX @ NYJ | 2022-12-22 |
| 2022 | DAL @ TEN | 2022-12-29 |
| 2023 | NO @ LAR | 2023-12-21 |
| 2023 | NYJ @ CLE | 2023-12-28 |
| 2024 | DEN @ LAC | 2024-12-19 |
| 2024 | SEA @ CHI | 2024-12-26 |
| 2025 | LAR @ SEA | 2025-12-18 |
| 2025 | DEN @ KC | 2025-12-25 |

These are all late-December games overlapping the Christmas/New Year window — a deliberate **scope decision** to keep the sample inside the regular-season measurement window and avoid contaminating the event-study baseline with holiday-driven search spikes. To use all 68 games, extend the Trends/Wikipedia window to `-12-31` and re-run notebook 00.

## Repo structure

```
tnf-prime-video-measurement/
├── notebooks/
│   ├── 00_data_collection.ipynb     ESPN schedule, Google Trends, Wikipedia pageviews
│   ├── 01_reddit_scraping.ipynb     Reddit pull via Arctic Shift (no API key)
│   ├── 02_llm_enrichment.ipynb      Two-pass LLM labeling of Reddit posts + validation
│   ├── 03_event_study_model.ipynb   Event study + CUPED
│   └── 04_characterization.ipynb    Reddit-based "what kind of attention" analysis
├── src/
│   ├── reddit.py                    Arctic Shift / PullPush helpers
│   ├── trends.py                    Google Trends helpers
│   ├── wiki.py                      Wikipedia pageviews helpers
│   └── measurement.py               Event study + CUPED
├── data/                            Raw + processed data (gitignored except schedule)
├── outputs/                         Figures, tables, model artifacts (gitignored)
├── docs/                            Method writeup + framing guardrails
└── app/                             Streamlit dashboard (placeholder)
```

## How to reproduce

```bash
git clone https://github.com/ggandara13/tnf-prime-video-measurement.git
cd tnf-prime-video-measurement

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# (optional, for LLM enrichment) set Anthropic API key
export ANTHROPIC_API_KEY=...

jupyter lab notebooks/
```

Notebooks are designed to run top-to-bottom. The Reddit pull (`01`) is resumable — if it dies mid-run, re-execute the cell and it picks up from per-game pickle caches in `reddit_cache/`.

## Data sources

| Source | What | Why |
|---|---|---|
| ESPN scoreboard API | Game schedule | Authoritative kickoff times |
| Google Trends (`pytrends`) | Daily search interest, 3-term basket | Curiosity signal |
| Wikipedia REST API | Daily pageviews, 3 articles | Independent active-information-seeking signal |
| Arctic Shift | Reddit submissions (no API key) | Conversation signal for LLM characterization |

**Trends basket:** `"Thursday Night Football"`, `"Prime Video"`, `"NFL Games"` — three comparable-scale terms in one query. A dominant term (e.g. raw `"NFL"`) would crush the small terms to zero under Google's per-basket normalization.

**Reddit subreddit list:** `r/nfl`, `r/PrimeVideo`, `r/cordcutters`, `r/fantasyfootball`, `r/Amazon`, plus the two team subs per game (home + away). (Note: the original PoC used `r/amazonprime`, which turned out to be the Amazon-shipping community rather than the Prime Video streaming community — the upgraded list, plus the move from PullPush to Arctic Shift, is documented in `docs/methodology.md`.)

## Method, briefly

- **Event study** with relative-time indicators (days −3 to +3) per game
- **Game fixed effects**; standard errors clustered by game
- **CUPED variance reduction** using pre-period covariates (−63% variance on the TNF series, mean unchanged)
- **Thanksgiving sensitivity** check (lift stable when 4 Thanksgiving games excluded)
- **Reddit characterization** via two-pass LLM labeling — descriptive *property of the conversation*, not a decomposition of the search lift

Full method, framing guardrails, and the explicit "what Reddit can and cannot claim" rules in [`docs/methodology.md`](docs/methodology.md).

## Caveats

- Public proxies — search and pageviews — stand in for attention, not for sign-ups or revenue.
- Google Trends interest is a 0–100 index per query basket, not a percentage.
- The TNF-search lift is partly mechanical (the search term *is* the event); the Prime Video day-after lift is the finding worth standing behind.
- Reddit population is not representative of the searching population; Reddit characterization is directional only.

## Author

**Gerardo Gandara** — Senior Data Scientist. Proof of concept on public data; not official reporting.

## License

MIT — see [LICENSE](LICENSE).
