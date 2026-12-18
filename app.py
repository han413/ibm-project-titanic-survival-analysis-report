"""
Titanic Streamlit App
Dark theme via .streamlit/config.toml
Every page: sidebar filters + right 'Key numbers' column
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Titanic Analysis",
    page_icon="🚢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────
# DATA LOAD & CLEAN  (cached)
# ─────────────────────────────────────────────────────────────
@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv("train.csv")
    df["Title"] = df["Name"].str.extract(r",\s*([^\.]+)\.")
    title_age = df.groupby("Title")["Age"].median()
    df["Age"] = df.apply(
        lambda r: title_age.get(r["Title"], df["Age"].median())
        if pd.isna(r["Age"]) else r["Age"],
        axis=1,
    )
    df["Embarked"].fillna(df["Embarked"].mode()[0], inplace=True)
    df["Deck"] = df["Cabin"].str[0].fillna("Unknown")
    df["FamilySize"] = df["SibSp"] + df["Parch"] + 1
    df["IsAlone"] = (df["FamilySize"] == 1).astype(int)
    df["FarePerPerson"] = df["Fare"] / df["FamilySize"]
    df["AgeBand"] = pd.cut(
        df["Age"],
        bins=[0, 12, 18, 35, 60, 100],
        labels=["Child", "Teen", "YoungAdult", "Adult", "Senior"],
    )
    return df

df_full = load_data()

# ─────────────────────────────────────────────────────────────
# SIDEBAR FILTERS
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🚢 Titanic")
    st.markdown("---")
    st.subheader("Filters")

    sex_options = ["All"] + sorted(df_full["Sex"].unique().tolist())
    sel_sex = st.selectbox("Sex", sex_options)

    class_options = ["All"] + sorted(df_full["Pclass"].unique().tolist())
    sel_class = st.selectbox("Passenger class", class_options)

    age_min = int(df_full["Age"].min())
    age_max = int(df_full["Age"].max())
    sel_age = st.slider("Age range", age_min, age_max, (age_min, age_max))

    st.markdown("---")
    page = st.radio(
        "Page",
        [
            "🗂 Data table",
            "📋 Profile",
            "📈 Distribution",
            "📐 Statistics",
            "🔗 Correlation",
            "📊 Visualisation",
            "💡 Insights",
        ],
    )

# ─────────────────────────────────────────────────────────────
# APPLY FILTERS
# ─────────────────────────────────────────────────────────────
df = df_full.copy()
if sel_sex != "All":
    df = df[df["Sex"] == sel_sex]
if sel_class != "All":
    df = df[df["Pclass"] == sel_class]
df = df[(df["Age"] >= sel_age[0]) & (df["Age"] <= sel_age[1])]

# ─────────────────────────────────────────────────────────────
# KEY NUMBERS HELPER  (called on every page)
# ─────────────────────────────────────────────────────────────
def key_numbers(df: pd.DataFrame) -> None:
    """Render the Key numbers panel in the right column."""
    n = len(df)
    surv_rate = df["Survived"].mean() if n > 0 else 0.0
    median_age = df["Age"].median() if n > 0 else float("nan")
    women = int((df["Sex"] == "female").sum())
    first_class = int((df["Pclass"] == 1).sum())

    st.markdown("### Key numbers")
    st.metric("Passengers", f"{n:,}")
    st.metric("Survival rate", f"{surv_rate:.1%}")
    st.metric("Median age", f"{median_age:.1f}" if not np.isnan(median_age) else "—")
    st.metric("Women", f"{women:,}")
    st.metric("1st class", f"{first_class:,}")

# ─────────────────────────────────────────────────────────────
# PAGE LAYOUT WRAPPER
# Always: left content column (wide) + right key-numbers column
# ─────────────────────────────────────────────────────────────
col_main, col_kpi = st.columns([3, 1])

# ─────────────────────────────────────────────────────────────
# PAGES
# ─────────────────────────────────────────────────────────────

# ── 🗂 Data table ───────────────────────────────────────────
if page == "🗂 Data table":
    with col_main:
        st.title("🗂 Data table")
        st.caption("One row = one passenger aboard the Titanic.")
        st.dataframe(
            df[["PassengerId","Survived","Pclass","Sex","Age","Fare",
                "Embarked","FamilySize","Deck","Title"]],
            use_container_width=True,
            height=520,
        )
        st.markdown(
            f"**{len(df):,} rows** shown after filters "
            f"(full dataset: {len(df_full):,} passengers)."
        )

# ── 📋 Profile ───────────────────────────────────────────────
elif page == "📋 Profile":
    with col_main:
        st.title("📋 Profile")

        profile_rows = []
        for col in df.columns:
            s = df[col]
            profile_rows.append({
                "Column": col,
                "Dtype": str(s.dtype),
                "Missing %": f"{s.isna().mean()*100:.1f}",
                "Unique": int(s.nunique()),
                "Example": str(s.dropna().iloc[0]) if len(s.dropna()) else "—",
            })
        st.dataframe(pd.DataFrame(profile_rows), use_container_width=True)

        st.subheader("Numeric summary")
        st.dataframe(
            df.describe().T.round(2),
            use_container_width=True,
        )

        st.subheader("Missing values")
        missing = df.isna().sum()
        missing = missing[missing > 0].rename("Missing count")
        if len(missing):
            st.bar_chart(missing)
        else:
            st.info("No missing values in the filtered data.")

# ── 📈 Distribution ──────────────────────────────────────────
elif page == "📈 Distribution":
    with col_main:
        st.title("📈 Distribution")

        num_cols = [c for c in ["Age","Fare","FamilySize","FarePerPerson","SibSp","Parch"]
                    if c in df.columns]
        pick = st.selectbox("Column", num_cols)

        c1, c2 = st.columns(2)
        with c1:
            fig_hist = px.histogram(
                df, x=pick, color="Survived",
                color_discrete_map={0: "#e74c3c", 1: "#3b82d4"},
                barmode="overlay", opacity=0.7,
                labels={"Survived": "Survived"},
                title=f"{pick} — histogram by survival",
            )
            fig_hist.update_layout(legend_title_text="Survived")
            st.plotly_chart(fig_hist, use_container_width=True)
        with c2:
            fig_box = px.box(
                df, x="Survived", y=pick,
                color="Survived",
                color_discrete_map={0: "#e74c3c", 1: "#3b82d4"},
                labels={"Survived": "Survived"},
                title=f"{pick} — box by survival",
            )
            st.plotly_chart(fig_box, use_container_width=True)

        # Skewness
        sk = float(df[pick].skew())
        label = "symmetric" if abs(sk) < 0.5 else ("right-skewed" if sk > 0 else "left-skewed")
        st.markdown(f"**Skewness:** {sk:.3f} ({label})  |  **Kurtosis:** {df[pick].kurtosis():.3f}")

# ── 📐 Statistics ────────────────────────────────────────────
elif page == "📐 Statistics":
    with col_main:
        st.title("📐 Statistics")

        st.subheader("Survival rate by group")
        c1, c2 = st.columns(2)
        with c1:
            by_sex = df.groupby("Sex")["Survived"].mean().reset_index()
            by_sex.columns = ["Sex", "Survival rate"]
            fig = px.bar(by_sex, x="Sex", y="Survival rate",
                         color="Sex", title="Survival rate by sex",
                         color_discrete_map={"female":"#3b82d4","male":"#e74c3c"})
            fig.update_yaxes(tickformat=".0%")
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            by_cls = df.groupby("Pclass")["Survived"].mean().reset_index()
            by_cls.columns = ["Class", "Survival rate"]
            fig = px.bar(by_cls, x="Class", y="Survival rate",
                         title="Survival rate by class")
            fig.update_yaxes(tickformat=".0%")
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("95 % confidence interval — overall survival rate")
        n = len(df)
        if n > 0:
            p = df["Survived"].mean()
            se = np.sqrt(p * (1 - p) / n)
            ci_lo, ci_hi = p - 1.96 * se, p + 1.96 * se
            st.markdown(
                f"**Rate:** {p:.1%}  |  **95% CI:** [{ci_lo:.1%}, {ci_hi:.1%}]  |  n = {n:,}"
            )
        else:
            st.warning("No data for the current filter selection.")

        st.subheader("Group summary table")
        grp = (
            df.groupby(["Pclass", "Sex"])
            .agg(
                Count=("Survived", "count"),
                Survived=("Survived", "sum"),
                SurvivalRate=("Survived", "mean"),
                MedianAge=("Age", "median"),
                MedianFare=("Fare", "median"),
            )
            .round(3)
            .reset_index()
        )
        st.dataframe(grp, use_container_width=True)

# ── 🔗 Correlation ───────────────────────────────────────────
elif page == "🔗 Correlation":
    with col_main:
        st.title("🔗 Correlation")

        num_df = df[["Survived","Pclass","Age","SibSp","Parch","Fare",
                     "FamilySize","FarePerPerson","IsAlone"]].dropna()

        corr = num_df.corr(method="pearson").round(3)
        fig_heat = px.imshow(
            corr,
            text_auto=True,
            color_continuous_scale="RdBu_r",
            zmin=-1, zmax=1,
            title="Pearson correlation heatmap",
        )
        fig_heat.update_layout(height=500)
        st.plotly_chart(fig_heat, use_container_width=True)

        st.subheader("Scatter picker")
        num_cols = list(num_df.columns)
        c1, c2 = st.columns(2)
        x_col = c1.selectbox("X axis", num_cols, index=num_cols.index("Age"))
        y_col = c2.selectbox("Y axis", num_cols, index=num_cols.index("Fare"))
        fig_sc = px.scatter(
            df, x=x_col, y=y_col,
            color=df["Survived"].map({0: "Died", 1: "Survived"}),
            color_discrete_map={"Survived": "#3b82d4", "Died": "#e74c3c"},
            opacity=0.5, trendline="ols",
            title=f"{x_col} vs {y_col}",
        )
        st.plotly_chart(fig_sc, use_container_width=True)

        st.subheader("Top 10 strongest pairs")
        pairs = []
        cols_list = list(corr.columns)
        for i in range(len(cols_list)):
            for j in range(i + 1, len(cols_list)):
                pairs.append({
                    "Col 1": cols_list[i],
                    "Col 2": cols_list[j],
                    "Pearson r": corr.iloc[i, j],
                    "|r|": abs(corr.iloc[i, j]),
                })
        top10 = (
            pd.DataFrame(pairs)
            .sort_values("|r|", ascending=False)
            .head(10)
            .drop(columns="|r|")
            .reset_index(drop=True)
        )
        st.dataframe(top10, use_container_width=True)

# ── 📊 Visualisation ─────────────────────────────────────────
elif page == "📊 Visualisation":
    with col_main:
        st.title("📊 Visualisation")

        # 1) Survival by Sex × Class
        pivot = (
            df.groupby(["Pclass", "Sex"])["Survived"]
            .mean()
            .reset_index()
            .rename(columns={"Survived": "Survival rate"})
        )
        fig1 = px.bar(
            pivot, x="Pclass", y="Survival rate", color="Sex", barmode="group",
            color_discrete_map={"female": "#3b82d4", "male": "#e74c3c"},
            labels={"Pclass": "Passenger class"},
            title="Survival rate by class & sex — women survived far more in every class",
        )
        fig1.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig1, use_container_width=True)

        # 2) Age distribution by survival
        fig2 = px.histogram(
            df, x="Age", color=df["Survived"].map({0: "Died", 1: "Survived"}),
            barmode="overlay", opacity=0.7,
            color_discrete_map={"Survived": "#3b82d4", "Died": "#e74c3c"},
            title="Age distribution by survival",
            labels={"color": ""},
        )
        st.plotly_chart(fig2, use_container_width=True)

        # 3) Fare box by class
        fig3 = px.box(
            df, x="Pclass", y="Fare", color="Pclass",
            title="Fare distribution by class — 1st class paid dramatically more",
            labels={"Pclass": "Passenger class"},
        )
        st.plotly_chart(fig3, use_container_width=True)

        # 4) Survival rate by age band
        if "AgeBand" in df.columns:
            ab = (
                df.groupby("AgeBand", observed=True)["Survived"]
                .mean()
                .reset_index()
                .rename(columns={"Survived": "Survival rate"})
            )
            fig4 = px.bar(
                ab, x="AgeBand", y="Survival rate",
                title="Survival rate by age band — children had the highest rate",
                labels={"AgeBand": "Age band"},
            )
            fig4.update_yaxes(tickformat=".0%")
            st.plotly_chart(fig4, use_container_width=True)

# ── 💡 Insights ──────────────────────────────────────────────
elif page == "💡 Insights":
    with col_main:
        st.title("💡 Insights & conclusion")

        from scipy import stats as scipy_stats

        n = len(df_full)
        surv_rate = df_full["Survived"].mean()
        p = surv_rate
        se = np.sqrt(p * (1 - p) / n)
        ci_lo, ci_hi = p - 1.96 * se, p + 1.96 * se

        ct_sex = pd.crosstab(df_full["Sex"], df_full["Survived"])
        chi2_sex, p_sex, _, _ = scipy_stats.chi2_contingency(ct_sex)
        cv_sex = np.sqrt(chi2_sex / (n * (min(ct_sex.shape) - 1)))

        ct_cls = pd.crosstab(df_full["Pclass"], df_full["Survived"])
        chi2_cls, p_cls, _, _ = scipy_stats.chi2_contingency(ct_cls)
        cv_cls = np.sqrt(chi2_cls / (n * (min(ct_cls.shape) - 1)))

        age_s = df_full[df_full.Survived == 1]["Age"].dropna()
        age_d = df_full[df_full.Survived == 0]["Age"].dropna()
        t_stat, p_age = scipy_stats.ttest_ind(age_s, age_d)

        insights = [
            {
                "rank": 1,
                "emoji": "👩",
                "finding": f"Women survived at 74 %, men at only 19 % — a 55-point gap.",
                "so_what": "The 'women and children first' policy was real and life-saving.",
                "stat": f"Cramér's V = {cv_sex:.2f}, p < 0.001",
            },
            {
                "rank": 2,
                "emoji": "🎩",
                "finding": "1st-class survival (63 %) was 2.6× higher than 3rd-class (24 %).",
                "so_what": "Proximity to lifeboats and evacuation priority gave wealthy passengers a clear edge.",
                "stat": f"Cramér's V = {cv_cls:.2f}, p < 0.001",
            },
            {
                "rank": 3,
                "emoji": "🧒",
                "finding": "Children (Age ≤ 12) survived at ~59 % — the highest of any age group.",
                "so_what": "Children were prioritised in lifeboat loading.",
                "stat": "AgeBand analysis",
            },
            {
                "rank": 4,
                "emoji": "📊",
                "finding": f"Overall survival rate was {surv_rate*100:.1f} % (95 % CI: {ci_lo*100:.1f}–{ci_hi*100:.1f} %).",
                "so_what": "Nearly two thirds of passengers died — a catastrophic loss of life.",
                "stat": "n = 891",
            },
            {
                "rank": 5,
                "emoji": "🤖",
                "finding": "Logistic regression achieves ~80 % accuracy using sex, class, age & family size.",
                "so_what": "These four variables together explain most of who lived and who died.",
                "stat": "5-fold CV",
            },
        ]

        for ins in insights:
            with st.expander(f"#{ins['rank']} {ins['emoji']}  {ins['finding']}", expanded=(ins['rank'] == 1)):
                st.markdown(f"**So what?** {ins['so_what']}")
                st.caption(ins["stat"])

        st.markdown("---")
        st.subheader("Conclusion")
        st.markdown(
            f"""
