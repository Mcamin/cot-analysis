from config.settings import KEEP_COLUMNS, DROP_COLUMNS_EXPLICIT, DROP_PREFIXES, DEFAULT_MARKET_COL, DEFAULT_DATE_COL
from helpers.utils import require_columns
from typing import List, Dict, Tuple
import pandas as pd

def prune_cot_columns(df) -> Tuple[pd.DataFrame, Dict[str, List[str]]]:
    """
    Prune a raw COT dataframe to a trading-relevant subset.

    Returns
    -------
    df_pruned : pd.DataFrame
        Dataframe with only trading-relevant columns (KEEP set), in a stable order.
        (Columns missing from the file are simply ignored.)

    report : dict
        Diagnostics:
        - keep_cols_used: columns kept (present in df)
        - drop_cols_used: columns dropped (present in df)
        - missing_keep_cols: columns we expected but did not find
        - remaining_unused_cols: columns neither kept nor explicitly dropped (good to review)
    """
    cols = list(df.columns)
    # 1) Handle date column merging (legacy format support)
    old_date_col = 'Report_Date_as_MM_DD_YYYY'
    new_date_col = 'Report_Date_as_YYYY-MM-DD'

    if old_date_col in cols:
        # Convert legacy to datetime and keep only the date part
        legacy_dates = pd.to_datetime(df[old_date_col], format="%Y-%m-%d", errors='coerce').dt.date

        if new_date_col in cols:
            # Merge: fill missing new dates with legacy dates
            df[new_date_col] = df[new_date_col].fillna(legacy_dates)
        else:
            # Create new from legacy
            df[new_date_col] = legacy_dates
        # Ensure the type of the new_date_col is datetime.date
        df[new_date_col] = df[new_date_col].astype('datetime64[ns]').dt.date

        # Ensure new_date_col is treated as a kept column
        if new_date_col not in cols:
            cols.append(new_date_col)

        # Drop the legacy column
        df.drop(columns=[old_date_col], inplace=True)
        cols = [c for c in cols if c != old_date_col]

    # 2) Keep columns that exist
    keep_cols_used = [c for c in KEEP_COLUMNS if c in cols]
    missing_keep_cols = [c for c in KEEP_COLUMNS if c not in cols]

    # 3) Drop explicit + prefix-based drops (only if present)
    drop_cols_used = [c for c in DROP_COLUMNS_EXPLICIT if c in cols]
    drop_cols_used += [c for c in cols if c.startswith(DROP_PREFIXES)]

    # 4) Anything not kept or dropped is "unused" (review bucket)
    keep_set = set(keep_cols_used)
    drop_set = set(drop_cols_used)
    remaining_unused_cols = [c for c in cols if (c not in keep_set and c not in drop_set)]

    # 4) Build pruned df
    df_pruned = df[keep_cols_used].copy()



    report = {
        "keep_cols_used": keep_cols_used,
        "drop_cols_used": sorted(list(drop_set)),
        "missing_keep_cols": missing_keep_cols,
        "remaining_unused_cols": remaining_unused_cols,
    }

    return df_pruned, report

def get_available_markets(df: pd.DataFrame, market_col: str = DEFAULT_MARKET_COL,split_token: str = " - ",) -> list[str]:
    """
    Return sorted unique market name prefixes from the COT report

    A "prefix" is the portion before the first `" - "` separator.
    Example:
        "NASDAQ-100 Consolidated - CHICAGO MERCANTILE EXCHANGE" -> "NASDAQ-100 CONSOLIDATED"

    Why this exists:
    - COT datasets contain exchange suffixes; for user lookups it's convenient to validate
      against stable prefixes first.

    Parameters
    ----------
    df : pd.DataFrame
        Input COT dataset.
    market_col : str
        Column containing market names.
    split_token : str
        Token used to split prefix from exchange suffix.

    Returns
    -------
    list[str]
        Sorted, unique market prefixes (uppercased).

    Raises
    ------
    ValueError
        If `market_col` is missing.
    """
    require_columns(df, [market_col], context="get_available_markets")

    s = df[market_col].dropna().astype(str)
    # vectorized split for speed
    prefixes = s.str.split(split_token, n=1, expand=True)[0].str.strip().str.upper()
    prefixes = prefixes[prefixes.ne("")]

    return sorted(prefixes.unique().tolist())

def get_market_data(
    df: pd.DataFrame,
    market_query: str,
    allow_multiple: bool = False
) -> pd.DataFrame:
    """
    Return COT data for a given market using case-insensitive / partial matching.

    Parameters
    ----------
    df : pd.DataFrame
        Pruned COT dataframe.
    market_query : str
        Partial or full market name (e.g. 'NASDAQ', 'E-MINI S&P 500').
    allow_multiple : bool
        If False (default), raises if multiple markets match the query.

    Returns
    -------
    pd.DataFrame
        Market-filtered dataframe.
    """
    require_columns(df, [DEFAULT_MARKET_COL], context="get_market_data")
    require_columns(df, [DEFAULT_DATE_COL], context="get_market_data")

    q = market_query.lower().strip()

    matches = df[DEFAULT_MARKET_COL].str.lower().str.contains(q, regex=False)
    d = df[matches].copy()

    if d.empty:
        raise ValueError(f"No markets matched query: '{market_query}'")
    # Get
    matched_markets = sorted(d[DEFAULT_MARKET_COL].str.strip().str.upper().unique())

    if len(matched_markets) > 1 and not allow_multiple:
        raise ValueError(
            f"Query '{market_query}' matched multiple markets:\n"
            + "\n".join(matched_markets)
            + "\n\nBe more specific or set allow_multiple=True."
        )

    d = d.sort_values("Report_Date_as_YYYY-MM-DD")
    return d.reset_index(drop=True)


