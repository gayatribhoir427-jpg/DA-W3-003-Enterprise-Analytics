
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "01_Raw_Datasets" / "online_retail_II.xlsx"

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "01_Quality_Investigation"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Loading original dataset...")

# Load both worksheets
sheets = pd.read_excel(DATA_PATH, sheet_name=None)
df = pd.concat(sheets.values(), ignore_index=True)

print("\nCreating quality audit files...")

# Identify data quality issues
duplicate_mask = df.duplicated(keep=False)
negative_quantity_mask = df["Quantity"] < 0
zero_price_mask = df["Price"] == 0
negative_price_mask = df["Price"] < 0

invoice_text = df["Invoice"].astype("string").str.strip()
cancellation_mask = invoice_text.str.startswith("C", na=False)

# Save flagged records separately for investigation
df.loc[duplicate_mask].to_csv(
    OUTPUT_DIR / "exact_duplicate_records.csv",
    index=False
)

df.loc[negative_quantity_mask].to_csv(
    OUTPUT_DIR / "negative_quantity_records.csv",
    index=False
)

df.loc[zero_price_mask].to_csv(
    OUTPUT_DIR / "zero_price_records.csv",
    index=False
)

df.loc[negative_price_mask].to_csv(
    OUTPUT_DIR / "negative_price_records.csv",
    index=False
)

df.loc[cancellation_mask].to_csv(
    OUTPUT_DIR / "cancellation_invoice_records.csv",
    index=False
)

# Compare cancellation invoices and negative quantities
overlap = (cancellation_mask & negative_quantity_mask).sum()
negative_without_c = (
    negative_quantity_mask & ~cancellation_mask
).sum()
c_with_positive_quantity = (
    cancellation_mask & (df["Quantity"] > 0)
).sum()

# Create an audit summary
summary = f"""
ONLINE RETAIL II - DATA QUALITY AUDIT
=====================================

Total records: {len(df)}
Total columns: {len(df.columns)}

Missing Invoice: {df['Invoice'].isnull().sum()}
Missing Description: {df['Description'].isnull().sum()}
Missing Customer ID: {df['Customer ID'].isnull().sum()}

Duplicate occurrences: {df.duplicated().sum()}
Rows involved in duplicate groups: {duplicate_mask.sum()}

Negative quantity records: {negative_quantity_mask.sum()}
Zero price records: {zero_price_mask.sum()}
Negative price records: {negative_price_mask.sum()}

Cancellation invoice records: {cancellation_mask.sum()}

Negative quantities with C-prefixed invoice: {overlap}
Negative quantities without C-prefixed invoice: {negative_without_c}
C-prefixed invoices with positive quantity: {c_with_positive_quantity}

Date range:
{df['InvoiceDate'].min()} to {df['InvoiceDate'].max()}

IMPORTANT:
No records have been deleted or changed.
All flagged records are saved for investigation.
"""

report_path = OUTPUT_DIR / "data_quality_audit_summary.txt"
report_path.write_text(summary, encoding="utf-8")

print("\nAUDIT FILES CREATED SUCCESSFULLY!")

print("\nOutput folder:", OUTPUT_DIR)
print("\nFiles created:")
for file in sorted(OUTPUT_DIR.iterdir()):
    print("-", file.name)

print("\nCANCELLATION AND RETURN COMPARISON")
print("Negative quantity with C invoice:", overlap)
print("Negative quantity without C invoice:", negative_without_c)
print("C invoice with positive quantity:", c_with_positive_quantity)

print("\n" + "=" * 60)
print("QUALITY AUDIT COMPLETED!")
print("=" * 60)