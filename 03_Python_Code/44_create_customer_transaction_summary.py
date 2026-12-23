
import pandas as pd
from pathlib import Path

# ============================================================
# PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "customer_transaction_summary.csv"
)

REPORT_FILE = (
    OUTPUT_DIR
    / "customer_transaction_summary_report.txt"
)

# ============================================================
# LOAD DATA
# ============================================================

print("\nCUSTOMER TRANSACTION SUMMARY")
print("=" * 60)

df = pd.read_csv(INPUT_FILE, low_memory=False)

print(f"\nMaster dataset records: {len(df):,}")

# ============================================================
# FILTER ELIGIBLE CUSTOMERS
# ============================================================

customer_df = df[
    df["Customer_Analysis_Eligible"].astype(str).str.strip().str.lower()
    == "true"
].copy()

customer_df["Customer ID"] = pd.to_numeric(
    customer_df["Customer ID"],
    errors="coerce"
)

customer_df = customer_df.dropna(subset=["Customer ID"])

print(f"Customer-linked records: {len(customer_df):,}")
print(
    f"Unique customers: "
    f"{customer_df['Customer ID'].nunique():,}"
)

# ============================================================
# PREPARE TRANSACTION VALUES
# ============================================================

customer_df["InvoiceDate"] = pd.to_datetime(
    customer_df["InvoiceDate"],
    errors="coerce"
)

customer_df["Line_Amount"] = pd.to_numeric(
    customer_df["Line_Amount"],
    errors="coerce"
)

customer_df["Quantity"] = pd.to_numeric(
    customer_df["Quantity"],
    errors="coerce"
)

customer_df["Invoice"] = customer_df["Invoice"].astype("string")

# Separate positive sales, cancellation indicators and bad debt.
customer_df["Positive_Sales_Value"] = customer_df[
    "Line_Amount"
].where(
    customer_df["Transaction_Value_Status"]
    == "Standard_Positive_Value",
    0
)

customer_df["Cancellation_Indicator_Value"] = customer_df[
    "Line_Amount"
].where(
    customer_df["Transaction_Value_Status"]
    == "Cancellation_Indicator_Negative_Value",
    0
)

customer_df["Bad_Debt_Adjustment_Value"] = customer_df[
    "Line_Amount"
].where(
    customer_df["Transaction_Value_Status"]
    == "Bad_Debt_Adjustment_Negative_Value",
    0
)

customer_df["Positive_Sales_Quantity"] = customer_df[
    "Quantity"
].where(
    customer_df["Transaction_Value_Status"]
    == "Standard_Positive_Value",
    0
)

# ============================================================
# CUSTOMER-LEVEL AGGREGATION
# ============================================================

customer_summary = (
    customer_df.groupby("Customer ID")
    .agg(
        Total_Transaction_Records=("Invoice", "size"),

        Unique_Invoices=("Invoice", "nunique"),

        Positive_Sales_Value=(
            "Positive_Sales_Value",
            "sum"
        ),

        Cancellation_Indicator_Value=(
            "Cancellation_Indicator_Value",
            "sum"
        ),

        Bad_Debt_Adjustment_Value=(
            "Bad_Debt_Adjustment_Value",
            "sum"
        ),

        Net_Transaction_Value=(
            "Line_Amount",
            "sum"
        ),

        Positive_Sales_Quantity=(
            "Positive_Sales_Quantity",
            "sum"
        ),

        Total_Positive_Quantity=(
            "Quantity",
            lambda x: x[x > 0].sum()
        ),

        First_Purchase_Date=(
            "InvoiceDate",
            "min"
        ),

        Last_Purchase_Date=(
            "InvoiceDate",
            "max"
        ),

        Unique_Products=(
            "Product_Code",
            "nunique"
        ),

        Unique_Countries=(
            "Country",
            "nunique"
        )
    )
    .reset_index()
)

# ============================================================
# ADD CUSTOMER BEHAVIOUR METRICS
# ============================================================

customer_summary["Purchase_Lifespan_Days"] = (
    customer_summary["Last_Purchase_Date"]
    - customer_summary["First_Purchase_Date"]
).dt.days

customer_summary["Average_Positive_Sales_Per_Invoice"] = (
    customer_summary["Positive_Sales_Value"]
    / customer_summary["Unique_Invoices"].replace(0, pd.NA)
)

customer_summary["Average_Records_Per_Invoice"] = (
    customer_summary["Total_Transaction_Records"]
    / customer_summary["Unique_Invoices"].replace(0, pd.NA)
)

# ============================================================
# SORT AND SAVE
# ============================================================

