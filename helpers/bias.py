import pandas as pd
from typing import Dict, Optional


def group_direction_score(row: pd.Series) -> float:
    """
    Convert a group snapshot row into a directional score:
      + = bullish pressure
      - = bearish pressure
    """
    score = 0.0

    # Base direction
    if row["net"] > 0:
        score += 1
    elif row["net"] < 0:
        score -= 1

    # Momentum/regime
    if row["regime"] in ["Long Build-Up", "Short Covering"]:
        score += 0.5
    elif row["regime"] in ["Long Unwind", "Short Build-Up"]:
        score -= 0.5

    # Crowding risk adjustment
    if bool(row.get("extreme_long", False)):
        score -= 0.5
    if bool(row.get("extreme_short", False)):
        score += 0.5

    return score

def cot_weekly_bias_engine(
    df_feat: pd.DataFrame,
    market: str,
    group_weights: Dict[str, float],
    date: Optional[pd.Timestamp] = None,
) -> Dict[str, object]:
    """
    Produce weekly bias for a given market (substring match) and optional date.

    Parameters
    ----------
    df_feat : pd.DataFrame
        Featured canonical COT dataframe with at least: date, market, group, net, net_change, regime,
        extreme_long, extreme_short.
    market : str
        Market selector. Can be a substring of df_feat["market"] (case-insensitive).
        Since df_feat is typically pre-filtered to one market, this function will:
          - try substring match
          - if multiple matches, it will use the first (sorted) match
    group_weights : Dict[str, float]
        Group weights for scoring.
    date : Optional[pd.Timestamp]
        Report "as of" date to score. If None, defaults to latest date in df_feat.

    Returns
    -------
    Dict[str, object]
        market (resolved full market name), date (resolved date), bias, confidence, score, breakdown.
    """
    # Resolve date (default = latest)
    if date is None:
        target_date = pd.to_datetime(df_feat["date"], errors="coerce").max()
    else:
        target_date = pd.to_datetime(date)

    # Resolve market (substring match, case-insensitive)
    market_series = df_feat["market"].astype(str)
    mask = market_series.str.contains(str(market), case=False, regex=False, na=False)
    matched_markets = sorted(market_series[mask].unique())

    if not matched_markets:
        raise ValueError(
            f"No market matched '{market}'. "
            f"Available markets in df_feat: {sorted(market_series.unique())[:10]}"
        )

    # Since you typically pass a single-market df, pick the first resolved full name
    resolved_market = matched_markets[0]

    # Snapshot at resolved market + date
    snap = df_feat[
        (df_feat["market"] == resolved_market) &
        (pd.to_datetime(df_feat["date"], errors="coerce") == target_date)
    ].copy()

    if snap.empty:
        available_dates = sorted(pd.to_datetime(
            df_feat[df_feat["market"] == resolved_market]["date"], errors="coerce"
        ).dropna().unique())

        raise ValueError(
            f"No data for market='{resolved_market}' at date={target_date.date()}. "
            f"Example available dates: {available_dates[-5:]}"
        )

    # Scoring
    snap["raw_score"] = snap.apply(group_direction_score, axis=1)
    snap["weight"] = snap["group"].map(group_weights).fillna(0.2)
    snap["weighted_score"] = snap["raw_score"] * snap["weight"]

    total_weight = snap["weight"].sum()
    normalized_score = float(snap["weighted_score"].sum() / total_weight) if total_weight else 0.0

    if normalized_score >= 0.35:
        bias = "Bullish"
    elif normalized_score <= -0.35:
        bias = "Bearish"
    else:
        bias = "Neutral"

    confidence = min(10, round(abs(normalized_score) * 10, 1))

    breakdown = snap[[
        "group", "net", "net_change", "regime",
        "extreme_long", "extreme_short",
        "raw_score", "weight", "weighted_score"
    ]].sort_values("weighted_score", ascending=False)

    return {
        "market": resolved_market,
        "date": target_date,
        "bias": bias,
        "confidence": confidence,
        "score": round(normalized_score, 3),
        "breakdown": breakdown,
    }

