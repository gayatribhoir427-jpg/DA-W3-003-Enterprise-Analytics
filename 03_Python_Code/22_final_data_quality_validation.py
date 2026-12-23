
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_negative_quantity_classified.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "final_data_quality_validation_report.txt"
)

df = pd.read_csv(input_file)

print("\nFINAL DATA QUALITY VALIDATION")
print("=============================")

print("\n1. Dataset dimensions")
print("Rows:", len(df))
print("Columns:", len(df.columns))

print("\n2. Missing values")
print(df.isna().sum())

print("\n3. Exact duplicate records")
original_columns = [
    "Invoice", "StockCode", "Description", "Quantity",
    "InvoiceDate", "Price", "Customer ID", "Country"
]

print(
    "Exact duplicates:",
    df.duplicated(subset=original_columns).sum()
)

print("\n4. Quantity classification")
print(df["Quantity_Quality_Status"].value_counts())

print("\n5. Price classification")
print(df["Price_Quality_Status"].value_counts())

print("\n6. Zero-price classification")
print(df["Zero_Price_Status"].value_counts())

print("\n7. Invoice classification")
print(df["Invoice_Quality_Status"].value_counts())

print("\n8. Description classification")
print(df["Description_Quality_Status"].value_counts())

print("\n9. Invalid numeric checks")
print("Negative prices:", (df["Price"] < 0).sum())
print("Zero prices:", (df["Price"] == 0).sum())
print("Negative quantities:", (df["Quantity"] < 0).sum())

report = f"""
FINAL DATA QUALITY VALIDATION
=============================

Dataset rows: {len(df)}
Dataset columns: {len(df.columns)}

Missing values:
{df.isna().sum().to_string()}

Exact duplicates across original eight columns:
{df.duplicated(subset=original_columns).sum()}

Quantity classification:
{df["Quantity_Quality_Status"].value_counts().to_string()}

Price classification:
{df["Price_Quality_Status"].value_counts().to_string()}

Zero-price classification:
{df["Zero_Price_Status"].value_counts().to_string()}

Invoice classification:
{df["Invoice_Quality_Status"].value_counts().to_string()}

Description classification:
{df["Description_Quality_Status"].value_counts().to_string()}

Negative prices: {(df["Price"] < 0).sum()}
Zero prices: {(df["Price"] == 0).sum()}
Negative quantities: {(df["Quantity"] < 0).sum()}
"""

report_file.write_text(report, encoding="utf-8")

print("\nReport saved:", report_file)
print("\nFINAL VALIDATION COMPLETED!")