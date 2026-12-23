
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

print("\n" + "=" * 75)
print("COUNTRY TRANSACTION BEHAVIOUR VISUALIZATION")
print("=" * 75)

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
    / "country_transaction_behaviour_analysis.csv"
)

OUTPUT_DIR = (
    BASE_DIR / "06_Exploratory_Data_Analysis"
    / "07_Geographic_Analysis"
)

df = pd.read_csv(INPUT_FILE)

print("\n1. DATA LOADED")
print("Countries:", len(df))

# Chart 1: Highest cancellation-indicator ratios
print("\n2. CREATING CANCELLATION-INDICATOR RATIO CHART")

ratio_data = (
    df[df["Positive_Sales"] > 0]
    .nlargest(12, "Cancellation_to_Sales_Percent")
    .sort_values("Cancellation_to_Sales_Percent")
)

plt.figure(figsize=(12, 7))
plt.barh(
    ratio_data["Country"],
    ratio_data["Cancellation_to_Sales_Percent"]
)
plt.title("Top 12 Countries by Cancellation-Indicator Ratio")
plt.xlabel("Cancellation-Indicator Value / Positive Sales (%)")
plt.ylabel("Country")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_countries_cancellation_indicator_ratio.png",
    dpi=300
)
plt.close()

print("Saved: top_countries_cancellation_indicator_ratio.png")

# Chart 2: Positive sales vs cancellation-indicator value
print("\n3. CREATING POSITIVE SALES VS CANCELLATION CHART")

plt.figure(figsize=(11, 7))
plt.scatter(
    df["Positive_Sales"],
    df["Cancellation_Indicator_Value"].abs(),
    alpha=0.7
)

plt.title("Country-wise Positive Sales vs Cancellation-Indicator Value")
plt.xlabel("Positive Sales (£)")
plt.ylabel("Absolute Cancellation-Indicator Value (£)")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "country_sales_vs_cancellation_indicator.png",
    dpi=300
)
plt.close()

print("Saved: country_sales_vs_cancellation_indicator.png")

# Chart 3: Highest absolute cancellation-indicator values
print("\n4. CREATING CANCELLATION VALUE RANKING")

cancellation_data = (
    df.nlargest(
        12,
        "Cancellation_Indicator_Value",
        keep="all"
    )
    .copy()
)

cancellation_data["Absolute_Cancellation_Value"] = (
    cancellation_data["Cancellation_Indicator_Value"].abs()
)

cancellation_data = cancellation_data.sort_values(
    "Absolute_Cancellation_Value"
)

plt.figure(figsize=(12, 7))
plt.barh(
    cancellation_data["Country"],
    cancellation_data["Absolute_Cancellation_Value"]
)
plt.title("Countries with Highest Cancellation-Indicator Values")
plt.xlabel("Absolute Cancellation-Indicator Value (£)")
plt.ylabel("Country")
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_countries_cancellation_indicator_value.png",
    dpi=300
)
plt.close()

print("Saved: top_countries_cancellation_indicator_value.png")

# Chart 4: Transaction composition
print("\n5. CREATING TRANSACTION COMPOSITION CHART")

composition = df.nlargest(10, "Positive_Sales").copy()

composition = composition.sort_values("Positive_Sales")

plt.figure(figsize=(13, 8))

plt.barh(
    composition["Country"],
    composition["Positive_Sales"],
    label="Positive Sales"
)

plt.barh(
    composition["Country"],
    composition["Cancellation_Indicator_Value"],
    label="Cancellation Indicator Value"
)

plt.title("Transaction Value Composition – Top 10 Countries")
plt.xlabel("Transaction Value (£)")
plt.ylabel("Country")
plt.legend()
plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "top_10_country_transaction_composition.png",
    dpi=300
)
plt.close()

print("Saved: top_10_country_transaction_composition.png")

# Final validation
print("\n6. VALIDATION")

chart_files = [
    "top_countries_cancellation_indicator_ratio.png",
    "country_sales_vs_cancellation_indicator.png",
    "top_countries_cancellation_indicator_value.png",
    "top_10_country_transaction_composition.png"
]

for file in chart_files:
    path = OUTPUT_DIR / file
    print(file, ":", "EXISTS" if path.exists() else "MISSING")

assert all(
    (OUTPUT_DIR / file).exists()
    for file in chart_files
)

print("\nAll 4 transaction behaviour charts created successfully.")
print("\nGEOGRAPHIC TRANSACTION VISUALIZATION COMPLETED")
print("=" * 75)
