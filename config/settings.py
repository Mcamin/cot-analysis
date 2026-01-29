# =========================
# Columns to KEEP (core)
# =========================

KEEP_IDENTIFIERS = [
    "Report_Date_as_YYYY-MM-DD",
    "Market_and_Exchange_Names",
    "CFTC_Contract_Market_Code",
    "CFTC_Commodity_Code",
    "FutOnly_or_Combined",
]

KEEP_OPEN_INTEREST = [
    "Open_Interest_All",
    "Change_in_Open_Interest_All",
]

# Directional positioning (contracts)
KEEP_POSITIONS = [
    # Dealers
    "Dealer_Positions_Long_All",
    "Dealer_Positions_Short_All",

    # Asset Managers
    "Asset_Mgr_Positions_Long_All",
    "Asset_Mgr_Positions_Short_All",

    # Leveraged Money
    "Lev_Money_Positions_Long_All",
    "Lev_Money_Positions_Short_All",

    # Other Reportables
    "Other_Rept_Positions_Long_All",
    "Other_Rept_Positions_Short_All",

    # Non-Reportables (small traders)
    "NonRept_Positions_Long_All",
    "NonRept_Positions_Short_All",
]

# Weekly changes (acceleration is edge)
KEEP_WEEKLY_CHANGES = [
    # Dealers
    "Change_in_Dealer_Long_All",
    "Change_in_Dealer_Short_All",

    # Asset Managers
    "Change_in_Asset_Mgr_Long_All",
    "Change_in_Asset_Mgr_Short_All",

    # Leveraged Money
    "Change_in_Lev_Money_Long_All",
    "Change_in_Lev_Money_Short_All",

    # Other Reportables
    "Change_in_Other_Rept_Long_All",
    "Change_in_Other_Rept_Short_All",

    # Non-Reportables
    "Change_in_NonRept_Long_All",
    "Change_in_NonRept_Short_All",
]

# Optional normalization helpers (keep if present)
KEEP_PCT_OI = [
    "Pct_of_OI_Dealer_Long_All",
    "Pct_of_OI_Dealer_Short_All",
    "Pct_of_OI_Asset_Mgr_Long_All",
    "Pct_of_OI_Asset_Mgr_Short_All",
    "Pct_of_OI_Lev_Money_Long_All",
    "Pct_of_OI_Lev_Money_Short_All",
    "Pct_of_OI_Other_Rept_Long_All",
    "Pct_of_OI_Other_Rept_Short_All",
    "Pct_of_OI_NonRept_Long_All",
    "Pct_of_OI_NonRept_Short_All",
]

KEEP_UNUSED_RECOMMENDED = [
    "Tot_Rept_Positions_Long_All",
    "Tot_Rept_Positions_Short_All",
    "Change_in_Tot_Rept_Long_All",
    "Change_in_Tot_Rept_Short_All",
    "Pct_of_OI_Tot_Rept_Long_All",
    "Pct_of_OI_Tot_Rept_Short_All",
]
# Data integrity checks (reportables + nonreportables should reconcile OI)
#“Big money” aggregation view (Total Reportables often cleaner than split buckets in some markets)

KEEP_COLUMNS = (
    KEEP_IDENTIFIERS
    + KEEP_OPEN_INTEREST
    + KEEP_POSITIONS
    + KEEP_WEEKLY_CHANGES
    + KEEP_PCT_OI
    + KEEP_UNUSED_RECOMMENDED
)

# =========================
# What to DROP (rules)
# =========================

# Always drop these if present
DROP_ALWAYS = [
    "As_of_Date_In_Form_YYMMDD",    # redundant date
    "Pct_of_Open_Interest_All", # This one is typically redundant / constant and doesn’t add signal:

]

# Usually drop spreads for v1 directional pipeline (we can re-add later)
DROP_SPREADS = [
    "Dealer_Positions_Spread_All",
    "Asset_Mgr_Positions_Spread_All",
    "Lev_Money_Positions_Spread_All",
    "Other_Rept_Positions_Spread_All",
    "Change_in_Dealer_Spread_All",
    "Change_in_Asset_Mgr_Spread_All",
    "Change_in_Lev_Money_Spread_All",
    "Change_in_Other_Rept_Spread_All",
    "Pct_of_OI_Dealer_Spread_All",
    "Pct_of_OI_Asset_Mgr_Spread_All",
    "Pct_of_OI_Lev_Money_Spread_All",
    "Pct_of_OI_Other_Rept_Spread_All",
]

