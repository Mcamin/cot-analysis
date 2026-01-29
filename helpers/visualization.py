import matplotlib.pyplot as plt
from typing import Optional, Union, Iterable, Literal

import pandas as pd

# Matplotlib defaults (keep simple & readable)
plt.rcParams["figure.figsize"] = (12, 5)
plt.rcParams["axes.grid"] = True


GroupName = Literal["LevMoney", "AssetMgr", "Dealer"]

GROUP_TO_COL = {
    "LevMoney": "LevMoney_Net_%OI",
    "AssetMgr": "AssetMgr_Net_%OI",
    "Dealer": "Dealer_Net_%OI",
}

def plot_net_pct_oi(
    d: pd.DataFrame,
    market: str,
    groups: Optional[Union[GroupName, Iterable[GroupName]]] = None,
    *,
    date_col: str = "Report_Date_as_YYYY-MM-DD",
    market_col: str = "Market_and_Exchange_Names",
    title: Optional[str] = None,
    figsize: tuple[int, int] = (10, 4),
    show_zero_line: bool = True,
) -> None:
    """
    Plot Net Positioning as % of Open Interest (%OI) for a given market.

    Parameters
    ----------
    d : pd.DataFrame
        DataFrame containing COT-derived columns including:
        - market_col (default 'Market_and_Exchange_Names')
        - date_col (default 'Report_Date_as_YYYY-MM-DD')
        - one or more of:
            'LevMoney_Net_%OI', 'AssetMgr_Net_%OI', 'Dealer_Net_%OI'

    market : str
        Exact value in market_col to filter for (e.g. 'NASDAQ-100 STOCK INDEX - CHICAGO MERCANTILE EXCHANGE').

    groups : None | str | iterable of str, default None
        Which participant group(s) to plot.
        - None: plot all available groups (LevMoney, AssetMgr, Dealer)
        - "LevMoney" | "AssetMgr" | "Dealer": plot only that one
        - ["LevMoney", "Dealer"]: plot a subset

    date_col : str
        Name of the date column.

    market_col : str
        Name of the market column.

    title : str | None
        Custom chart title. If None, a default is generated.

    figsize : tuple
        Figure size.

    show_zero_line : bool
        Draw horizontal line at 0 for quick long/short dominance reference.

    Notes
    -----
    - Net %OI can be negative (net short) or positive (net long).
    - Open Interest itself is never negative; this is *net positioning as a % of OI*.
    """

    # --- filter market ---
    x = d.loc[d[market_col] == market].copy()
    if x.empty:
        raise ValueError(f"Market '{market}' not found in dataframe column '{market_col}'.")

    # --- parse / sort dates safely ---
    x[date_col] = pd.to_datetime(x[date_col], errors="coerce")
    x = x.dropna(subset=[date_col]).sort_values(date_col)

    # --- decide which groups to plot ---
    if groups is None:
        chosen_groups = list(GROUP_TO_COL.keys())  # all
    elif isinstance(groups, str):
        chosen_groups = [groups]
    else:
        chosen_groups = list(groups)

    # validate group names
    bad = [g for g in chosen_groups if g not in GROUP_TO_COL]
    if bad:
        raise ValueError(f"Unknown group(s): {bad}. Valid: {list(GROUP_TO_COL.keys())}")

    # only plot groups that exist as columns
    missing_cols = [GROUP_TO_COL[g] for g in chosen_groups if GROUP_TO_COL[g] not in x.columns]
    if missing_cols:
        raise ValueError(f"Missing required column(s) for selected groups: {missing_cols}")

    # --- plot ---
    fig, ax = plt.subplots(figsize=figsize)

    for g in chosen_groups:
        col = GROUP_TO_COL[g]
        ax.plot(x[date_col], x[col], label=f"{g} Net %OI")

    if show_zero_line:
        ax.axhline(0, linewidth=1)

    chart_title = title or f"{market}\nNet Positioning as % of Open Interest"
    ax.set_title(chart_title)
    ax.set_ylabel("Net %OI")
    ax.legend()
    plt.tight_layout()
    plt.show()


def plot_flow_impulse(d: pd.DataFrame, market: str):
    x = d[d["Market_and_Exchange_Names"] == market].sort_values(
        "Report_Date_as_YYYY-MM-DD"
    )
    if x.empty:
        raise ValueError("Market not found in dataframe.")

    fig, ax = plt.subplots(figsize=(10,4))
    ax.bar(x["Report_Date_as_YYYY-MM-DD"], x["LevMoney_Net_WoW"], label="Lev Money Net WoW")
    ax.axhline(0, linewidth=1)
    ax.set_title(f"{market}\nLev Money Flow Impulse (WoW Change in Net)")
    ax.set_ylabel("Δ Net (contracts)")
    ax.legend()
    plt.tight_layout()
    plt.show()


def plot_family_compare(d: pd.DataFrame, keyword: str, metric="LevMoney_Net_%OI"):
    fam = d[d["Market_and_Exchange_Names"].str.upper().str.contains(keyword.upper(), na=False)].copy()
    if fam.empty:
        raise ValueError("No matches for keyword.")

    pivot = fam.pivot_table(index="Report_Date_as_YYYY-MM-DD", columns="Market_and_Exchange_Names", values=metric, aggfunc="last")

    fig, ax = plt.subplots(figsize=(10,4))
    for col in pivot.columns:
        ax.plot(pivot.index, pivot[col], label=col.split(" - ")[0][:40])
    ax.axhline(0, linewidth=1)
    ax.set_title(f"{keyword.upper()} family — {metric}")
    ax.set_ylabel(metric)
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.show()

def add_crowding(d: pd.DataFrame, col="LevMoney_Net_%OI", w=156):
    d = d.copy().sort_values("Report_Date_as_YYYY-MM-DD")
    r = d[col].rolling(w)
    d[f"{col}_z{w}"] = (d[col] - r.mean()) / r.std(ddof=0)
    d[f"{col}_pct{w}"] = d[col].rolling(w).apply(
        lambda x: pd.Series(x).rank(pct=True).iloc[-1], raw=False
    )
    return d

def plot_flow_impulse(df_feat: pd.DataFrame, market: str):
    x = df_feat[
        (df_feat["market"] == market) &
        (df_feat["group"] == "Leveraged Money")
        ].sort_values("date")

    if x.empty:
        return

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.bar(x["date"], x["net_change"], color='blue', alpha=0.6, label="Lev Money Net WoW Change")
    ax.axhline(0, color='black', linewidth=1)
    ax.set_title(f"{market}\nLeveraged Money Flow Impulse (WoW Change in Net)")
    ax.set_ylabel("Δ Net (contracts)")
    ax.legend()
    plt.tight_layout()
    plt.show()


