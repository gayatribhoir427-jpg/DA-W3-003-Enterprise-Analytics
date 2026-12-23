
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# ---------------------------------------------------------
# 1. PROJECT PATHS
# ---------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = (
    BASE_DIR
    / "06_Exploratory_Data_Analysis"
    / "06_Customer_Analysis"
)

DETAILS_FILE = OUTPUT_DIR / "customer_retention_risk_details.csv"
SUMMARY_FILE = OUTPUT_DIR / "customer_retention_status_summary.csv"
TOP_RISK_FILE = OUTPUT_DIR / "top_20_customers_potential_churn_risk.csv"

print("\nCUSTOMER RETENTION VISUALIZATION")
print("=" * 75)

# ---------------------------------------------------------
# 2. LOAD DATA
# ---------------------------------------------------------

print("\n1. LOADING CUSTOMER RETENTION DATA")
print("-" * 75)

details = pd.read_csv(DETAILS_FILE)
summary = pd.read_csv(SUMMARY_FILE)
top_risk = pd.read_csv(TOP_RISK_FILE)

print("Customer details:", details.shape)
print("Retention summary:", summary.shape)
print("Top risk customers:", top_risk.shape)

# ---------------------------------------------------------
# 3. VALIDATE REQUIRED COLUMNS
# ---------------------------------------------------------

print("\n2. VALIDATING REQUIRED COLUMNS")
print("-" * 75)

required_columns = {
    "details": [
        "Customer ID",
        "Recency_Days",
        "Total_Positive_Sales",
        "Retention_Status",
    ],
    "summary": [
        "Retention_Status",
        "Total_Customers",
        "Total_Positive_Sales",
        "Customer_Share_Percent",
        "Sales_Share_Percent",
        "Average_Recency_Days",
    ],
    "top_risk": [
        "Customer ID",
        "Total_Positive_Sales",
        "Recency_Days",
        "Retention_Status",
    ],
}

for column in required_columns["details"]:
    assert column in details.columns, f"Missing details column: {column}"

for column in required_columns["summary"]:
    assert column in summary.columns, f"Missing summary column: {column}"

for column in required_columns["top_risk"]:
    assert column in top_risk.columns, f"Missing top-risk column: {column}"

print("All required columns verified.")

# ---------------------------------------------------------
# 4. PREPARE VISUALIZATION DATA
# ---------------------------------------------------------

print("\n3. PREPARING VISUALIZATION DATA")
print("-" * 75)

status_order = [
    "On Track",
    "Watch",
    "At Risk",
    "High Risk",
    "Single-Purchase Customer",
    "Insufficient Cadence History",
]

summary["Retention_Status"] = pd.Categorical(
    summary["Retention_Status"],
    categories=status_order,
    ordered=True,
)

summary = summary.sort_values("Retention_Status").copy()

top_risk = top_risk.sort_values(
    "Total_Positive_Sales",
    ascending=True,
).copy()

top_risk["Customer_Label"] = (
    top_risk["Customer ID"]
    .astype("Int64")
    .astype(str)
)

print("Retention categories:", summary["Retention_Status"].nunique())
print("Top-risk customers available:", len(top_risk))

# ---------------------------------------------------------
# 5. CHART 1: CUSTOMER DISTRIBUTION
# ---------------------------------------------------------

print("\n4. CREATING CUSTOMER DISTRIBUTION CHART")
print("-" * 75)

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.bar(
    summary["Retention_Status"].astype(str),
    summary["Total_Customers"],
)

ax.set_title(
    "Customer Distribution by Retention Status",
    fontsize=16,
    fontweight="bold",
    pad=18,
)

ax.set_xlabel("Retention Status", fontsize=11)
ax.set_ylabel("Number of Customers", fontsize=11)

ax.tick_params(axis="x", rotation=25)

for bar in bars:
    height = bar.get_height()
    ax.annotate(
        f"{height:,.0f}",
        (bar.get_x() + bar.get_width() / 2, height),
        ha="center",
        va="bottom",
        fontsize=9,
    )

ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

plt.tight_layout()

