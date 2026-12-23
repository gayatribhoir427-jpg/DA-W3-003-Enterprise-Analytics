
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = BASE_DIR / "01_Raw_Datasets" / "online_retail_II.xlsx"

OUTPUT_DIR = BASE_DIR / "02_Cleaned_Datasets"
AUDIT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "02_Data_Cleaning"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
AUDIT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading original workbook...")

# Read each worksheet and preserve its name
sheets = pd.read_excel(DATA_PATH, sheet_name=None)

frames = []

for sheet_name, sheet_df in sheets.items():
    sheet_df["Source_Sheet"] = sheet_name
    frames.append(sheet_df)

df = pd.concat(frames, ignore_index=True)

print("\nOriginal records:", len(df))

# Use the original eight columns to identify exact duplicates
original_columns = [
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Customer ID",
    "Country"
]

# Identify extra occurrences, keeping the first copy
duplicate_mask = df.duplicated(
    subset=original_columns,
    keep="first"
)

removed_duplicates = df.loc[duplicate_mask].copy()

# Create deduplicated dataset
cleaned_df = df.drop_duplicates(
    subset=original_columns,
    keep="first"
).copy()

print("Duplicate occurrences removed:", len(removed_duplicates))
print("Records after deduplication:", len(cleaned_df))

# Save cleaned dataset
cleaned_path = OUTPUT_DIR / "online_retail_II_deduplicated.csv"

cleaned_df.to_csv(cleaned_path, index=False)

# Save removed duplicate records for audit
duplicate_path = (
    AUDIT_DIR / "removed_duplicate_occurrences.csv"
)

removed_duplicates.to_csv(duplicate_path, index=False)

# Save a summary
summary = f"""
DUPLICATE CLEANING REPORT
=========================

Original records: {len(df)}
Duplicate occurrences removed: {len(removed_duplicates)}
Records after deduplication: {len(cleaned_df)}

Duplicate handling:
One occurrence of each exact transaction row was retained.

Source worksheet information:
Preserved in the Source_Sheet column.

Original workbook:
Not modified.

Cleaned dataset:
{cleaned_path}

Removed duplicate audit:
{duplicate_path}
"""

(AUDIT_DIR / "duplicate_cleaning_report.txt").write_text(
    summary,
    encoding="utf-8"
)

print("\nCleaned dataset saved:", cleaned_path)
print("Removed duplicates saved:", duplicate_path)

print("\nRemaining exact duplicates:")
print(
    cleaned_df.duplicated(subset=original_columns).sum()
)

print("\nDUPLICATE CLEANING COMPLETED!")