# Methodology

This document expands on the method summarized in the [README](../README.md).

## Estimand

Effect of relative day k ∈ {−3, −2, −1, 0, +1, +2, +3} on a public attention proxy, measured against the day −1 baseline.

Each TNF game is treated as a dated shock to a known audience. The counterfactual for each game is the attention level that would have prevailed on the same days had the game not aired; the quiet days just before each game (−3, −2, −1) estimate that baseline.

## Specification

OLS regression with:

- **Relative-time indicators** for k ≠ −1 (baseline)
- **Game fixed effects** to absorb between-game level differences
- **Standard errors clustered by game** to handle within-game serial correlation
- **A general football-demand control** (Google Trends "NFL Games") to absorb common shocks

The estimating equation is:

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

Two candidate covariates X:

1. **Pre-period covariate** — each game's own baseline (mean of days −3 to −1).
2. **Control-series covariate** — the lift in the football-demand control series (Google Trends "NFL Games").

The pre-period covariate reduces variance by **−63%** on the TNF detection series; the control covariate reduces by **−19%**. CUPED reduces noise without changing the mean — the lift estimate is unchanged, only its standard error tightens.

## Thanksgiving sensitivity

Four Thanksgiving Thursday games (2022–2025) are flagged separately. Excluding them moves the TNF lift from 15.6 → 16.6 (stable).

## Triangulation

Two independent feeds — Google Trends and Wikipedia pageviews — are compared via their daily correlation across the September–December window each season. The observed correlation between "Thursday Night Football" search and Thursday_Night_Football pageviews is **r = 0.93**, indicating the signal is not an artifact of a single data source.

## Reddit characterization (separate from the lift model)

Reddit data is not used to *estimate* the lift — Google Trends + Wikipedia already do that. Reddit is used to *characterize* the lift via LLM-labeled per-post features aggregated to game-level:

| Field | Type | Job |
|---|---|---|
| `prime_video_related` | binary | Gate for all downstream Prime-Video rates |
| `attention_stage` | categorical (AWARENESS / ACCESS / EXPERIENCE / NFL_ONLY) | Decompose the day-after lift into a narrative |
| `topic` | categorical | Finer texture (watch_how / signup_cost / stream_quality / etc.) |
| `sentiment` | categorical | Meaningful conditional on stage |
| `friction_present` | binary | Single-field signal for the access-friction narrative |
| `watch_intent` | binary | Pairs with AWARENESS/ACCESS to estimate demand |
| `is_substantive` | binary | Filter or weight noisy posts |

All Prime-Video-conditioned rates use `| prime_video_related` as the conditioning bar to avoid NFL-only volume swamping the metric.

## Honest scope

- The TNF-search lift is partly mechanical — the search term *is* the event.
- The Prime Video day-after lift is the finding worth standing behind.
- Public proxies — search and pageviews — measure attention, not outcomes (sign-ups, watch-time, revenue).
- Reddit characterization is directional. Reddit population is not representative of the searching population, so the topic mix is consistent with — not a decomposition of — the +5.3.
- The framework is designed so first-party signals (sign-ups, streaming starts, clean-room exposure logs) can be swapped in without changing the identification strategy.
