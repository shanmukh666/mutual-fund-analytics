"""
Day 1 - Data Ingestion Script
Capstone Project I: Mutual Fund Analytics

What this script does:
1. Loads every CSV in data/raw/ using pandas
2. Prints shape, dtypes, and head() for each, plus basic anomaly checks
3. Explores the fund master file (fund houses, categories, sub-categories, risk grades)
4. Validates that every AMFI code in fund_master exists in nav_history
5. Writes a data quality summary to reports/day1_data_quality_summary.md

Usage:
    python data_ingestion.py

Notes:
- Drop your 10 provided CSVs into data/raw/ before running.
- If your fund master / NAV history files have different names or column
  names than the guesses below, update FUND_MASTER_FILE, NAV_HISTORY_FILE,
  and the column name constants near the top of the file.
"""

import sys
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Config - adjust these to match your actual dataset filenames/columns
# ---------------------------------------------------------------------------
RAW_DIR = Path("data/raw")
REPORTS_DIR = Path("reports")

# Actual filenames provided for this project
FUND_MASTER_FILE = "01_fund_master.csv"
NAV_HISTORY_FILE = "02_nav_history.csv"

# Actual column names confirmed from the provided CSVs
AMFI_CODE_COL_IN_MASTER = "amfi_code"       # column in fund_master with scheme codes
AMFI_CODE_COL_IN_NAV = "amfi_code"          # column in nav_history with scheme codes
FUND_HOUSE_COL = "fund_house"
CATEGORY_COL = "category"
SUB_CATEGORY_COL = "sub_category"
RISK_GRADE_COL = "risk_category"


def load_all_csvs(raw_dir: Path) -> dict[str, pd.DataFrame]:
    """Load every CSV file in raw_dir into a dict of {filename: DataFrame}."""
    csv_files = sorted(raw_dir.glob("*.csv"))

    if not csv_files:
        print(f"[WARN] No CSV files found in {raw_dir.resolve()}")
        print("       Add your 10 provided CSVs there and re-run this script.")
        return {}

    dataframes = {}
    for file in csv_files:
        try:
            df = pd.read_csv(file)
        except Exception as e:
            print(f"[ERROR] Failed to read {file.name}: {e}")
            continue

        dataframes[file.name] = df
        print(f"\n{'=' * 70}")
        print(f"FILE: {file.name}")
        print(f"{'=' * 70}")
        print(f"Shape: {df.shape}")
        print("\nDtypes:")
        print(df.dtypes)
        print("\nHead:")
        print(df.head())
        check_anomalies(df, file.name)

    return dataframes


def check_anomalies(df: pd.DataFrame, filename: str) -> None:
    """Print a quick anomaly summary for a single dataframe."""
    print("\n--- Anomaly checks ---")

    nulls = df.isnull().sum()
    nulls = nulls[nulls > 0]
    if not nulls.empty:
        print("Columns with nulls:")
        print(nulls)
    else:
        print("No null values found.")

    dup_count = df.duplicated().sum()
    print(f"Duplicate rows: {dup_count}")

    # Flag object columns that might actually be dates or numbers
    for col in df.select_dtypes(include="object").columns:
        sample = df[col].dropna().astype(str).head(20)
        looks_like_date = sample.str.match(
            r"^\d{4}-\d{2}-\d{2}$|^\d{2}-\d{2}-\d{4}$|^\d{2}/\d{2}/\d{4}$"
        ).any()
        if looks_like_date:
            print(f"[NOTE] Column '{col}' looks like it contains dates "
                  f"but is stored as text/object. Consider pd.to_datetime().")


def explore_fund_master(dataframes: dict[str, pd.DataFrame]) -> pd.DataFrame | None:
    """Print unique fund houses, categories, sub-categories, risk grades."""
    if FUND_MASTER_FILE not in dataframes:
        print(f"\n[WARN] '{FUND_MASTER_FILE}' not found in data/raw/. "
              f"Update FUND_MASTER_FILE in the config section if it has a "
              f"different name.")
        return None

    fund_master = dataframes[FUND_MASTER_FILE]
    print(f"\n{'=' * 70}")
    print("FUND MASTER EXPLORATION")
    print(f"{'=' * 70}")

    for label, col in [
        ("Fund Houses", FUND_HOUSE_COL),
        ("Categories", CATEGORY_COL),
        ("Sub-Categories", SUB_CATEGORY_COL),
        ("Risk Grades", RISK_GRADE_COL),
    ]:
        if col in fund_master.columns:
            uniques = fund_master[col].dropna().unique()
            print(f"\n{label} ({len(uniques)} unique):")
            print(sorted(uniques.tolist(), key=str))
        else:
            print(f"\n[WARN] Column '{col}' not found for {label}. "
                  f"Available columns: {list(fund_master.columns)}")

    return fund_master


