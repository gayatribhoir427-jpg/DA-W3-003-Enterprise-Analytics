
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_negative_price_classified.csv"
)

output_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_quantity_investigation.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_quantity_investigation_report.txt"
)

print("Loading dataset...")

df = pd.read_csv(input_file)

negative = df[df["Quantity"] < 0].copy()

invoice = negative["Invoice"].astype(str)

negative["Invoice_Type"] = "Other_Invoice"

negative.loc[
    invoice.str.startswith("C"),
    "Invoice_Type"
] = "C_Prefixed_Invoice"

print("\nNEGATIVE-QUANTITY INVESTIGATION")
print("================================")

print(f"\nTotal dataset records: {len(df)}")
print(f"Negative-quantity records: {len(negative)}")

print("\nInvoice classification:")
print(negative["Invoice_Type"].value_counts())

print("\nPrice classification:")
print(negative["Price"].value_counts().head(10))

print("\nMissing Customer IDs:")
print(negative["Customer ID"].isna().sum())

print("\nMissing descriptions:")
print(negative["Description"].isna().sum())

print("\nTop 20 descriptions:")
print(negative["Description"].value_counts().head(20))

print("\nTop 20 StockCodes:")
print(negative["StockCode"].value_counts().head(20))

print("\nQuantity summary:")
print(negative["Quantity"].describe())

negative.to_csv(output_file, index=False)

report = f"""
NEGATIVE-QUANTITY INVESTIGATION
===============================

Total dataset records: {len(df)}
Negative-quantity records: {len(negative)}

Invoice classification:
{negative['Invoice_Type'].value_counts().to_string()}

Missing Customer IDs: {negative['Customer ID'].isna().sum()}
Missing descriptions: {negative['Description'].isna().sum()}

Price classification:
{negative['Price'].value_counts().head(10).to_string()}

Top descriptions:
{negative['Description'].value_counts().head(20).to_string()}

Quantity summary:
{negative['Quantity'].describe().to_string()}
"""

report_file.write_text(report, encoding="utf-8")

print(f"\nInvestigation data saved: {output_file}")
print(f"Report saved: {report_file}")

print("\nNEGATIVE-QUANTITY INVESTIGATION COMPLETED!")