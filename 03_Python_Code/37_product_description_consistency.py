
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

summary_file = (
    output_folder / "product_description_consistency_summary.csv"
)

detail_file = (
    output_folder / "product_description_variations.csv"
)

report_file = (
    output_folder / "product_description_consistency_report.txt"
)

# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(input_file)

df["Product_Code"] = (
    df["Product_Code"]
    .astype("string")
    .str.strip()
)

print("\nPRODUCT DESCRIPTION CONSISTENCY ANALYSIS")
print("=========================================")

print("Total dataset records:", len(df))

# ==========================================
# 3. PREPARE PRODUCT DESCRIPTIONS
# ==========================================

product_data = df[
    df["Product_Code"].notna()
    & (df["Product_Code"] != "")
].copy()

product_data["Description_Normalized"] = (
    product_data["Description"]
    .astype("string")
    .str.strip()
    .str.upper()
)

# Treat known missing-value placeholders as missing
missing_placeholders = [
    "",
    "MISSING",
    "NAN",
    "NONE",
    "NULL"
]

valid_descriptions = product_data[
    product_data["Description_Normalized"].notna()
    & ~product_data["Description_Normalized"].isin(
        missing_placeholders
    )
].copy()

print("Records with valid descriptions:", len(valid_descriptions))

# ==========================================
# 4. COUNT DESCRIPTION VARIATIONS
# ==========================================

description_counts = (
    valid_descriptions.groupby(
        ["Product_Code", "Description_Normalized"]
    )
    .size()
    .reset_index(name="Description_Record_Count")
)

# ==========================================
# 5. COUNT ALL PRODUCT CODES
# ==========================================

total_records = (
    product_data.groupby("Product_Code")
    .size()
    .reset_index(name="Total_Product_Records")
)

# Start with ALL product codes, including those
# with no valid descriptions
variation_summary = total_records.copy()

# ==========================================
# 6. CALCULATE DESCRIPTION COUNTS
# ==========================================

description_summary = (
    description_counts.groupby("Product_Code")
    .agg(
        Unique_Description_Count=(
            "Description_Normalized", "nunique"
        ),
        Total_Described_Records=(
            "Description_Record_Count", "sum"
        )
    )
    .reset_index()
)

variation_summary = variation_summary.merge(
    description_summary,
    on="Product_Code",
    how="left"
)

# Fill missing counts for codes with no valid descriptions
variation_summary[
    "Unique_Description_Count"
] = variation_summary[
    "Unique_Description_Count"
].fillna(0).astype(int)

variation_summary[
    "Total_Described_Records"
] = variation_summary[
    "Total_Described_Records"
].fillna(0).astype(int)

# ==========================================
# 7. CLASSIFY DESCRIPTION CONSISTENCY
# ==========================================

def classify_description(count):

    if count == 0:
        return "NO VALID DESCRIPTION"

    elif count == 1:
        return "SINGLE DESCRIPTION"

    else:
        return "MULTIPLE DESCRIPTIONS"


variation_summary["Consistency_Status"] = (
    variation_summary["Unique_Description_Count"]
    .apply(classify_description)
)

variation_summary["Missing_Description_Records"] = (
    variation_summary["Total_Product_Records"]
    - variation_summary["Total_Described_Records"]
)

variation_summary = variation_summary.sort_values(
    [
        "Unique_Description_Count",
        "Total_Described_Records"
    ],
    ascending=[False, False]
).reset_index(drop=True)

# ==========================================
# 8. CREATE DESCRIPTION DETAIL REPORT
# ==========================================

description_variations = description_counts.merge(
    variation_summary[
        [
            "Product_Code",
            "Unique_Description_Count",
            "Consistency_Status"
        ]
    ],
    on="Product_Code",
    how="left"
)

description_variations = description_variations.sort_values(
    [
        "Unique_Description_Count",
        "Product_Code",
        "Description_Record_Count"
    ],
    ascending=[False, True, False]
)

# ==========================================
# 9. ANALYSIS RESULTS
# ==========================================

multiple_description_products = variation_summary[
    variation_summary["Consistency_Status"]
    == "MULTIPLE DESCRIPTIONS"
]

single_description_products = variation_summary[
    variation_summary["Consistency_Status"]
    == "SINGLE DESCRIPTION"
]

no_description_products = variation_summary[
    variation_summary["Consistency_Status"]
    == "NO VALID DESCRIPTION"
]

products_with_missing_records = variation_summary[
    variation_summary["Missing_Description_Records"] > 0
]

print("\nDESCRIPTION CONSISTENCY RESULTS")
print("================================")

print("Unique product codes:", len(variation_summary))