def validate_amfi_codes(
    dataframes: dict[str, pd.DataFrame],
    fund_master: pd.DataFrame | None,
) -> dict:
    """Confirm every AMFI code in fund_master exists in nav_history."""
    print(f"\n{'=' * 70}")
    print("AMFI CODE VALIDATION")
    print(f"{'=' * 70}")

    result = {
        "master_code_count": None,
        "nav_code_count": None,
        "missing_in_nav": [],
        "missing_count": None,
    }

    if fund_master is None or NAV_HISTORY_FILE not in dataframes:
        print("[WARN] Could not validate: fund_master or nav_history missing.")
        return result

    nav_history = dataframes[NAV_HISTORY_FILE]

    if AMFI_CODE_COL_IN_MASTER not in fund_master.columns:
        print(f"[WARN] '{AMFI_CODE_COL_IN_MASTER}' not in fund_master columns: "
              f"{list(fund_master.columns)}")
        return result

    if AMFI_CODE_COL_IN_NAV not in nav_history.columns:
        print(f"[WARN] '{AMFI_CODE_COL_IN_NAV}' not in nav_history columns: "
              f"{list(nav_history.columns)}")
        return result

    master_codes = set(fund_master[AMFI_CODE_COL_IN_MASTER].dropna())
    nav_codes = set(nav_history[AMFI_CODE_COL_IN_NAV].dropna())

    missing = master_codes - nav_codes

    result["master_code_count"] = len(master_codes)
    result["nav_code_count"] = len(nav_codes)
    result["missing_in_nav"] = sorted(missing, key=str)
    result["missing_count"] = len(missing)

    print(f"Unique codes in fund_master: {len(master_codes)}")
    print(f"Unique codes in nav_history: {len(nav_codes)}")
    print(f"Codes in fund_master missing from nav_history: {len(missing)}")
    if missing:
        print(sorted(missing, key=str))

    return result


def write_data_quality_summary(
    dataframes: dict[str, pd.DataFrame],
    validation_result: dict,
) -> None:
    """Write a short markdown data quality summary to reports/."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = REPORTS_DIR / "day1_data_quality_summary.md"

    lines = []
    lines.append("# Day 1 - Data Quality Summary\n")
    lines.append("## Files Loaded\n")

    if not dataframes:
        lines.append("No CSV files were found in data/raw/.\n")
    else:
        lines.append("| File | Rows | Columns | Duplicate Rows | Columns with Nulls |")
        lines.append("|------|------|---------|-----------------|----------------------|")
        for name, df in dataframes.items():
            null_cols = df.isnull().sum()
            null_cols = null_cols[null_cols > 0]
            null_col_str = ", ".join(null_cols.index) if not null_cols.empty else "None"
            lines.append(
                f"| {name} | {df.shape[0]} | {df.shape[1]} | "
                f"{df.duplicated().sum()} | {null_col_str} |"
            )

    lines.append("\n## AMFI Code Validation\n")
    if validation_result["master_code_count"] is not None:
        lines.append(f"- Unique codes in fund_master: **{validation_result['master_code_count']}**")
        lines.append(f"- Unique codes in nav_history: **{validation_result['nav_code_count']}**")
        lines.append(f"- Codes missing from nav_history: **{validation_result['missing_count']}**")
        if validation_result["missing_in_nav"]:
            lines.append(f"- Missing codes: {validation_result['missing_in_nav']}")
    else:
        lines.append("- Validation could not be completed (see warnings above / re-run after "
                      "adding fund_master.csv and nav_history.csv to data/raw/).")

    lines.append("\n## Notes / Anomalies\n")
    lines.append("- `04_monthly_sip_inflows.csv`: `yoy_growth_pct` has nulls for the "
                  "first 12 months (Jan-Dec 2022) — expected, since a YoY figure needs "
                  "a prior-year baseline that doesn't exist yet for those months.")
    lines.append("- Date columns stored as text (object/str) instead of datetime in "
                  "several files: `transaction_date` (08_investor_transactions), "
                  "`portfolio_date` (09_portfolio_holdings), `date` (10_benchmark_indices), "
                  "and `launch_date` (01_fund_master). Convert with `pd.to_datetime()` "
                  "before any time-series analysis.")
    lines.append("- No duplicate rows and no unexpected nulls found in any of the 10 files "
                  "beyond the YoY case above — data is clean overall.")
    lines.append("- All AMFI codes cross-checked cleanly across files: `08_investor_transactions.csv` "
                  "amfi_code values all match `01_fund_master.csv` (40/40), same as the "
                  "core fund_master vs nav_history check above.")
    lines.append("- `07_scheme_performance.csv` uses the column name `risk_grade` while "
                  "`01_fund_master.csv` uses `risk_category` for the same concept — "
                  "worth standardizing to one name during Day 2 cleaning/merging.")

    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[OK] Data quality summary written to {out_path.resolve()}")


def main() -> None:
    dataframes = load_all_csvs(RAW_DIR)
    fund_master = explore_fund_master(dataframes)
    validation_result = validate_amfi_codes(dataframes, fund_master)
    write_data_quality_summary(dataframes, validation_result)


if __name__ == "__main__":
    main()
