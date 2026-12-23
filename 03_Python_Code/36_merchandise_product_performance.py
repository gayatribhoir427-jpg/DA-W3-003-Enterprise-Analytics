
import pandas as pd
import matplotlib.pyplot as plt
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

csv_file = output_folder / "top_10_non_operational_products.csv"
chart_file = output_folder / "top_10_non_operational_products.png"
report_file = output_folder / "non_operational_product_report.txt"

# ==========================================
# 2. LOAD DATA
# ==========================================

df = pd.read_csv(input_file)

df["Product_Code"] = (
    df["Product_Code"].astype("string").str.strip()
)

df["Line_Amount"] = pd.to_numeric(
    df["Line_Amount"], errors="coerce"
)

print("\nNON-OPERATIONAL PRODUCT PERFORMANCE")
print("===================================")

print("Total dataset records:", len(df))

# ==========================================
# 3. FILTER POSITIVE SALES
# ==========================================

positive = df[
    df["Transaction_Value_Status"]
    == "Standard_Positive_Value"
].copy()

# ==========================================
# 4. EXCLUDE KNOWN OPERATIONAL CODES
# ==========================================

operational_codes = ["M", "DOT", "POST"]

excluded = positive[
    positive["Product_Code"].isin(operational_codes)
]

analysis_data = positive[
    ~positive["Product_Code"].isin(operational_codes)
].copy()

print("Positive sales records:", len(positive))
print("Excluded operational records:", len(excluded))
print("Remaining records:", len(analysis_data))

# ==========================================
# 5. PRODUCT-LEVEL PERFORMANCE
# ==========================================

product_summary = (
    analysis_data.groupby("Product_Code")
    .agg(
        Product_Description=("Description", "first"),
        Positive_Sales_Value=("Line_Amount", "sum"),
        Transaction_Records=("Line_Amount", "count"),
        Total_Quantity=("Quantity", "sum")
    )
    .reset_index()
)

product_summary = product_summary.sort_values(
    "Positive_Sales_Value",
    ascending=False
)

# ==========================================
# 6. TOP 10 STOCK CODES
# ==========================================

top_10 = product_summary.head(10).copy()

top_10["Positive_Sales_Value"] = (
    top_10["Positive_Sales_Value"].round(2)
)

print("\nTOP 10 STOCK CODES EXCLUDING KNOWN OPERATIONAL CODES")
print("====================================================")

print(top_10.to_string(index=False))

# ==========================================
# 7. VALIDATION
# ==========================================

print("\nVALIDATION CHECKS")
print("=================")

print("Top 10 records:", len(top_10))

print(
    "Operational codes remaining:",
    top_10["Product_Code"].isin(operational_codes).sum()
)

print(
    "Remaining positive sales total:",
    round(analysis_data["Line_Amount"].sum(), 2)
)

if top_10["Product_Code"].isin(operational_codes).any():
    raise ValueError("Operational code found in top 10.")

if len(top_10) != 10:
    raise ValueError("Expected 10 stock codes.")

# ==========================================
# 8. CREATE BAR CHART
# ==========================================

plot_data = top_10.sort_values(
    "Positive_Sales_Value",
    ascending=True
)

fig, ax = plt.subplots(figsize=(13, 8))

bars = ax.barh(
    plot_data["Product_Code"].astype(str)
    + " | "
    + plot_data["Product_Description"].fillna("Unknown").astype(str).str.slice(0, 38),
    plot_data["Positive_Sales_Value"],
    height=0.68
)

for bar, value in zip(
    bars,
    plot_data["Positive_Sales_Value"]
):
    ax.text(
        bar.get_width() + 3000,
        bar.get_y() + bar.get_height() / 2,
        f"£{value:,.0f}",
        va="center",
        fontsize=9,
        fontweight="bold"
    )

ax.set_title(
    "Top 10 Stock Codes by Positive Sales\n(Excluding Known Operational Codes)",
    fontsize=15,
    fontweight="bold",
    pad=18
)

ax.set_xlabel("Positive Sales Value (£)")
ax.set_ylabel("Stock Code and Description")

ax.grid(axis="x", linestyle="--", alpha=0.3)
ax.set_axisbelow(True)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.set_xlim(
    0,
    plot_data["Positive_Sales_Value"].max() * 1.18
)

plt.tight_layout()

plt.savefig(
    chart_file,
    dpi=300,
    bbox_inches="tight"
)

# ==========================================
# 9. SAVE OUTPUTS
# ==========================================

top_10.to_csv(csv_file, index=False)

report = f"""
NON-OPERATIONAL PRODUCT PERFORMANCE REPORT
===========================================

Total dataset records: {len(df)}

Positive sales records: {len(positive)}

Excluded operational codes: {operational_codes}

Excluded operational transaction records: {len(excluded)}

Remaining transaction records: {len(analysis_data)}

Remaining positive sales value:
£{analysis_data["Line_Amount"].sum():,.2f}

TOP 10 STOCK CODES:

{top_10.to_string(index=False)}

IMPORTANT NOTES:

1. Only Standard_Positive_Value records are included.

2. Known operational codes M, DOT and POST are excluded.

3. Remaining codes are not automatically verified
   as physical merchandise.

4. No source dataset records were deleted or modified.
"""

report_file.write_text(report, encoding="utf-8")

plt.show()

print("\nOUTPUT FILES SAVED")
print("==================")
print("CSV:", csv_file)
print("Chart:", chart_file)
print("Report:", report_file)

print("\nNON-OPERATIONAL PRODUCT ANALYSIS COMPLETED!")