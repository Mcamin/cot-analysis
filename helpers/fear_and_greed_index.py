from config.settings import CNN_FG_URL, HEADERS

import pandas as pd
import requests

def get_fear_greed_index() -> dict:
    """
    Fetch latest CNN Fear & Greed Index (robust to CNN bot protection).

    Returns:
      {
        'value': int,
        'classification': str,
        'timestamp': pd.Timestamp
      }
    """
    try:
        r = requests.get(CNN_FG_URL, headers=HEADERS, timeout=10)
        r.raise_for_status()
        data = r.json()

        fg = data["fear_and_greed"]
        return {
            "value": int(fg["score"]),
            "classification": fg["rating"],
            "timestamp": pd.to_datetime(fg["timestamp"], unit="ms"),
        }

    except Exception as e:
        # Fail gracefully – sentiment is an overlay, not a core signal
        return {
            "value": None,
            "classification": "Unavailable",
            "timestamp": pd.NaT,
            "error": str(e),
        }

def get_fear_greed_history() -> pd.DataFrame:
    """
    Fetch historical daily Fear & Greed Index.
    """
    r = requests.get(CNN_FG_URL, headers=HEADERS, timeout=10)
    r.raise_for_status()

    data = r.json()
    hist = data["fear_and_greed_historical"]["data"]

    df = pd.DataFrame(hist)
    df["date"] = pd.to_datetime(df["x"], unit="ms")
    df["value"] = df["y"].astype(int)

    return df[["date", "value", "rating"]].sort_values("date")

if __name__ == "__main__":
    print(get_fear_greed_history())