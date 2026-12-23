
import pandas as pd
from pathlib import Path

base = Path(__file__).resolve().parent.parent

input_file = base / "02_Cleaned_Datasets" / "online_retail_II_classified.csv"

output_file = (
    base / "06_Exploratory_Data_Analysis" /
    "02_Data_Cleaning" /
    "missing_invoice_investigation.csv"
)

df = pd.read_csv(input_file)

missing_invoice = df[df["Invoice"].isna()].copy()

print("\nMISSING INVOICE INVESTIGATION")
print("=============================")

print(f"Total records: {len(df)}")
print(f"Missing Invoice records: {len(missing_invoice)}")

if len(missing_invoice) > 0:
    print("\nMissing Invoice record details:")
    print(missing_invoice.to_string(index=False))

    print("\nRelated field checks:")
    print(f"Missing StockCode: {missing_invoice['StockCode'].isna().sum()}")
    print(f"Missing Description: {missing_invoice['Description'].isna().sum()}")
    print(f"Missing Customer ID: {missing_invoice['Customer ID'].isna().sum()}")
    print(f"Total Quantity: {missing_invoice['Quantity'].sum()}")
    print(f"Total Price: {missing_invoice['Price'].sum()}")

    missing_invoice.to_csv(output_file, index=False)
    print(f"\nInvestigation saved: {output_file}")

print("\nINVESTIGATION COMPLETED!")