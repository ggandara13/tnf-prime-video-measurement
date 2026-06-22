# Methodology

This document expands on the method summarized in the [README](../README.md) and locks down the framing rules that apply to all deliverables (notebooks, deck, app).

## Estimand

Effect of relative day k ∈ {−3, −2, −1, 0, +1, +2, +3} on a public attention proxy, measured against the day −1 baseline.

Each TNF game is treated as a dated shock to a known audience. The counterfactual for each game is the attention level that would have prevailed on the same days had the game not aired; the quiet days just before each game (−3, −2, −1) estimate that baseline.

## Window

The Trends + Wikipedia daily series each season runs **Sept 1 – Dec 15**. This is a deliberate scope decision, not a data limitation:

- **Daily granularity** — Google Trends returns daily data only for windows under 9 months; the Sept–Dec window keeps it daily.
- **Avoiding holiday contamination** — late-December games (Dec 18–29 across the four seasons) overlap Christmas/New Year, a period where consumer search is dominated by holiday shopping, gift-card activation, and post-Christmas streaming patterns rather than NFL/TNF demand. Including those games would contaminate the event-study baseline.

Eight TNF games fall after Dec 15 (see README table). They are dropped, leaving 60 games — 15 per season, balanced.

## Specification

OLS regression with:

- **Relative-time indicators** for k ≠ −1 (baseline)
- **Game fixed effects** to absorb between-game level differences
- **Standard errors clustered by game** to handle within-game serial correlation
- **A general football-demand control** (Google Trends "NFL Games") to absorb common shocks

```
y_{g,t} = α_g + Σ_k β_k · 1{rel_time_{g,t} = k} + γ · control_{g,t} + ε_{g,t}
```

where g indexes games and t indexes relative day. The β_k coefficients are the relative-time effects.

## Game-level lift

For deck-ready single numbers, lift per game is computed as:

```
lift_g = mean(y_{g, k ∈ {0, +1}}) − mean(y_{g, k ∈ {−3, −2, −1}})
```

The headline number (e.g. **+5.3** for Prime Video, day +1) is the average of `lift_g` across the 60 games.

## CUPED variance reduction

Pre-period variance reduction following Deng et al. (2013):

```
Y* = Y − θ · (X − X̄),    θ = cov(Y, X) / var(X)
```

Two candidate covariates X are compared:

1. **Pre-period covariate** — each game's own baseline (mean of days −3 to −1). Reduces variance by **−63%** on the TNF detection series.
2. **Control-series covariate** — the lift in the football-demand control series ("NFL Games"). Reduces by **−19%** on the TNF series.

On the **Prime Video** series CUPED gains are weak (~0–4%) — the brand series is less self-correlated across the pre-period, which is itself informative (TNF interest builds over the week; Prime Video brand search does not).

CUPED reduces noise without changing the mean — the lift estimate is unchanged, only its standard error tightens.

## Thanksgiving sensitivity

Four Thanksgiving Thursday games (one per season) are flagged. Excluding them moves the TNF lift from 15.6 → 16.6 (stable).

## Triangulation

Two independent feeds — Google Trends and Wikipedia pageviews — are compared via their **plain Pearson correlation** across the September–December window each season. The observed correlation between "Thursday Night Football" search and `Thursday_Night_Football` pageviews is **r = 0.93**.

This is a **robustness check, not a finding** — it shows the signal is not an artifact of a single data source. It is not a model output.

## Reddit data — what we collect and why

**Sources:** Arctic Shift (primary) + PullPush (per-sub fallback). No Reddit API key required.

**Subreddits (per game):**
- Cross-game: `r/nfl`, `r/PrimeVideo`, `r/cordcutters`, `r/fantasyfootball`, `r/Amazon`
- Team-specific: home + away subs

**Window:** ±5 days around kickoff (72h pre, 48h post).

**Note on the sub list change:** The original PoC pipeline used `r/nfl` + `r/amazonprime` via PullPush. Two issues with that setup were discovered and corrected:

