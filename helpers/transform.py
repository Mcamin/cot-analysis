
from config.settings import DEFAULT_MARKET_COL, DEFAULT_DATE_COL
from helpers.utils import require_columns
import pandas as pd


def make_cot_canonical(
    df: pd.DataFrame,
    groups: dict,
    market_col: str = DEFAULT_MARKET_COL,
    date_col: str = DEFAULT_DATE_COL,
) -> pd.DataFrame:
    """
    Convert wide COT dataframe into canonical long format.

    Output schema:
    date | market | group | long | short | net | net_change | net_pct_oi
    """
    require_columns(
        df,
        [market_col, date_col],
        context="Canonical reshape"
    )

    rows = []

    for group_name, cols in groups.items():
        tmp = pd.DataFrame({
            "date": pd.to_datetime(df[date_col]),
            "market": df[market_col],
            "group": group_name,
            "long": df[cols["long"]],
            "short": df[cols["short"]],
            "net": df[cols["long"]] - df[cols["short"]],
            "net_change": df[cols["change_long"]] - df[cols["change_short"]],
            "net_pct_oi": df[cols["pct_long"]] - df[cols["pct_short"]],
        })
        rows.append(tmp)

    out = (
        pd.concat(rows, ignore_index=True)
        .sort_values(["group", "date"])
        .reset_index(drop=True)
    )

    return out

