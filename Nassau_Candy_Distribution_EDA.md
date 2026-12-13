# **Nassau Candy Distributor — Product Line Profitability & Margin Performance Analysis**
**Objective:** Evaluate product, division, regional, and factory-assigned portfolio profitability; diagnose unit-cost and margin risks; and establish data-driven pricing and portfolio recommendations.  
**Dataset:** 10,194 order records (`Nassau Candy Distributor.csv`) covering January 2, 2024 – December 31, 2025.  

> **Data-Quality Note:** Use `Order Date` for all time-series analyses. Supplied `Ship Date` values fall **904–1,642 days** after `Order Date` and are flagged as a source-data anomaly rather than used for transit delay claims.

---

# Background and Context:
For distributors like Nassau Candy, sales volume alone is misleading. Some products:

- Sell in high volume but generate low profit
- Consume disproportionate manufacturing or operational cost
- Appear successful but weaken overall margins
To remain competitive, the company must understand:
- Which products truly drive profit
- Which divisions underperform financially
- Where pricing, sourcing, or product rationalization is needed

---

# Problem Statement
Currently, the organization lacks visibility into:

* Which product lines deliver the highest gross margin
* Whether high-sales products are actually profitable
* How profitability varies across product divisions
* Which products represent margin risk

---

## Dataset Fields Description

| **Field** | **Description** |
|---|---|
| Row ID | Unique row identifier |
| Order ID | Unique order identifier |
| Order Date | Date of order |
| Ship Date | Date of shipment |
| Ship Mode | Shipping method of order |
| Customer ID | Unique customer identifier |
| Country/Region | Country or region of customer |
| City | City of customer |
| State/Province | State/province of customer |
| Postal Code | Postal code / zip code |
| Division | Product division |
| Region | Region of customer |
| Product ID | Unique product identifier |
| Product Name | Product long name |
| Sales | Total sales value of order |
| Units | Total units of order |
| Gross Profit | Gross profit of order (Sales - Cost) |
| Cost | Cost to manufacture |

---

## Phase 1: Environment Setup & Dataset Inspection
Import required libraries (`pandas`, `numpy`, `matplotlib`, `seaborn`, `folium`) and load `Nassau Candy Distributor.csv` to verify dimensions, data types, and schema structure.

---

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import folium
from pathlib import Path

sns.set_theme(style="whitegrid")
plt.rcParams["figure.figsize"] = (10, 5)

file_path = "/content/Nassau Candy Distributor.csv"
if not Path(file_path).exists():
    from google.colab import files
    uploaded = files.upload()
    file_path = next(iter(uploaded))

raw = pd.read_csv(file_path)
print("Initial Dataset Shape:", raw.shape)
display(raw.head())
print("\nSchema & Data Types:")
print(raw.info())
```

**Output:**
```text
Initial Dataset Shape: (10194, 18)
```

**Output:**
```text
Schema & Data Types:
<class 'pandas.core.frame.DataFrame'>
RangeIndex: 10194 entries, 0 to 10193
Data columns (total 18 columns):
 #   Column          Non-Null Count  Dtype  
---  ------          --------------  -----  
 0   Row ID          10194 non-null  int64  
 1   Order ID        10194 non-null  object 
 2   Order Date      10194 non-null  object 
 3   Ship Date       10194 non-null  object 
 4   Ship Mode       10194 non-null  object 
 5   Customer ID     10194 non-null  int64  
 6   Country/Region  10194 non-null  object 
 7   City            10194 non-null  object 
 8   State/Province  10194 non-null  object 
 9   Postal Code     10194 non-null  object 
 10  Division        10194 non-null  object 
 11  Region          10194 non-null  object 
 12  Product ID      10194 non-null  object 
 13  Product Name    10194 non-null  object 
 14  Sales           10194 non-null  float64
 15  Units           10194 non-null  int64  
 16  Gross Profit    10194 non-null  float64
 17  Cost            10194 non-null  float64
dtypes: float64(3), int64(3), object(12)
memory usage: 1.4+ MB
None
```

### Phase 1 — Observations & Findings
* The raw dataset contains **10,194 rows and 18 columns** with zero missing values across all fields.
* `Order Date` and `Ship Date` are stored as `DD-MM-YYYY` text strings and require datetime conversion, while core financial columns (`Sales`, `Units`, `Gross Profit`, `Cost`) are properly typed as numeric (`float64`/`int64`).

---

## Phase 2: Data Cleaning & Validation
Validate accounting consistency (`Sales - Cost = Gross Profit`), check for duplicates or non-positive financial values, parse dates, audit `Ship Date` anomalies, and standardize product/division text labels (fixing the spacing inconsistency in `Wonka Bar - Scrumdiddlyumptious`).

---

```python
df = raw.copy()
df.columns = df.columns.str.strip()

