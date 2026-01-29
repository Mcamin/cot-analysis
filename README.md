# COT Analysis Workspace

A professional-grade toolkit for downloading, cleaning, and analyzing CFTC Commitment of Traders (COT) reports. This project focuses on the "Traders in Financial Futures" (TFF) and Disaggregated COT reports, providing automated feature engineering, market-level sentiment analysis, and directional bias scoring.

## 🚀 Overview

The **COT Analysis Workspace** streamlines the workflow of transforming raw CFTC data into actionable trading insights. It handles legacy data format inconsistencies, calculates institutional positioning metrics, and generates a quantitative "Bias Score" based on momentum and crowding risk.

## 📂 Project Structure

```text
cot-analysis/
├── config/
│   └── settings.py           # Core configuration: column mappings, weights, and thresholds.
├── helpers/
│   ├── bias.py               # Directional scoring engine and bias calculation logic.
│   ├── cot_helpers.py        # Data pruning, market filtering, and legacy date handling.
│   ├── fear_and_greed_index.py # (Optional) Utilities for market sentiment integration.
│   ├── features.py           # Feature engineering: z-scores, percentile ranks, and regime labels.
│   ├── transform.py          # Long-format data reshaping (Canonical COT format).
│   └── utils.py              # Data validation and safe numeric coercion.
├── notebooks/
│   └──  COT_reports.ipynb     # Primary analysis workflow and visualization.
├── docs/
│   ├── COT_DATA_DICTIONARY.md # Reference for CFTC column definitions.
│   └── COT_CONCEPTS_AND_FEATURES.md # Explanation of participants, terms, and feature engineering.
└── README.md                 # Project documentation.
```

## ✨ Key Features

-   **Automated Data Pruning**: Intelligently strips 100+ columns down to core trading-relevant metrics.
-   **Legacy Data Support**: Automatically merges and fixes date formats (e.g., `MM_DD_YYYY` to `YYYY-MM-DD`) found in older datasets.
-   **Canonical Reshaping**: Converts wide-format CFTC data into a long-format "Canonical" schema for easier multi-group analysis.
-   **Quantitative Features**:
    -   **Net Positioning**: Calculations for Dealers, Asset Managers, and Leveraged Money.
    -   **Rolling Statistics**: 52-week Z-Scores and Percentile Ranks for positioning extremity.
    -   **Market Regimes**: Automated labeling (e.g., "Long Build-Up", "Short Covering") based on positioning changes.
-   **Weekly Bias Engine**: A weighted scoring system that produces a Bullish/Bearish/Neutral outlook with a confidence score (0-10).

## 🛠️ Getting Started

### Prerequisites
- Python 3.8+
- Pandas, NumPy, Matplotlib, Yahoo Finance

### Setup
1. Clone the repository.
2. Install dependencies (recommended to use a virtual environment):
   ```bash
   pip install pandas numpy matplotlib cftc-cot yfinance
   ```

### Usage
1.  **Launch the Notebook**: Open `notebooks/COT_reports.ipynb`.
2.  **Download Data**: Run the initial cells to fetch COT reports (defaults to 2010-2026).
3.  **Analyze Markets**: Use the `get_market_data` helper to focus on specific instruments (e.g., "NASDAQ-100 CONSOLIDATED").
4.  **Generate Bias**: Execute the `cot_weekly_bias_engine` to see institutional sentiment breakdown.

## Core API & Utility Reference

This project is powered by a modular suite of helpers designed for high-performance COT analysis.

### `helpers/cot_helpers.py` (Data Management)
- **`prune_cot_columns(df)`**: Strips 100+ raw CFTC columns down to a stable, trading-relevant subset. Handles legacy date format normalization.
- **`get_available_markets(df)`**: Builds a validated list of unique market prefixes (e.g., "NASDAQ-100") for easier lookup.
- **`get_market_data(df, query)`**: Case-insensitive substring matching to extract specific contract data (e.g., matching "GOLD" to "GOLD - COMMODITY EXCHANGE").

### `helpers/transform.py` (Reshaping)
- **`make_cot_canonical(df, groups)`**: Transforms wide-format CFTC data into a long-format "Canonical" schema, aligning multiple participant groups into a uniform structure.

### `helpers/features.py` (Quantitative Analysis)
- **`build_features(df_canonical)`**: The primary pipeline. Calculates z-scores, percentile ranks, and automatically assigns market regime labels (e.g., "Short Covering").
- **`add_positioning_stats(df)`**: Adds rolling 52-week statistical benchmarks to gauge positioning extremity.
- **`latest_snapshot(df)`**: Extracts the most recent week's data for all markets, sorted by crowding risk.

### `helpers/bias.py` (Scoring Engine)
- **`cot_weekly_bias_engine(df_features, market, date)`**: Processes engineered features through a weighted logic gate to produce a final Bullish/Bearish/Neutral bias and a 0-10 confidence score.
- **`group_direction_score(row)`**: The underlying logic that converts individual group positioning and momentum into a raw directional component.

### `helpers/utils.py` (Validation & Safety)
- **`coerce_cot_numeric(df)`**: Robustly converts raw string data (with commas/whitespace) into clean numeric formats for arithmetic operations.
- **`require_columns(df, cols)`**: Internal validator to ensure required data fields are present before processing.

### `helpers/fear_and_greed_index.py` (Sentiment Integration)
- **`get_fear_greed_index()`**: Fetches the latest CNN Fear & Greed score as a secondary sentiment overlay.
- **`get_fear_greed_history()`**: Retrieves historical sentiment data for correlation analysis.

## 📊 Data Source
Data is sourced directly from the **Commodity Futures Trading Commission (CFTC)** Commitment of Traders reports. The tool specifically targets the Disaggregated and TFF reports to distinguish between institutional commercial and non-commercial participants.

---
*Note: This tool is for informational purposes only. Trading involves significant risk.*