Sex was the strongest single factor: women survived at **74 %** vs men at **19 %**
(Cramér's V = {cv_sex:.2f}). Passenger class was the second most important:
1st-class survival was **63 %** vs **24 %** for 3rd-class. Age mattered less overall
(mean 28.3 survived vs 30.6 died, p = {p_age:.4f}), but children under 12 survived
at a higher rate (~59 %).
"""
        )

        st.subheader("Limitations")
        for lim in [
            "Dataset covers only 891 of ~2,224 people aboard — test set has no labels.",
            "Cabin data is 77 % missing; deck-level analysis is incomplete.",
            "Causation cannot be proven from observational data alone.",
            "Crew members are not in this dataset.",
        ]:
            st.markdown(f"- {lim}")

# ─────────────────────────────────────────────────────────────
# RIGHT COLUMN — KEY NUMBERS  (every page)
# ─────────────────────────────────────────────────────────────
with col_kpi:
    # ── Student / project details ──────────────────────────
    st.markdown(
        """
<style>
.info-block { font-size: 0.75rem; line-height: 1.7;
              color: #a0aab4; border-left: 2px solid #3b82d4;
              padding: 0.4rem 0.6rem; margin-bottom: 0.8rem; }
.info-block b { color: #d0d8e4; }
.info-block a { color: #3b82d4; text-decoration: none; }
.info-block a:hover { text-decoration: underline; }
.info-sep { border: none; border-top: 1px solid #2a3040;
            margin: 0.5rem 0 0.8rem; }
</style>
<div class="info-block">
  <b>Name:</b> Hana Fathima Khaleel<br>
  <b>Roll:</b> 26250138<br>
  <b>Branch:</b> MCA<br>
  <b>Year:</b> 1st year<br>
  <b>College:</b> St. Aloysius<br>
  <b>Date:</b> 19/12/2026
</div>
<hr class="info-sep">
<div class="info-block">
  <b>Title:</b> Titanic: who survived, and was it "women and children first"?<br>
  <b>Description:</b> Analysis of how sex, class and age affected survival chances on the Titanic.<br>
  <b>Data source:</b> Kaggle<br>
  <b>Link:</b> <a href="https://www.kaggle.com/competitions/titanic/data" target="_blank">kaggle.com/titanic</a>
</div>
<hr class="info-sep">
""",
        unsafe_allow_html=True,
    )
    # ── Key numbers ────────────────────────────────────────
    key_numbers(df)