# 1. Parse dates & validate numeric fields
for col in ["Order Date", "Ship Date"]:
    df[col] = pd.to_datetime(df[col], format="%d-%m-%Y", errors="coerce")

for col in ["Sales", "Units", "Gross Profit", "Cost"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# 2. Data quality & accounting checks
print("Missing values:", int(df.isna().sum().sum()))
print("Duplicate rows:", int(df.duplicated().sum()))
print("Non-positive Sales:", int((df["Sales"] <= 0).sum()))
print("Non-positive Units:", int((df["Units"] <= 0).sum()))
print("Max accounting difference |Sales - Cost - Gross Profit|:", round((df["Sales"] - df["Cost"] - df["Gross Profit"]).abs().max(), 6))

# 3. Clean & standardize labels
df = df.drop_duplicates()
df = df.dropna(subset=["Order Date", "Sales", "Gross Profit", "Cost", "Units"])
df = df[(df["Sales"] > 0) & (df["Units"] > 0)]

text_cols = ["Ship Mode", "Country/Region", "City", "State/Province", "Division", "Region", "Product ID", "Product Name"]
for col in text_cols:
    df[col] = df[col].astype(str).str.strip()

df["Product Name"] = df["Product Name"].str.replace(" -Scrumdiddlyumptious", " - Scrumdiddlyumptious")

ship_gap = (df["Ship Date"] - df["Order Date"]).dt.days
print("Cleaned Shape:", df.shape)
print("Order Date Range:", df["Order Date"].min().date(), "to", df["Order Date"].max().date())
print("Ship-to-Order Date Gap (days):", int(ship_gap.min()), "to", int(ship_gap.max()))
```

**Output:**
```text
Missing values: 0
Duplicate rows: 0
Non-positive Sales: 0
Non-positive Units: 0
Max accounting difference |Sales - Cost - Gross Profit|: 0.0
Cleaned Shape: (10194, 18)
Order Date Range: 2024-01-02 to 2025-12-31
Ship-to-Order Date Gap (days): 904 to 1642
```

### Phase 2 — Observations & Findings
* **100% Financial Integrity:** Zero missing values, zero duplicate rows, zero non-positive financial entries, and exact accounting alignment ($\text{Sales} = \text{Cost} + \text{Gross Profit}$) across all **10,194 records** from **January 2, 2024 to December 31, 2025**.
* **Standardized Catalog:** Cleaning confirmed **15 distinct SKUs** across **3 divisions** (`Chocolate`, `Other`, `Sugar`) and **4 U.S. regions** (`Pacific`, `Atlantic`, `Interior`, `Gulf`).
* **Data-Quality Warning (`Ship Date`):** Recorded shipment dates fall **904 to 1,642 days** after order dates. These fields are retained intact, but shipping-delay claims are excluded from operational conclusions until source timestamps are audited.

---

## Phase 3: Core Profitability Metric Calculation
Compute transaction-level financial KPIs—**Gross Margin (%)**, **Profit per Unit ($)**, **Revenue Contribution (%)**, and **Profit Contribution (%)**—to establish the company-wide financial baseline.

---

```python
total_sales = df["Sales"].sum()
total_profit = df["Gross Profit"].sum()
total_cost = df["Cost"].sum()
total_units = int(df["Units"].sum())

df["Gross Margin (%)"] = (df["Gross Profit"] / df["Sales"]) * 100
df["Profit per Unit"] = df["Gross Profit"] / df["Units"]
df["Revenue Contribution (%)"] = (df["Sales"] / total_sales) * 100
df["Profit Contribution (%)"] = (df["Gross Profit"] / total_profit) * 100
df["Order Month"] = df["Order Date"].dt.to_period("M").astype(str)

print(f"Total Revenue:         ${total_sales:,.2f}")
print(f"Total Manufacturing Cost: ${total_cost:,.2f}")
print(f"Total Gross Profit:    ${total_profit:,.2f}")
print(f"Weighted Gross Margin: {(total_profit / total_sales) * 100:.2f}%")
print(f"Total Units Sold:      {total_units:,}")
display(df[["Order ID", "Product Name", "Sales", "Cost", "Gross Profit", "Gross Margin (%)", "Profit per Unit"]].head(8))
```

**Output:**
```text
Total Revenue:         $141,783.63
Total Manufacturing Cost: $48,340.83
Total Gross Profit:    $93,442.80
Weighted Gross Margin: 65.91%
Total Units Sold:      38,654
```

### Phase 3 — Observations & Findings
* Across **38,654 total units sold**, Nassau Candy generated **$141,783.63** in revenue against **$48,340.83** in manufacturing cost, yielding **$93,442.80** in gross profit and a strong weighted portfolio gross margin of **65.91%**.

---

## Phase 4: Product-Level Profitability & Quadrant Segmentation
Aggregate financial performance across all 15 SKUs, rank products by **Gross Profit** and **Gross Margin (%)**, and segment them against median sales (**$597.50**) and median margin (**62.31%**) into four strategic quadrants.

---

```python
product = (
    df.groupby(["Product ID", "Product Name", "Division"], as_index=False)
    .agg(
        Orders=("Order ID", "nunique"),
        Units=("Units", "sum"),
        Sales=("Sales", "sum"),
        Gross_Profit=("Gross Profit", "sum"),
        Cost=("Cost", "sum")
    )
)

product["Gross Margin (%)"] = (product["Gross_Profit"] / product["Sales"]) * 100
product["Profit per Unit"] = product["Gross_Profit"] / product["Units"]
product["Revenue Contribution (%)"] = (product["Sales"] / total_sales) * 100
product["Profit Contribution (%)"] = (product["Gross_Profit"] / total_profit) * 100

med_sales = product["Sales"].median()
med_margin = product["Gross Margin (%)"].median()

product["Strategic Quadrant"] = np.select(
    [
        (product["Sales"] >= med_sales) & (product["Gross Margin (%)"] >= med_margin),
        (product["Sales"] >= med_sales) & (product["Gross Margin (%)"] < med_margin),
        (product["Sales"] < med_sales) & (product["Gross Margin (%)"] >= med_margin)
    ],
    [
        "High Sales - High Margin (Stars)",
        "High Sales - Low Margin (Margin Drainers)",
        "Low Sales - High Margin (Niche Gems)"
    ],
    default="Low Sales - Low Margin (Review/Drop)"
)

display(product.sort_values("Gross_Profit", ascending=False))

fig, axes = plt.subplots(1, 2, figsize=(15, 6))
sns.barplot(data=product.sort_values("Gross_Profit", ascending=False), x="Gross_Profit", y="Product Name", ax=axes[0], palette="viridis")
axes[0].set_title("Products Ranked by Total Gross Profit ($)")

sns.barplot(data=product.sort_values("Gross Margin (%)", ascending=False), x="Gross Margin (%)", y="Product Name", ax=axes[1], palette="magma")
axes[1].axvline(med_margin, color="red", linestyle="--", label=f"Median Margin ({med_margin:.1f}%)")
axes[1].set_title("Products Ranked by Gross Margin (%)")
axes[1].legend()
plt.tight_layout()
plt.show()
```

**Output:**
```text
/tmp/ipykernel_2590/3027723676.py:37: FutureWarning: 

Passing `palette` without assigning `hue` is deprecated and will be removed in v0.14.0. Assign the `y` variable to `hue` and set `legend=False` for the same effect.

  sns.barplot(data=product.sort_values("Gross_Profit", ascending=False), x="Gross_Profit", y="Product Name", ax=axes[0], palette="viridis")
/tmp/ipykernel_2590/3027723676.py:40: FutureWarning: 

Passing `palette` without assigning `hue` is deprecated and will be removed in v0.14.0. Assign the `y` variable to `hue` and set `legend=False` for the same effect.

  sns.barplot(data=product.sort_values("Gross Margin (%)", ascending=False), x="Gross Margin (%)", y="Product Name", ax=axes[1], palette="magma")
```

### Phase 4 — Observations & Findings
* **Core Profit Stars (`High Sales - High Margin`):** All five Wonka Chocolate bars anchor company earnings. **Wonka Bar - Scrumdiddlyumptious** generates the highest gross profit (**$19,357.50**; 20.72% profit share; 69.44% margin), **Wonka Bar - Triple Dazzle Caramel** leads top-line revenue (**$28,485.00**; 65.33% margin), and **Wonka Bar - Nutty Crunch Surprise** leads chocolate margin efficiency (**71.35%**).
* **Severe Margin Drainer (`High Sales - Low Margin`):** **Kazookles** ranks 7th in revenue (**$1,205.75** across 371 units) but yields just **$92.75 in profit (7.69% margin; $0.25/unit)** because manufacturing cost ($3.00/unit) consumes 92.31% of the $3.25 unit price. **Lickable Wallpaper** ($7,860.00 sales; 50.00% margin) and **Wonka Gum** ($597.50 sales; 52.00% margin) also sit below the median margin threshold.
* **Under-Leveraged Niche Gems (`Low Sales - High Margin`):** **Everlasting Gobstopper** (**80.00%** margin; $8.00/unit) and **Hair Toffee** (**77.78%** margin; $3.50/unit) deliver the highest percentage margins in the catalog but suffer from minimal order volume (3 and 4 orders respectively).
* **Low-Volume Underperformers (`Low Sales - Low Margin`):** **Fun Dip** (40.00% margin; $4.80 profit), **Nerds** (46.67%; $7.00), **SweeTARTS** (46.67%; $28.70), and **Fizzy Lifting Drinks** (60.00%; $47.25) contribute minimal net profit.

---

## Phase 5: Division-Level Performance & Margin Volatility
Aggregate financial metrics by `Division` (`Chocolate`, `Other`, `Sugar`) to compare **Revenue Share vs. Profit Share** and compute **Monthly Margin Volatility** ($\sigma$ of monthly gross margin).

---

```python
division = (
    df.groupby("Division", as_index=False)
    .agg(
        Orders=("Order ID", "nunique"),
        SKUs=("Product ID", "nunique"),
        Units=("Units", "sum"),
        Sales=("Sales", "sum"),
        Gross_Profit=("Gross Profit", "sum"),
        Cost=("Cost", "sum")
    )
)
division["Weighted Margin (%)"] = (division["Gross_Profit"] / division["Sales"]) * 100
division["Revenue Share (%)"] = (division["Sales"] / total_sales) * 100
division["Profit Share (%)"] = (division["Gross_Profit"] / total_profit) * 100

monthly_div = df.groupby(["Order Month", "Division"], as_index=False).agg(Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum"))
monthly_div["Monthly Margin (%)"] = (monthly_div["Gross_Profit"] / monthly_div["Sales"]) * 100
vol = monthly_div.groupby("Division")["Monthly Margin (%)"].std().reset_index(name="Monthly Margin Volatility (Std %)")

division = division.merge(vol, on="Division")
display(division.sort_values("Gross_Profit", ascending=False))

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
division.set_index("Division")[["Revenue Share (%)", "Profit Share (%)"]].plot(kind="bar", ax=axes[0], color=["#4C72B0", "#55A868"])
axes[0].set_title("Revenue Share vs. Profit Share by Division (%)")
axes[0].set_ylabel("Share (%)")
axes[0].tick_params(axis="x", rotation=0)

sns.boxplot(data=monthly_div, x="Division", y="Monthly Margin (%)", ax=axes[1], palette="Set2")
axes[1].set_title("Monthly Gross Margin Distribution by Division (%)")
plt.tight_layout()
plt.show()
```

**Output:**
```text
/tmp/ipykernel_2590/2962732301.py:29: FutureWarning: 

Passing `palette` without assigning `hue` is deprecated and will be removed in v0.14.0. Assign the `x` variable to `hue` and set `legend=False` for the same effect.

  sns.boxplot(data=monthly_div, x="Division", y="Monthly Margin (%)", ax=axes[1], palette="Set2")
```

### Phase 5 — Observations & Findings
* **Chocolate Dominance & Stability:** **Chocolate** generates **92.88% of revenue ($131,692.90)** and **95.06% of gross profit ($88,824.62)** at a **67.45%** weighted margin with near-zero monthly margin volatility (**0.24% std dev**).
* **Structural Margin Drag in "Other":** **Other** contributes **6.82% of revenue ($9,663.25)** but only **4.64% of profit ($4,333.45)** with a compressed **44.84%** weighted margin and **10.17%** monthly margin volatility, dragged down primarily by *Kazookles*.
* **Low Sample Scale in "Sugar":** While **Sugar** posts a **66.61%** weighted margin, it represents only **0.30% of revenue ($427.48)** across 40 orders and exhibits **11.08%** monthly margin volatility—requiring cautious interpretation due to low order volume.

---

## Phase 6: Profit Concentration (Pareto) & Regional Dependency
Evaluate SKU-level Pareto concentration (how many products generate 80% of revenue and profit) and identify sales and order clustering across U.S. regions and states.

---

```python
rev_pareto = product.sort_values("Sales", ascending=False).copy()
rev_pareto["Cumulative Revenue (%)"] = (rev_pareto["Sales"].cumsum() / total_sales) * 100

prof_pareto = product.sort_values("Gross_Profit", ascending=False).copy()
prof_pareto["Cumulative Profit (%)"] = (prof_pareto["Gross_Profit"].cumsum() / total_profit) * 100

rev_80 = int((rev_pareto["Cumulative Revenue (%)"] < 80).sum() + 1)
prof_80 = int((prof_pareto["Cumulative Profit (%)"] < 80).sum() + 1)

print(f"Products reaching >=80% Revenue: {rev_80} of {len(product)} ({rev_80/len(product)*100:.1f}%)")
print(f"Products reaching >=80% Profit:  {prof_80} of {len(product)} ({prof_80/len(product)*100:.1f}%)")

plt.figure(figsize=(10, 5))
plt.plot(range(1, len(product) + 1), prof_pareto["Cumulative Profit (%)"], marker="o", label="Cumulative Profit (%)")
plt.plot(range(1, len(product) + 1), rev_pareto["Cumulative Revenue (%)"], marker="s", linestyle="--", label="Cumulative Revenue (%)")
plt.axhline(80, color="red", linestyle=":", label="80% Threshold")
plt.title("Product Pareto Concentration Curve")
plt.xlabel("Products Ranked by Contribution")
plt.ylabel("Cumulative Share (%)")
plt.legend()
plt.show()

region = df.groupby("Region", as_index=False).agg(Line_Items=("Row ID", "count"), Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum")).sort_values("Sales", ascending=False)
region["Revenue Share (%)"] = (region["Sales"] / total_sales) * 100

state = df.groupby(["State/Province", "Region"], as_index=False).agg(Line_Items=("Row ID", "count"), Sales=("Sales", "sum"), Gross_Profit=("Gross Profit", "sum")).sort_values("Sales", ascending=False)
state["Revenue Share (%)"] = (state["Sales"] / total_sales) * 100

display(region)
display(state.head(10))
```

**Output:**
```text
Products reaching >=80% Revenue: 5 of 15 (33.3%)
Products reaching >=80% Profit:  5 of 15 (33.3%)
```

### Phase 6 — Observations & Findings
* **Acute Pareto Concentration (95/33 Rule):** Exactly **5 of 15 products (33.3%)**—the five Wonka Chocolate bars—account for **92.88% of revenue** and **95.06% of gross profit** (crossing the 80% threshold at the 5th SKU). The remaining 10 SKUs combined generate less than 5% of total profit.
* **Geographic Sales Clustering:** **Pacific** (**$46,301.53** sales; 32.66% share) and **Atlantic** (**$41,197.24** sales; 29.06% share) drive **61.71%** of company revenue. At the state level, **California** (**$27,917.40**; 2,001 order lines), **New York** (**$15,541.03**; 1,128 lines), and **Texas** (**$13,416.09**; 985 lines) represent **40.36%** of all order line items. *(Note: These reflect demand-concentration clusters rather than direct warehouse or road congestion metrics.)*

---

## Phase 7: Cost Structure Diagnostics & Risk Flagging
Examine the relationship between manufacturing **Cost** and **Sales** ($r = 0.959$) and flag margin-risk SKUs requiring **Repricing**, **Cost Renegotiation**, or **Discontinuation Review**.

---

```python
print("Transaction-level Cost-Sales Correlation (r):", round(df["Cost"].corr(df["Sales"]), 3))

def assign_diagnostic_flag(row):
    if row["Gross Margin (%)"] < 20:
        return "High Risk: Critical Repricing / Cost Overhaul"
    elif row["Sales"] >= med_sales and row["Gross Margin (%)"] < med_margin:
        return "Watch: Repricing / Cost Renegotiation"
    elif row["Sales"] < med_sales and row["Gross Margin (%)"] < med_margin:
        return "Review: Discontinuation / Bundle Candidate"
    else:
        return "Healthy: Protect Margin"

product["Diagnostic Flag"] = product.apply(assign_diagnostic_flag, axis=1)
display(product[["Product Name", "Division", "Sales", "Cost", "Gross_Profit", "Gross Margin (%)", "Diagnostic Flag"]].sort_values("Gross Margin (%)"))

plt.figure(figsize=(11, 6))
sns.scatterplot(
    data=product,
    x="Sales",
    y="Cost",
    hue="Diagnostic Flag",
    size="Gross_Profit",
    sizes=(70, 420),
    alpha=0.85
)
max_val = product["Sales"].max()
plt.plot([0, max_val], [0, max_val], "r--", label="Break-Even Line (Cost = Sales)")
plt.title("Product Manufacturing Cost vs. Sales Diagnostics")
plt.xlabel("Total Sales ($)")
plt.ylabel("Total Manufacturing Cost ($)")
plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.show()
```

**Output:**
```text
Transaction-level Cost-Sales Correlation (r): 0.959
```

### Phase 7 — Observations & Findings
* **Strong Cost-to-Sales Scaling ($r = 0.959$):** Manufacturing cost scales linearly with sales across core Chocolate bars, preserving ~65%–71% margins.
* **Critical Margin Risk (`Kazookles`):** **Kazookles** plots immediately beneath the red break-even diagonal (`Cost = $1,113.00` vs. `Sales = $1,205.75`; **7.69% margin**) and is the sole product below the 20% High-Risk threshold.
* **Secondary Repricing & Rationalization Targets:** **Lickable Wallpaper** (50.00% margin) and **Wonka Gum** (52.00% margin) warrant moderate price optimization, while **Fun Dip** (40.00%), **Nerds** (46.67%), **SweeTARTS** (46.67%), and **Fizzy Lifting Drinks** (60.00%) are candidates for bundling or discontinuation.

---

## Phase 8: Factory Location Map & Product-to-Factory Correlation
Link all 15 SKUs to their assigned manufacturing facilities and plot an interactive **Folium** geographic map of Nassau Candy's five plants. *(Note: These metrics reflect assigned product portfolio profitability rather than internal plant operating efficiency.)*

---

```python
import folium
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# 1. Product-to-Factory Assignment & Coordinates
factory_mapping = pd.DataFrame({
    "Product Name": [
        "Wonka Bar - Nutty Crunch Surprise", "Wonka Bar - Fudge Mallows", "Wonka Bar - Scrumdiddlyumptious",
        "Wonka Bar - Milk Chocolate", "Wonka Bar - Triple Dazzle Caramel",
        "Laffy Taffy", "SweeTARTS", "Nerds", "Fun Dip", "Fizzy Lifting Drinks",
        "Everlasting Gobstopper", "Hair Toffee", "Lickable Wallpaper", "Wonka Gum", "Kazookles"
    ],
    "Factory": [
        "Lot's O' Nuts", "Lot's O' Nuts", "Lot's O' Nuts",
        "Wicked Choccy's", "Wicked Choccy's",
        "Sugar Shack", "Sugar Shack", "Sugar Shack", "Sugar Shack", "Sugar Shack",
        "Secret Factory", "The Other Factory", "Secret Factory", "Secret Factory", "The Other Factory"
    ]
})

coordinates = pd.DataFrame({
    "Factory": ["Lot's O' Nuts", "Wicked Choccy's", "Sugar Shack", "Secret Factory", "The Other Factory"],
    "State": ["Arizona", "Georgia", "Minnesota", "Illinois", "Tennessee"],
    "Latitude": [32.881893, 32.076176, 48.11914, 41.446333, 35.1175],
    "Longitude": [-111.768036, -81.088371, -96.18115, -90.565487, -89.971107]
})

# Merge Product Profitability with Factory Mapping
factory_products = product.merge(factory_mapping, on="Product Name", how="left")

# Aggregate Factory Performance
factory_perf = (
    factory_products.groupby("Factory", as_index=False)
    .agg(
        Assigned_SKUs=("Product Name", "nunique"),
        Units=("Units", "sum"),
        Sales=("Sales", "sum"),
        Cost=("Cost", "sum"),
        Gross_Profit=("Gross_Profit", "sum")
    )
)
factory_perf["Portfolio Margin (%)"] = (factory_perf["Gross_Profit"] / factory_perf["Sales"]) * 100
factory_perf["Profit Share (%)"] = (factory_perf["Gross_Profit"] / total_profit) * 100
factory_perf = factory_perf.merge(coordinates, on="Factory", how="left")

display(factory_perf.sort_values("Gross_Profit", ascending=False))

# ---------------------------------------------------------
# 2. Real Interactive World Map (Free, No API Key, Full Labels)
# ---------------------------------------------------------
factory_map = folium.Map(
    location=[39.8283, -98.5795],
    zoom_start=4,
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri WorldStreetMap"
)

# Optional Layer 2: Topographic / Terrain Map with full place labels
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri WorldTopoMap",
    name="Terrain + Place Labels"
).add_to(factory_map)

# Optional Layer 3: Satellite Imagery + Country/State/City Label Overlay
satellite_group = folium.FeatureGroup(name="Satellite + Place Labels", show=False)
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attr="Esri WorldImagery"
).add_to(satellite_group)
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
    attr="Esri Boundaries & Places",
    overlay=True
).add_to(satellite_group)
satellite_group.add_to(factory_map)

