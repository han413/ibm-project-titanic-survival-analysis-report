# P56 · Titanic: who survived, and was it “women and children first”?

**Question:** How much did sex, class and age change survival chances?

**Dataset:** Titanic (train.csv) (Kaggle competition) — https://www.kaggle.com/competitions/titanic/data  
**Size:** 891 rows × 12 cols

**Key columns:** PassengerId, Survived, Pclass, Name, Sex, Age, SibSp, Parch, Ticket, Fare, Cabin, Embarked

## 1 · Data table — Data table — what exactly is in this table?
- [ ] Load the file into pandas (check separator, encoding, sheet name)
- [ ] Look at the table: head(), tail(), sample(10) — read real rows, not just column names
- [ ] Rows × columns: how big is it? one file or several tables?
- [ ] Granularity: what does ONE row represent (an order, a person, a day, a match…)?
- [ ] Primary key: which column(s) identify a row uniquely?
- [ ] List every column with its meaning in your own words
- [ ] Time and place coverage: which years, which cities/countries?
- [ ] Write the 3–5 questions you want this table to answer
- [ ] Download it from the dataset link; note the source and licence
- [ ] Check the size against the page: 891 rows × 12 cols
- [ ] Write one sentence: “One row in this table is one …”
- [ ] Find these key columns and say what each means: PassengerId, Survived, Pclass, Name, Sex, Age …

## 2 · Profile — Profile & data description — describe every column
- [ ] df.info(): dtype, non-null count and memory of every column
- [ ] Profile table: dtype, missing %, unique count, an example value — for EVERY column
- [ ] Classify every column (Day 1): ID · numeric continuous · numeric discrete · categorical nominal · ordinal · datetime · free text
- [ ] Count duplicate rows and duplicate IDs
- [ ] Numeric summary: describe().T — spot impossible min/max values
- [ ] Categorical summary: describe(include="object").T — top value and frequency
- [ ] Missing-value map: which columns, how much, missing together?
- [ ] Write a data dictionary: column → meaning → type → unit → problems found
- [ ] Generate an automatic ydata-profiling report and compare it with your own findings
- [ ] Profile “PassengerId”: type, missing %, unique values, min/max or top values
- [ ] Profile “Survived”: type, missing %, unique values, min/max or top values
- [ ] Profile “Pclass”: type, missing %, unique values, min/max or top values
- [ ] Profile “Name”: type, missing %, unique values, min/max or top values
- [ ] Profile “Sex”: type, missing %, unique values, min/max or top values
- [ ] Profile “Age”: type, missing %, unique values, min/max or top values
- [ ] Profile “SibSp”: type, missing %, unique values, min/max or top values
- [ ] Profile “Parch”: type, missing %, unique values, min/max or top values
- [ ] Profile “Ticket”: type, missing %, unique values, min/max or top values
- [ ] Profile “Fare”: type, missing %, unique values, min/max or top values
- [ ] Profile “Cabin”: type, missing %, unique values, min/max or top values
- [ ] Profile “Embarked”: type, missing %, unique values, min/max or top values

## 3 · Cleaning — Cleaning — fix every problem the profile found
- [ ] Fix data types: numbers stored as text, dates as text, codes as numbers
- [ ] Decide per column: drop, fill (median/mode/group median) or flag missing — write WHY
- [ ] Remove exact duplicates; decide on near-duplicates
- [ ] Standardise text: strip spaces, one spelling, one case, merge synonyms
- [ ] Check valid ranges (age 0–100, rating 0–5, price > 0) and fix or drop
- [ ] Decide on outliers: real but extreme (keep) vs error (fix/drop)
- [ ] Keep a cleaning log: problem → fix → rows affected
- [ ] Re-run the profile on the cleaned data and compare before vs after
- [ ] Age missing — impute by title (Mr, Mrs, Miss)
- [ ] Cabin mostly missing → deck letter
- [ ] Embarked 2 missing

## 4 · Manipulation — Manipulation — build the table your question needs
- [ ] Create derived columns (ratios, per-unit values, totals, flags)
- [ ] Date parts: year, month, weekday, hour (if there is a date)
- [ ] Bin numbers into bands with pd.cut / pd.qcut
- [ ] groupby + agg summaries (count, mean, median, sum) for key groups
- [ ] Pivot tables for two-way views
- [ ] Merge / join extra tables if the dataset has more than one file
- [ ] Save the clean, shaped data (parquet) for the app
- [ ] Title from Name
- [ ] Family size
- [ ] Fare per person

## 5 · Distribution — Distribution — the shape of every column
- [ ] Histogram + box plot for EVERY numeric column
- [ ] Centre & spread table: mean, median, mode, SD, IQR, min, max
- [ ] Skewness and kurtosis table — label each column symmetric / right / left skewed
- [ ] Normality check: Q-Q plot + D’Agostino (normaltest) p-value
- [ ] Outliers per column with the IQR rule (and z > 3) — count and show them
- [ ] Log / sqrt transform for heavily skewed columns (|skew| > 1) and re-plot
- [ ] Value counts (+ %) bar chart for EVERY categorical column; group rare levels as “Other”
- [ ] Distribution of the target / main variable on its own page
- [ ] Compare one distribution across groups (overlaid histograms or violins)
- [ ] Fare distribution