chart1 = OUTPUT_DIR / "customer_retention_status_distribution.png"
plt.savefig(chart1, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", chart1.name)

# ---------------------------------------------------------
# 6. CHART 2: SALES CONTRIBUTION
# ---------------------------------------------------------

print("\n5. CREATING SALES CONTRIBUTION CHART")
print("-" * 75)

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.bar(
    summary["Retention_Status"].astype(str),
    summary["Total_Positive_Sales"],
)

ax.set_title(
    "Positive Sales Contribution by Retention Status",
    fontsize=16,
    fontweight="bold",
    pad=18,
)

ax.set_xlabel("Retention Status", fontsize=11)
ax.set_ylabel("Positive Sales Value (£)", fontsize=11)

ax.yaxis.set_major_formatter(
    FuncFormatter(lambda value, position: f"£{value / 1_000_000:.1f}M")
)

ax.tick_params(axis="x", rotation=25)

for bar in bars:
    height = bar.get_height()
    ax.annotate(
        f"£{height / 1_000_000:.2f}M",
        (bar.get_x() + bar.get_width() / 2, height),
        ha="center",
        va="bottom",
        fontsize=9,
    )

ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

plt.tight_layout()

chart2 = OUTPUT_DIR / "customer_retention_sales_contribution.png"
plt.savefig(chart2, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", chart2.name)

# ---------------------------------------------------------
# 7. CHART 3: AVERAGE RECENCY
# ---------------------------------------------------------

print("\n6. CREATING CUSTOMER RECENCY CHART")
print("-" * 75)

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.bar(
    summary["Retention_Status"].astype(str),
    summary["Average_Recency_Days"],
)

ax.set_title(
    "Average Customer Recency by Retention Status",
    fontsize=16,
    fontweight="bold",
    pad=18,
)

ax.set_xlabel("Retention Status", fontsize=11)
ax.set_ylabel("Average Recency (Days)", fontsize=11)

ax.tick_params(axis="x", rotation=25)

for bar in bars:
    height = bar.get_height()
    ax.annotate(
        f"{height:.1f} days",
        (bar.get_x() + bar.get_width() / 2, height),
        ha="center",
        va="bottom",
        fontsize=9,
    )

ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

plt.tight_layout()

chart3 = OUTPUT_DIR / "customer_average_recency_by_status.png"
plt.savefig(chart3, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", chart3.name)

# ---------------------------------------------------------
# 8. CHART 4: TOP 20 POTENTIAL CHURN-RISK CUSTOMERS
# ---------------------------------------------------------

print("\n7. CREATING TOP 20 POTENTIAL CHURN-RISK CHART")
print("-" * 75)

fig, ax = plt.subplots(figsize=(12, 9))

bars = ax.barh(
    top_risk["Customer_Label"],
    top_risk["Total_Positive_Sales"],
)

ax.set_title(
    "Top 20 Potential Churn-Risk Customers by Historical Positive Sales",
    fontsize=15,
    fontweight="bold",
    pad=18,
)

ax.set_xlabel("Historical Positive Sales (£)", fontsize=11)
ax.set_ylabel("Customer ID", fontsize=11)

ax.xaxis.set_major_formatter(
    FuncFormatter(lambda value, position: f"£{value / 1_000:.0f}K")
)

for bar in bars:
    width = bar.get_width()
    ax.annotate(
        f"£{width:,.0f}",
        (width, bar.get_y() + bar.get_height() / 2),
        xytext=(5, 0),
        textcoords="offset points",
        va="center",
        fontsize=8,
    )

ax.grid(axis="x", alpha=0.25)
ax.set_axisbelow(True)

plt.tight_layout()

chart4 = OUTPUT_DIR / "top_20_potential_churn_risk_customers.png"
plt.savefig(chart4, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", chart4.name)

# ---------------------------------------------------------
# 9. VALIDATION
# ---------------------------------------------------------

print("\n8. VALIDATING GENERATED VISUALIZATIONS")
print("-" * 75)

checks = []

checks.append(
    ("Customer distribution reconciles",
     int(summary["Total_Customers"].sum()) == len(details))
)

checks.append(
    ("Sales contribution reconciles",
     abs(
         summary["Total_Positive_Sales"].sum()
         - details["Total_Positive_Sales"].sum()
     ) < 0.02)
)

checks.append(
    ("All six retention statuses are represented",
     len(summary) == 6)
)

checks.append(
    ("Top 20 chart contains 20 customers",
     len(top_risk) == 20)
)

checks.append(
    ("All four visualization files exist",
     all(
         path.exists() and path.stat().st_size > 0
         for path in [chart1, chart2, chart3, chart4]
     ))
)

passed = 0

for description, result in checks:
    if result:
        print(f"[PASS] {description}")
        passed += 1
    else:
        print(f"[FAIL] {description}")

print("-" * 75)
print(f"VALIDATION RESULT: {passed}/{len(checks)} checks passed")

# ---------------------------------------------------------
# 10. FINAL SUMMARY
# ---------------------------------------------------------

print("\nCUSTOMER RETENTION VISUALIZATION COMPLETED")
print("=" * 75)

print("Customers analysed:", len(details))
print("Retention statuses:", len(summary))
print("Visualizations generated: 4")
print("Validation checks passed:", f"{passed}/{len(checks)}")

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

if passed != len(checks):
    raise ValueError("Visualization validation failed. Review the errors above.")

print("\nALL CUSTOMER RETENTION VISUALIZATIONS GENERATED SUCCESSFULLY.")
