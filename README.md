# 🍬 Product Line Profitability & Margin Performance Analysis of Nassau Candy Distributor
*Python • Streamlit • Plotly • Folium • Pandas • Live App*

**Client / Organization:** Nassau Candy Distributor  
**Program:** Unified Mentor — Data Analytics Internship Project  
**Live Dashboard:** [Launch Streamlit Web App](https://nassaucandydistributionanalytics.streamlit.app/) • **Full Notebook:** [View Nassau_Candy_Distribution_EDA.ipynb](Nassau_Candy_Distribution_EDA.ipynb)

---

## Part 1: Project Charter, Background & Problem Statement
Detailed guide and project requirements for the **Product Line Profitability & Margin Performance Analysis for Nassau Candy Distributor** analysis.

### 📌 Background and Context
For wholesale confectionery distributors like Nassau Candy, raw sales volume alone is misleading. Some products:
- Sell in high volume but generate low profit
- Consume disproportionate manufacturing or operational cost
- Appear successful on top-line reports but weaken overall portfolio margins

To remain competitive, Nassau Candy must understand:
- Which product lines truly drive gross profit
- Which divisions and manufacturing facilities underperform financially
- Where pricing, cost renegotiation, or product rationalization is needed

### 🎯 Problem Statement
Despite having detailed order-level transaction data, Nassau Candy lacks visibility into:
- Which product lines deliver the highest gross margin (%) and profit per unit ($)
- Whether high-sales products are actually profitable
- How profitability and margin stability vary across product divisions
- Which products represent acute margin risk
- How profit and order volume concentrate across SKUs, U.S. states, and assigned factories

Without lifecycle and margin intelligence, decisions on pricing, promotions, and product portfolio management remain reactive and intuition-based.

### 🗂️ Dataset Fields Description

| Column | Description |
| :--- | :--- |
| `Row ID` | Unique row identifier |
| `Order ID` | Unique order identifier |
| `Order Date` | Date of order (`2024-01-02` to `2025-12-31`) |
| `Ship Date` | Date of shipment *(flagged source anomaly: 904–1,642 days post-order)* |
| `Ship Mode` | Shipping method of order |
| `Customer ID` | Unique customer identifier |
| `Country/Region` | Country or region of customer (`United States`) |
| `City` | City of customer |
| `State/Province` | State/province of customer |
| `Postal Code` | Postal code / zip code of customer |
| `Division` | Product division (`Chocolate`, `Other`, `Sugar`) |
| `Region` | Region of customer (`Pacific`, `Atlantic`, `Interior`, `Gulf`) |
| `Product ID` | Unique product identifier |
| `Product Name` | Standardized product name (15 SKUs) |
| `Sales` | Total sales value of order line ($) |
| `Units` | Total units of order line |
| `Gross Profit` | Gross profit of order line (`Sales - Cost`) ($) |
| `Cost` | Cost to manufacture ($) |

### 🔬 Analytical Methodology (Step-by-Step)
1. **Data Cleaning & Validation:** Validate accounting consistency (`Sales - Cost = Gross Profit`), verify zero missing/duplicate/non-positive records, parse dates, audit `Ship Date` anomalies, and standardize product/division text labels.
2. **Profitability Metric Calculation:** Compute transaction-level and SKU-level **Gross Margin (%)**, **Profit per Unit ($)**, **Revenue Contribution (%)**, and **Profit Contribution (%)**.
3. **Product-Level Profitability Analysis:** Rank all 15 SKUs by Gross Profit and Gross Margin (%), and segment products against median sales ($597.50) and median margin (62.31%) into four strategic quadrants (*Stars*, *Margin Drainers*, *Niche Gems*, and *Review/Drop*).
4. **Division-Level Performance Analysis:** Aggregate financial metrics by Division (`Chocolate`, `Other`, `Sugar`), compare Revenue Share vs. Profit Share imbalances, and measure **Monthly Margin Volatility** ($\sigma$).
5. **Profit Concentration (Pareto) Analysis:** Determine the percentage of SKUs contributing $\ge 80\%$ of revenue and $\ge 80\%$ of gross profit, and identify geographic demand clustering across U.S. regions and states.
6. **Cost Structure Diagnostics:** Conduct Cost-vs.-Sales scatter and Pearson correlation ($r$) diagnostics against the break-even line (`Cost = Sales`) and flag SKUs requiring **Repricing**, **Cost Renegotiation**, or **Discontinuation Review**.
7. **Factory Location Map & Product-to-Factory Correlation:** Map all 5 U.S. manufacturing facilities using interactive **Folium** layers and evaluate assigned SKU portfolio profitability and correlation heatmaps.

### 📈 Key Performance Indicators (KPIs)

| KPI Name | Formula / Description | Portfolio Baseline |
| :--- | :--- | :--- |
| **Total Revenue** | $\sum \text{Sales}$ | **$141,783.63** (38,654 units) |
| **Total Gross Profit** | $\sum (\text{Sales} - \text{Cost})$ | **$93,442.80** |
| **Gross Margin (%)** | $\text{Gross Profit} \div \text{Sales}$ | **65.91%** |
| **Profit per Unit ($)** | $\text{Gross Profit} \div \text{Units}$ | **$2.42 / unit** |
| **Revenue & Profit Contribution (%)** | $\text{SKU Metric} \div \text{Total Portfolio Metric}$ | Top 5 SKUs = **95.06%** profit |
| **Margin Volatility ($\sigma$)** | Monthly standard deviation of gross margin | **0.53%** (Chocolate: **0.24%**) |

### 📦 Deliverables & Conclusion
- **Deliverables:** Exploratory Data Analysis Notebook (`Nassau_Candy_Distribution_EDA.md` / `.ipynb`), Live Interactive Streamlit Dashboard (`app.py`), and Executive Summary.
- **Conclusion:** This project establishes a clear, data-driven framework for product-line profitability, cost structure control, and portfolio rationalization at Nassau Candy Distributor—enabling leadership to protect high-margin Chocolate profit engines, remediate margin-draining SKUs (*Kazookles*), and optimize regional and factory-level inventory allocation.

---

## Part 2: Exploratory Data Analysis & Lifecycle Research (`Nassau_Candy_Distribution_EDA.md`)
📓 **Full Analysis & Code:** [Open Nassau_Candy_Distribution_EDA.md](Nassau_Candy_Distribution_EDA.md) *(includes complete Python pipelines, statistical diagnostics, Folium factory maps, and phase-by-phase findings)*

### 🔍 Data Engineering & Validation Summary
- **Raw & Validated Dataset:** **10,194 order records** across **18 fields** covering **January 2, 2024 – December 31, 2025** with **0 missing values**, **0 duplicates**, and exact accounting parity (`|Sales - Cost - Gross Profit| = 0.00`).
- **Entity Standardization:** Cleaned trailing spaces and standardized product naming (resolving `Wonka Bar -Scrumdiddlyumptious` spacing), confirming **15 unique SKUs**, **3 divisions**, **4 U.S. regions**, and **5 manufacturing plants**.
- **Data Governance Resolution:** Audited `Ship Date` values and confirmed they fall **904–1,642 days** after `Order Date`; excluded shipment-duration claims while preserving `Order Date` integrity for all time-series metrics.

### 📊 Key Analytical Highlights

| Metric / Dimension | Key Finding |
| :--- | :--- |
| **Dataset Coverage** | 10,194 validated order lines across 38,654 units ($141,783.63 revenue; $93,442.80 gross profit; 65.91% weighted margin) |
| **95/33 Pareto Concentration** | **5 of 15 SKUs (33.3%)**—all five *Wonka Chocolate* bars—generate **92.88% of revenue** ($131,692.90) and **95.06% of gross profit** ($88,824.62) |
| **Divisional Efficiency** | **Chocolate** leads with a **67.45%** margin and **0.24%** monthly volatility; **Other** trails at **44.84%** margin (**10.17%** volatility); **Sugar** posts **66.61%** margin on small volume (0.30% revenue share) |
| **Critical Margin Risk (*Kazookles*)** | Selling 371 units ($1,205.75 revenue), *Kazookles* yields just **$92.75 profit** (**7.69% margin**; $0.25/unit) due to a $3.00 unit manufacturing cost vs. $3.25 price |
| **Under-Leveraged Niche Gems** | *Everlasting Gobstopper* (**80.00% margin**; $8.00/unit) and *Hair Toffee* (**77.78% margin**; $3.50/unit) deliver top catalog margins but suffer from low order frequency |
| **Cost-to-Sales & Plant Dependency** | Cost scales linearly with sales ($r = 0.959$); **Lot's O' Nuts** (AZ; 56.47% profit share) and **Wicked Choccy's** (GA; 38.58% profit share) drive **95.06%** of gross profit, while **CA, NY, and TX** represent **40.36%** of order lines |

### 💡 Key Insights & Strategic Recommendations

#### Core Insights
1. **Strong Baseline Margin Masked by Extreme Concentration:** Nassau Candy achieved **$141,783.63** in revenue and **$93,442.80** in gross profit (**65.91%** weighted margin), but **5 of 15 SKUs (all Chocolate)** generate **95.06%** of total profit with ultra-low monthly margin volatility (**0.24%**).
2. **Primary Margin Risk (*Kazookles*):** Selling 371 units at a **7.69%** gross margin ($0.25/unit profit), *Kazookles* depresses both the **Other** division (**44.84%** margin) and **The Other Factory** (**11.87%** margin).
3. **Under-Monetized Niche Gems:** *Everlasting Gobstopper* (**80.00%** margin) and *Hair Toffee* (**77.78%** margin) offer the highest percentage returns in the catalog but suffer from negligible order volume (3 and 4 orders respectively).
4. **High SKU Complexity with Minimal Return at *Sugar Shack*:** Producing **5 distinct SKUs** in Minnesota, *Sugar Shack* yields only **$121.23** in total gross profit (**0.13%** share) across 107 units.
5. **Geographic & Plant Dependency:** Over **40.36%** of order lines terminate in **California, New York, and Texas**, while **95.06%** of profit is tied to two facilities (**Lot's O' Nuts** in AZ and **Wicked Choccy's** in GA).

#### Actionable Business Recommendations
1. **Reprice & Restructure *Kazookles* and *Lickable Wallpaper*:** Raise *Kazookles* unit pricing from **$3.25 to $4.25+** or renegotiate its **$3.00** unit manufacturing cost at *The Other Factory* to restore a >30% margin; apply a **6%–8%** price optimization on *Lickable Wallpaper* (currently 50.00% margin).
2. **Consolidate Low-Yield Sugar SKUs at *Sugar Shack*:** Discontinue or bundle ultra-low-volume items (*Fun Dip*, *Nerds*, *SweeTARTS*) into multi-pack assortments to eliminate fragmented production runs at *Sugar Shack*.
3. **Cross-Sell High-Margin Niche SKUs:** Bundle *Everlasting Gobstopper* (80.00% margin) and *Hair Toffee* (77.78% margin) with wholesale Chocolate orders in **California, New York, and Texas** to scale high-margin unit volume without heavy standalone marketing spend.
4. **Align Regional Inventory with Factory Output:** Position forward inventory from **Lot's O' Nuts** (AZ) for West Coast/Pacific fulfillment and **Wicked Choccy's** (GA) for East Coast/Atlantic fulfillment to protect core Chocolate profit drivers.
5. **Audit Source `Ship Date` Pipeline:** Fix the timestamp ingestion issue causing `Ship Date` anomalies (904–1,642 days post-order) before conducting transit lead-time or carrier SLA analyses.
---

## Part 3: Interactive Streamlit Profitability & Margin Dashboard
🌐 **Live Web Application:** [https://nassaucandydistributionanalytics.streamlit.app/](https://nassaucandydistributionanalytics.streamlit.app/)

An interactive **Streamlit** analytics dashboard built to translate the EDA, cost-structure diagnostics, and factory mapping into self-service executive intelligence for Nassau Candy Distributor.

### 🚀 Dashboard Modules & Interactive Features

#### 5 Analytical Modules
1. **1️⃣ Product Profitability Overview:** Horizontal SKU gross margin leaderboard benchmarked against a dynamic target threshold line, profit contribution ($) & share (%) bar charts, revenue vs. profit contribution grouped comparisons, and a downloadable filtered CSV scorecard.
2. **2️⃣ Division Performance Dashboard:** Revenue share vs. profit share imbalance comparison, monthly gross margin distribution & volatility boxplots, longitudinal monthly margin trend lines, and divisional efficiency summary table.
3. **3️⃣ Cost vs. Margin Diagnostics:** Interactive manufacturing cost vs. sales scatter plot plotted against the red break-even diagonal (`Cost = Sales`) with automated risk-tier flags and a dynamic below-threshold SKU alert table.
4. **4️⃣ Profit Concentration (Pareto):** Dual-axis cumulative profit Pareto curve with an 80% threshold marker, SKU/state dependency KPI cards, and Top 10 high-demand U.S. states bar chart.
5. **5️⃣ Factory Map & Correlation:** Interactive **Folium** U.S. manufacturing footprint map (featuring Street, Terrain, and Satellite + Place Labels layers with profit-scaled bubbles) paired with a dynamic Product-vs.-Factory correlation heatmap (`Gross_Profit`, `Sales`, `Gross Margin (%)`, `Units`).

#### Interactive Sidebar Controls
- **📅 Date Range Selector:** Dynamic order date filtering (`2024/01/02` to `2025/12/31`)
- **🏢 Division Filter:** Compact dropdown popover with a **Select All** master toggle (`Chocolate`, `Other`, `Sugar`)
- **🎯 Margin Threshold Slider (%):** Adjustable target benchmark (`0%` to `85%`) updating chart target lines and SKU risk classifications in real time
- **🔍 Product Search:** Instant keyword filtering across SKU names

### 🗂️ Repository Structure

```text
Nassau_Candy_Distribution_Analytics/
├── Nassau_Candy_Distribution_EDA.md  # Complete Markdown export of the Colab EDA notebook & findings
├── app.py                            # Main Streamlit interactive dashboard application
├── nassau_candy_cleaned.csv          # Cleaned & validated order-level dataset (10,194 records)
├── factory_locations.csv             # U.S. manufacturing facility coordinates & state metadata
├── requirements.txt                  # Python dependencies for Streamlit Community Cloud
└── README.md                         # Unified project charter, EDA highlights & dashboard guide
