
import pandas as pd
from pathlib import Path

# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
    / "customer_transaction_summary.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SEGMENT_FILE = OUTPUT_DIR / "repeat_customer_segmentation.csv"
SUMMARY_FILE = OUTPUT_DIR / "repeat_customer_summary.csv"
REPORT_FILE = OUTPUT_DIR / "repeat_customer_analysis_report.txt"

# ============================================================
# LOAD CUSTOMER DATA
# ============================================================

print("\nREPEAT CUSTOMER ANALYSIS")
print("=" * 65)

df = pd.read_csv(INPUT_FILE)

print(f"\nTotal customers loaded: {len(df):,}")

# ============================================================
# DATA PREPARATION
# ============================================================

required_columns = [
    "Customer ID",
    "Unique_Invoices",
    "Positive_Sales_Value",
    "Cancellation_Indicator_Value",
    "Net_Transaction_Value",
    "Positive_Sales_Quantity"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

df["Unique_Invoices"] = pd.to_numeric(
    df["Unique_Invoices"],
    errors="coerce"
)

df["Positive_Sales_Value"] = pd.to_numeric(
    df["Positive_Sales_Value"],
    errors="coerce"
).fillna(0)

df["Cancellation_Indicator_Value"] = pd.to_numeric(
    df["Cancellation_Indicator_Value"],
    errors="coerce"
).fillna(0)

df["Net_Transaction_Value"] = pd.to_numeric(
    df["Net_Transaction_Value"],
    errors="coerce"
).fillna(0)

df["Positive_Sales_Quantity"] = pd.to_numeric(
    df["Positive_Sales_Quantity"],
    errors="coerce"
).fillna(0)

if df["Unique_Invoices"].isna().any():
    raise ValueError("Missing invoice counts found.")

if (df["Unique_Invoices"] < 1).any():
    raise ValueError("Unexpected customer with fewer than one invoice.")

# ============================================================
# CLASSIFY CUSTOMERS
# ============================================================

df["Customer_Type"] = df["Unique_Invoices"].apply(
    lambda x: "One-Time Customer" if x == 1
    else "Repeat Customer"
)

df["Customer_Type"] = pd.Categorical(
    df["Customer_Type"],
    categories=[
        "One-Time Customer",
        "Repeat Customer"
    ],
    ordered=True
)

# ============================================================
# CUSTOMER GROUP SUMMARY
# ============================================================

summary = (
    df.groupby("Customer_Type", observed=False)
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Total_Invoices=("Unique_Invoices", "sum"),
        Total_Positive_Sales=("Positive_Sales_Value", "sum"),
        Total_Cancellation_Indicators=(
            "Cancellation_Indicator_Value",
            "sum"
        ),
        Total_Net_Transaction_Value=(
            "Net_Transaction_Value",
            "sum"
        ),
        Total_Positive_Quantity=(
            "Positive_Sales_Quantity",
            "sum"
        )
    )
    .reset_index()
)

# ============================================================
# CALCULATE PERCENTAGES AND AVERAGES
# ============================================================

total_customers = df["Customer ID"].nunique()
total_revenue = df["Positive_Sales_Value"].sum()
total_invoices = df["Unique_Invoices"].sum()

summary["Customer_Share_Percent"] = (
    summary["Total_Customers"] / total_customers
) * 100

summary["Revenue_Share_Percent"] = (
    summary["Total_Positive_Sales"] / total_revenue
) * 100

summary["Average_Invoices_Per_Customer"] = (
    summary["Total_Invoices"] / summary["Total_Customers"]
)

summary["Average_Positive_Sales_Per_Customer"] = (
    summary["Total_Positive_Sales"] / summary["Total_Customers"]
)

summary["Average_Sales_Per_Invoice"] = (
    summary["Total_Positive_Sales"] / summary["Total_Invoices"]
)

# Save outputs
df.to_csv(SEGMENT_FILE, index=False)
summary.to_csv(SUMMARY_FILE, index=False)

# ============================================================
# DISPLAY RESULTS
# ============================================================

print("\nCUSTOMER TYPE DISTRIBUTION")
print("-" * 65)

print(
    summary.to_string(
        index=False,
        formatters={
            "Total_Positive_Sales": lambda x: f"£{x:,.2f}",
            "Total_Cancellation_Indicators": lambda x: f"£{x:,.2f}",
            "Total_Net_Transaction_Value": lambda x: f"£{x:,.2f}",
            "Customer_Share_Percent": lambda x: f"{x:.2f}%",
            "Revenue_Share_Percent": lambda x: f"{x:.2f}%",
            "Average_Invoices_Per_Customer": lambda x: f"{x:.2f}",
            "Average_Positive_Sales_Per_Customer": lambda x: f"£{x:,.2f}",
            "Average_Sales_Per_Invoice": lambda x: f"£{x:,.2f}"
        }
    )
)

