
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = base / "06_Exploratory_Data_Analysis" / "02_Data_Cleaning" / "remaining_missing_descriptions.csv"
report_file = base / "06_Exploratory_Data_Analysis" / "02_Data_Cleaning" / "remaining_missing_patterns_report.txt"

df = pd.read_csv(input_file)

print("\nREMAINING MISSING DESCRIPTION PATTERN ANALYSIS")
print("==============================================")

print(f"\nTotal records: {len(df)}")

print("\n1. Price distribution:")
print(df["Price"].value_counts(dropna=False))

print("\n2. Customer ID missing:")
print(f"Missing: {df['Customer ID'].isna().sum()}")
print(f"Available: {df['Customer ID'].notna().sum()}")

print("\n3. Quantity classification:")
print(f"Negative quantity: {(df['Quantity'] < 0).sum()}")
print(f"Positive quantity: {(df['Quantity'] > 0).sum()}")
print(f"Zero quantity: {(df['Quantity'] == 0).sum()}")

print("\n4. Invoice classification:")
invoice = df["Invoice"].astype(str)
print(f"C-prefixed invoices: {invoice.str.startswith('C').sum()}")
print(f"Other invoices: {(~invoice.str.startswith('C')).sum()}")

print("\n5. Country distribution:")
print(df["Country"].value_counts().head(10))

report = f"""
REMAINING MISSING DESCRIPTION PATTERN REPORT
============================================

Total records: {len(df)}

Price:
{df["Price"].value_counts(dropna=False).to_string()}

Customer ID missing: {df["Customer ID"].isna().sum()}
Customer ID available: {df["Customer ID"].notna().sum()}

Negative quantity: {(df["Quantity"] < 0).sum()}
Positive quantity: {(df["Quantity"] > 0).sum()}
Zero quantity: {(df["Quantity"] == 0).sum()}

C-prefixed invoices: {invoice.str.startswith('C').sum()}
Other invoices: {(~invoice.str.startswith('C')).sum()}

Country distribution:
{df["Country"].value_counts().to_string()}
"""

report_file.write_text(report, encoding="utf-8")

print(f"\nReport saved: {report_file}")
print("\nPATTERN ANALYSIS COMPLETED!")