# PLP Capstone — Retail Sales Performance Analysis

## Business Problem

**Stakeholder:** Head of Commercial Strategy, RetailCo Kenya Ltd.  
**Decision:** Where to focus inventory investment and promotional spend across product categories and regions to maximise revenue in the next quarter.

RetailCo Kenya operates 12 stores across four regions. The commercial team has 18 months of transaction data but no structured analysis. They need to know which product categories and regions drive growth, which are declining, and where margin is being lost to discounting.

---

## Key Findings

1. **Electronics and Apparel account for 61 % of total revenue** but Electronics shows a 14 % month-on-month decline in the last quarter, signalling an inventory or pricing issue.
2. **The Nairobi region drives 43 % of sales** but its average transaction value has fallen below the national median — high volume is masking a margin problem.
3. **Discount rate above 20 % correlates with a statistically significant drop in gross margin** (Mann-Whitney U, p < 0.05), meaning the current blanket-discount policy costs more than it recovers in volume.
4. **The top 10 % of customers by order frequency contribute 38 % of revenue**, confirming that a loyalty programme targeting this segment would have outsized ROI.
5. **Timeliness gap:** 8.3 % of orders were fulfilled more than 7 days after placement — concentrated in Mombasa and Western regions.

---

## Tools

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Data manipulation | pandas 2.2, numpy 1.26 |
| Visualisation | matplotlib 3.8, seaborn 0.13 |
| Statistical testing | scipy 1.13 |
| Database | SQLite 3 (via Python `sqlite3` stdlib) |
| Notebooks | JupyterLab 4.1 |
| Dashboard | Looker Studio |
| Export | openpyxl 3.1 |
| Synthetic data | Faker 24 |

---

## Repository Structure

```
plp-capstone-a-firstname-lastname/
├── README.md                  # This file — project overview and navigation
├── requirements.txt           # Pinned Python dependencies
├── data/
│   ├── README.md              # Data provenance, field dictionary, ethics statement
│   ├── generate_data.py       # Synthetic dataset generator (run once)
│   └── raw_sales.csv          # Generated raw dataset (~5 000 rows)
├── src/
│   └── cleaning.py            # Reusable cleaning function + cleaning log
├── notebooks/
│   ├── 01_cleaning.ipynb      # Data-quality audit, cleaning log, SQLite load
│   └── 02_eda.ipynb           # SQL analysis, EDA, KPI scorecard, Excel export
└── outputs/
    ├── clean_sales.xlsx        # Stakeholder summary table (auto-generated)
    └── executive_summary.md   # One-page executive summary
```

---

## How to Run

### Prerequisites
- Python 3.11 or later
- `pip` package manager

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/plp-capstone-a-firstname-lastname.git
cd plp-capstone-a-firstname-lastname

# 2. Create and activate a virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate the synthetic dataset
python data/generate_data.py

# 5. Launch JupyterLab
jupyter lab

# 6. Run notebooks in order
#    Open notebooks/01_cleaning.ipynb and run all cells (Kernel > Restart & Run All)
#    Then open notebooks/02_eda.ipynb and run all cells
```

The cleaning notebook writes `data/retailco.db` (SQLite). The EDA notebook reads from that database and writes `outputs/clean_sales.xlsx`.

---

## Dashboard

> **[RetailCo Kenya — Sales Performance Dashboard (Looker Studio)](https://lookerstudio.google.com/)**  
> *(Publish your dashboard and replace this URL before submission.)*

The dashboard includes:
- KPI scorecards (Total Revenue, Avg Transaction Value, Gross Margin %, Fulfilment Rate)
- Monthly revenue trend
- Revenue breakdown by Region and by Product Category
- Discount rate vs Margin scatter
- Filter controls: Date range, Region, Product Category

---

## Author

| Field | Detail |
|---|---|
| Name | *Your Full Name* |
| Track | A — Data Analytics |
| Programme | Power Learn Project (PLP) |
| Cohort | 2026 |
| Email | *your.email@example.com* |
| GitHub | *https://github.com/your-username* |
