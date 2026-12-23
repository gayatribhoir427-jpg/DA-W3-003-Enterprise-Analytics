
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "06_Exploratory_Data_Analysis" / "06_Customer_Analysis"

print("\nCUSTOMER SALES DIFFERENCE INVESTIGATION")
print("=" * 75)

# Load existing outputs
transaction = pd.read_csv(DATA_DIR / "customer_transaction_summary.csv")
orders = pd.read_csv(DATA_DIR / "customer_order_value_summary.csv")
retention = pd.read_csv(DATA_DIR / "customer_retention_risk_details.csv")

# Select relevant columns
transaction_sales = transaction[
    ["Customer ID", "Positive_Sales_Value"]
].copy()

order_sales = orders[
    ["Customer ID", "Total_Order_Value"]
].copy()

retention_sales = retention[
    ["Customer ID", "Total_Positive_Sales"]
].copy()

# Rename for comparison
transaction_sales.rename(
    columns={"Positive_Sales_Value": "Transaction_Sales"},
    inplace=True
)

order_sales.rename(
    columns={"Total_Order_Value": "Order_Sales"},
    inplace=True
)

retention_sales.rename(
    columns={"Total_Positive_Sales": "Retention_Sales"},
    inplace=True
)

# Merge customer-level results
comparison = transaction_sales.merge(
    order_sales,
    on="Customer ID",
    how="outer"
).merge(
    retention_sales,
    on="Customer ID",
    how="outer"
)

# Fill missing amounts only for comparison
sales_columns = [
    "Transaction_Sales",
    "Order_Sales",
    "Retention_Sales"
]

for column in sales_columns:
    comparison[column] = pd.to_numeric(
        comparison[column], errors="coerce"
    ).fillna(0)

# Calculate differences
comparison["Transaction_vs_Order_Difference"] = (
    comparison["Transaction_Sales"] - comparison["Order_Sales"]
)

comparison["Order_vs_Retention_Difference"] = (
    comparison["Order_Sales"] - comparison["Retention_Sales"]
)

comparison["Transaction_vs_Retention_Difference"] = (
    comparison["Transaction_Sales"] - comparison["Retention_Sales"]
)

# Identify meaningful differences
mismatch = comparison[
    comparison[
        "Transaction_vs_Order_Difference"
    ].abs() > 0.005
].copy()

# Display totals
print("\n1. TOTAL SALES COMPARISON")
print("-" * 75)

for column in sales_columns:
    print(
        f"{column}: "
        f"£{comparison[column].sum():,.2f}"
    )

print(
    "\nTransaction vs Order difference: "
    f"£{comparison['Transaction_vs_Order_Difference'].sum():,.2f}"
)

print(
    "Order vs Retention difference: "
    f"£{comparison['Order_vs_Retention_Difference'].sum():,.2f}"
)

print(
    "Transaction vs Retention difference: "
    f"£{comparison['Transaction_vs_Retention_Difference'].sum():,.2f}"
)

# Customer mismatch analysis
print("\n2. CUSTOMERS WITH SALES DIFFERENCES")
print("-" * 75)

print(f"Customers compared: {len(comparison):,}")
print(f"Customers with differences: {len(mismatch):,}")

if not mismatch.empty:
    mismatch = mismatch.sort_values(
        "Transaction_vs_Order_Difference",
        key=lambda x: x.abs(),
        ascending=False
    )

    print("\nCUSTOMER-LEVEL DIFFERENCES:")
    print(
        mismatch.head(30).to_string(
            index=False,
            float_format=lambda x: f"{x:,.4f}"
        )
    )
else:
    print("No customer-level differences found.")

# Check missing customer IDs
print("\n3. CUSTOMER ID COVERAGE")
print("-" * 75)

print(
    "Transaction summary customers:",
    transaction["Customer ID"].nunique()
)

print(
    "Order summary customers:",
    orders["Customer ID"].nunique()
)

print(
    "Retention detail customers:",
    retention["Customer ID"].nunique()
)

# Save detailed investigation
output_file = DATA_DIR / "customer_sales_difference_investigation.csv"

comparison.to_csv(output_file, index=False)

mismatch_file = DATA_DIR / "customer_sales_mismatch_details.csv"

mismatch.to_csv(mismatch_file, index=False)

print("\n4. INVESTIGATION FILES CREATED")
print("-" * 75)
print(output_file)
print(mismatch_file)

print("\nINVESTIGATION COMPLETED")
print("=" * 75)
