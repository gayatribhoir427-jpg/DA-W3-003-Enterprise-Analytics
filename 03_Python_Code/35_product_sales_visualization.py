
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.patches import Patch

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

chart_file = (
    output_folder /
    "top_10_product_sales_visualization.png"
)

csv_file = (
    output_folder /
    "top_10_product_sales_visualization_data.csv"
)

# ==========================================
# 2. LOAD DATASET
# ==========================================

df = pd.read_csv(input_file)

df["Product_Code"] = (
    df["Product_Code"].astype("string").str.strip()
)

df["Line_Amount"] = pd.to_numeric(
    df["Line_Amount"], errors="coerce"
)

print("\nPRODUCT SALES VISUALIZATION")
print("===========================")

print("Total dataset records:", len(df))

# ==========================================
# 3. FILTER POSITIVE SALES
# ==========================================

positive = df[
    df["Transaction_Value_Status"]
    == "Standard_Positive_Value"
].copy()

print("Positive sales records:", len(positive))

# ==========================================
# 4. CALCULATE PRODUCT PERFORMANCE
# ==========================================

sales_summary = (
    positive.groupby("Product_Code")
    .agg(
        Positive_Sales_Value=("Line_Amount", "sum"),
        Transaction_Records=("Line_Amount", "count")
    )
    .reset_index()
)

description_summary = (
    positive.groupby("Product_Code")["Description"]
    .agg(
        lambda x: (
            x.dropna().mode().iloc[0]
            if not x.dropna().mode().empty
            else "DESCRIPTION UNAVAILABLE"
        )
    )
    .reset_index(name="Product_Description")
)

sales_summary = sales_summary.merge(
    description_summary,
    on="Product_Code",
    how="left"
)

# ==========================================
# 5. CLASSIFY KNOWN OPERATIONAL CODES
# ==========================================

operational_codes = ["M", "DOT", "POST"]

sales_summary["Entry_Type"] = sales_summary[
    "Product_Code"
].apply(
    lambda code:
    "Operational / Service Code"
    if code in operational_codes
    else "Other Stock Code"
)

# ==========================================
# 6. SELECT TOP 10
# ==========================================

top_10 = (
    sales_summary.sort_values(
        "Positive_Sales_Value",
        ascending=False
    )
    .head(10)
    .copy()
)

top_10["Positive_Sales_Value"] = (
    top_10["Positive_Sales_Value"].round(2)
)

top_10["Chart_Label"] = (
    top_10["Product_Code"].astype(str)
    + " | "
    + top_10["Product_Description"].fillna("Unknown")
    .astype(str).str.slice(0, 38)
)

print("\nTOP 10 PRODUCT / SERVICE CODES")
print("==============================")

print(
    top_10[
        [
            "Product_Code",
            "Product_Description",
            "Entry_Type",
            "Positive_Sales_Value",
            "Transaction_Records"
        ]
    ].to_string(index=False)
)

# ==========================================
# 7. VALIDATION
# ==========================================

print("\nVALIDATION CHECKS")
print("=================")

print("Top 10 records:", len(top_10))
print(
    "Top 10 positive sales total:",
    round(top_10["Positive_Sales_Value"].sum(), 2)
)

print(
    "Operational/service codes in top 10:",
    (top_10["Entry_Type"] == "Operational / Service Code").sum()
)

if top_10["Product_Code"].duplicated().any():
    raise ValueError("Duplicate product codes found.")

if len(top_10) != 10:
    raise ValueError("Expected 10 product codes.")

# ==========================================
# 8. CREATE HORIZONTAL BAR CHART
# ==========================================

plot_data = top_10.sort_values(
    "Positive_Sales_Value",
    ascending=True
)

colors = [
    "#E69F00"
    if entry_type == "Operational / Service Code"
    else "#2878B5"
    for entry_type in plot_data["Entry_Type"]
]

fig, ax = plt.subplots(figsize=(13, 8))

bars = ax.barh(
    plot_data["Chart_Label"],
    plot_data["Positive_Sales_Value"],
    color=colors,
    edgecolor="white",
    height=0.68
)

# Add value labels
for bar, value in zip(
    bars,
    plot_data["Positive_Sales_Value"]
):
    ax.text(
        bar.get_width() + 3500,
        bar.get_y() + bar.get_height() / 2,
        f"£{value:,.0f}",
        va="center",
        fontsize=9,
        fontweight="bold"
    )

# Chart title and labels
ax.set_title(
    "Top 10 Product / Service Codes by Positive Sales",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel(
    "Positive Sales Value (£)",
    fontsize=11
)

ax.set_ylabel(
    "Product Code and Description",
    fontsize=11
)

# Legend
legend_items = [
    Patch(
        facecolor="#2878B5",
        label="Other stock codes"
    ),
    Patch(
        facecolor="#E69F00",
        label="Known operational / service codes"
    )
]

ax.legend(
    handles=legend_items,
    loc="lower right",
    frameon=True
)

# Formatting
ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.3
)

ax.set_axisbelow(True)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

ax.set_xlim(
    0,
    plot_data["Positive_Sales_Value"].max() * 1.18
)

plt.tight_layout()

# ==========================================
# 9. SAVE OUTPUTS
# ==========================================

plt.savefig(
    chart_file,
    dpi=300,
    bbox_inches="tight"
)

top_10.to_csv(
    csv_file,
    index=False
)

plt.show()

# ==========================================
# 10. OUTPUT CONFIRMATION
# ==========================================

print("\nOUTPUT FILES SAVED")
print("==================")

print("Chart:", chart_file)
print("Data:", csv_file)

print("\nPRODUCT SALES VISUALIZATION COMPLETED!")