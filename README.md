# TNF × Prime Video — Measurement Framework

> Can we measure whether Thursday Night Football lifts public attention to Prime Video, with no broadcast tag to follow?

A proof of concept on **public data**: an event-study design applied to TNF games (2022–2025) to detect untagged broadcast effects on consumer attention. Three independent signals — Google Trends, Wikipedia pageviews, and LLM-enriched Reddit conversation — triangulate the result.

**Headline finding (proxy data, not official reporting):**

| Signal | Effect |
|---|---|
| Google Trends — "Thursday Night Football" lift | **+15.6** per game (event detection) |
| Google Trends — "Prime Video" lift, day +1 | **+5.3** (vs +1.1 game-day) |
| Google × Wikipedia agreement | **r = 0.93** |
| CUPED variance reduction (pre-period, TNF series) | **−63%** |

The day-after asymmetry is the core finding: Prime Video brand search peaks the day **after** each game with no anticipation rise — a signature consistent with reaction to the broadcast, not anticipation.

**Reddit characterization (LLM-labeled, hand-validated):**

Among Prime-Video-related TNF conversation, attention is overwhelmingly **EXPERIENCE — 87%** (reactions to the broadcast itself: announcers, stream quality, audio, ads). ACCESS is ~4%, AWARENESS ~2%. This is the *live in-game audience* (90% of comments are posted during the broadcast), so the conversation reflects people **already watching, reacting to the broadcast — not struggling to access it.** Pre-game discovery lives in search (the Trends layer), so the two layers are complementary. Hand-validated against 52 manually-labeled comments: **100% agreement on attention-stage**, ≥96% on every other field.

> The Reddit layer is **descriptive** — a property of the conversation. It is **never** a decomposition of the +5.3 search lift (the searching population and the conversing population are different groups).

**Units note:** all headline numbers are Google Trends interest **index points (0–100), not percentages.**

## What this measures (and what it doesn't)

**It measures:** incremental consumer attention around each game; lift with confidence intervals; agreement across two independent public signals; and *what kind* of attention the conversation reflects.

**It does not:** estimate sign-ups, revenue, or watch-time; assign person-level attribution; replace MMM; make causal claims on subscriptions; or decompose the search lift into awareness/access/experience components.

The framework is designed so the public proxies can be swapped for first-party signals (sign-ups, streaming starts) without changing the design — making it directly applicable to other untagged premium-sports buys (NBA, NASCAR). **The proxy's job is to point internal measurement at the right question; first-party data does the decomposition.**

## Locked framing decisions

These are stated up-front because the most common failure mode for this kind of measurement deck is overclaim:

- **Hero finding** is the Prime Video day-after lift (**+5.3**). TNF (+15.6) is the **sanity check** — it proves the design detects the event, but it is partly mechanical (the search term *is* the event).
- **Triangulation (r = 0.93)** is a **robustness check**, not a finding — a plain Pearson correlation between two independent sources, not a model output.
- **CUPED 63%** is the variance reduction on the **TNF series**, using the **pre-period covariate**. On the Prime Video series CUPED is weak (~0–4%).
- **Reddit's 87% EXPERIENCE** is a **property of the conversation**, validated for label accuracy — not a population estimate and not a decomposition of the +5.3.
- **Units are index points, not percentages.**
- Language: *"the broadcast / the game"*, never *"the buy"* — there is no media buy in public data.
- No monetary claims, no sign-up estimates, no platform-vision hype.

## A note on game counts (the two layers use different samples)

- **Trends / Wikipedia layer → 60 games.** Window each season runs **Sept 1 – Dec 15** (kept narrow to preserve daily Google Trends granularity); 8 late-December games fall outside it (table below).
- **Reddit layer → 49 games.** It additionally drops the **4 NBC season-opener "Kickoff" games** and **3 Thanksgiving games**, which are **not Amazon broadcasts**. These were surfaced by the method itself — near-zero Prime-Video chatter in their game threads — not assumed away. Of the 50 Amazon games scraped, 49 carry meaningful Prime-Video conversation.

The 8 games outside the Trends window (Trends layer only):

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

To use all games, extend the Trends/Wikipedia window to `-12-31` and re-run notebook 00.

## Repo structure

```
tnf-prime-video-measurement/
├── notebooks/
│   ├── 00_data_collection.ipynb          ESPN schedule, Google Trends, Wikipedia pageviews
│   ├── 01_reddit_scraping.ipynb          Reddit submissions pull (PoC — superseded by 01c)
│   ├── 01c_reddit_thread_comments.ipynb  Game-thread COMMENTS pull (the sample fix)
│   ├── 02_llm_enrichment.ipynb           Two-pass LLM labeling of Reddit comments + validation
│   ├── 03_event_study_model.ipynb        Event study + CUPED
│   └── 04_characterization.ipynb         "What kind of attention" — 87% experiential, validated
├── src/
│   ├── reddit.py                         Arctic Shift helpers
│   ├── trends.py                         Google Trends helpers
│   ├── wiki.py                           Wikipedia pageviews helpers
│   └── measurement.py                    Event study + CUPED
├── data/                                 Raw + processed data (gitignored except schedule)
├── outputs/                              Figures, tables, model artifacts
├── docs/                                 Method writeup + framing guardrails
└── app/                                  Streamlit dashboard (placeholder)
```