## 6 · Statistics — Statistics — describe, estimate, test, decide
- [ ] Descriptive (Day 3 · 2): mean, median, mode, SD, IQR, range, percentiles of the main measure — overall AND per group
- [ ] Coefficient of variation per group: which group is most consistent?
- [ ] Sampling (Day 3 · 4): draw 1,000 random samples of n = 30 and n = 300 — plot how the sample mean moves
- [ ] Stratified sample by your main group: does it keep the group shares?
- [ ] Inferential (Day 3 · 5): 95% confidence interval for the main mean or proportion
- [ ] Bootstrap 95% CI for a median (when data is skewed)
- [ ] Significance (Day 3 · 6): shuffle (permutation) test for one group difference
- [ ] Test & decide (Day 3 · 7): H₀/H₁ → right test → p-value → effect size → act / don’t act / collect more
- [ ] At least one claim that turns out NOT significant — explain what that means
- [ ] Model (Day 3 · 8, optional): regression to explain or predict the main measure
- [ ] Ask the Day 3 🤖 AI statistician one question and verify its numbers yourself
- [ ] Chi-square: sex vs survival
- [ ] t-test: age survived vs not
- [ ] Logistic regression / decision tree

## 7 · Correlation — Correlation — what moves together (and what does not)
- [ ] Pearson AND Spearman correlation heatmaps of all numeric columns
- [ ] Table of the top 10 strongest pairs (by |r|) with strength words
- [ ] Scatter + trend line for the 3 strongest pairs; check outliers driving r
- [ ] Numeric vs category: box/violin plots and group means table
- [ ] Category vs category: crosstab (row %), stacked bar, chi-square p and Cramér’s V
- [ ] Pair plot of the 4–5 most important columns
- [ ] Multicollinearity: flag pairs with |r| > 0.8 before modelling
- [ ] Write one line per strong pair: “correlation, not proof of cause, because …”
- [ ] Fare vs class vs survival

## 8 · Visualisation — Visualisation — the charts that tell the story
- [ ] Pick the chart by the question: compare → bar · trend → line · distribution → histogram/box · relationship → scatter · share → stacked bar · two categories → heatmap
- [ ] Every chart: a title that states the finding, labelled axes with units, readable numbers
- [ ] Sort bars by value; highlight the one bar that matters, grey the rest
- [ ] No pie charts with more than 4 slices; no 3D; start bar axes at zero
- [ ] At least one interactive chart (Plotly) with hover and a filter
- [ ] At least one map or time chart if the data has places or dates
- [ ] One “small multiples” view (facet_col) to compare groups side by side
- [ ] Remove every chart that does not support an insight
- [ ] Bar: survival by sex × class
- [ ] Histogram: age by survival
- [ ] Box: fare by class

## 9 · Insights — Insights & conclusion — answer the question
- [ ] 5 insights, each = a number + a chart + “so what?”
- [ ] Rank the insights: which one matters most and why
- [ ] Separate what the data SHOWS from what you GUESS (correlation ≠ cause)
- [ ] Say how sure you are: confidence intervals, p-values, sample size
- [ ] Limitations: missing data, bias, old data, what the table cannot tell
- [ ] Next steps: what data or analysis would answer the open questions
- [ ] Write the conclusion in plain English for a non-technical manager
- [ ] Put the same insights on the Insights page of your Streamlit app
- [ ] Answer the project question in 2–3 sentences: How much did sex, class and age change survival chances?
- [ ] Name the single most important factor you found, with its number
- [ ] Give 2 concrete recommendations to a real decision-maker for this data

## 🖥 Streamlit app — Streamlit app — the whole flow, interactive
- [ ] Sidebar filters that change every page
- [ ] 🗂 Data table page: searchable table + what one row means
- [ ] 📋 Profile page: profile table, missing chart, summary statistics
- [ ] 📈 Distribution page: pick a column → histogram + box + skew, normality, outliers
- [ ] 📐 Statistics page: group summary, 95% CI, test with p-value and effect size
- [ ] 🔗 Correlation page: heatmap, top pairs, scatter picker, crosstab + chi-square
- [ ] 📊 Visualisation page: your best story charts
- [ ] 💡 Insights & conclusion page; download cleaned data; deploy on Streamlit Community Cloud
- [ ] “Would I survive?” form
- [ ] Story page
- [ ] Class explorer

## 📦 Hand-in — Hand-in
- [ ] Notebook analysis.ipynb with every step explained in markdown
- [ ] Cleaning log table: problem → fix → rows affected
- [ ] app.py Streamlit app with filters, KPIs and at least 4 charts
- [ ] requirements.txt and README.md (question, data link, how to run)
- [ ] App deployed on Streamlit Community Cloud — link in README
- [ ] 5 insights, each with a number, a chart and a “so what”
- [ ] 5-minute demo to the class

## Stretch goals
- [ ] Submit to the Kaggle competition
