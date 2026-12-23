
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_invoice_classified.csv"
)

output_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "zero_price_investigation.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "zero_price_investigation_report.txt"
)

print("Loading classified dataset...")

df = pd.read_csv(input_file)

zero_price = df[df["Price"] == 0].copy()

invoice = zero_price["Invoice"].astype(str)

print("\nZERO-PRICE TRANSACTION INVESTIGATION")
print("====================================")

print(f"\nTotal dataset records: {len(df)}")
print(f"Zero-price records: {len(zero_price)}")

print("\nQuantity classification:")
print(f"Positive: {(zero_price['Quantity'] > 0).sum()}")
print(f"Negative: {(zero_price['Quantity'] < 0).sum()}")
print(f"Zero: {(zero_price['Quantity'] == 0).sum()}")

print("\nMissing values:")
print(f"Missing Customer ID: {zero_price['Customer ID'].isna().sum()}")
print(f"Missing Description: {zero_price['Description'].isna().sum()}")

print("\nInvoice classification:")
print(f"C-prefixed: {invoice.str.startswith('C').sum()}")
print(f"Other: {(~invoice.str.startswith('C')).sum()}")

print("\nTop 20 StockCodes:")
print(zero_price["StockCode"].value_counts().head(20))

print("\nTop 20 descriptions:")
print(zero_price["Description"].value_counts().head(20))

zero_price.to_csv(output_file, index=False)

report = f"""
ZERO-PRICE TRANSACTION INVESTIGATION
====================================

Total dataset records: {len(df)}
Zero-price records: {len(zero_price)}

Quantity classification:
Positive: {(zero_price['Quantity'] > 0).sum()}
Negative: {(zero_price['Quantity'] < 0).sum()}
Zero: {(zero_price['Quantity'] == 0).sum()}

Missing Customer ID: {zero_price['Customer ID'].isna().sum()}
Missing Description: {zero_price['Description'].isna().sum()}

C-prefixed invoices: {invoice.str.startswith('C').sum()}
Other invoices: {(~invoice.str.startswith('C')).sum()}

Top StockCodes:
{zero_price['StockCode'].value_counts().head(20).to_string()}

Top descriptions:
{zero_price['Description'].value_counts().head(20).to_string()}
"""

report_file.write_text(report, encoding="utf-8")

print(f"\nInvestigation data saved: {output_file}")
print(f"Investigation report saved: {report_file}")

print("\nZERO-PRICE INVESTIGATION COMPLETED!")