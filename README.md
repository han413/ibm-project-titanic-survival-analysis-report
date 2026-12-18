# 🚢 Titanic: Who Survived, and Was It "Women and Children First"?

**Project P56 · MCA 1st Year · St. Aloysius College**  
**Student:** Hana Fathima Khaleel &nbsp;·&nbsp; **Roll:** 26250138  
**Date:** 19/12/2026

> *How much did sex, class and age change survival chances on the Titanic?*

---

## 📋 Project Overview

This project is a full end-to-end data analysis of the Titanic passenger dataset.  
It covers data profiling, cleaning, feature engineering, statistical testing, correlation
analysis, visualisation, and machine-learning modelling — all structured across 10 sections
in both a static HTML report and an interactive Streamlit app.

**Key finding:** Sex was the single strongest predictor of survival (Cramér's V = 0.54).
Women survived at **74 %** vs men at **19 %**. Passenger class was second (Cramér's V = 0.34):
1st-class survival was **63 %** vs **24 %** for 3rd class.

---

## 📂 Repository Structure

```
.
├── train.csv                   # Kaggle training dataset (891 rows × 12 cols)
├── test.csv                    # Kaggle test set (no labels)
├── gender_submission.csv       # Kaggle baseline submission
│
├── analysis.ipynb              # Main Jupyter notebook — all 10 sections
├── analysis.py                 # Python script version of the analysis
├── cleaning.py                 # Standalone data-cleaning module
│
├── app.py                      # Streamlit interactive app
├── .streamlit/
│   └── config.toml             # Dark theme configuration
│
├── report.html                 # Static dark-theme HTML report (self-contained)
├── generate_report.py          # Script that builds report.html from scratch
├── make_s8_charts.py           # Generates the three Section 8 dark-theme charts
│
├── output/
│   └── charts/                 # All chart PNG files + interactive Plotly HTML
│
├── problem.md                  # Project brief and checklist
└── README.md                   # This file
```

---

## 🗂 Report Sections

| # | Section | What it covers |
|---|---|---|
| 1 | About Data | Dataset description, KPI strip, data table, column guide |
| 2 | Profile | Missing-data heatmap, dtype table, numeric summary |
| 3 | Cleaning | Age/Embarked/Cabin imputation log, before-vs-after table |
| 4 | Feature Engineering | 7 derived columns: Title, Deck, FamilySize, IsAlone, FarePerPerson, AgeBand, FareBand |
| 5 | Distribution | Histograms, box plots, skewness & kurtosis table, Q-Q plots |
| 6 | Statistics | Survival rates by group, chi-square, t-test, logistic regression (CV 79.8 %) |
| 7 | Correlation | Pearson & Spearman heatmaps, top-10 pairs, pair plot |
| 8 | Visualisation | Survival by sex & class, age histogram, small multiples, sorted bars |
| 9 | Key Performance Indicators | 8 KPI cards calculated from data (green = good, red = bad) |
| 10 | Insights & Conclusion | 5 ranked insights with numbers, so-whats, limitations |

---

## 📊 Dataset

| Property | Value |
|---|---|
| **Source** | [Kaggle — Titanic competition](https://www.kaggle.com/competitions/titanic/data) |
| **Licence** | Kaggle competition rules |
| **Rows** | 891 (training set) |
| **Columns** | 12 |
| **Granularity** | One row = one passenger |
| **Coverage** | RMS Titanic maiden voyage, April 10–15, 1912 |

---

## 🚀 How to Run

### 1 · Install dependencies

```bash
pip install pandas numpy matplotlib seaborn plotly scipy streamlit
```

### 2 · Interactive Streamlit app

```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`. Use the sidebar to filter by sex, class and age
range. Every page updates live and shows the **Key numbers** panel on the right.

### 3 · Regenerate the HTML report

```bash
# Generate the three Section 8 charts (only needed once, or after editing make_s8_charts.py)
python make_s8_charts.py

# Build / rebuild report.html with dark theme, profile card, KPI section
python generate_report.py
```

Then open `report.html` in any browser — no server needed.

### 4 · Run the analysis notebook

```bash
jupyter notebook analysis.ipynb
```

---

## 🔍 Key Results

| Metric | Value |
|---|---|
| Passengers analysed | 891 |
| Overall survival rate | 38.4 % |
| Women survival rate | 74.2 % 🟢 |
| Men survival rate | 18.9 % 🔴 |
| 1st class survival | 63.0 % 🟢 |
| 3rd class survival | 24.2 % 🔴 |
| Median age | 28 yrs |
| Average fare | £32.20 |
| Logistic regression CV accuracy | 79.8 % ± 2.6 % |

---

## 💡 Top 5 Insights

1. **Women survived at 74 %, men at only 19 %** — a 55-point gap confirming the "women and children first" policy (Cramér's V = 0.54, p < 0.001).
2. **1st-class survival (63 %) was 2.6× higher than 3rd-class (24 %)** — wealth and deck proximity to lifeboats mattered (Cramér's V = 0.34, p < 0.001).
3. **Children (≤ 12) survived at ~58 %** — the highest of any age group.
4. **Overall survival rate was just 38.4 %** — 549 of 891 passengers in this dataset died.
5. **Four variables (sex, class, age, family size) predict survival at ~80 % accuracy** in logistic regression.

---

## 🛠 Tools & Libraries

| Tool | Purpose |
|---|---|
| Python 3.x | Core language |
| pandas | Data loading, cleaning, groupby, feature engineering |
| NumPy | Numerical operations |
| Matplotlib | Static dark-theme chart generation |
| Seaborn | Heatmaps, pair plots, violin plots |
| Plotly | Interactive chart (class × sex × survival) |
| SciPy | Chi-square, t-test, normality tests |
| scikit-learn | Logistic regression, cross-validation |
| Streamlit | Interactive web app |
| Jupyter | Notebook analysis |

---

## 📄 Licence

Dataset © Kaggle competition rules.  
Code and report © 2026 Hana Fathima Khaleel — St. Aloysius College, MCA 1st Year.
