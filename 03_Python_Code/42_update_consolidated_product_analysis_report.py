
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

base = Path(__file__).resolve().parent.parent

analysis_folder = (
    base / "06_Exploratory_Data_Analysis" /
    "05_Product_Analysis"
)

master_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_business_ready_master.csv"
)

output_report = (
    analysis_folder /
    "consolidated_product_analysis_report.txt"
)

output_kpi = (
    analysis_folder /
    "product_analysis_kpi_summary.csv"
)

# ==========================================
# 2. LOAD BUSINESS-READY MASTER DATASET
# ==========================================

print("\nLOADING BUSINESS-READY MASTER DATASET")
print("=" * 50)

if not master_file.exists():
    raise FileNotFoundError(
        f"Master dataset not found: {master_file}"
    )

master_df = pd.read_csv(master_file)

print(f"Master dataset rows: {len(master_df):,}")

required_master_columns = [
    "Quantity",
    "Line_Amount",
    "Transaction_Value_Status"
]

missing_master_columns = [
    col for col in required_master_columns
    if col not in master_df.columns
]

if missing_master_columns:
    raise ValueError(
        f"Missing master dataset columns: "
        f"{missing_master_columns}"
    )

# ==========================================
# 3. LOAD ALL EIGHT PRODUCT DATASETS
# ==========================================

print("\nCONSOLIDATED PRODUCT ANALYSIS")
print("=============================")

files = {
    "performance": "product_performance_summary.csv",
    "top_sales": "top_10_products_by_sales.csv",
    "top_quantity": "top_10_products_by_quantity.csv",
    "top_merchandise": "top_10_non_operational_products.csv",
    "consistency": "product_description_consistency_summary.csv",
    "variations": "product_description_variations.csv",
    "priority_review": "priority_product_description_review.csv",
    "anomalies": "classified_product_description_anomalies.csv"
}

data = {}

for key, filename in files.items():

    file_path = analysis_folder / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required file not found: {file_path}"
        )

    data[key] = pd.read_csv(file_path)

    print(
        f"{filename}: "
        f"{data[key].shape[0]} rows, "
        f"{data[key].shape[1]} columns"
    )

# ==========================================
# 4. VALIDATE REQUIRED COLUMNS
# ==========================================

required_columns = {
    "performance": [
        "Product_Code",
        "Positive_Sales_Value",
        "Positive_Quantity_Sold",
        "Cancellation_Indicator_Value",
        "Total_Transaction_Records"
    ],

    "top_sales": [
        "Sales_Rank",
        "Product_Code",
        "Product_Description",
        "Positive_Sales_Value"
    ],

    "top_quantity": [
        "Quantity_Rank",
        "Product_Code",
        "Product_Description",
        "Positive_Quantity_Sold"
    ],

    "top_merchandise": [
        "Product_Code",
        "Product_Description",
        "Positive_Sales_Value",
        "Transaction_Records",
        "Total_Quantity"
    ],

    "consistency": [
        "Product_Code",
        "Unique_Description_Count",
        "Consistency_Status",
        "Missing_Description_Records"
    ],

    "variations": [
        "Product_Code",
        "Description_Normalized",
        "Description_Record_Count"
    ],

    "priority_review": [
        "Product_Code",
        "Description_Normalized",
        "Description_Record_Count"
    ],

    "anomalies": [
        "Product_Code",
        "Description_Normalized",
        "Description_Record_Count",
        "Anomaly_Category",
        "Review_Required"
    ]
}

for key, columns in required_columns.items():

    missing = [
        column for column in columns
        if column not in data[key].columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns in {files[key]}: {missing}"
        )

print("\nAll required columns verified.")

# ==========================================
# 5. OVERALL TRANSACTION RECONCILIATION
# ==========================================

print("\nOVERALL TRANSACTION RECONCILIATION")
print("=" * 50)

overall_positive_sales = master_df.loc[
    master_df["Line_Amount"] > 0,
    "Line_Amount"
].sum()

overall_cancellation_value = master_df.loc[
    master_df["Transaction_Value_Status"]
    == "Cancellation_Indicator_Negative_Value",
    "Line_Amount"
].sum()