# Add Factory Markers & Profit-Scaled Bubbles
for _, row in factory_perf.iterrows():
    pin_color = (
        "green" if row["Portfolio Margin (%)"] >= 60
        else ("orange" if row["Portfolio Margin (%)"] >= 40 else "red")
    )
    popup_html = f"""
    <div style="font-family: Arial; width: 220px;">
        <h4 style="margin-bottom:5px; color:#1f4e79;">🏭 {row['Factory']}</h4>
        <b>State:</b> {row['State']}<br>
        <b>Assigned SKUs:</b> {row['Assigned_SKUs']}<br>
        <b>Units Sold:</b> {int(row['Units']):,}<br>
        <b>Total Sales:</b> ${row['Sales']:,.2f}<br>
        <b>Gross Profit:</b> ${row['Gross_Profit']:,.2f}<br>
        <b>Profit Share:</b> {row['Profit Share (%)']:.2f}%<br>
        <b>Portfolio Margin:</b> {row['Portfolio Margin (%)']:.2f}%
    </div>
    """
    folium.Marker(
        location=[row["Latitude"], row["Longitude"]],
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=f"{row['Factory']} | Profit: ${row['Gross_Profit']:,.2f} ({row['Portfolio Margin (%)']:.1f}% Margin)",
        icon=folium.Icon(color=pin_color, icon="industry", prefix="fa")
    ).add_to(factory_map)

    folium.CircleMarker(
        location=[row["Latitude"], row["Longitude"]],
        radius=max(8, row["Profit Share (%)"] * 0.6),
        color=pin_color,
        fill=True,
        fill_opacity=0.25
    ).add_to(factory_map)

