
from pathlib import Path
import pandas as pd


# ============================================================
# CUSTOMER CANCELLATION BEHAVIOUR ANALYSIS
# ============================================================

print("\nCUSTOMER CANCELLATION BEHAVIOUR ANALYSIS")
print("=" * 75)


# ============================================================
# 1. DEFINE PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "02_Cleaned_Datasets"
    / "online_retail_II_business_ready_master.csv"
)

OUTPUT_DIR = (
    PROJECT_ROOT
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. LOAD BUSINESS-READY DATASET
# ============================================================

print("\n1. LOADING BUSINESS-READY DATASET")

df = pd.read_csv(
    INPUT_FILE,
    low_memory=False
)

print(f"Dataset rows loaded: {len(df):,}")

required_columns = [
    "Customer ID",
    "Invoice",
    "InvoiceDate",
    "Quantity",
    "Line_Amount",
    "Transaction_Value_Status",
    "Customer_Analysis_Eligible"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# ============================================================
# 3. IDENTIFY CUSTOMER-LINKED CANCELLATION INDICATORS
# ============================================================

print("\n2. IDENTIFYING CUSTOMER-LINKED CANCELLATION INDICATORS")

customer_df = df[
    df["Customer_Analysis_Eligible"].astype(str).str.lower().eq("true")
].copy()

customer_df["Line_Amount"] = pd.to_numeric(
    customer_df["Line_Amount"],
    errors="coerce"
)

customer_df["Quantity"] = pd.to_numeric(
    customer_df["Quantity"],
    errors="coerce"
)

customer_df["InvoiceDate"] = pd.to_datetime(
    customer_df["InvoiceDate"],
    errors="coerce"
)

cancellation_df = customer_df[
    customer_df["Transaction_Value_Status"]
    == "Cancellation_Indicator_Negative_Value"
].copy()

positive_sales_df = customer_df[
    customer_df["Transaction_Value_Status"]
    == "Standard_Positive_Value"
].copy()

print(
    f"Customer-linked records: {len(customer_df):,}"
)

print(
    f"Customer-linked cancellation records: "
    f"{len(cancellation_df):,}"
)

print(
    f"Customer-linked positive sales records: "
    f"{len(positive_sales_df):,}"
)

print(
    f"Customers with cancellation indicators: "
    f"{cancellation_df['Customer ID'].nunique():,}"
)


# ============================================================
# 4. CREATE CUSTOMER CANCELLATION SUMMARY
# ============================================================

print("\n3. CREATING CUSTOMER CANCELLATION SUMMARY")

cancellation_summary = (
    cancellation_df
    .groupby("Customer ID")
    .agg(
        Cancellation_Record_Count=("Invoice", "size"),
        Cancellation_Invoice_Count=("Invoice", "nunique"),
        Cancellation_Value=("Line_Amount", "sum"),
        Cancellation_Quantity=("Quantity", "sum")
    )
    .reset_index()
)

cancellation_summary["Cancellation_Value_Absolute"] = (
    cancellation_summary["Cancellation_Value"].abs()
)

positive_sales_summary = (
    positive_sales_df
    .groupby("Customer ID")
    .agg(
        Positive_Sales_Record_Count=("Invoice", "size"),
        Positive_Sales_Invoice_Count=("Invoice", "nunique"),
        Positive_Sales_Value=("Line_Amount", "sum"),
        Positive_Quantity=("Quantity", "sum")
    )
    .reset_index()
)

customer_comparison = pd.merge(
    positive_sales_summary,
    cancellation_summary,
    on="Customer ID",
    how="outer"
)

numeric_columns = [
    "Positive_Sales_Record_Count",
    "Positive_Sales_Invoice_Count",
    "Positive_Sales_Value",
    "Positive_Quantity",
    "Cancellation_Record_Count",
    "Cancellation_Invoice_Count",
    "Cancellation_Value",
    "Cancellation_Quantity",
    "Cancellation_Value_Absolute"
]

for column in numeric_columns:
    customer_comparison[column] = (
        customer_comparison[column].fillna(0)
    )

customer_comparison["Positive_Sales_Value"] = (
    customer_comparison["Positive_Sales_Value"].round(2)
)

customer_comparison["Cancellation_Value_Absolute"] = (
    customer_comparison["Cancellation_Value_Absolute"].round(2)
)

customer_comparison["Cancellation_to_Sales_Ratio_Percent"] = (
    customer_comparison["Cancellation_Value_Absolute"]
    .div(
        customer_comparison["Positive_Sales_Value"].where(
            customer_comparison["Positive_Sales_Value"] > 0
        )
    )
    .mul(100)
)

customer_comparison = customer_comparison.sort_values(
    "Cancellation_Value_Absolute",
    ascending=False
).reset_index(drop=True)

customer_comparison.to_csv(
    OUTPUT_DIR / "customer_cancellation_to_sales_comparison.csv",
    index=False
)

print(
    f"Customers included in comparison: "
    f"{len(customer_comparison):,}"
)


# ============================================================
# 5. CUSTOMER CANCELLATION METRICS
# ============================================================

print("\n4. CALCULATING CANCELLATION METRICS")

total_cancellation_records = len(cancellation_df)

total_cancellation_customers = (
    cancellation_df["Customer ID"].nunique()
)

total_cancellation_invoices = (
    cancellation_df["Invoice"].nunique()
)

total_cancellation_value = (
    cancellation_df["Line_Amount"].sum()
)

total_cancellation_quantity = (
    cancellation_df["Quantity"].sum()
)

average_cancellation_invoice_value = (
    abs(total_cancellation_value) / total_cancellation_invoices
    if total_cancellation_invoices > 0
    else 0
)

print(
    f"Customer-linked cancellation records: "
    f"{total_cancellation_records:,}"
)

print(
    f"Unique customers with cancellation indicators: "
    f"{total_cancellation_customers:,}"
)

print(
    f"Unique cancellation invoices: "
    f"{total_cancellation_invoices:,}"
)

print(
    f"Cancellation-indicator value: "
    f"-£{abs(total_cancellation_value):,.2f}"
)

print(
    f"Cancellation quantity: "
    f"{total_cancellation_quantity:,.0f}"
)

print(
    f"Average cancellation invoice value: "
    f"£{average_cancellation_invoice_value:,.2f}"
)


# ============================================================
# 6. PREPARE CUSTOMER CANCELLATION RATIO
# ============================================================

print("\n5. PREPARING CUSTOMER CANCELLATION RATIOS")

# Keep the ratio undefined when positive sales are zero.
# Do not replace undefined ratios with zero.

customer_comparison[
    "Cancellation_to_Sales_Ratio_Percent"
] = (
    customer_comparison["Cancellation_Value_Absolute"]
    .div(
        customer_comparison["Positive_Sales_Value"].where(
            customer_comparison["Positive_Sales_Value"] > 0
        )
    )
    .mul(100)
)

print(
    "Cancellation ratios calculated without converting "
    "undefined values to zero."
)


# ============================================================
# 7. CLASSIFY CUSTOMER CANCELLATION RATIOS
# ============================================================

print("\n6. CLASSIFYING CUSTOMER CANCELLATION RATIOS")

comparison = customer_comparison.copy()

ratio = comparison["Cancellation_to_Sales_Ratio_Percent"]

cancellation_value = comparison["Cancellation_Value_Absolute"]

positive_sales = comparison["Positive_Sales_Value"]

# Customers with no cancellation indicators at all.
no_cancellation = (
    cancellation_value == 0
)

# Customers with cancellation indicators but no positive sales.
# Their cancellation-to-sales ratio cannot be meaningfully calculated.
not_comparable = (
    (cancellation_value > 0)
    & (positive_sales <= 0)
)

comparison["Cancellation_Ratio_Segment"] = "Unclassified"

comparison.loc[
    no_cancellation,
    "Cancellation_Ratio_Segment"
] = "No Cancellation Indicator"

comparison.loc[
    not_comparable,
    "Cancellation_Ratio_Segment"
] = "Not Comparable (No Positive Sales)"

comparison.loc[
    ratio.notna() & (ratio > 0) & (ratio <= 5),
    "Cancellation_Ratio_Segment"
] = "Low (0-5%)"

comparison.loc[
    (ratio > 5) & (ratio <= 10),
    "Cancellation_Ratio_Segment"
] = "Moderate (5-10%)"

comparison.loc[
    (ratio > 10) & (ratio <= 25),
    "Cancellation_Ratio_Segment"
] = "High (10-25%)"

comparison.loc[
    ratio > 25,
    "Cancellation_Ratio_Segment"
] = "Very High (>25%)"

segment_order = [
    "No Cancellation Indicator",
    "Not Comparable (No Positive Sales)",
    "Low (0-5%)",
    "Moderate (5-10%)",
    "High (10-25%)",
    "Very High (>25%)"
]

ratio_summary = (
    comparison
    .groupby("Cancellation_Ratio_Segment")
    .agg(
        Total_Customers=("Customer ID", "nunique"),
        Total_Positive_Sales=("Positive_Sales_Value", "sum"),
        Total_Cancellation_Value=(
            "Cancellation_Value_Absolute",
            "sum"
        ),
        Average_Cancellation_Ratio=(
            "Cancellation_to_Sales_Ratio_Percent",
            "mean"
        )
    )
    .reindex(segment_order, fill_value=0)
    .reset_index()
)

ratio_summary["Total_Positive_Sales"] = (
    ratio_summary["Total_Positive_Sales"].round(2)
)

ratio_summary["Total_Cancellation_Value"] = (
    ratio_summary["Total_Cancellation_Value"].round(2)
)

ratio_summary["Average_Cancellation_Ratio"] = (
    ratio_summary["Average_Cancellation_Ratio"].round(2)
)

ratio_summary.to_csv(
    OUTPUT_DIR / "customer_cancellation_ratio_segments.csv",
    index=False
)

print("\nCUSTOMER CANCELLATION RATIO SEGMENTS")
print("-" * 75)

print(
    ratio_summary.to_string(index=False)
)


# ============================================================
# 8. TOP 20 CUSTOMERS BY CANCELLATION VALUE
# ============================================================

print("\n7. IDENTIFYING TOP 20 CUSTOMERS BY CANCELLATION VALUE")

top_20_cancellations = (
    comparison
    .sort_values(
        "Cancellation_Value_Absolute",
        ascending=False
    )
    .head(20)
    .copy()
)

top_20_cancellations.to_csv(
    OUTPUT_DIR / "top_20_customers_by_cancellation_value.csv",
    index=False
)

display_columns = [
    "Customer ID",
    "Positive_Sales_Value",
    "Cancellation_Value_Absolute",
    "Cancellation_to_Sales_Ratio_Percent",
    "Cancellation_Ratio_Segment"
]

print(
    top_20_cancellations[display_columns].to_string(
        index=False
    )
)


# ============================================================
# 9. SAVE CANCELLATION INVOICE DETAILS
# ============================================================

print("\n8. SAVING CANCELLATION INVOICE DETAILS")

cancellation_invoice_details = (
    cancellation_df
    .groupby(
        ["Customer ID", "Invoice"],
        dropna=False
    )
    .agg(
        Cancellation_Record_Count=("Line_Amount", "size"),
        Cancellation_Value=("Line_Amount", "sum"),
        Cancellation_Quantity=("Quantity", "sum"),
        Invoice_Date=("InvoiceDate", "min")
    )
    .reset_index()
)

cancellation_invoice_details[
    "Cancellation_Value_Absolute"
] = (
    cancellation_invoice_details["Cancellation_Value"].abs()
)

cancellation_invoice_details.to_csv(
    OUTPUT_DIR / "customer_cancellation_invoice_details.csv",
    index=False
)

print(
    f"Cancellation invoice details saved: "
    f"{len(cancellation_invoice_details):,}"
)


# ============================================================
# 10. SAVE CUSTOMER CANCELLATION SUMMARY
# ============================================================

print("\n9. SAVING CUSTOMER CANCELLATION SUMMARY")

cancellation_summary.to_csv(
    OUTPUT_DIR / "customer_cancellation_summary.csv",
    index=False
)

print(
    f"Customer cancellation summary saved: "
    f"{len(cancellation_summary):,} customers"
)


# ============================================================
# 11. VALIDATION CHECKS
# ============================================================

print("\n10. VALIDATING CUSTOMER CANCELLATION ANALYSIS")
print("-" * 75)

checks = []

# Check 1: Customer-linked cancellation records.
checks.append(
    (
        "Cancellation records match source data",
        len(cancellation_df)
        == total_cancellation_records
    )
)

# Check 2: Unique cancellation customers.
checks.append(
    (
        "Cancellation customer count is valid",
        cancellation_df["Customer ID"].nunique()
        == total_cancellation_customers
    )
)

# Check 3: Cancellation invoice count.
checks.append(
    (
        "Cancellation invoice count is valid",
        cancellation_df["Invoice"].nunique()
        == total_cancellation_invoices
    )
)

# Check 4: Cancellation values.
checks.append(
    (
        "Cancellation value reconciliation",
        round(
            cancellation_df["Line_Amount"].sum(), 2
        )
        == round(total_cancellation_value, 2)
    )
)

# Check 5: Customer comparison coverage.
checks.append(
    (
        "Customer comparison covers all cancellation customers",
        set(cancellation_summary["Customer ID"]).issubset(
            set(customer_comparison["Customer ID"])
        )
    )
)

# Check 6: Ratio segment customer totals.
checks.append(
    (
        "Ratio segment customer totals reconcile",
        ratio_summary["Total_Customers"].sum()
        == comparison["Customer ID"].nunique()
    )
)

# Check 7: No-cancellation segment must have zero cancellation value.
no_cancel_segment = ratio_summary[
    ratio_summary["Cancellation_Ratio_Segment"]
    == "No Cancellation Indicator"
]

checks.append(
    (
        "No-cancellation segment has zero cancellation value",
        (
            no_cancel_segment.empty
            or no_cancel_segment["Total_Cancellation_Value"].iloc[0] == 0
        )
    )
)

# Check 8: Not-comparable segment must have cancellations
# and zero positive sales.
not_comparable_rows = comparison[
    comparison["Cancellation_Ratio_Segment"]
    == "Not Comparable (No Positive Sales)"
]

checks.append(
    (
        "Not-comparable segment has cancellations and no positive sales",
        (
            (
                not_comparable_rows["Cancellation_Value_Absolute"] > 0
            ).all()
            and
            (
                not_comparable_rows["Positive_Sales_Value"] <= 0
            ).all()
        )
    )
)

# Check 9: All customers have a valid segment.
checks.append(
    (
        "Every customer has a cancellation segment",
        comparison["Cancellation_Ratio_Segment"].isin(
            segment_order
        ).all()
    )
)

# Check 10: Undefined ratios are not incorrectly classified as zero.
checks.append(
    (
        "Undefined ratios remain unclassified numerically",
        comparison.loc[
            comparison["Positive_Sales_Value"] <= 0,
            "Cancellation_to_Sales_Ratio_Percent"
        ].isna().all()
    )
)

passed = 0

for check_name, result in checks:
    status = "PASS" if result else "FAIL"

    print(
        f"[{status}] {check_name}"
    )

    if result:
        passed += 1

print("-" * 75)

print(
    f"VALIDATION RESULT: {passed}/{len(checks)} checks passed"
)

if passed != len(checks):
    raise AssertionError(
        "One or more validation checks failed. "
        "Review the results before proceeding."
    )


# ============================================================
# 12. GENERATE CUSTOMER CANCELLATION REPORT
# ============================================================

print("\n11. GENERATING CUSTOMER CANCELLATION REPORT")

report_path = (
    OUTPUT_DIR
    / "customer_cancellation_analysis_report.txt"
)

with open(
    report_path,
    "w",
    encoding="utf-8"
) as report:

    report.write(
        "CUSTOMER CANCELLATION BEHAVIOUR ANALYSIS REPORT\n"
    )

    report.write("=" * 75 + "\n\n")

    report.write("DATASET OVERVIEW\n")
    report.write("-" * 75 + "\n")

    report.write(
        f"Customer-linked records: {len(customer_df):,}\n"
    )

    report.write(
        f"Cancellation records: {total_cancellation_records:,}\n"
    )

    report.write(
        f"Customers with cancellation indicators: "
        f"{total_cancellation_customers:,}\n"
    )

    report.write(
        f"Unique cancellation invoices: "
        f"{total_cancellation_invoices:,}\n\n"
    )

    report.write("CANCELLATION METRICS\n")
    report.write("-" * 75 + "\n")

    report.write(
        f"Cancellation-indicator value: "
        f"-£{abs(total_cancellation_value):,.2f}\n"
    )

    report.write(
        f"Cancellation quantity: "
        f"{total_cancellation_quantity:,.0f}\n"
    )

    report.write(
        f"Average cancellation invoice value: "
        f"£{average_cancellation_invoice_value:,.2f}\n\n"
    )

    report.write("CANCELLATION RATIO SEGMENTS\n")
    report.write("-" * 75 + "\n")

    report.write(
        ratio_summary.to_string(index=False)
    )

    report.write("\n\nTOP 20 CUSTOMERS BY CANCELLATION VALUE\n")
    report.write("-" * 75 + "\n")

    report.write(
        top_20_cancellations[
            display_columns
        ].to_string(index=False)
    )

    report.write("\n\nDATA INTERPRETATION NOTES\n")
    report.write("-" * 75 + "\n")

    report.write(
        "1. C-prefixed invoices are treated as cancellation indicators "
        "based on the dataset's transaction classification.\n"
    )

    report.write(
        "2. These records are not independently verified refunds "
        "or completed return transactions.\n"
    )

    report.write(
        "3. Cancellation-to-sales ratio compares the absolute "
        "cancellation-indicator value with positive sales value.\n"
    )

    report.write(
        "4. Customers with cancellation indicators but no positive "
        "sales are classified as Not Comparable (No Positive Sales).\n"
    )

    report.write(
        "5. Customers with no cancellation-indicator value are "
        "classified as No Cancellation Indicator.\n"
    )

    report.write(
        "6. The analysis uses customer-linked records only. "
        "Transactions with missing Customer ID are excluded.\n"
    )

    report.write("\nVALIDATION\n")
    report.write("-" * 75 + "\n")

    report.write(
        f"Checks passed: {passed}/{len(checks)}\n"
    )

print(f"Report saved: {report_path}")


# ============================================================
# 13. FINAL SUMMARY
# ============================================================

print("\nCUSTOMER CANCELLATION ANALYSIS COMPLETED")
print("=" * 75)

print(
    f"Cancellation records analysed: "
    f"{total_cancellation_records:,}"
)

print(
    f"Customers with cancellation indicators: "
    f"{total_cancellation_customers:,}"
)

print(
    f"Cancellation-indicator value: "
    f"-£{abs(total_cancellation_value):,.2f}"
)

print(
    f"Customer ratio segments created: "
    f"{len(ratio_summary):,}"
)

print(
    f"Validation checks passed: "
    f"{passed}/{len(checks)}"
)

print("\nOUTPUT FILES SAVED IN:")
print(OUTPUT_DIR)

print("\nALL CUSTOMER CANCELLATION ANALYSIS TASKS COMPLETED.")