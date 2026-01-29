# Column Dictionary (COT Disaggregated, Futures-Only)

This file matches the **CFTC Commitments of Traders (COT) “Disaggregated” format** (participant groups like Dealer / Asset Manager / Leveraged Money / Other Reportables) and the sample rows indicate **`FutOnly`** (futures-only, not futures+options combined).
Units are generally **number of futures contracts** unless noted. Percent fields are **percent of open interest**.
## 1) Identifiers & Dates
- **Market_and_Exchange_Names**: Market name plus exchange (human-readable), e.g., `CANADIAN DOLLAR - CHICAGO MERCANTILE EXCHANGE`.
- **As_of_Date_In_Form_YYMMDD**: Report ‘as of’ date in `YYMMDD` integer format (same information as the YYYY-MM-DD field).
- **Report_Date_as_YYYY-MM-DD**: Report ‘as of’ date in ISO format `YYYY-MM-DD` (the key weekly timestamp).
- **CFTC_Contract_Market_Code**: CFTC contract market code identifying the specific futures market.
- **CFTC_Market_Code**: Exchange/market code (e.g., CME).
- **CFTC_Region_Code**: CFTC region code (numeric; used for internal classification).
- **CFTC_Commodity_Code**: CFTC commodity code for the instrument.

## 2) Open Interest
- **Open_Interest_All**: Total open interest (all positions) in contracts for the market on the report date.
- **Change_in_Open_Interest_All**: Week-over-week change in total open interest (contracts).
- **Pct_of_Open_Interest_All**: Sanity-check field showing 100% in most datasets (represents total OI coverage). Depending on source formatting, it may be included as a constant reference.

## 3) Positions by Participant Group (Contracts)
Each participant group reports **Long**, **Short**, and sometimes **Spreading** (a long & short position held simultaneously, typically part of a spread/relative-value strategy).

### Dealer
_Dealers / intermediaries (often hedging client flow, market-making, or facilitating risk transfer)._
- **Dealer_Positions_Long_All**: Long positions (contracts).
- **Dealer_Positions_Short_All**: Short positions (contracts).
- **Dealer_Positions_Spread_All**: Spreading positions (contracts) — long & short simultaneously.

### Asset Mgr
_Asset Managers / Institutional (often longer-term directional or hedging overlays)._
- **Asset_Mgr_Positions_Long_All**: Long positions (contracts).
- **Asset_Mgr_Positions_Short_All**: Short positions (contracts).
- **Asset_Mgr_Positions_Spread_All**: Spreading positions (contracts) — long & short simultaneously.

### Lev Money
_Leveraged Money (hedge funds / CTAs / other leveraged spec)._
- **Lev_Money_Positions_Long_All**: Long positions (contracts).
- **Lev_Money_Positions_Short_All**: Short positions (contracts).
- **Lev_Money_Positions_Spread_All**: Spreading positions (contracts) — long & short simultaneously.

### Other Rept
_Other Reportables (reporting entities not classified above)._
- **Other_Rept_Positions_Long_All**: Long positions (contracts).
- **Other_Rept_Positions_Short_All**: Short positions (contracts).
- **Other_Rept_Positions_Spread_All**: Spreading positions (contracts) — long & short simultaneously.

### Total Reportables
- **Tot_Rept_Positions_Long_All**: Total reportable long positions.
- **Tot_Rept_Positions_Short_All**: Total reportable short positions.

### Non-Reportables
- **NonRept_Positions_Long_All**: Estimated non-reportable long positions.
- **NonRept_Positions_Short_All**: Estimated non-reportable short positions.

## 4) Weekly Changes in Positions (Δ Contracts vs prior report)
These columns show the **week-over-week change** in each position bucket.
- **Change_in_Dealer_Long_All**: Dealer long positions change (contracts).
- **Change_in_Dealer_Short_All**: Dealer short positions change (contracts).
- **Change_in_Dealer_Spread_All**: Dealer spreading positions change (contracts).
- **Change_in_Asset_Mgr_Long_All**: Asset Manager long change (contracts).
- **Change_in_Asset_Mgr_Short_All**: Asset Manager short change (contracts).
- **Change_in_Asset_Mgr_Spread_All**: Asset Manager spread change (contracts).
- **Change_in_Lev_Money_Long_All**: Leveraged Money long change (contracts).
- **Change_in_Lev_Money_Short_All**: Leveraged Money short change (contracts).
- **Change_in_Lev_Money_Spread_All**: Leveraged Money spread change (contracts).
- **Change_in_Other_Rept_Long_All**: Other Reportables long change (contracts).
- **Change_in_Other_Rept_Short_All**: Other Reportables short change (contracts).
- **Change_in_Other_Rept_Spread_All**: Other Reportables spread change (contracts).
- **Change_in_Tot_Rept_Long_All**: Total reportables long change (contracts).
- **Change_in_Tot_Rept_Short_All**: Total reportables short change (contracts).
- **Change_in_NonRept_Long_All**: Non-reportables long change (contracts).
- **Change_in_NonRept_Short_All**: Non-reportables short change (contracts).

