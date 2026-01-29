import numpy as np
import pandas as pd

def add_positioning_stats(df: pd.DataFrame, lookback: int = 52, min_periods: int = 26) -> pd.DataFrame:
    """
    Add rolling statistical features per (market, group):
    - zscore_net: standard deviations from rolling mean
    - pct_rank_net: rolling percentile rank (0..1)
    """

    d = df.copy()

    def _zscore(s: pd.Series) -> pd.Series:
        mean = s.rolling(lookback, min_periods=min_periods).mean()
        std  = s.rolling(lookback, min_periods=min_periods).std(ddof=0)
        return (s - mean) / std

    def _pct_rank(s: pd.Series) -> pd.Series:
        return s.rolling(lookback, min_periods=min_periods).apply(
            lambda w: pd.Series(w).rank(pct=True).iloc[-1],
            raw=False
        )

    d["zscore_net"] = d.groupby(["market", "group"])["net"].transform(_zscore)
    d["pct_rank_net"] = d.groupby(["market", "group"])["net"].transform(_pct_rank)

    return d

def add_extreme_flags(df: pd.DataFrame, extreme_pct: float = 0.90) -> pd.DataFrame:
    """Add crowding flags and regime labels based on net and weekly change."""
    d = df.copy()

    d["extreme_long"]  = d["pct_rank_net"] >= extreme_pct
    d["extreme_short"] = d["pct_rank_net"] <= (1 - extreme_pct)

    d["net_direction"] = np.where(d["net"] > 0, "Net Long",
                           np.where(d["net"] < 0, "Net Short", "Flat"))

    d["regime"] = np.select(
        [
            (d["net"] > 0) & (d["net_change"] > 0),
            (d["net"] > 0) & (d["net_change"] < 0),
            (d["net"] < 0) & (d["net_change"] < 0),
            (d["net"] < 0) & (d["net_change"] > 0),
        ],
        [
            "Long Build-Up",
            "Long Unwind",
            "Short Build-Up",
            "Short Covering",
        ],
        default="Neutral"
    )

    return d

def add_net_pct_oi_features(df: pd.DataFrame, lookback: int = 52, min_periods: int = 26) -> pd.DataFrame:
    """Add WoW change + z-score for net_pct_oi."""
    d = df.copy()

    d["net_pct_oi_change"] = d.groupby(["market", "group"])["net_pct_oi"].diff()

    d["zscore_net_pct_oi"] = (
        d.groupby(["market", "group"])["net_pct_oi"]
         .transform(lambda s: (s - s.rolling(lookback, min_periods=min_periods).mean())
                              / s.rolling(lookback, min_periods=min_periods).std(ddof=0))
    )

    return d

def build_features(df_canon: pd.DataFrame, lookback: int = 52, min_periods: int = 26, extreme_pct: float = 0.90) -> pd.DataFrame:
    """One-call feature pipeline."""
    out = add_positioning_stats(df_canon, lookback=lookback, min_periods=min_periods)
    out = add_extreme_flags(out, extreme_pct=extreme_pct)
    out = add_net_pct_oi_features(out, lookback=lookback, min_periods=min_periods)
    return out

def latest_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    """
    Return latest weekly snapshot per group, sorted by extremity.
    """
    latest_date = df["date"].max()
    snap = df[df["date"] == latest_date].copy()

    return snap.sort_values("pct_rank_net", ascending=False)