1. **`r/amazonprime` is the wrong sub for streaming signal.** That community is dominated by Amazon Prime shipping, delivery, and membership-billing posts — not Prime Video streaming. The correct streaming community is `r/PrimeVideo`. The old sub list materially undercounted the AWARENESS / ACCESS signal we need.
2. **PullPush 2025 ingestion was unreliable.** The 2025 TNF games returned zero rows under PullPush. Arctic Shift (the community successor to Pushshift, with its own "Watch" ingester for recent content) returns full coverage 2022–present.

The upgraded sub list + Arctic Shift gives 60-game apples-to-apples coverage with the right communities.

## Reddit characterization — schema

LLM-labeled per-post features, aggregated to game-level. Two-pass labeling: a cheap Pass 1 screens for relevance and substance; the full schema runs only on PV-related posts.

| Field | Type | Job |
|---|---|---|
| `prime_video_related` | binary | Gates all PV-conditional rates |
| `is_substantive` | binary | Filter or weight noisy posts (replaces a 1–5 importance scale) |
| `attention_stage` | categorical: AWARENESS / ACCESS / EXPERIENCE / NFL_ONLY | The spine — what kind of attention is showing up |
| `topic` | categorical: watch_how / signup_cost / stream_quality / audio / ads / ui_navigation / broadcast_talent / game_content / other | Finer texture under stage |
| `sentiment` | positive / neutral / negative | Meaningful only conditional on stage |
| `friction_present` | binary | Single-field signal for the access-friction narrative |
| `watch_intent` | binary | Pairs with AWARENESS / ACCESS to estimate demand-side signal |

All Prime-Video-conditioned game-level rates use `| prime_video_related == 1` as the conditioning bar to prevent NFL-only volume from swamping denominators.

## Framing guardrails for Reddit (READ BEFORE BUILDING NOTEBOOK 04)

These are non-negotiable. A technical interviewer (the COMFLUENCE/Amazon audience this work targets) will catch any of these overclaims instantly.

**1. Reddit is descriptive, NOT a decomposition of the lift.**

You **cannot** say *"X% of the +5.3 is AWARENESS."* Reddit chatter and Google search are different populations. There is no valid mapping that partitions a search-index lift into Reddit-derived stages.

The only acceptable claim is a property of the conversation:

> *"Among Prime-Video-related TNF chatter, the AWARENESS / ACCESS / EXPERIENCE mix is X% / Y% / Z%."*

The qualitative link to the search lift is:

> *"...consistent with a discovery component to the day-after lift."*

Never as a percentage of the +5.3. Never "the lift skews toward X." Never "the +5.3 breaks down into X."

**2. Do not lead with friction-rate × lift correlation across 60 games.**

With n=60 and noisy LLM-derived rates, any cross-game correlation between Reddit features and the per-game search lift will be unstable. Such correlations are **exploratory only**, never a headline. If reported, report the confidence interval and flag the small-n caution.

**3. Validate the LLM labels before reporting any aggregate.**

Hand-label 50–100 posts and report agreement with the LLM (and inter-rater agreement on the categorical `attention_stage`). One validation table makes the entire characterization layer defensible. Without it, the whole layer is hand-waving.

**4. Reddit enrichment is a layer, not a pillar.**

The quantitative story (Trends + Wikipedia + CUPED) is complete on its own. Reddit adds the *"we can characterize attention, not just detect it"* narrative — valuable for measurement-team framing if kept within these guardrails. If the layer can't be executed in time, the existing POC stands on its own.

## Honest scope (final)

- Public proxies — search and pageviews — measure attention, not outcomes (sign-ups, watch-time, revenue).
- The TNF-search lift is partly mechanical — the search term *is* the event.
- The Prime Video day-after lift (+5.3) is the finding worth standing behind.
- Reddit characterization is directional. The Reddit population is not representative of the searching population, so the topic mix is *consistent with* — not a decomposition of — the +5.3.
- The framework is designed so first-party signals (sign-ups, streaming starts, clean-room exposure logs) can be swapped in without changing the identification strategy.