print(
    "Products with multiple descriptions:",
    len(multiple_description_products)
)

print(
    "Products with a single description:",
    len(single_description_products)
)

print(
    "Products with no valid descriptions:",
    len(no_description_products)
)

print(
    "Total description variations:",
    len(description_counts)
)

print(
    "Products with missing description records:",
    len(products_with_missing_records)
)

print(
    "Total missing description records:",
    variation_summary["Missing_Description_Records"].sum()
)

# ==========================================
# 10. TOP INCONSISTENT PRODUCTS
# ==========================================

print("\nTOP 15 PRODUCTS WITH MULTIPLE DESCRIPTIONS")
print("==========================================")

print(
    multiple_description_products.head(15).to_string(
        index=False
    )
)

# ==========================================
# 11. INVESTIGATE PRODUCT CODE 85099B
# ==========================================

print("\nSPECIFIC INVESTIGATION: PRODUCT 85099B")
print("======================================")

product_85099b = description_variations[
    description_variations["Product_Code"] == "85099B"
]

if product_85099b.empty:

    print("No valid descriptions found for 85099B.")

else:

    print(
        product_85099b[
            [
                "Product_Code",
                "Description_Normalized",
                "Description_Record_Count"
            ]
        ].to_string(index=False)
    )

print("\n85099B PRODUCT SUMMARY")

print(
    variation_summary[
        variation_summary["Product_Code"] == "85099B"
    ].to_string(index=False)
)

# ==========================================
# 12. VALIDATION CHECKS
# ==========================================

description_count_check = (
    description_counts["Description_Record_Count"].sum()
    == len(valid_descriptions)
)

product_count_check = (
    variation_summary["Total_Product_Records"].sum()
    == len(product_data)
)

missing_count_check = (
    variation_summary["Missing_Description_Records"].sum()
    == (
        len(product_data) - len(valid_descriptions)
    )
)

unique_product_check = (
    variation_summary["Product_Code"].nunique()
    == product_data["Product_Code"].nunique()
)

print("\nVALIDATION CHECKS")
print("=================")

print("Product summary records:", len(variation_summary))
print("Description detail records:", len(description_variations))

print(
    "Description count reconciliation:",
    description_count_check
)

print(
    "Product count reconciliation:",
    product_count_check
)

print(
    "Missing description reconciliation:",
    missing_count_check
)

print(
    "Unique product code reconciliation:",
    unique_product_check
)

if not all([
    description_count_check,
    product_count_check,
    missing_count_check,
    unique_product_check
]):

    raise ValueError(
        "One or more validation checks failed."
    )

# ==========================================
# 13. SAVE OUTPUT FILES
# ==========================================

variation_summary.to_csv(
    summary_file,
    index=False
)

description_variations.to_csv(
    detail_file,
    index=False
)

# ==========================================
# 14. CREATE INVESTIGATION REPORT
# ==========================================

report = f"""
PRODUCT DESCRIPTION CONSISTENCY REPORT
======================================

Total dataset records: {len(df)}

Records with valid product codes: {len(product_data)}

Records with valid descriptions: {len(valid_descriptions)}

Unique product codes: {len(variation_summary)}

Products with multiple descriptions:
{len(multiple_description_products)}

Products with a single description:
{len(single_description_products)}

Products with no valid descriptions:
{len(no_description_products)}

Total description variations:
{len(description_counts)}

Products with missing description records:
{len(products_with_missing_records)}

Total missing description records:
{variation_summary["Missing_Description_Records"].sum()}

TOP PRODUCTS WITH MULTIPLE DESCRIPTIONS:

{multiple_description_products.head(15).to_string(index=False)}

PRODUCT CODE 85099B INVESTIGATION:

{product_85099b.to_string(index=False)}

VALIDATION:

Description count reconciliation: {description_count_check}

Product count reconciliation: {product_count_check}

Missing description reconciliation: {missing_count_check}

Unique product code reconciliation: {unique_product_check}

IMPORTANT NOTES:

1. Description variations are identified after trimming
   spaces and converting text to uppercase.

2. Known missing-value placeholders are excluded
   from valid description counts.

3. Different descriptions are flagged for investigation,
   not automatically classified as incorrect.

4. No product descriptions are automatically replaced.

5. No transaction records are deleted or modified.
"""

report_file.write_text(report, encoding="utf-8")

# ==========================================
# 15. OUTPUT CONFIRMATION
# ==========================================

print("\nOUTPUT FILES SAVED")
print("==================")

print("Summary:", summary_file)
print("Details:", detail_file)
print("Report:", report_file)

print("\nPRODUCT DESCRIPTION CONSISTENCY ANALYSIS COMPLETED!")