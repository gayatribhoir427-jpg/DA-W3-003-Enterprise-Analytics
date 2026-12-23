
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

output_folder.mkdir(parents=True, exist_ok=True)

output_file = (
    output_folder /
    "priority_product_description_review.csv"
)

# ==========================================
# 2. LOAD DESCRIPTION VARIATIONS
# ==========================================

df = pd.read_csv(input_file)

print("\nPRODUCT DESCRIPTION VARIATION INVESTIGATION")
print("===========================================")

print("Description variation records:", len(df))

# ==========================================
# 3. IDENTIFY PRIORITY PRODUCT CODES
# ==========================================

priority_codes = [
    "22423",
    "20713",
    "23084",
    "22734",
    "21181",
    "85123A",
    "85099B",
    "47566B",
    "23843"
]

priority = df[
    df["Product_Code"].astype(str).isin(priority_codes)
].copy()

# ==========================================
# 4. SORT DESCRIPTION VARIATIONS
# ==========================================

priority = priority.sort_values(
    [
        "Product_Code",
        "Description_Record_Count"
    ],
    ascending=[True, False]
)

# ==========================================
# 5. DISPLAY RESULTS
# ==========================================

print("\nPRIORITY PRODUCT DESCRIPTION VARIATIONS")
print("=======================================")

for code in priority_codes:

    product = priority[
        priority["Product_Code"].astype(str) == code
    ]

    if product.empty:
        continue

    print(f"\nPRODUCT CODE: {code}")
    print("-" * 60)

    print(
        product[
            [
                "Description_Normalized",
                "Description_Record_Count",
                "Unique_Description_Count"
            ]
        ].to_string(index=False)
    )

# ==========================================
# 6. VALIDATION
# ==========================================

print("\nVALIDATION CHECKS")
print("=================")

print("Priority product codes requested:", len(priority_codes))

print(
    "Priority product codes found:",
    priority["Product_Code"].nunique()
)

print(
    "Priority description records:",
    len(priority)
)

# ==========================================
# 7. SAVE OUTPUT
# ==========================================

priority.to_csv(
    output_file,
    index=False
)

print("\nOUTPUT FILE SAVED")
print("=================")

print("Review file:", output_file)

print("\nPRODUCT DESCRIPTION VARIATION INVESTIGATION COMPLETED!")