import pandas as pd
from typing import Dict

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

def cot_weekly_bias_engine(df_feat: pd.DataFrame, market: str, group_weights: Dict[str, float]) -> Dict[str, object]:
    """
    Produce weekly bias from the latest snapshot for a given market.
    Returns bias, confidence(0-10), score, breakdown table.
    """
    latest_date = df_feat["date"].max()

    snap = df_feat[(df_feat["market"] == market) & (df_feat["date"] == latest_date)].copy()
    if snap.empty:
        raise ValueError(f"No data for market='{market}' at date={latest_date}")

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
        "market": market,
        "date": latest_date,
        "bias": bias,
        "confidence": confidence,
        "score": round(normalized_score, 3),
        "breakdown": breakdown,
    }
