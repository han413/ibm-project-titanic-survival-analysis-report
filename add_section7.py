"""
add_section7.py  — appends Section 7 Correlation cells to analysis.ipynb
"""
import json, uuid

with open('analysis.ipynb', 'r', encoding='utf-8') as f:
    nb = json.load(f)

def mid():
    return str(uuid.uuid4())[:8]

def md(text):
    return {'cell_type': 'markdown', 'id': mid(), 'metadata': {}, 'source': [text]}

def code(src):
    return {'cell_type': 'code', 'execution_count': None, 'id': mid(),
            'metadata': {}, 'outputs': [], 'source': [src]}

# ── Section header ─────────────────────────────────────────────────────────
new_cells = [

md("""---
## Section 7 · Correlation — How One Column Affects Another

Correlation tells us which columns **move together** (and which do not).  
We use:
- **Pearson r** — linear relationship between two continuous variables  
- **Spearman ρ** — monotonic relationship (better for skewed / ordinal data)  
- **Cramér's V** — association between two categorical columns  
- **Box/violin plots** — numeric column vs category  
- **Scatter + trend line** — for the strongest numeric pairs  
- **Pair plot** — 5 key columns at a glance  

> ⚠️ Correlation ≠ Causation. We can only say two columns move together, not that one causes the other."""),

# 7.1 Pearson heatmap
md("### 7.1 · Pearson Correlation Heatmap — all numeric columns"),
code("""\
NUM = ['Survived','Pclass','Age','SibSp','Parch','Fare',
       'FamilySize','FarePerPerson','IsAlone','Sex_enc']

pearson = df[NUM].corr(method='pearson').round(3)

mask = np.triu(np.ones_like(pearson, dtype=bool))
fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(pearson, mask=mask, annot=True, fmt='.2f', cmap='coolwarm',
            center=0, linewidths=0.4, ax=ax, annot_kws={'size': 9})
ax.set_title('Pearson Correlation — Lower Triangle  (Titanic numeric columns)', pad=14)
plt.tight_layout()
plt.savefig('output/charts/s7_pearson_heatmap.png', bbox_inches='tight')
plt.show()
print('Saved output/charts/s7_pearson_heatmap.png')
"""),

# 7.2 Spearman heatmap
md("### 7.2 · Spearman Correlation Heatmap\n> Better for skewed and ordinal data (Pclass, SibSp, Parch)"),
code("""\
spearman = df[NUM].corr(method='spearman').round(3)

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(spearman, mask=mask, annot=True, fmt='.2f', cmap='coolwarm',
            center=0, linewidths=0.4, ax=ax, annot_kws={'size': 9})
ax.set_title('Spearman Correlation — Lower Triangle', pad=14)
plt.tight_layout()
plt.savefig('output/charts/s7_spearman_heatmap.png', bbox_inches='tight')
plt.show()
print('Saved output/charts/s7_spearman_heatmap.png')
"""),

# 7.3 Top-10 pairs table
md("""### 7.3 · Top 10 Strongest Pairs (by |Pearson r|)

Strength guide: |r| < 0.1 = negligible · 0.1–0.3 = weak · 0.3–0.5 = moderate · 0.5–0.7 = strong · > 0.7 = very strong"""),
code("""\
cols = list(pearson.columns)
pairs = []
for i in range(len(cols)):
    for j in range(i+1, len(cols)):
        pr = float(pearson.iloc[i, j])
        sr = float(spearman.iloc[i, j])
        pairs.append({'Col A': cols[i], 'Col B': cols[j],
                      'Pearson r': round(pr, 3), 'Spearman rho': round(sr, 3),
                      'abs_r': abs(pr)})

top10 = sorted(pairs, key=lambda x: x['abs_r'], reverse=True)[:10]

def strength(r):
    a = abs(r)
    if a < 0.1:  return 'negligible'
    if a < 0.3:  return 'weak'
    if a < 0.5:  return 'moderate'
    if a < 0.7:  return 'strong'
    return 'very strong'

print(f"{'Rank':<5} {'Col A':<16} {'Col B':<16} {'Pearson r':>10} {'Spearman rho':>13} {'Strength':<14} Direction")
print('-' * 90)
for rank, p in enumerate(top10, 1):
    pr = p['Pearson r']
    direction = 'positive' if pr > 0 else 'negative'
    print(f"{rank:<5} {p['Col A']:<16} {p['Col B']:<16} {pr:>10.3f} {p['Spearman rho']:>13.3f} {strength(pr):<14} {direction}")
"""),

# 7.4 Multicollinearity
md("### 7.4 · Multicollinearity — Pairs with |r| > 0.8 (dangerous for regression)"),
code("""\
high_corr = [(p['Col A'], p['Col B'], p['Pearson r'])
             for p in pairs if abs(p['Pearson r']) > 0.8]

if high_corr:
    print("WARNING — Pairs with |Pearson r| > 0.8: do NOT use both in the same regression model:")
    for a, b, r in high_corr:
        print(f"  {a} <-> {b}: r = {r:.3f}")
else:
    print("No pairs with |r| > 0.8 found.")

print()
print("Moderate collinearity (0.5 < |r| <= 0.8):")
mod_corr = [(p['Col A'], p['Col B'], p['Pearson r'])
            for p in pairs if 0.5 < abs(p['Pearson r']) <= 0.8]
for a, b, r in sorted(mod_corr, key=lambda x: abs(x[2]), reverse=True):
    print(f"  {a} <-> {b}: r = {r:.3f}")
"""),

# 7.5 Scatter + trend for 3 strongest pairs
md("### 7.5 · Scatter + Trend Line — 3 Strongest Numeric Pairs"),
code("""\
from scipy.stats import linregress

flag_cols = {'Sex_enc', 'IsAlone', 'Survived'}
scatter_pairs = [(p['Col A'], p['Col B'], p['Pearson r'])
                 for p in top10
                 if p['Col A'] not in flag_cols and p['Col B'] not in flag_cols][:3]

fig, axes = plt.subplots(1, len(scatter_pairs), figsize=(5 * len(scatter_pairs), 4.5))
if len(scatter_pairs) == 1:
    axes = [axes]

for ax, (ca, cb, r) in zip(axes, scatter_pairs):
    x = df[ca].dropna()
    common_idx = x.index.intersection(df[cb].dropna().index)
    x = x[common_idx]
    y = df[cb][common_idx]

    color = df['Survived'].map({0: RED, 1: BLUE}).reindex(common_idx)
    ax.scatter(x, y, c=color, alpha=0.35, s=18, edgecolors='none')

    slope, intercept, *_ = linregress(x.values, y.values)
    xline = np.linspace(x.min(), x.max(), 100)
    ax.plot(xline, slope * xline + intercept, color='black', linewidth=1.5,
            label=f'y = {slope:.3f}x + {intercept:.2f}')
    ax.set_xlabel(ca)
    ax.set_ylabel(cb)
    ax.set_title(f'{ca} vs {cb}\\nPearson r = {r:.3f}')
    ax.legend(fontsize=8)

    # highlight extreme outliers
    zx = np.abs((x - x.mean()) / x.std())
    zy = np.abs((y - y.mean()) / y.std())
    outliers_idx = x.index[(zx > 2.5) & (zy > 2.5)]
    if len(outliers_idx):
        ax.scatter(x[outliers_idx], y[outliers_idx], color='orange',
                   s=60, zorder=5, label=f'{len(outliers_idx)} extreme pts')
        ax.legend(fontsize=8)

from matplotlib.patches import Patch
handles = [Patch(color=BLUE, label='Survived'), Patch(color=RED, label='Died')]
fig.legend(handles=handles, loc='lower right', fontsize=9)

plt.suptitle('Section 7 · Scatter + Trend Lines — Strongest Numeric Pairs', fontsize=12)
plt.tight_layout()
plt.savefig('output/charts/s7_scatter_trend.png', bbox_inches='tight')
plt.show()
print('Saved output/charts/s7_scatter_trend.png')
"""),

# 7.6 Numeric vs Category: Fare box plots
md("### 7.6 · Numeric vs Category — Fare Box Plots and Group Means\nHow does Fare vary by Pclass, Sex, and Embarked?"),
code("""\
fig, axes = plt.subplots(1, 3, figsize=(14, 5))

cat_groups = [
    ('Pclass',   [1, 2, 3]),
    ('Sex',      ['male', 'female']),
    ('Embarked', ['S', 'C', 'Q']),
]

for ax, (cat, vals) in zip(axes, cat_groups):
    pal = sns.color_palette('muted', len(vals))
    data = [df[df[cat] == v]['Fare'].dropna().values for v in vals]
    bp = ax.boxplot(data, patch_artist=True,
                    tick_labels=[str(v) for v in vals],
                    medianprops=dict(color='black', linewidth=2))
    for patch, col in zip(bp['boxes'], pal):
        patch.set_facecolor(col)
        patch.set_alpha(0.75)
    ax.set_title(f'Fare by {cat}')
    ax.set_xlabel(cat)
    ax.set_ylabel('Fare (£)')

plt.suptitle('Section 7 · Fare distribution by Category', fontsize=12)
plt.tight_layout()
plt.savefig('output/charts/s7_fare_by_cat.png', bbox_inches='tight')
plt.show()

print('\\nGroup means table — Fare by Pclass, Sex, Embarked:')
for cat in ['Pclass', 'Sex', 'Embarked']:
    tbl = df.groupby(cat)['Fare'].agg(['mean', 'median', 'std', 'count']).round(2)
    print(f'\\n  {cat}:')
    print(tbl.to_string())
"""),

# 7.7 Age violin by Title
md("### 7.7 · Violin Plot — Age by Title (numeric vs category)"),
code("""\
titles_ordered = df['Title'].value_counts().index.tolist()
data_violin = [df[df['Title'] == t]['Age'].dropna().values for t in titles_ordered]

fig, ax = plt.subplots(figsize=(10, 5))
parts = ax.violinplot(data_violin, positions=range(len(titles_ordered)),
                      showmedians=True, showextrema=True)
for pc in parts['bodies']:
    pc.set_facecolor(PURPLE)
    pc.set_alpha(0.5)
parts['cmedians'].set_color(RED)

ax.set_xticks(range(len(titles_ordered)))
ax.set_xticklabels(titles_ordered, rotation=20, ha='right')
ax.set_title('Age distribution by Title (violin)\\nMaster = children; Rare = older professionals')
ax.set_ylabel('Age')
ax.set_xlabel('Title')
plt.tight_layout()
plt.savefig('output/charts/s7_age_violin_title.png', bbox_inches='tight')
plt.show()

print('Age stats by Title:')
print(df.groupby('Title')['Age'].agg(['mean', 'median', 'min', 'max']).round(1).to_string())
"""),

# 7.8 Category vs Category
md("### 7.8 · Category vs Category — Crosstab, Stacked Bar, Chi-square & Cramér's V\nSex × Pclass · Embarked × Pclass · Title × Survived"),
code("""\
from scipy.stats import chi2_contingency

def cramers_v(ct):
    chi2_val, _, _, _ = chi2_contingency(ct)
    n = ct.values.sum()
    return float(np.sqrt(chi2_val / (n * (min(ct.shape) - 1))))

cat_pairs = [
    ('Sex',      'Pclass',   'Sex vs Pclass'),
    ('Embarked', 'Pclass',   'Embarked vs Pclass'),
    ('Title',    'Survived', 'Title vs Survived'),
]

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

print(f"{'Pair':<26}  {'Chi-square':>12}  {'p-value':>12}  {'Cramers V':>10}  Association")
print('-' * 76)

for ax, (ca, cb, label) in zip(axes, cat_pairs):
    ct = pd.crosstab(df[ca], df[cb])
    ct_pct = ct.div(ct.sum(axis=1), axis=0) * 100
    chi2_val, p, _, _ = chi2_contingency(ct)
    cv = cramers_v(ct)
    assoc = 'strong' if cv > 0.3 else ('moderate' if cv > 0.15 else 'weak')
    print(f"{label:<26}  {chi2_val:>12.2f}  {p:>12.2e}  {cv:>10.3f}  {assoc}")

    ct_pct.plot(kind='bar', stacked=True, ax=ax,
                color=sns.color_palette('muted', ct.shape[1]),
                edgecolor='white')
    ax.set_title(f'{label}\\nV={cv:.3f}  p={p:.1e}', fontsize=9)
    ax.set_ylabel('Row %')
    ax.set_xlabel(ca)
    ax.tick_params(axis='x', rotation=30)
    ax.legend(title=cb, fontsize=8, loc='upper right')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}%'))

plt.suptitle('Section 7 · Category vs Category — Stacked Bar (Row %)', fontsize=12)
plt.tight_layout()
plt.savefig('output/charts/s7_cat_vs_cat.png', bbox_inches='tight')
plt.show()
print('Saved output/charts/s7_cat_vs_cat.png')
"""),

# 7.9 Fare vs Class vs Survival
md("### 7.9 · Fare vs Class vs Survival\nSpecific focus from problem.md"),
code("""\
fig, axes = plt.subplots(1, 2, figsize=(13, 5))

# Left: grouped box — Fare by Pclass, split by Survival
positions   = []
all_data    = []
all_colors  = []
tick_pos    = []
tick_lbl    = []

for i, cls in enumerate([1, 2, 3]):
    base = i * 3
    for j, (surv, col) in enumerate([(0, RED), (1, BLUE)]):
        positions.append(base + j)
        all_data.append(df[(df.Pclass == cls) & (df.Survived == surv)]['Fare'].values)
        all_colors.append(col)
    tick_pos.append(base + 0.5)
    tick_lbl.append(f'Class {cls}')

bp = axes[0].boxplot(all_data, positions=positions, widths=0.6,
                     patch_artist=True,
                     medianprops=dict(color='black', linewidth=1.5))
for patch, col in zip(bp['boxes'], all_colors):
    patch.set_facecolor(col)
    patch.set_alpha(0.65)

axes[0].set_xticks(tick_pos)
axes[0].set_xticklabels(tick_lbl)
axes[0].set_ylabel('Fare (£)')
axes[0].set_title('Fare by Class × Survival')
from matplotlib.patches import Patch
axes[0].legend(handles=[Patch(color=BLUE, label='Survived'),
                         Patch(color=RED, label='Died')], fontsize=9)

# Right: survival rate vs FareBand
fb_order   = ['Low', 'Mid', 'High', 'VHigh']
surv_by_fb = df.groupby('FareBand', observed=True)['Survived'].mean() * 100
surv_by_fb = surv_by_fb.reindex(fb_order)
bar_cols    = sns.color_palette('Blues_d', 4)
bars        = axes[1].bar(fb_order, surv_by_fb.values, color=bar_cols, edgecolor='white')
for b in bars:
    axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.5,
                 f'{b.get_height():.1f}%', ha='center', fontsize=9, fontweight='bold')
axes[1].set_title('Survival rate by Fare quartile\\n(Higher fare = higher survival)')
axes[1].set_ylabel('Survival rate (%)')
axes[1].set_xlabel('Fare band')
axes[1].set_ylim(0, 80)

plt.suptitle('Section 7 · Fare vs Class vs Survival', fontsize=12)
plt.tight_layout()
plt.savefig('output/charts/s7_fare_class_survival.png', bbox_inches='tight')
plt.show()

print('\\nMean Fare & survival rate by Pclass:')
print(df.groupby('Pclass').agg(
    Mean_Fare=('Fare', 'mean'),
    Median_Fare=('Fare', 'median'),
    Survival_rate=('Survived', 'mean')).round(3).to_string())
"""),

# 7.10 Pair plot
md("### 7.10 · Pair Plot — 5 Key Columns\nEach cell = relationship between two columns; diagonal = distribution; colour = survival"),
code("""\
pair_df = df[['Survived', 'Pclass', 'Age', 'Fare', 'FamilySize']].copy()
pair_df['Survived'] = pair_df['Survived'].map({0: 'Died', 1: 'Survived'})

g = sns.pairplot(pair_df, hue='Survived',
                 palette={'Survived': BLUE, 'Died': RED},
                 plot_kws={'alpha': 0.35, 's': 12},
                 diag_kind='hist',
                 diag_kws={'alpha': 0.6, 'bins': 20})
g.fig.suptitle('Section 7 · Pair Plot — Pclass, Age, Fare, FamilySize', y=1.02, fontsize=12)
g.savefig('output/charts/s7_pairplot.png', dpi=90, bbox_inches='tight')
plt.show()
print('Saved output/charts/s7_pairplot.png')
"""),

# 7.11 Causation note
md("""### 7.11 · Correlation ≠ Causation — One Line Per Strong Pair

| Pair | Pearson r | Note |
|------|-----------|------|
| SibSp ↔ FamilySize | ~0.89 | FamilySize = SibSp + Parch + 1 — mathematical identity, not causal |
| Fare ↔ FarePerPerson | ~0.84 | FarePerPerson is derived from Fare — same money split differently |
| Parch ↔ FamilySize | ~0.78 | Same reason as SibSp; both feed into FamilySize |
| Pclass ↔ Fare | ~−0.55 | Wealthy passengers bought higher-class tickets; correlation, not proof class *caused* survival |
| Sex_enc ↔ Survived | ~−0.54 | Strongest predictor, but it was the evacuation *policy* that caused the gap — sex encoded that policy |
| Pclass ↔ Survived | ~−0.34 | Class co-varies with lifeboat access — class did not *directly* cause survival |

> **Bottom line:** Use these correlations to select features for modelling. Interpret them as associations, not mechanisms."""),

# 7.12 Summary
md("### 7.12 · Section 7 Summary"),
code("""\
print("Section 7 · Correlation — Summary")
print("=" * 60)
print()
print("Strongest linear relationships (Pearson |r| > 0.4):")
strong = [(p['Col A'], p['Col B'], p['Pearson r'])
          for p in pairs if abs(p['Pearson r']) > 0.4]
strong.sort(key=lambda x: abs(x[2]), reverse=True)
for a, b, r in strong:
    direction = "positive" if r > 0 else "negative"
    print(f"  {a:<16} <-> {b:<16}  r={r:+.3f}  ({direction})")

print()
print("Category associations (Cramer's V):")
for ca, cb, label in [('Sex','Pclass','Sex vs Pclass'),
                       ('Title','Survived','Title vs Survived'),
                       ('Embarked','Pclass','Embarked vs Pclass')]:
    ct = pd.crosstab(df[ca], df[cb])
    cv = cramers_v(ct)
    chi2_val, p, _, _ = chi2_contingency(ct)
    print(f"  {label:<26}  V={cv:.3f}  chi2={chi2_val:.1f}  p={p:.2e}")

print()
print("Charts saved:")
import os
charts = sorted([f for f in os.listdir('output/charts') if f.startswith('s7_')])
for c in charts:
    size = os.path.getsize(f'output/charts/{c}') // 1024
    print(f"  {c}  ({size} KB)")
"""),

]  # end new_cells

nb['cells'].extend(new_cells)

with open('analysis.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print(f'Added {len(new_cells)} new cells. Total cells now: {len(nb["cells"])}')
