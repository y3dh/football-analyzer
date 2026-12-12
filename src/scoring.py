"""Performance-score engine.

Score formula (see README "Performance Score"):

    pct_m   = percentile rank (0-100) of metric m among players of the SAME
              position in the SAME season (min. MIN_MINUTES played)
    raw     = sum_m  w_{pos,m} * pct_m            (weights sum to 1 per position)
    r       = min(1, minutes / FULL_RELIABILITY_MINUTES)
    score   = r * raw + (1 - r) * 50              (shrink small samples to average)
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MIN_MINUTES = 450            # below this a season is not scored
FULL_RELIABILITY_MINUTES = 2000

# metric column -> display label
METRIC_LABELS: dict[str, str] = {
    "goals_p90": "Goals / 90",
    "xg_p90": "xG / 90",
    "assists_p90": "Assists / 90",
    "xa_p90": "xA / 90",
    "key_passes_p90": "Key passes / 90",
    "dribbles_p90": "Dribbles / 90",
    "pass_acc": "Pass accuracy %",
    "tackles_p90": "Tackles / 90",
    "interceptions_p90": "Interceptions / 90",
    "cs_rate": "Clean-sheet rate",
    "save_pct": "Save %",
    "saves_p90": "Saves / 90",
}

# Position-specific weights; every row sums to 1.0.
WEIGHTS: dict[str, dict[str, float]] = {
    "FW": {"goals_p90": .25, "xg_p90": .15, "assists_p90": .15, "xa_p90": .10,
           "key_passes_p90": .08, "dribbles_p90": .12, "pass_acc": .08,
           "tackles_p90": .07},
    "MF": {"goals_p90": .10, "xg_p90": .05, "assists_p90": .15, "xa_p90": .12,
           "key_passes_p90": .15, "dribbles_p90": .10, "pass_acc": .13,
           "tackles_p90": .10, "interceptions_p90": .10},
    "DF": {"goals_p90": .04, "assists_p90": .06, "xa_p90": .06,
           "key_passes_p90": .06, "dribbles_p90": .05, "pass_acc": .15,
           "tackles_p90": .25, "interceptions_p90": .23, "cs_rate": .10},
    "GK": {"save_pct": .40, "cs_rate": .30, "pass_acc": .15, "saves_p90": .15},
}
POSITION_NAMES = {"FW": "Forward", "MF": "Midfielder", "DF": "Defender", "GK": "Goalkeeper"}

GENERAL_AXES = ["goals_p90", "xg_p90", "assists_p90", "xa_p90", "key_passes_p90",
                "dribbles_p90", "pass_acc", "tackles_p90", "interceptions_p90"]

REQUIRED_COLUMNS = [
    "player", "club", "league", "nation", "position", "season", "age",
    "appearances", "minutes", "goals", "assists", "xg", "xa", "pass_acc",
    "key_passes", "dribbles", "tackles", "interceptions", "clean_sheets",
    "saves", "save_pct",
]

for _pos, _w in WEIGHTS.items():
    assert abs(sum(_w.values()) - 1.0) < 1e-9, f"weights for {_pos} must sum to 1"


def add_derived(df: pd.DataFrame) -> pd.DataFrame:
    """Per-90 and rate columns."""
    df = df.copy()
    n90 = (df["minutes"] / 90).replace(0, np.nan)
    for src, dst in [("goals", "goals_p90"), ("xg", "xg_p90"), ("assists", "assists_p90"),
                     ("xa", "xa_p90"), ("key_passes", "key_passes_p90"),
                     ("dribbles", "dribbles_p90"), ("tackles", "tackles_p90"),
                     ("interceptions", "interceptions_p90"), ("saves", "saves_p90")]:
        df[dst] = df[src] / n90
    df["cs_rate"] = df["clean_sheets"] / df["appearances"].replace(0, np.nan)
    df["g_minus_xg"] = df["goals"] - df["xg"]
    df["g_plus_a"] = df["goals"] + df["assists"]
    return df


def add_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Adds pct_<metric> columns (0-100), raw_score and score."""
    df = add_derived(df)
    metrics = list(METRIC_LABELS)
    eligible = df["minutes"] >= MIN_MINUTES
    for m in metrics:
        df[f"pct_{m}"] = np.nan
        pct = (df[eligible].groupby(["season", "position"])[m]
               .rank(pct=True, method="average") * 100)
        df.loc[eligible, f"pct_{m}"] = pct

    raw = pd.Series(np.nan, index=df.index)
    for pos, w in WEIGHTS.items():
        mask = (df["position"] == pos) & eligible
        raw[mask] = sum(df.loc[mask, f"pct_{m}"].fillna(0) * wt for m, wt in w.items())
    df["raw_score"] = raw
    r = (df["minutes"] / FULL_RELIABILITY_MINUTES).clip(upper=1)
    df["score"] = (r * df["raw_score"] + (1 - r) * 50).round(1)
    df["rank_pos"] = (df.groupby(["season", "position"])["score"]
                      .rank(ascending=False, method="min"))
    return df


def score_breakdown(row: pd.Series) -> pd.DataFrame:
    """Per-metric contribution (weight x percentile) for one player-season."""
    w = WEIGHTS[row["position"]]
    out = pd.DataFrame({
        "metric": [METRIC_LABELS[m] for m in w],
        "weight": list(w.values()),
        "percentile": [row[f"pct_{m}"] for m in w],
    })
    out["points"] = out["weight"] * out["percentile"]
    return out


def grade(score: float) -> str:
    if pd.isna(score):
        return "N/A"
    for cut, g in [(85, "World Class"), (72, "Elite"), (58, "Strong"), (45, "Solid")]:
        if score >= cut:
            return g
    return "Developing"
