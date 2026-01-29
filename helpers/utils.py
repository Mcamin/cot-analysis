from typing import Sequence, Any
import pandas as pd
from numpy import dtype, integer, ndarray


def require_columns(df: pd.DataFrame, cols: Sequence[str], context: str = "") -> None:
    """Raise a ValueError if any required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"Missing required columns: {missing}"
        if context:
            msg = f"{context}: {msg}"
        raise ValueError(msg)

def to_numeric_safe(s: pd.Series) -> ndarray[tuple[int], dtype[integer[Any]]]:
    """Safely coerce strings like '1,234' to numeric, invalid -> NaN."""
    return pd.to_numeric(
        s.astype(str).str.replace(",", "", regex=False).str.strip(),
        errors="coerce"
    )

def coerce_cot_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """
     Coerce all numeric-intended COT columns to numeric safely.

     This function handles:
     - Position columns (Long / Short / Spread)
     - Weekly change columns (Change_in_*)
     - Percent of Open Interest columns (Pct_of_OI_*)
     - Open Interest columns

     Behavior:
     - Strips whitespace
     - Removes commas
     - Converts invalid values to NaN
     - Leaves non-numeric columns untouched

     Recommended usage:
     Run ONCE after column pruning and market filtering,
     BEFORE any arithmetic or feature engineering.
     """
    d = df.copy()

    numeric_prefixes = ("Change_in_", "Pct_of_OI_")
    numeric_substrings = ("_Positions_", "Open_Interest")

    for col in d.columns:
        if col.startswith(numeric_prefixes) or any(sub in col for sub in numeric_substrings):
            d[col] = to_numeric_safe(d[col])

    return d
