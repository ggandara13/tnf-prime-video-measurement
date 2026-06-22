"""Event-study estimator and CUPED variance reduction for TNF lift analysis."""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf


def build_panel(daily, tnf, outcome, control, rel_range=(-3, 4)):
    """Build a per-(game, relative_day) panel for event-study estimation."""
    didx = daily.set_index("date").sort_index()
    rows = []
    for _, gm in tnf.iterrows():
        g0 = pd.Timestamp(gm["game_date"]).normalize()
        for k in range(*rel_range):
            d = g0 + pd.Timedelta(days=k)
            if d in didx.index:
                r = didx.loc[d]
                rows.append({
                    "game_id":  gm["event_id"],
                    "season":   gm["season"],
                    "rel_time": k,
                    "is_thx":   bool(gm.get("is_thanksgiving_game", False)),
                    "y":        float(r[outcome]),
                    "control":  float(r[control]),
                })
    return pd.DataFrame(rows)


def cuped(y, x):
    """CUPED variance reduction. Returns (theta, adjusted_y, variance_reduction)."""
    y = np.asarray(y, float)
    x = np.asarray(x, float)
    if np.var(x, ddof=1) == 0:
        return 0.0, y, 0.0
    theta = np.cov(y, x, ddof=1)[0, 1] / np.var(x, ddof=1)
    y_adj = y - theta * (x - x.mean())
    var_reduction = 1 - np.var(y_adj, ddof=1) / np.var(y, ddof=1)
    return theta, y_adj, var_reduction


def event_study_ols(panel, baseline_rel=-1):
    """OLS event study with game fixed effects and game-clustered SEs."""
    cats = [baseline_rel] + sorted(c for c in panel["rel_time"].unique() if c != baseline_rel)
    panel = panel.copy()
    panel["rel_f"] = pd.Categorical(panel["rel_time"], categories=cats)
    return smf.ols(
        "y ~ C(rel_f) + control + C(game_id)",
        data=panel,
    ).fit(cov_type="cluster", cov_kwds={"groups": panel["game_id"]})


def game_level_lift(panel, pre=(-3, -1), post=(0, 1)):
    """Per-game lift = mean(post window) - mean(pre window)."""
    rows = []
    for gid, g in panel.groupby("game_id"):
        pre_mask  = g["rel_time"].between(*pre)
        post_mask = g["rel_time"].between(*post)
        if pre_mask.sum() and post_mask.sum():
            rows.append({
                "game_id":       gid,
                "is_thx":        g["is_thx"].iloc[0],
                "baseline":      g.loc[pre_mask, "y"].mean(),
                "lift":          g.loc[post_mask, "y"].mean() - g.loc[pre_mask, "y"].mean(),
                "control_lift":  g.loc[post_mask, "control"].mean() - g.loc[pre_mask, "control"].mean(),
            })
    return pd.DataFrame(rows)
