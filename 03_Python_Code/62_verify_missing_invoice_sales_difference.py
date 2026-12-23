
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

MASTER_FILE = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

print("\nVERIFYING THE £18 CUSTOMER SALES DIFFERENCE")
print("=" * 75)

columns = [
    "Invoice",
    "Customer ID",
    "Description",
    "Country",
    "Quantity",
    "Price",
    "Line_Amount",
    "Transaction_Value_Status"
]

df = pd.read_csv(MASTER_FILE, usecols=columns)

missing_invoice = df[df["Invoice"].isna()].copy()

print("\n1. ALL RECORDS WITH MISSING INVOICE")
print("-" * 75)
print(missing_invoice.to_string(index=False))

print("\n2. CUSTOMER 12680 MISSING-INVOICE RECORDS")
print("-" * 75)

customer_record = missing_invoice[
    missing_invoice["Customer ID"] == 12680
]

print(customer_record.to_string(index=False))

print("\n3. FINANCIAL VERIFICATION")
print("-" * 75)

print(
    "Missing-invoice line amount: £"
    f"{customer_record['Line_Amount'].sum():,.2f}"
)

print(
    "Missing-invoice customer count:",
    customer_record["Customer ID"].nunique()
)

print(
    "Missing-invoice record count:",
    len(missing_invoice)
)

print("\nVERIFICATION COMPLETED")
print("=" * 75)
