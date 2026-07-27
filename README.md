# Capstone Project I — Mutual Fund Analytics

## Day 1 — Project Setup + Data Ingestion (ETL)

### Folder structure
```
mutual-fund-analytics/
├── data/
│   ├── raw/            # place your 10 provided CSVs + fetched NAV CSVs here
│   └── processed/       # cleaned/transformed data goes here (Day 2+)
├── notebooks/           # exploratory Jupyter notebooks
├── sql/                 # SQL scripts / queries
├── dashboard/            # dashboard app files (later day)
├── reports/              # generated summaries, e.g. data quality report
├── data_ingestion.py
├── live_nav_fetch.py
├── requirements.txt
└── README.md
```

### Setup
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Run Day 1 scripts

1. Place the 10 provided CSVs into `data/raw/`.
2. Fetch live NAV data:
   ```bash
   python live_nav_fetch.py
   ```
   This saves one CSV per scheme (HDFC Top 100, SBI Bluechip, ICICI Bluechip,
   Nippon Large Cap, Axis Bluechip, Kotak Bluechip) plus a combined file, all
   into `data/raw/`.
3. Run ingestion, exploration, and validation:
   ```bash
   python data_ingestion.py
   ```
   This prints shape/dtypes/head for every CSV, explores the fund master
   file, validates AMFI codes against `nav_history`, and writes
   `reports/day1_data_quality_summary.md`.

### Before running `data_ingestion.py`
Open the file and confirm these match your actual dataset:
- `FUND_MASTER_FILE`, `NAV_HISTORY_FILE` (filenames)
- `AMFI_CODE_COL_IN_MASTER`, `AMFI_CODE_COL_IN_NAV`, `FUND_HOUSE_COL`,
  `CATEGORY_COL`, `SUB_CATEGORY_COL`, `RISK_GRADE_COL` (column names)

### Git
```bash
git init
git add .
git commit -m "Day 1: Data ingestion complete"
git remote add origin <your-repo-url>
git push -u origin main
```