customer_summary = customer_summary.sort_values(
    by="Positive_Sales_Value",
    ascending=False
)

customer_summary.to_csv(
    OUTPUT_FILE,
    index=False
)

# ============================================================
# VALIDATION
# ============================================================

print("\nCUSTOMER SUMMARY VALIDATION")
print("-" * 60)

checks = {
    "One row per customer": (
        customer_summary["Customer ID"].is_unique
    ),

    "No missing customer IDs": (
        customer_summary["Customer ID"].notna().all()
    ),

    "Customer count reconciliation": (
        len(customer_summary)
        == customer_df["Customer ID"].nunique()
    ),

    "Positive sales values non-negative": (
        customer_summary["Positive_Sales_Value"].ge(0).all()
    ),

    "Cancellation indicators non-positive": (
        customer_summary[
            "Cancellation_Indicator_Value"
        ].le(0).all()
    ),

    "Positive quantity non-negative": (
        customer_summary["Positive_Sales_Quantity"].ge(0).all()
    )
}

for check, result in checks.items():
    print(f"{check}: {'PASSED' if result else 'FAILED'}")

# ============================================================
# RECONCILIATION
# ============================================================

print("\nFINANCIAL RECONCILIATION")
print("-" * 60)

print(
    "Customer positive sales: "
    f"£{customer_summary['Positive_Sales_Value'].sum():,.2f}"
)

print(
    "Customer cancellation indicators: "
    f"£{customer_summary['Cancellation_Indicator_Value'].sum():,.2f}"
)

print(
    "Customer bad debt adjustments: "
    f"£{customer_summary['Bad_Debt_Adjustment_Value'].sum():,.2f}"
)

print(
    "Customer net transaction value: "
    f"£{customer_summary['Net_Transaction_Value'].sum():,.2f}"
)

print("\nCUSTOMER SUMMARY OVERVIEW")
print("-" * 60)

print(f"Total customers: {len(customer_summary):,}")

print(
    "Total customer-linked transaction records: "
    f"{customer_summary['Total_Transaction_Records'].sum():,}"
)

print(
    "Total distinct customer invoices: "
    f"{customer_summary['Unique_Invoices'].sum():,}"
)

print("\nTOP 10 CUSTOMERS BY POSITIVE SALES")
print("-" * 60)

print(
    customer_summary[
        [
            "Customer ID",
            "Positive_Sales_Value",
            "Unique_Invoices",
            "Positive_Sales_Quantity"
        ]
    ].head(10).to_string(index=False)
)

# ============================================================
# SAVE VALIDATION REPORT
# ============================================================

with open(REPORT_FILE, "w", encoding="utf-8") as report:

    report.write("CUSTOMER TRANSACTION SUMMARY REPORT\n")
    report.write("=" * 60 + "\n\n")

    report.write(
        f"Total customers: {len(customer_summary):,}\n"
    )

    report.write(
        f"Transaction records: {len(customer_df):,}\n"
    )

    report.write(
        f"Unique invoices: "
        f"{customer_summary['Unique_Invoices'].sum():,}\n\n"
    )

    report.write("FINANCIAL SUMMARY\n")
    report.write("-" * 60 + "\n")

    report.write(
        f"Positive sales: "
        f"£{customer_summary['Positive_Sales_Value'].sum():,.2f}\n"
    )

    report.write(
        f"Cancellation indicators: "
        f"£{customer_summary['Cancellation_Indicator_Value'].sum():,.2f}\n"
    )

    report.write(
        f"Bad debt adjustments: "
        f"£{customer_summary['Bad_Debt_Adjustment_Value'].sum():,.2f}\n"
    )

    report.write(
        f"Net transaction value: "
        f"£{customer_summary['Net_Transaction_Value'].sum():,.2f}\n\n"
    )

    report.write("VALIDATION RESULTS\n")
    report.write("-" * 60 + "\n")

    for check, result in checks.items():
        report.write(
            f"{check}: {'PASSED' if result else 'FAILED'}\n"
        )

    report.write("\nTOP 10 CUSTOMERS BY POSITIVE SALES\n")
    report.write("-" * 60 + "\n")

    report.write(
        customer_summary.head(10).to_string(index=False)
    )

print("\nOUTPUT FILES")
print("-" * 60)
print(OUTPUT_FILE)
print(REPORT_FILE)

if not all(checks.values()):
    raise ValueError(
        "One or more customer summary validations failed."
    )

print("\nCUSTOMER TRANSACTION SUMMARY CREATED SUCCESSFULLY!")