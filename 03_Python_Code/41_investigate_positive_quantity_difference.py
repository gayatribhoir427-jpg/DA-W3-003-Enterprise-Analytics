
import pandas as pd

# ==========================================
# POSITIVE QUANTITY RECONCILIATION
# ==========================================

file_path = "02_Cleaned_Datasets/online_retail_II_business_ready_master.csv"

df = pd.read_csv(file_path)

print("\nPOSITIVE QUANTITY RECONCILIATION")
print("=" * 50)

# 1. Overall positive quantity
overall_qty = df.loc[
    df["Quantity"] > 0, "Quantity"
].sum()

# 2. Positive quantity with positive line amount
positive_sales_qty = df.loc[
    (df["Quantity"] > 0) & (df["Line_Amount"] > 0),
    "Quantity"
].sum()

# 3. Positive quantity with zero line amount
zero_value_qty = df.loc[
    (df["Quantity"] > 0) & (df["Line_Amount"] == 0),
    "Quantity"
].sum()

# 4. Positive quantity with negative line amount
negative_value_qty = df.loc[
    (df["Quantity"] > 0) & (df["Line_Amount"] < 0),
    "Quantity"
].sum()

print(f"Overall positive quantity: {overall_qty:,.0f}")
print(f"Positive sales quantity:  {positive_sales_qty:,.0f}")
print(f"Zero-value quantity:      {zero_value_qty:,.0f}")
print(f"Negative-value quantity:  {negative_value_qty:,.0f}")

# ==========================================
# RECONCILIATION VALIDATION
# ==========================================

print("\nRECONCILIATION VALIDATION")
print("=" * 50)

calculated_total = (
    positive_sales_qty
    + zero_value_qty
    + negative_value_qty
)

difference = overall_qty - calculated_total

print(f"Calculated total: {calculated_total:,.0f}")
print(f"Overall total:    {overall_qty:,.0f}")
print(f"Difference:       {difference:,.0f}")
print(f"Reconciliation:   {overall_qty == calculated_total}")

# ==========================================
# TRANSACTION VALUE STATUS BREAKDOWN
# ==========================================

print("\nPOSITIVE QUANTITY BY TRANSACTION VALUE STATUS")
print("=" * 50)

status_summary = (
    df.loc[df["Quantity"] > 0]
    .groupby("Transaction_Value_Status")
    .agg(
        Transaction_Records=("Quantity", "count"),
        Total_Quantity=("Quantity", "sum")
    )
    .reset_index()
)

print(status_summary.to_string(index=False))

# ==========================================
# FINAL VALIDATION
# ==========================================

print("\nFINAL VALIDATION")
print("=" * 50)

print(
    "Quantity reconciliation:",
    "PASSED" if difference == 0 else "FAILED"
)

print(
    "Status category column exists:",
    "PASSED" if "Transaction_Value_Status" in df.columns else "FAILED"
)

print("\nINVESTIGATION COMPLETED")