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
│   ├── COT_reports.ipynb     # Primary analysis workflow and visualization.
│   └── dataset/              # Local storage for downloaded COT data zips (2010-2026).
├── docs/
│   └── COT_DATA_DICTIONARY.md # Reference for CFTC column definitions.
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
- Pandas, NumPy, Matplotlib

### Setup
1. Clone the repository.
2. Install dependencies (recommended to use a virtual environment):
   ```bash
   pip install pandas numpy matplotlib
   ```

### Usage
1.  **Launch the Notebook**: Open `notebooks/COT_reports.ipynb`.
2.  **Download Data**: Run the initial cells to fetch COT reports (defaults to 2010-2026).
3.  **Analyze Markets**: Use the `get_market_data` helper to focus on specific instruments (e.g., "NASDAQ-100 CONSOLIDATED").
4.  **Generate Bias**: Execute the `cot_weekly_bias_engine` to see institutional sentiment breakdown.

## 📊 Data Source
Data is sourced directly from the **Commodity Futures Trading Commission (CFTC)** Commitment of Traders reports. The tool specifically targets the Disaggregated and TFF reports to distinguish between institutional commercial and non-commercial participants.

---
*Note: This tool is for informational purposes only. Trading involves significant risk.*
