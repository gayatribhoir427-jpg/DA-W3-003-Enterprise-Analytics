
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "02_Cleaned_Datasets" /
    "online_retail_II_business_ready_master.csv"
)

output_folder = (
    base / "06_Exploratory_Data_Analysis" /
    "05_Product_Analysis"
)

output_folder.mkdir(parents=True, exist_ok=True)

summary_file = output_folder / "product_anomaly_investigation.csv"
detail_file = output_folder / "unusual_product_transactions.csv"
report_file = output_folder / "product_anomaly_investigation_report.txt"

# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(input_file)

df["Product_Code"] = df["Product_Code"].astype("string").str.strip()
df["Line_Amount"] = pd.to_numeric(df["Line_Amount"], errors="coerce")
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")

print("\nPRODUCT ANOMALY INVESTIGATION")
print("=============================")

print("Total dataset records:", len(df))

# ==========================================
# 3. SELECT PRODUCTS
# ==========================================

investigate_codes = [
    "M", "DOT", "POST", "23843",
    "84077", "22423", "85123A", "85099B"
]

selected = df[
    df["Product_Code"].isin(investigate_codes)
].copy()

print("Products investigated:", len(investigate_codes))
print("Selected transaction records:", len(selected))

# ==========================================
# 4. PRODUCT DESCRIPTIONS
# ==========================================

product_descriptions = (
    selected.groupby("Product_Code")["Description"]
    .agg(
        lambda x: (
            x.dropna().mode().iloc[0]
            if not x.dropna().mode().empty
            else "DESCRIPTION UNAVAILABLE"
        )
    )
    .rename("Product_Description")
)

# ==========================================
# 5. TRANSACTION RECORD COUNTS
# ==========================================

transaction_records = (
    selected.groupby("Product_Code")
    .size()
    .rename("Transaction_Records")
)

positive_quantity_records = (
    selected.groupby("Product_Code")["Quantity"]
    .apply(lambda x: (x > 0).sum())
    .rename("Positive_Quantity_Records")
)

negative_quantity_records = (
    selected.groupby("Product_Code")["Quantity"]
    .apply(lambda x: (x < 0).sum())
    .rename("Negative_Quantity_Records")
)

# ==========================================
# 6. QUANTITY ANALYSIS
# ==========================================

maximum_quantity = (
    selected.groupby("Product_Code")["Quantity"]
    .max()
    .rename("Maximum_Quantity")
)

minimum_quantity = (
    selected.groupby("Product_Code")["Quantity"]
    .min()
    .rename("Minimum_Quantity")
)

total_quantity = (
    selected.groupby("Product_Code")["Quantity"]
    .sum()
    .rename("Total_Quantity")
)

# ==========================================
# 7. POSITIVE SALES ANALYSIS
# ==========================================

positive_data = selected[
    selected["Transaction_Value_Status"]
    == "Standard_Positive_Value"
].copy()

positive_sales = (
    positive_data.groupby("Product_Code")["Line_Amount"]
    .sum()
    .rename("Positive_Sales_Value")
)

positive_sales_count = (
    positive_data.groupby("Product_Code")
    .size()
    .rename("Positive_Sales_Records")
)

# ==========================================
# 8. CANCELLATION-INDICATOR ANALYSIS
# ==========================================

cancellation_data = selected[
    selected["Transaction_Value_Status"]
    == "Cancellation_Indicator_Negative_Value"
].copy()

cancellation_value = (
    cancellation_data.groupby("Product_Code")["Line_Amount"]
    .sum()
    .rename("Cancellation_Indicator_Value")
)

cancellation_count = (
    cancellation_data.groupby("Product_Code")
    .size()
    .rename("Cancellation_Indicator_Records")
)

# ==========================================
# 9. COMBINE PRODUCT METRICS
# ==========================================

summary = pd.concat(
    [
        product_descriptions,
        transaction_records,
        positive_quantity_records,
        negative_quantity_records,
        maximum_quantity,
        minimum_quantity,
        total_quantity,
        positive_sales_count,
        positive_sales,
        cancellation_count,
        cancellation_value
    ],
    axis=1
).reset_index()

summary["Positive_Sales_Value"] = (
    summary["Positive_Sales_Value"].fillna(0).round(2)
)

summary["Cancellation_Indicator_Value"] = (
    summary["Cancellation_Indicator_Value"].fillna(0).round(2)
)

summary = summary.sort_values(
    "Positive_Sales_Value",
    ascending=False
).reset_index(drop=True)

# ==========================================
# 10. INDEPENDENT SALES VERIFICATION
# ==========================================

direct_positive_total = round(
    positive_data["Line_Amount"].sum(), 2
)

