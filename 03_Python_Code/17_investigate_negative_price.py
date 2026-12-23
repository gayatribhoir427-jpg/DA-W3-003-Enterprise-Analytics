
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_zero_price_classified.csv"
)

output_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_price_investigation.csv"
)

report_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "negative_price_investigation_report.txt"
)

print("Loading classified dataset...")

df = pd.read_csv(input_file)

negative_price = df[df["Price"] < 0].copy()

print("\nNEGATIVE-PRICE INVESTIGATION")
print("============================")

print(f"\nTotal dataset records: {len(df)}")
print(f"Negative-price records: {len(negative_price)}")

if len(negative_price) > 0:

    print("\nNegative-price transaction details:")
    print(
        negative_price[
            [
                "Invoice", "StockCode", "Description",
                "Quantity", "InvoiceDate", "Price",
                "Customer ID", "Country"
            ]
        ].to_string(index=False)
    )

    print("\nQuantity classification:")
    print(f"Positive: {(negative_price['Quantity'] > 0).sum()}")
    print(f"Negative: {(negative_price['Quantity'] < 0).sum()}")

    print("\nStockCode distribution:")
    print(negative_price["StockCode"].value_counts())

    print("\nDescription distribution:")
    print(negative_price["Description"].value_counts())

    print("\nTotal negative-price amount:")
    print(negative_price["Price"].sum())

    negative_price.to_csv(output_file, index=False)

    report = f"""
NEGATIVE-PRICE INVESTIGATION
============================

Total dataset records: {len(df)}
Negative-price records: {len(negative_price)}

Quantity classification:
Positive: {(negative_price['Quantity'] > 0).sum()}
Negative: {(negative_price['Quantity'] < 0).sum()}

StockCode distribution:
{negative_price['StockCode'].value_counts().to_string()}

Description distribution:
{negative_price['Description'].value_counts().to_string()}

Total negative-price amount:
{negative_price['Price'].sum()}
"""

    report_file.write_text(report, encoding="utf-8")

    print(f"\nInvestigation data saved: {output_file}")
    print(f"Report saved: {report_file}")

print("\nNEGATIVE-PRICE INVESTIGATION COMPLETED!")