overall_bad_debt_value = master_df.loc[
    master_df["Transaction_Value_Status"]
    == "Bad_Debt_Adjustment_Negative_Value",
    "Line_Amount"
].sum()

overall_zero_value_records = (
    master_df["Transaction_Value_Status"]
    == "Zero_Value_Transaction"
).sum()

overall_positive_quantity = master_df.loc[
    master_df["Quantity"] > 0,
    "Quantity"
].sum()

overall_positive_sales_quantity = master_df.loc[
    master_df["Line_Amount"] > 0,
    "Quantity"
].sum()

overall_zero_value_quantity = master_df.loc[
    (master_df["Quantity"] > 0)
    & (master_df["Line_Amount"] == 0),
    "Quantity"
].sum()

overall_negative_value_positive_quantity = master_df.loc[
    (master_df["Quantity"] > 0)
    & (master_df["Line_Amount"] < 0),
    "Quantity"
].sum()

overall_net_transaction_value = (
    overall_positive_sales
    + overall_cancellation_value
    + overall_bad_debt_value
)

print(f"Positive sales value: £{overall_positive_sales:,.2f}")
print(f"Cancellation value: £{overall_cancellation_value:,.2f}")
print(f"Bad debt adjustment: £{overall_bad_debt_value:,.2f}")
print(f"Zero-value records: {overall_zero_value_records:,}")
print(f"Overall net transaction value: £{overall_net_transaction_value:,.2f}")

print("\nPOSITIVE QUANTITY RECONCILIATION")

print(f"Overall positive quantity: {overall_positive_quantity:,.0f}")
print(f"Positive sales quantity: {overall_positive_sales_quantity:,.0f}")
print(f"Zero-value quantity: {overall_zero_value_quantity:,.0f}")
print(
    "Negative-value positive quantity: "
    f"{overall_negative_value_positive_quantity:,.0f}"
)

quantity_reconciled = (
    overall_positive_quantity
    ==
    overall_positive_sales_quantity
    + overall_zero_value_quantity
    + overall_negative_value_positive_quantity
)

print(f"Quantity reconciliation: {quantity_reconciled}")

# ==========================================
# 6. CALCULATE PRODUCT PERFORMANCE KPIs
# ==========================================

performance = data["performance"]

total_product_codes = performance[
    "Product_Code"
].nunique()

total_positive_sales = performance[
    "Positive_Sales_Value"
].sum()

total_positive_quantity = performance[
    "Positive_Quantity_Sold"
].sum()

total_cancellation_value = performance[
    "Cancellation_Indicator_Value"
].sum()

total_transaction_records = performance[
    "Total_Transaction_Records"
].sum()

product_analysis_net_value = (
    total_positive_sales
    + total_cancellation_value
)

# ==========================================
# 7. PRODUCT DESCRIPTION KPIs
# ==========================================

consistency = data["consistency"]

total_description_variations = len(
    data["variations"]
)

products_multiple_descriptions = (
    consistency["Unique_Description_Count"] > 1
).sum()

products_single_description = (
    consistency["Unique_Description_Count"] == 1
).sum()

products_without_valid_descriptions = (
    consistency["Unique_Description_Count"] == 0
).sum()

total_missing_description_records = (
    consistency["Missing_Description_Records"].sum()
)

total_priority_review_records = len(
    data["priority_review"]
)

anomalies = data["anomalies"]

