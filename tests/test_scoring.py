import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.scoring import MIN_MINUTES, REQUIRED_COLUMNS, WEIGHTS, add_scores  # noqa: E402

DF = pd.read_csv(Path(__file__).resolve().parent.parent / "data" / "players.csv")


def test_weights_sum_to_one():
    for w in WEIGHTS.values():
        assert abs(sum(w.values()) - 1) < 1e-9


def test_schema():
    assert set(REQUIRED_COLUMNS) <= set(DF.columns)


def test_scores_in_range_and_gated():
    s = add_scores(DF)
    ok = s[s["minutes"] >= MIN_MINUTES]["score"]
    assert ok.between(0, 100).all()
    assert s[s["minutes"] < MIN_MINUTES]["score"].isna().all()


def test_better_stats_score_higher():
    base = DF[(DF.position == "FW") & (DF.season == "2024/25")].copy()
    a = base.iloc[0].copy()
    boosted = base.copy()
    boosted.loc[boosted.index[0], ["goals", "xg"]] = [a.goals + 20, a.xg + 15]
    assert add_scores(boosted).score.iloc[0] >= add_scores(base).score.iloc[0]


def test_small_sample_shrinks_to_average():
    d = DF[(DF.position == "FW") & (DF.season == "2024/25")].copy()
    d.loc[d.index[0], "minutes"] = MIN_MINUTES
    s = add_scores(d).iloc[0]
    r = MIN_MINUTES / 2000
    assert np.isclose(s.score, round(r * s.raw_score + (1 - r) * 50, 1))