# Drop trader counts + concentration columns (advanced, low short-term trading value)
DROP_PREFIXES = (
    "Traders_",   # trader counts
    "Conc_",      # concentration ratios
)

# Mostly metadata / join helpers (not signal)
DROP_METADATA = [
    "Contract_Units",
    "CFTC_Contract_Market_Code_Quotes",
    "CFTC_Market_Code",
    "CFTC_Market_Code_Quotes",
    "CFTC_Commodity_Code_Quotes",
    "CFTC_SubGroup_Code",
    "CFTC_Region_Code",
]

DROP_COLUMNS_EXPLICIT = DROP_ALWAYS + DROP_SPREADS + DROP_METADATA

# -------------------------
# Default column names
# -------------------------
DEFAULT_MARKET_COL = "Market_and_Exchange_Names"
DEFAULT_DATE_COL = "Report_Date_as_YYYY-MM-DD"

# -------------------------
# Feature parameters
# -------------------------
ROLLING_LOOKBACK = 52       # weeks
MIN_PERIODS = 26            # weeks
EXTREME_PCT = 0.70          # top/bottom 30%

# -------------------------
# Group weights (bias engine)
# -------------------------
GROUP_WEIGHTS = {
    "Leveraged Money": 1.0,
    "Asset Manager": 0.8,
    "Dealer": 0.4,
    "Other Reportables": 0.3,
    "Non-Reportables": 0.2,
}

# -------------------------
# COT group column mapping
# (Disaggregated Futures-Only format)
# -------------------------
COT_GROUPS = {
    "Dealer": {
        "long": "Dealer_Positions_Long_All",
        "short": "Dealer_Positions_Short_All",
        "change_long": "Change_in_Dealer_Long_All",
        "change_short": "Change_in_Dealer_Short_All",
        "pct_long": "Pct_of_OI_Dealer_Long_All",
        "pct_short": "Pct_of_OI_Dealer_Short_All",
    },
    "Asset Manager": {
        "long": "Asset_Mgr_Positions_Long_All",
        "short": "Asset_Mgr_Positions_Short_All",
        "change_long": "Change_in_Asset_Mgr_Long_All",
        "change_short": "Change_in_Asset_Mgr_Short_All",
        "pct_long": "Pct_of_OI_Asset_Mgr_Long_All",
        "pct_short": "Pct_of_OI_Asset_Mgr_Short_All",
    },
    "Leveraged Money": {
        "long": "Lev_Money_Positions_Long_All",
        "short": "Lev_Money_Positions_Short_All",
        "change_long": "Change_in_Lev_Money_Long_All",
        "change_short": "Change_in_Lev_Money_Short_All",
        "pct_long": "Pct_of_OI_Lev_Money_Long_All",
        "pct_short": "Pct_of_OI_Lev_Money_Short_All",
    },
    "Other Reportables": {
        "long": "Other_Rept_Positions_Long_All",
        "short": "Other_Rept_Positions_Short_All",
        "change_long": "Change_in_Other_Rept_Long_All",
        "change_short": "Change_in_Other_Rept_Short_All",
        "pct_long": "Pct_of_OI_Other_Rept_Long_All",
        "pct_short": "Pct_of_OI_Other_Rept_Short_All",
    },
    "Non-Reportables": {
        "long": "NonRept_Positions_Long_All",
        "short": "NonRept_Positions_Short_All",
        "change_long": "Change_in_NonRept_Long_All",
        "change_short": "Change_in_NonRept_Short_All",
        "pct_long": "Pct_of_OI_NonRept_Long_All",
        "pct_short": "Pct_of_OI_NonRept_Short_All",
    },
}
# -------------------------
# Fear and GREED index config
# -------------------------
CNN_FG_URL = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://edition.cnn.com/",
}