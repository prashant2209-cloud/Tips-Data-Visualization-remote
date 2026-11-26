# Tips Data Analysis and Visualization

## Project Overview

This repository contains a complete **Jupyter notebook** and a **stand‑alone Python script** that perform an exploratory data analysis (EDA) on the built‑in Seaborn **Tips** dataset. The goal is to answer four analytical questions about restaurant billing and tipping patterns and to produce professional visualizations.

## Objective

- Load, inspect, and clean the `tips` dataset (built‑in, no external data).
- Answer the four business‑oriented questions (bill distribution, tip variations by day, relationship between bill and tip, and strongest numeric correlations).
- Generate five high‑quality charts and a 2×2 dashboard image.
- Document the workflow, key findings, and reproducibility instructions.

## Dataset

The dataset is loaded directly via:

```python
import seaborn as sns
tips = sns.load_dataset('tips')
```

It contains 244 rows and 7 columns:
- `total_bill` (float) – bill amount in USD
- `tip` (float) – tip amount in USD
- `sex` (category)
- `smoker` (category)
- `day` (category) – Thu, Fri, Sat, Sun
- `time` (category) – Lunch or Dinner
- `size` (int) – party size

> **Note:** The dataset is simulated/built‑in; it does **not** represent real customer transactions.

## Analytical Questions

| # | Question | Chart Type |
|---|----------|------------|
| **Q1** | How are restaurant bills distributed? | Histogram |
| **Q2** | Do tips differ across days of the week? | Box plot |
| **Q3** | Does a bigger bill generally mean a bigger tip? | Scatter plot |
| **Q4** | Which numerical variables have the strongest relationships? | Correlation heatmap |

## Technology Stack

- Python 3.10+ 
- pandas, numpy, matplotlib, seaborn 
- Jupyter Notebook

## Repository Structure

```
Tips-Data-Visualization/
│   README.md               # (this file)
│   requirements.txt        # Python dependencies
│   Tips_Data_Visualization.ipynb  # Full notebook
│   generate_charts.py      # Script that reproduces all charts
│
└───outputs/                # Generated PNG images (150 DPI for dashboard, 300 DPI for individual charts)
        bill_distribution.png
        tips_by_day.png
        bill_vs_tip.png
        correlation_heatmap.png
        tips_overview.png
```

## Running the Notebook

1. (Optional) Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch Jupyter:
   ```bash
   jupyter notebook Tips_Data_Visualization.ipynb
   ```
4. Execute the cells sequentially – all code runs without external data or internet access (once the notebook is opened, the dataset loads from Seaborn's bundled resources).

## Running the Script

The script reproduces **all five charts** and prints a concise key‑findings summary.

```bash
MPLCONFIGDIR=/tmp/mpl python3 generate_charts.py
```

The images are saved under `outputs/`.

## Key Findings (auto‑generated summary)

```
Dataset             : 244 records, 7 columns
Missing values      : 0
Duplicate rows      : 1

HISTOGRAM – Bills
  Mean   : $19.79  |  Median: $17.80  |  SD: $8.90
  Range  : $3.07 – $50.81
  Shape  : Right‑skewed (mean > median)

BOX PLOT – Tips by Day
  Thur : median tip = $2.30
  Fri  : median tip = $3.00
  Sat  : median tip = $2.75
  Sun  : median tip = $3.15
  Highest median: Sun
  Lowest  median: Thur

SCATTER – Bill vs Tip
  Pearson r   : 0.6757 (moderate positive correlation)
  Trend slope : $0.1050 tip per $1 of bill
  Dinner orders: 176  |  Lunch: 68

HEATMAP – Correlations
  total_bill ↔ tip  : 0.676 (strongest)
  total_bill ↔ size : 0.598
  tip        ↔ size : 0.489
```

## License

This project is provided under the MIT License – feel free to fork, adapt, and reuse for your own learning or teaching.