## 5) Positions as % of Open Interest
These are the same position buckets expressed as **percent of total open interest**.
- **Pct_of_OI_Dealer_Long_All**: Dealer long as % of OI.
- **Pct_of_OI_Dealer_Short_All**: Dealer short as % of OI.
- **Pct_of_OI_Dealer_Spread_All**: Dealer spreading as % of OI.
- **Pct_of_OI_Asset_Mgr_Long_All**: Asset Manager long as % of OI.
- **Pct_of_OI_Asset_Mgr_Short_All**: Asset Manager short as % of OI.
- **Pct_of_OI_Asset_Mgr_Spread_All**: Asset Manager spreading as % of OI.
- **Pct_of_OI_Lev_Money_Long_All**: Leveraged Money long as % of OI.
- **Pct_of_OI_Lev_Money_Short_All**: Leveraged Money short as % of OI.
- **Pct_of_OI_Lev_Money_Spread_All**: Leveraged Money spreading as % of OI.
- **Pct_of_OI_Other_Rept_Long_All**: Other Reportables long as % of OI.
- **Pct_of_OI_Other_Rept_Short_All**: Other Reportables short as % of OI.
- **Pct_of_OI_Other_Rept_Spread_All**: Other Reportables spreading as % of OI.
- **Pct_of_OI_Tot_Rept_Long_All**: Total reportables long as % of OI.
- **Pct_of_OI_Tot_Rept_Short_All**: Total reportables short as % of OI.
- **Pct_of_OI_NonRept_Long_All**: Non-reportables long as % of OI.
- **Pct_of_OI_NonRept_Short_All**: Non-reportables short as % of OI.

## 6) Trader Counts (Number of Traders)
Counts of unique reporting entities with positions in each bucket.
- **Traders_Tot_All**: Total number of reporting entities in the market (all reportables).
- **Traders_Dealer_Long_All**: Number of dealers holding longs.
- **Traders_Dealer_Short_All**: Number of dealers holding shorts.
- **Traders_Dealer_Spread_All**: Number of dealers in spreading positions.
- **Traders_Asset_Mgr_Long_All**: Number of asset managers holding longs.
- **Traders_Asset_Mgr_Short_All**: Number of asset managers holding shorts.
- **Traders_Asset_Mgr_Spread_All**: Number of asset managers in spreading.
- **Traders_Lev_Money_Long_All**: Number of leveraged money holding longs.
- **Traders_Lev_Money_Short_All**: Number of leveraged money holding shorts.
- **Traders_Lev_Money_Spread_All**: Number of leveraged money in spreading.
- **Traders_Other_Rept_Long_All**: Number of other reportables holding longs.
- **Traders_Other_Rept_Short_All**: Number of other reportables holding shorts.
- **Traders_Other_Rept_Spread_All**: Number of other reportables in spreading.
- **Traders_Tot_Rept_Long_All**: Number of total reportables holding longs.
- **Traders_Tot_Rept_Short_All**: Number of total reportables holding shorts.

## 7) Concentration Ratios (Largest Traders)
These show how concentrated positions are among the largest traders.
- **Gross concentration**: share of all longs/shorts held by the largest traders on that side.
- **Net concentration**: share of net positions held by the largest traders (directional concentration).
- **Conc_Gross_LE_4_TDR_Long_All**: % of gross long positions held by the largest 4 traders.
- **Conc_Gross_LE_4_TDR_Short_All**: % of gross short positions held by the largest 4 traders.
- **Conc_Gross_LE_8_TDR_Long_All**: % of gross long positions held by the largest 8 traders.
- **Conc_Gross_LE_8_TDR_Short_All**: % of gross short positions held by the largest 8 traders.
- **Conc_Net_LE_4_TDR_Long_All**: % of net long concentration attributable to the largest 4 traders.
- **Conc_Net_LE_4_TDR_Short_All**: % of net short concentration attributable to the largest 4 traders.
- **Conc_Net_LE_8_TDR_Long_All**: % of net long concentration attributable to the largest 8 traders.
- **Conc_Net_LE_8_TDR_Short_All**: % of net short concentration attributable to the largest 8 traders.

## 8) Contract Metadata / Quote Codes
- **Contract_Units**: Contract sizing description (e.g., `CONTRACTS OF CAD 100,000`).
- **CFTC_Contract_Market_Code_Quotes**: Same market code used in quote tables/metadata joins.
- **CFTC_Market_Code_Quotes**: Exchange/market code used in quote tables/metadata joins.
- **CFTC_Commodity_Code_Quotes**: Commodity code used in quote tables/metadata joins.
- **CFTC_SubGroup_Code**: Subgroup classification code (used for grouping markets).
- **FutOnly_or_Combined**: Indicates whether the dataset row is **Futures Only** (`FutOnly`) or **Futures + Options Combined**.

---
## Practical Trading Interpretation (quick)
- **Dealers**: often behave as the other side of risk transfer; context-dependent (not simply “bullish/bearish”).
- **Asset Managers**: can reflect slower-moving institutional positioning.
- **Leveraged Money**: tends to represent faster/active speculative positioning (often useful for swing bias + squeeze risk).
- **Other Reportables**: mixed bag; use as supporting context.
- **Non-reportables**: small traders; best used as a sentiment/extreme indicator, not a standalone signal.
