
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_deduplicated.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "02_Data_Cleaning"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading deduplicated dataset...")

df = pd.read_csv(DATA_PATH)

print("\n" + "=" * 60)
print("MISSING VALUE ANALYSIS")
print("=" * 60)

# 1. Missing values in every column
print("\n1. MISSING VALUE COUNTS")

missing_counts = df.isnull().sum()
print(missing_counts)

# 2. Missing value percentages
print("\n2. MISSING VALUE PERCENTAGES")

missing_percentages = (
    df.isnull().mean() * 100
).round(2)

print(missing_percentages)

# 3. Customer ID investigation
print("\n3. CUSTOMER ID INVESTIGATION")

missing_customer = df["Customer ID"].isnull().sum()

print("Missing Customer IDs:", missing_customer)
print(
    "Missing Customer ID percentage:",
    round(df["Customer ID"].isnull().mean() * 100, 2),
    "%"
)

# 4. Invoice investigation
print("\n4. MISSING INVOICE INVESTIGATION")

missing_invoice = df[df["Invoice"].isnull()]

print("Missing Invoice records:", len(missing_invoice))
print(missing_invoice.to_string(index=False))

# 5. Description recovery investigation
print("\n5. DESCRIPTION RECOVERY INVESTIGATION")

missing_description = df[df["Description"].isnull()].copy()

# Count distinct non-missing descriptions for each StockCode
description_counts = (
    df.dropna(subset=["Description"])
    .groupby("StockCode")["Description"]
    .nunique()
)

# StockCodes with exactly one known description
reliable_stockcodes = description_counts[
    description_counts == 1
].index

# Find missing descriptions with a potentially reliable match
recovery_candidates = missing_description[
    missing_description["StockCode"].isin(reliable_stockcodes)
].copy()

print("Missing descriptions:", len(missing_description))
print(
    "Potential recovery candidates:",
    len(recovery_candidates)
)

# Save recovery candidates for manual review
recovery_candidates.to_csv(
    OUTPUT_DIR / "description_recovery_candidates.csv",
    index=False
)

# 6. StockCodes with multiple descriptions
ambiguous_stockcodes = description_counts[
    description_counts > 1
]

print(
    "\nStockCodes with multiple known descriptions:",
    len(ambiguous_stockcodes)
)

# 7. Save missing value report
report = f"""
MISSING VALUE ANALYSIS
======================

Dataset records: {len(df)}

MISSING VALUE COUNTS
{missing_counts.to_string()}

MISSING VALUE PERCENTAGES
{missing_percentages.to_string()}

Missing Customer IDs: {missing_customer}
Missing Invoice records: {len(missing_invoice)}
Missing Description records: {len(missing_description)}

Potential description recovery candidates:
{len(recovery_candidates)}

StockCodes with multiple known descriptions:
{len(ambiguous_stockcodes)}

No missing values have been filled or deleted.
"""

report_path = OUTPUT_DIR / "missing_value_analysis_report.txt"

report_path.write_text(report, encoding="utf-8")

print("\nReport saved:", report_path)
print("Recovery candidates saved.")

print("\n" + "=" * 60)
print("MISSING VALUE ANALYSIS COMPLETED!")
print("=" * 60)