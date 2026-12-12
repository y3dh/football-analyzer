from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from .scoring import REQUIRED_COLUMNS, add_scores

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "players.csv"


def season_sort_key(s: str) -> int:
    return int(s[:4])


@st.cache_data(show_spinner=False)
def load_data(path: str | None = None) -> pd.DataFrame:
    df = pd.read_csv(path or DATA_PATH)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"players.csv is missing columns: {missing}")
    return add_scores(df)