folium.LayerControl().add_to(factory_map)
display(factory_map)

# ---------------------------------------------------------
# 3. Product vs. Factory Profit Heatmap & Correlation Matrix
# ---------------------------------------------------------
pf_profit_matrix = factory_products.pivot_table(
    index="Product Name",
    columns="Factory",
    values="Gross_Profit",
    fill_value=0
)
pf_profit_matrix = pf_profit_matrix.loc[
    factory_products.sort_values("Gross_Profit", ascending=False)["Product Name"]
]

plt.figure(figsize=(11, 7))
sns.heatmap(
    pf_profit_matrix,
    annot=True,
    fmt=",.2f",
    cmap="YlGnBu",
    linewidths=0.5,
    cbar_kws={"label": "Gross Profit ($)"}
)
plt.title("Product vs. Factory Profit Attribution Heatmap ($)")
plt.xlabel("Manufacturing Facility")
plt.ylabel("Product Name")
plt.xticks(rotation=25, ha="right")
plt.tight_layout()
plt.show()

corr_cols = ["Assigned_SKUs", "Units", "Sales", "Cost", "Gross_Profit", "Portfolio Margin (%)"]
plt.figure(figsize=(8, 5))
sns.heatmap(
    factory_perf[corr_cols].corr(),
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    vmin=-1,
    vmax=1
)
plt.title("Factory Portfolio Metrics Correlation Heatmap")
plt.tight_layout()
plt.show()
```

### Phase 8 — Observations & Findings
- **Extreme Plant Profit Concentration (95.06% Across Two Facilities):** Just two factories generate over 95% of company-wide gross profit—**Lot's O' Nuts** (Arizona; 3 Chocolate SKUs; **$52,771.05** profit; **56.47%** profit share; **69.13%** margin) and **Wicked Choccy's** (Georgia; 2 Chocolate SKUs; **$36,053.57** profit; **38.58%** profit share; **65.13%** margin).
- **Severe Margin Drag at *The Other Factory*:** Assigned **Kazookles** and **Hair Toffee** in Tennessee, **The Other Factory** records a portfolio margin of just **11.87%** (**$152.25** profit on **$1,282.25** sales), pulled down directly by Kazookles' 7.69% gross margin.
- **High SKU Complexity with Minimal Profit Return (*Sugar Shack*):** Located in Minnesota, **Sugar Shack** produces the largest variety of SKUs (**5 products**: *Laffy Taffy*, *SweeTARTS*, *Nerds*, *Fun Dip*, and *Fizzy Lifting Drinks*) but generates only **$121.23** in gross profit (**0.13%** share) across 107 units.
- **Mid-Tier Specialty Performance (*Secret Factory*):** Operating in Illinois with 3 assigned SKUs (*Lickable Wallpaper*, *Wonka Gum*, and *Everlasting Gobstopper*), **Secret Factory** contributes **$4,344.70** in gross profit (**4.65%** share) at a **50.59%** portfolio margin.
- **Strong Linear Volume-to-Profit Scaling Across Facilities:** Factory-level correlation analysis confirms near-perfect positive alignment between assigned unit volume, sales, and gross profit ($r \approx 1.00$), whereas portfolio margin percentage depends strictly on product-mix pricing rather than plant volume. *(Note: These results reflect assigned SKU portfolio profitability rather than internal plant operating efficiency.)*

---

## Phase 9: Insights & Strategic Recommendations

### Summary of Key Analytical Findings
1. **Strong Baseline Margin Masked by Extreme Concentration:** Nassau Candy achieved **$141,783.63** in revenue and **$93,442.80** in gross profit (**65.91%** weighted margin), but **5 of 15 SKUs (all Chocolate)** generate **95.06%** of total profit with ultra-low monthly margin volatility (**0.24%**).
2. **Primary Margin Risk (`Kazookles`):** Selling 371 units at a **7.69%** gross margin ($0.25/unit profit), *Kazookles* depresses both the **Other** division (**44.84%** margin) and **The Other Factory** (**11.87%** margin).
3. **Under-Monetized Niche Gems:** *Everlasting Gobstopper* (**80.00%** margin) and *Hair Toffee* (**77.78%** margin) offer the highest percentage returns in the catalog but suffer from negligible order volume.
4. **Geographic & Plant Dependency:** Over **40.36%** of order lines terminate in **California, New York, and Texas**, while **95.06%** of profit is tied to two factories (*Lot's O' Nuts* in AZ and *Wicked Choccy's* in GA).
5. **Data Governance Caveat:** `Ship Date` values (904–1,642 days post-order) must be audited before conducting transit or delivery-time optimization.

### Actionable Business Recommendations
1. **Reprice & Restructure *Kazookles* and *Lickable Wallpaper*:** Raise *Kazookles* unit pricing from $3.25 to $4.25+ or renegotiate its $3.00 unit manufacturing cost at *The Other Factory* to restore a >30% margin; apply a 6%–8% price optimization on *Lickable Wallpaper* (currently 50.00% margin).
2. **Consolidate Low-Yield Sugar SKUs at *Sugar Shack*:** Discontinue or bundle ultra-low-volume items (*Fun Dip*, *Nerds*, *SweeTARTS*) into multi-pack assortments to eliminate fragmented production runs at *Sugar Shack*.
3. **Cross-Sell High-Margin Niche SKUs:** Bundle *Everlasting Gobstopper* (80.00% margin) and *Hair Toffee* (77.78% margin) with wholesale Chocolate orders in California, New York, and Texas.
4. **Align Regional Inventory with Factory Output:** Position forward inventory from *Lot's O' Nuts* (AZ) for West Coast/Pacific fulfillment and *Wicked Choccy's* (GA) for East Coast/Atlantic fulfillment to protect core Chocolate profit drivers.

---

# Phase 10 — Final findings

1. The business generated **$141.78K revenue** and **$93.44K gross profit**, with a **65.91% weighted gross margin**.
2. Chocolate is the core profit engine, delivering **95.06% of gross profit**.
3. Five products contribute at least 80% of sales and profit, indicating product-portfolio concentration.
4. Kazookles is the clearest margin-risk product (**7.69% margin**); investigate its selling price and cost before deciding on repricing or discontinuation.
5. Pacific leads regional sales; California leads state sales.
6. Validate the unusual Ship Date values before any shipping or delivery analysis.
7. Factory comparisons are indicative portfolio allocations only, not manufacturing-efficiency comparisons.

**Dashboard modules:** Product Profitability Overview; Division Performance; Cost vs Margin Diagnostics; Profit Concentration; date range, division, margin threshold and product search filters.

---

```python
import json
from google.colab import files

# Save current notebook state first (Ctrl+S), then mount/read from Drive or convert
from google.colab import drive
drive.mount('/content/drive')

nb_path = "/content/drive/MyDrive/Colab Notebooks/Nassau_Candy_Distribution_EDA.ipynb"
txt_path = "/content/Nassau_Candy_Distribution_EDA.txt"

with open(nb_path, "r", encoding="utf-8") as f:
    nb = json.load(f)

with open(txt_path, "w", encoding="utf-8") as out:
    for i, cell in enumerate(nb["cells"], 1):
        cell_type = cell["cell_type"].upper()
        out.write(f"--- CELL {i} ({cell_type}) ---\n")
        out.write("".join(cell["source"]) + "\n\n")

files.download(txt_path)
```

**Output:**
```text
Mounted at /content/drive
```