total_review_required = (
    anomalies["Review_Required"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
    .sum()
)

# ==========================================
# 8. CATEGORY SUMMARIES
# ==========================================

consistency_summary = (
    consistency.groupby("Consistency_Status")
    .agg(
        Product_Count=("Product_Code", "nunique")
    )
    .reset_index()
    .sort_values("Product_Count", ascending=False)
)

anomaly_summary = (
    anomalies.groupby("Anomaly_Category")
    .agg(
        Description_Variations=(
            "Description_Normalized", "count"
        ),
        Transaction_Records=(
            "Description_Record_Count", "sum"
        ),
        Unique_Product_Codes=(
            "Product_Code", "nunique"
        )
    )
    .reset_index()
    .sort_values(
        "Transaction_Records",
        ascending=False
    )
)

# ==========================================
# 9. CREATE KPI SUMMARY
# ==========================================

kpi_summary = pd.DataFrame({
    "Metric": [
        "Total Unique Product Codes",
        "Total Positive Sales Value",
        "Product Analysis Positive Quantity Sold",
        "Overall Positive Quantity",
        "Zero Value Positive Quantity",
        "Bad Debt Positive Quantity",
        "Cancellation Indicator Value",
        "Bad Debt Adjustment Value",
        "Product Analysis Net Transaction Value",
        "Overall Net Transaction Value",
        "Total Product Transaction Records",
        "Products With Multiple Descriptions",
        "Products With Single Description",
        "Products Without Valid Descriptions",
        "Total Description Variations",
        "Missing Description Records",
        "Priority Description Review Records",
        "Review Required Description Variations"
    ],

    "Value": [
        total_product_codes,
        round(total_positive_sales, 2),
        int(total_positive_quantity),
        int(overall_positive_quantity),
        int(overall_zero_value_quantity),
        int(overall_negative_value_positive_quantity),
        round(total_cancellation_value, 2),
        round(overall_bad_debt_value, 2),
        round(product_analysis_net_value, 2),
        round(overall_net_transaction_value, 2),
        int(total_transaction_records),
        int(products_multiple_descriptions),
        int(products_single_description),
        int(products_without_valid_descriptions),
        total_description_variations,
        int(total_missing_description_records),
        total_priority_review_records,
        int(total_review_required)
    ]
})

# ==========================================
# 10. VALIDATION CHECKS
# ==========================================

validation_results = {

    "Product count reconciliation": (
        total_product_codes == len(consistency)
    ),

    "Description variation reconciliation": (
        len(data["variations"]) == len(anomalies)
    ),

    "Anomaly category reconciliation": (
        anomaly_summary["Description_Variations"].sum()
        == len(anomalies)
    ),

    "Description transaction reconciliation": (
        anomalies["Description_Record_Count"].sum()
        == data["variations"]["Description_Record_Count"].sum()
    ),

    "Top sales ranking contains 10 records": (
        len(data["top_sales"]) == 10
    ),

    "Top quantity ranking contains 10 records": (
        len(data["top_quantity"]) == 10
    ),

    "Top merchandise ranking contains 10 records": (
        len(data["top_merchandise"]) == 10
    ),

    "Positive sales value reconciliation": (
        abs(total_positive_sales - overall_positive_sales) < 0.01
    ),

    "Cancellation value reconciliation": (
        abs(total_cancellation_value - overall_cancellation_value) < 0.01
    ),

    "Positive quantity reconciliation": (
        int(total_positive_quantity)
        == int(overall_positive_sales_quantity)
    ),

    "Overall positive quantity reconciliation": (
        quantity_reconciled
    ),

    "Overall net transaction value reconciliation": (
        abs(
            overall_net_transaction_value
            - (
                overall_positive_sales
                + overall_cancellation_value
                + overall_bad_debt_value
            )
        ) < 0.01
    )
}

# ==========================================
# 11. GENERATE CONSOLIDATED REPORT
# ==========================================

report = f"""
=========================================================
CONSOLIDATED PRODUCT ANALYSIS REPORT
DA-W3-003 - ENTERPRISE ANALYTICS
=========================================================

1. OVERALL PRODUCT PERFORMANCE
---------------------------------------------------------

Total unique product codes: {total_product_codes:,}

Total positive sales value: £{total_positive_sales:,.2f}

Product analysis positive quantity sold:
{total_positive_quantity:,.0f}

Cancellation indicator value:
£{total_cancellation_value:,.2f}

Product analysis net transaction value:
£{product_analysis_net_value:,.2f}

Total product transaction records:
{total_transaction_records:,.0f}


2. OVERALL TRANSACTION RECONCILIATION
---------------------------------------------------------

Overall positive sales value:
£{overall_positive_sales:,.2f}

Cancellation indicator value:
£{overall_cancellation_value:,.2f}

Bad debt adjustment value:
£{overall_bad_debt_value:,.2f}

Overall net transaction value:
£{overall_net_transaction_value:,.2f}

Zero-value transaction records:
{overall_zero_value_records:,.0f}


3. POSITIVE QUANTITY RECONCILIATION
---------------------------------------------------------

Overall positive quantity:
{overall_positive_quantity:,.0f}

Positive sales quantity:
{overall_positive_sales_quantity:,.0f}

Zero-value transaction quantity:
{overall_zero_value_quantity:,.0f}

Positive quantity with negative value:
{overall_negative_value_positive_quantity:,.0f}

Quantity reconciliation:
{'PASSED' if quantity_reconciled else 'FAILED'}


IMPORTANT KPI DEFINITIONS:

1. Product analysis positive quantity includes only
   transactions with positive line amounts.

2. Overall positive quantity includes all records
   where Quantity is greater than zero.

3. Zero-value transaction quantities are excluded
   from positive sales quantity.

4. Bad debt adjustments are kept separate from
   product sales performance.

5. Product analysis net transaction value excludes
   bad debt adjustments.

6. Overall net transaction value includes positive
   sales, cancellation indicators and bad debt
   adjustments.

7. Net transaction value is an analytical measure.
   It is not confirmed accounting revenue.


4. TOP 10 PRODUCTS BY POSITIVE SALES
---------------------------------------------------------

{data["top_sales"].to_string(index=False)}


5. TOP 10 PRODUCTS BY POSITIVE QUANTITY
---------------------------------------------------------

{data["top_quantity"].to_string(index=False)}


6. TOP 10 NON-OPERATIONAL PRODUCTS
---------------------------------------------------------

{data["top_merchandise"].to_string(index=False)}


7. PRODUCT DESCRIPTION CONSISTENCY
---------------------------------------------------------

Products with multiple descriptions:
{products_multiple_descriptions}

Products with a single description:
{products_single_description}

Products without valid descriptions:
{products_without_valid_descriptions}

Total description variations:
{total_description_variations}

Missing description records:
{total_missing_description_records}


CONSISTENCY CATEGORY SUMMARY:

{consistency_summary.to_string(index=False)}


8. PRODUCT DESCRIPTION VARIATIONS
---------------------------------------------------------

Total description variation records:
{len(data["variations"])}

Unique product codes represented:
{data["variations"]["Product_Code"].nunique()}


9. PRIORITY PRODUCT DESCRIPTION REVIEW
---------------------------------------------------------

Priority description review records:
{total_priority_review_records}

{data["priority_review"].to_string(index=False)}


10. DESCRIPTION ANOMALY CLASSIFICATION
---------------------------------------------------------

Total classified variations:
{len(anomalies)}

Review-required variations:
{total_review_required}

ANOMALY CATEGORY SUMMARY:

{anomaly_summary.to_string(index=False)}


IMPORTANT CLASSIFICATION LIMITATIONS:

1. Classification uses keyword-based rules.

2. A flagged description is not automatically proof
   of an incorrect product code or data error.

3. Other Description / Not Keyword-Flagged means
   no defined anomaly keyword was detected.

4. Human review is required before correcting
   product descriptions or product codes.

5. No original transaction records were modified.


11. DATA VALIDATION RESULTS
---------------------------------------------------------

"""

for check, result in validation_results.items():

    report += (
        f"{check}: "
        f"{'PASSED' if result else 'FAILED'}\n"
    )

report += """

=========================================================
END OF CONSOLIDATED PRODUCT ANALYSIS REPORT
=========================================================
"""

# ==========================================
# 12. SAVE OUTPUT FILES
# ==========================================

output_report.write_text(
    report,
    encoding="utf-8"
)

kpi_summary.to_csv(
    output_kpi,
    index=False
)

# ==========================================
# 13. DISPLAY FINAL RESULTS
# ==========================================

print("\nPRODUCT ANALYSIS KPI SUMMARY")
print("=============================")

print(kpi_summary.to_string(index=False))

print("\nVALIDATION RESULTS")
print("==================")

for check, result in validation_results.items():

    print(
        f"{check}: "
        f"{'PASSED' if result else 'FAILED'}"
    )

print("\nOUTPUT FILES SAVED")
print("==================")

print("Consolidated report:", output_report)
print("KPI summary:", output_kpi)

if all(validation_results.values()):

    print(
        "\nCONSOLIDATED PRODUCT ANALYSIS "
        "UPDATED SUCCESSFULLY!"
    )

else:

    print(
        "\nWARNING: SOME VALIDATION CHECKS FAILED. "
        "INVESTIGATION REQUIRED."
    )
