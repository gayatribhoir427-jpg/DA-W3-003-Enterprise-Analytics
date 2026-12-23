
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

base = Path(__file__).resolve().parent.parent

input_file = (
    base / "06_Exploratory_Data_Analysis" /
    "05_Product_Analysis" /
    "product_description_variations.csv"
)

output_folder = (
    base / "06_Exploratory_Data_Analysis" /
    "05_Product_Analysis"
)

output_file = (
    output_folder /
    "classified_product_description_anomalies.csv"
)

report_file = (
    output_folder /
    "description_anomaly_classification_report.txt"
)

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(input_file)

df["Product_Code"] = (
    df["Product_Code"].astype(str).str.strip()
)

df["Description_Normalized"] = (
    df["Description_Normalized"]
    .fillna("")
    .astype(str)
    .str.strip()
    .str.upper()
)

print("\nPRODUCT DESCRIPTION ANOMALY CLASSIFICATION")
print("===========================================")

print("Description records:", len(df))

# ==========================================
# 3. DEFINE CLASSIFICATION RULES
# ==========================================

def classify_description(description):

    text = description.upper()

    damage_keywords = [
        "DAMAGED", "DAMAGE", "BROKEN",
        "SMASHED", "FAULTY", "WONKY",
        "UNEVEN", "DEFECT"
    ]

    mismatch_keywords = [
        "WRONGLY CODED",
        "WRONGLY MARKED",
        "INCORRECTLY CODED",
        "WRONGLY"
    ]

    operational_keywords = [
        "AMAZON", "WEBSITE", "DOTCOM",
        "ONLINE ORDER", "ONLINE RETAIL",
        "STOCK TO ALLOCATE", "TEMP ADJUSTMENT",
        "ADJUSTMENT", "AMENDMENT",
        "CARGO ORDER", "ALLOCATE STOCK",
        "CARTON QNTY", "FIXED"
    ]

    credit_keywords = [
        "CREDITED", "CREDIT",
        "REVERSE", "REFUND"
    ]

    if any(word in text for word in damage_keywords):
        return "Damage / Quality Note"

    elif any(word in text for word in mismatch_keywords):
        return "Possible Product-Code Mismatch"

    elif any(word in text for word in credit_keywords):
        return "Credit / Reversal Note"

    elif any(word in text for word in operational_keywords):
        return "Operational / Adjustment Note"

    elif text in ["", "NAN", "NONE", "NULL", "MISSING"]:
        return "Missing Description"

    else:
        return "Other Description / Not Keyword-Flagged"


df["Anomaly_Category"] = (
    df["Description_Normalized"]
    .apply(classify_description)
)

df["Review_Required"] = (
    df["Anomaly_Category"]
    != "Other Description / Not Keyword-Flagged"
)

# ==========================================
# 4. CATEGORY SUMMARY
# ==========================================

category_summary = (
    df.groupby("Anomaly_Category")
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

print("\nANOMALY CATEGORY SUMMARY")
print("========================")

print(category_summary.to_string(index=False))

# ==========================================
# 5. PRODUCT CODE MISMATCH REVIEW
# ==========================================

mismatch_records = df[
    df["Anomaly_Category"]
    == "Possible Product-Code Mismatch"
]

print("\nPOSSIBLE PRODUCT-CODE MISMATCHES")
print("================================")

if mismatch_records.empty:
    print("No matching descriptions found.")
else:
    print(
        mismatch_records[
            [
                "Product_Code",
                "Description_Normalized",
                "Description_Record_Count"
            ]
        ].to_string(index=False)
    )

# ==========================================
# 6. DAMAGE / QUALITY REVIEW
# ==========================================

damage_records = df[
    df["Anomaly_Category"]
    == "Damage / Quality Note"
]

print("\nDAMAGE / QUALITY DESCRIPTION RECORDS")
print("====================================")

print(
    damage_records[
        [
            "Product_Code",
            "Description_Normalized",
            "Description_Record_Count"
        ]
    ].to_string(index=False)
)

# ==========================================
# 7. VALIDATION
# ==========================================

print("\nVALIDATION CHECKS")
print("=================")

print("Input description records:", len(df))

print(
    "Classified description records:",
    len(df["Anomaly_Category"])
)

original_record_total = pd.read_csv(
    input_file
)["Description_Record_Count"].sum()

print(
    "Record count reconciliation:",
    df["Description_Record_Count"].sum()
    == original_record_total
)

print(
    "Unclassified records:",
    df["Anomaly_Category"].isna().sum()
)

print(
    "Review required records:",
    df["Review_Required"].sum()
)

# ==========================================
# 8. SAVE OUTPUT
# ==========================================

df.to_csv(output_file, index=False)

report = f"""
PRODUCT DESCRIPTION ANOMALY CLASSIFICATION REPORT
=================================================

Total description variation records: {len(df)}

Total transaction records represented:
{df["Description_Record_Count"].sum()}

CATEGORY SUMMARY:

{category_summary.to_string(index=False)}

POSSIBLE PRODUCT-CODE MISMATCHES:

{mismatch_records.to_string(index=False)}

DAMAGE / QUALITY NOTES:

{damage_records.to_string(index=False)}

IMPORTANT LIMITATIONS:

1. Categories are assigned using keyword-based rules.

2. Classification is preliminary and requires human review.

3. A description containing a keyword is not automatically
   proof of a data error.

4. Other Description / Not Keyword-Flagged means that
   no defined anomaly keyword was detected. It does not
   guarantee that the description is correct.

5. No descriptions or transaction records were modified.

6. No product codes were automatically corrected.
"""

report_file.write_text(report, encoding="utf-8")

print("\nOUTPUT FILES SAVED")
print("==================")

print("Classified data:", output_file)
print("Report:", report_file)

print("\nDESCRIPTION ANOMALY CLASSIFICATION COMPLETED!")