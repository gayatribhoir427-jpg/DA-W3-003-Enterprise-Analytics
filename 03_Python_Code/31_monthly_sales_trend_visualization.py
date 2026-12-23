
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project directory
base = Path(__file__).resolve().parent.parent

# Input file
input_file = (
    base / "06_Exploratory_Data_Analysis" /
    "03_Sales_Performance" /
    "monthly_sales_performance.csv"
)

# Output folder
output_folder = (
    base / "06_Exploratory_Data_Analysis" /
    "03_Sales_Performance"
)

output_folder.mkdir(parents=True, exist_ok=True)

# Load monthly sales data
df = pd.read_csv(input_file)

# Prepare data
df["Transaction_Month"] = pd.to_datetime(
    df["Transaction_Month"]
)

df = df.sort_values("Transaction_Month")

# Create monthly sales trend chart
plt.figure(figsize=(15, 7))

plt.plot(
    df["Transaction_Month"],
    df["Positive_Sales_Value"],
    marker="o",
    linewidth=2,
    label="Positive Sales Value"
)

plt.title(
    "Monthly Positive Sales Trend (2009–2011)",
    fontsize=16,
    fontweight="bold"
)

plt.xlabel("Transaction Month", fontsize=12)
plt.ylabel("Positive Sales Value (£)", fontsize=12)

plt.xticks(
    df["Transaction_Month"],
    df["Transaction_Month"].dt.strftime("%b %Y"),
    rotation=45
)

plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()

# Save chart
chart_file = (
    output_folder / "monthly_positive_sales_trend.png"
)

plt.savefig(
    chart_file,
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("\nMONTHLY SALES TREND VISUALIZATION COMPLETED!")
print("Chart saved:", chart_file)