# ============================================================
# BUSINESS INSIGHTS
# ============================================================

one_time = summary[
    summary["Customer_Type"] == "One-Time Customer"
].iloc[0]

repeat = summary[
    summary["Customer_Type"] == "Repeat Customer"
].iloc[0]

print("\nKEY BUSINESS INSIGHTS")
print("-" * 65)

print(
    f"One-time customers: "
    f"{int(one_time['Total_Customers']):,}"
)

print(
    f"Repeat customers: "
    f"{int(repeat['Total_Customers']):,}"
)

print(
    f"Repeat customer percentage: "
    f"{repeat['Customer_Share_Percent']:.2f}%"
)

print(
    f"One-time customer percentage: "
    f"{one_time['Customer_Share_Percent']:.2f}%"
)

print(
    f"Repeat customer revenue contribution: "
    f"{repeat['Revenue_Share_Percent']:.2f}%"
)

print(
    f"Average invoices per customer: "
    f"{total_invoices / total_customers:.2f}"
)

# ============================================================
# VALIDATION
# ============================================================

print("\nVALIDATION CHECKS")
print("-" * 65)

checks = {
    "All customers classified": (
        df["Customer_Type"].notna().all()
    ),

    "One-time customers have exactly one invoice": (
        df.loc[
            df["Customer_Type"] == "One-Time Customer",
            "Unique_Invoices"
        ].eq(1).all()
    ),

    "Repeat customers have more than one invoice": (
        df.loc[
            df["Customer_Type"] == "Repeat Customer",
            "Unique_Invoices"
        ].gt(1).all()
    ),

    "Customer counts reconcile": (
        summary["Total_Customers"].sum() == total_customers
    ),

    "Invoice counts reconcile": (
        summary["Total_Invoices"].sum() == total_invoices
    ),

    "Positive sales reconcile": (
        abs(
            summary["Total_Positive_Sales"].sum()
            - total_revenue
        ) < 0.01
    ),

    "Customer percentages total 100%": (
        abs(summary["Customer_Share_Percent"].sum() - 100) < 0.0001
    ),

    "Revenue percentages total 100%": (
        abs(summary["Revenue_Share_Percent"].sum() - 100) < 0.0001
    )
}

for name, result in checks.items():
    print(f"{name}: {'PASSED' if result else 'FAILED'}")

# ============================================================
# SAVE REPORT
# ============================================================

with open(REPORT_FILE, "w", encoding="utf-8") as report:

    report.write("REPEAT CUSTOMER ANALYSIS REPORT\n")
    report.write("=" * 65 + "\n\n")

    report.write(f"Total customers: {total_customers:,}\n")
    report.write(f"Total distinct customer invoices: {total_invoices:,}\n")
    report.write(f"Customer-linked positive sales: £{total_revenue:,.2f}\n\n")

    report.write("CUSTOMER TYPE SUMMARY\n")
    report.write("-" * 65 + "\n")
    report.write(summary.to_string(index=False))

    report.write("\n\nKEY BUSINESS INSIGHTS\n")
    report.write("-" * 65 + "\n")

    report.write(
        f"One-time customers: {int(one_time['Total_Customers']):,}\n"
    )

    report.write(
        f"Repeat customers: {int(repeat['Total_Customers']):,}\n"
    )

    report.write(
        f"Repeat customer share: {repeat['Customer_Share_Percent']:.2f}%\n"
    )

    report.write(
        f"Repeat customer revenue share: {repeat['Revenue_Share_Percent']:.2f}%\n"
    )

    report.write("\nVALIDATION RESULTS\n")
    report.write("-" * 65 + "\n")

    for name, result in checks.items():
        report.write(
            f"{name}: {'PASSED' if result else 'FAILED'}\n"
        )

# ============================================================
# FINAL RESULT
# ============================================================

print("\nOUTPUT FILES")
print("-" * 65)
print(SEGMENT_FILE)
print(SUMMARY_FILE)
print(REPORT_FILE)

if not all(checks.values()):
    raise ValueError(
        "One or more repeat customer validations failed."
    )

print("\nREPEAT CUSTOMER ANALYSIS COMPLETED SUCCESSFULLY!")