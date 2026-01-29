# COT Reports Workspace

Utilities and notebooks for downloading, cleaning, and exploring CFTC Commitment of Traders (COT) data.

## Contents
- `COT_reports.ipynb`: primary notebook workflow for loading data, feature engineering, and market-level analysis.
- `helpers/cftc_cot.py`: CFTC download helpers (including year-range pulls).
- `helpers/cot.py`: helper functions for downloading and parsing COT datasets (includes `cot_year_range`).

## Quick Start
1. Open `COT_reports.ipynb` (or `COT_reports.py.ipynb`).
2. Run the setup cell to import dependencies.
3. Run the data loading and analysis cells.

## Notes
- Data source: CFTC Commitment of Traders reports.
- Network access is required to download data.