## The Reddit layer, briefly

The Reddit signal was upgraded from **submissions** (notebook 01) to **game-thread comments** (notebook 01c). Submissions yielded only ~1% Prime-relevant content; the live game-thread comments are where the watch / stream / access / broadcast conversation actually lives.

Pipeline:
1. **Scrape** (01c) — game-thread comments for 49 Amazon TNF games via Arctic Shift, matched to each game's teams, filtered with a two-tier Prime-anchored keyword filter. **29,331 Prime-relevant comments.**
2. **Screen** (02, Pass 1, Claude Haiku) — cheap binary pass: is each comment Prime-related and substantive? 68% Prime-related.
3. **Classify** (02, Pass 2, Claude Sonnet) — full schema (attention stage, topic, sentiment, friction, watch-intent) on the 13,557 eligible comments.
4. **Validate** (02 §5) — 52 comments hand-labeled independently and compared to the model. 100% agreement on attention-stage; ≥96% on all other fields. (Known gap: the model reads sarcasm as neutral, so reported sentiment slightly under-counts negativity.)

Notebook 02 is **idempotent** — the labeling cells skip the LLM entirely if the cached label files are present, so it can be re-run end-to-end at no cost.

**Subreddits:** `r/nfl`, `r/PrimeVideo`, `r/cordcutters`, `r/Amazon`, plus the two team subs per game (home + away). `r/fantasyfootball` was dropped from the comments pipeline (≈0% Prime-relevant). (The original PoC used `r/amazonprime`, which is the Amazon-*shipping* community, not Prime Video — corrected in `docs/methodology.md`.)

### An honest exploratory lead (not a finding)

Across the 49 games, games with more **access-friction** talk ("how do I watch," signup, app navigation) also showed a larger day-after brand-search bump (partial r ≈ 0.5, controlling for conversation volume). That friction is a **different population** than the 87% experiential majority — a small, vocal slice that drives outsized search, not the engaged crowd that dominates the conversation. Reddit can *flag* that an access component plausibly exists; it cannot *size* it. That is exactly where a public proxy hands off to first-party data (credit-card spend, lapsed-spend segments, internal viewing data) that can actually decompose the lift. **Exploratory, n=49, "associated with," not causal.**

## Method (event-study layer)

- **Event study** with relative-time indicators (days −3 to +3) per game
- **Game fixed effects**; standard errors clustered by game
- **CUPED variance reduction** using pre-period covariates (−63% variance on the TNF series, mean unchanged)
- **Thanksgiving sensitivity** check (lift stable when Thanksgiving games excluded)
- **Reddit characterization** via two-pass LLM labeling — descriptive *property of the conversation*, not a decomposition of the search lift

Full method, framing guardrails, and the explicit "what Reddit can and cannot claim" rules in [`docs/methodology.md`](docs/methodology.md).

## How to reproduce

```bash
git clone https://github.com/ggandara13/tnf-prime-video-measurement.git
cd tnf-prime-video-measurement
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# (optional, only needed to label NEW Reddit comments) set Anthropic API key
export ANTHROPIC_API_KEY=...
jupyter lab notebooks/
```

Notebooks run top-to-bottom. The Reddit comment pull (`01c`) is resumable — if it dies mid-run, re-execute the cell and it resumes from per-game pickle caches. The LLM enrichment (`02`) is idempotent — it skips all API calls if cached label files are present.

## Data sources

| Source | What | Why |
|---|---|---|
| ESPN scoreboard API | Game schedule | Authoritative kickoff times |
| Google Trends (`pytrends`) | Daily search interest, 3-term basket | Curiosity signal |
| Wikipedia REST API | Daily pageviews, 3 articles | Independent active-information-seeking signal |
| Arctic Shift | Reddit game-thread comments (no API key) | Live-audience conversation for LLM characterization |

**Trends basket:** `"Thursday Night Football"`, `"Prime Video"`, `"NFL Games"` — three comparable-scale terms in one query. A dominant term (e.g. raw `"NFL"`) would crush the small terms to zero under Google's per-basket normalization.

## Caveats

- Public proxies — search, pageviews, conversation — stand in for attention, not for sign-ups or revenue.
- Google Trends interest is a 0–100 index per query basket, not a percentage.
- The TNF-search lift is partly mechanical (the search term *is* the event); the Prime Video day-after lift is the finding worth standing behind.
- **Reddit is a biased, vocal sample** — younger, more male, more streaming-literate, more engaged than the general TNF audience. A qualitative signal source, not a measurement panel. Because it skews tech-savvy, the access-friction signal is more likely a floor than a ceiling.
- The Reddit characterization is descriptive and validated for label accuracy; cross-game correlations are exploratory and non-causal.

## Author

**Gerardo Gandara** — Senior Data Scientist. Proof of concept on public data; not official reporting.

## License

MIT — see [LICENSE](LICENSE).
