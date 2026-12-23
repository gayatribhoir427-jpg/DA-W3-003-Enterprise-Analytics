
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "01_Raw_Datasets" / "online_retail_II.xlsx"

print("Loading Online Retail II dataset...")

sheets = pd.read_excel(DATA_PATH, sheet_name=None)
df = pd.concat(sheets.values(), ignore_index=True)

print("\n" + "=" * 60)
print("DATA QUALITY INVESTIGATION")
print("=" * 60)

# 1. Missing values
print("\n1. MISSING VALUE COUNTS")
print(df.isnull().sum())

print("\nMissing Customer ID percentage:")
print(round(df["Customer ID"].isnull().mean() * 100, 2), "%")

# 2. Invoice investigation
print("\n2. MISSING INVOICE RECORDS")
print(df[df["Invoice"].isnull()])

# 3. Negative and zero quantities
print("\n3. QUANTITY INVESTIGATION")
print("Negative quantity rows:", (df["Quantity"] < 0).sum())
print("Zero quantity rows:", (df["Quantity"] == 0).sum())

print("\nSample negative quantity records:")
print(df[df["Quantity"] < 0].head(10).to_string(index=False))

# 4. Negative and zero prices
print("\n4. PRICE INVESTIGATION")
print("Negative price rows:", (df["Price"] < 0).sum())
print("Zero price rows:", (df["Price"] == 0).sum())

print("\nSample negative price records:")
print(df[df["Price"] < 0].head(10).to_string(index=False))

# 5. Cancellation invoice investigation
invoice_text = df["Invoice"].astype("string").str.strip()

print("\n5. CANCELLATION INVOICE INVESTIGATION")
print(
    "Invoices beginning with C:",
    invoice_text.str.startswith("C", na=False).sum()
)

print("\nSample cancellation invoice records:")
print(
    df[invoice_text.str.startswith("C", na=False)]
    .head(10)
    .to_string(index=False)
)

# 6. Duplicate investigation
print("\n6. DUPLICATE INVESTIGATION")
print("Duplicate occurrences:", df.duplicated().sum())
print("Rows involved in duplicates:", df.duplicated(keep=False).sum())

# 7. Date range
print("\n7. TRANSACTION DATE RANGE")
print("Earliest date:", df["InvoiceDate"].min())
print("Latest date:", df["InvoiceDate"].max())

print("\n" + "=" * 60)
print("INVESTIGATION COMPLETED!")
print("=" * 60)