summary_positive_total = round(
    summary["Positive_Sales_Value"].sum(), 2
)

direct_cancellation_total = round(
    cancellation_data["Line_Amount"].sum(), 2
)

summary_cancellation_total = round(
    summary["Cancellation_Indicator_Value"].sum(), 2
)

print("\nAGGREGATION VERIFICATION")
print("========================")

print(
    summary[
        [
            "Product_Code",
            "Positive_Sales_Records",
            "Positive_Sales_Value",
            "Cancellation_Indicator_Value"
        ]
    ].to_string(index=False)
)

print("\nDirect positive sales total:", direct_positive_total)
print("Summary positive sales total:", summary_positive_total)

print("\nDirect cancellation total:", direct_cancellation_total)
print("Summary cancellation total:", summary_cancellation_total)

# ==========================================
# 11. PRODUCT CLASSIFICATION BREAKDOWN
# ==========================================

classification = pd.crosstab(
    selected["Product_Code"],
    selected["Transaction_Value_Status"]
)

print("\nTRANSACTION CLASSIFICATION BREAKDOWN")
print("====================================")

print(classification.to_string())

# ==========================================
# 12. INVESTIGATE LARGE QUANTITIES
# ==========================================

large_quantity = selected[
    selected["Quantity"].abs() >= 10000
].copy()

large_quantity = large_quantity.sort_values(
    "Quantity",
    ascending=False
)

detail_columns = [
    "Invoice",
    "Product_Code",
    "Description",
    "Quantity",
    "InvoiceDate",
    "Price",
    "Line_Amount",
    "Transaction_Value_Status",
    "Country"
]

print("\nTRANSACTIONS WITH ABSOLUTE QUANTITY >= 10,000")
print("============================================")

if large_quantity.empty:
    print("No matching transactions found.")
else:
    print(
        large_quantity[detail_columns]
        .to_string(index=False)
    )

# ==========================================
# 13. VALIDATION CHECKS
# ==========================================

print("\nVALIDATION CHECKS")
print("=================")

positive_check = abs(
    direct_positive_total - summary_positive_total
) < 0.01

cancellation_check = abs(
    direct_cancellation_total - summary_cancellation_total
) < 0.01

print("Positive sales aggregation:", "PASS" if positive_check else "FAIL")
print("Cancellation aggregation:", "PASS" if cancellation_check else "FAIL")

print("Selected transaction records:", len(selected))
print("Product summary records:", len(summary))
print("Large quantity transactions:", len(large_quantity))

if not positive_check or not cancellation_check:
    raise ValueError(
        "Aggregation validation failed. Do not use the summary outputs."
    )

# ==========================================
# 14. SAVE CSV OUTPUTS
# ==========================================

summary.to_csv(summary_file, index=False)

large_quantity[detail_columns].to_csv(
    detail_file,
    index=False
)

# ==========================================
# 15. CREATE INVESTIGATION REPORT
# ==========================================

report = f"""
PRODUCT ANOMALY INVESTIGATION REPORT
====================================

Total dataset records: {len(df)}

Products investigated: {len(investigate_codes)}

Selected transaction records: {len(selected)}

Transactions with absolute quantity >= 10,000:
{len(large_quantity)}

PRODUCT-LEVEL SUMMARY:
{summary.to_string(index=False)}

TRANSACTION CLASSIFICATION BREAKDOWN:
{classification.to_string()}

INDEPENDENT AGGREGATION VERIFICATION:

Direct positive sales total: {direct_positive_total}
Summary positive sales total: {summary_positive_total}

Direct cancellation total: {direct_cancellation_total}
Summary cancellation total: {summary_cancellation_total}

Positive sales validation: {"PASS" if positive_check else "FAIL"}
Cancellation validation: {"PASS" if cancellation_check else "FAIL"}

IMPORTANT NOTES:

1. Large quantities are flagged for investigation,
   not automatically classified as errors.

2. Service and operational entries require
   business-context verification.

3. Cancellation-indicator records are not
   independently verified refunds or returns.

4. No transaction records were modified or removed.

5. Positive sales include only Standard_Positive_Value records.

6. Cancellation-indicator values are calculated separately.

7. Aggregation totals are independently verified
   against the selected transaction records.
"""

report_file.write_text(report, encoding="utf-8")

# ==========================================
# 16. OUTPUT CONFIRMATION
# ==========================================

print("\nOUTPUT FILES SAVED")
print("==================")

print("Summary:", summary_file)
print("Unusual transactions:", detail_file)
print("Report:", report_file)

print("\nPRODUCT ANOMALY INVESTIGATION COMPLETED!")