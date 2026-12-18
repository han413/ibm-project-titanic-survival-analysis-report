"""
generate_report.py
Reads report.html, applies full dark-theme transformation, injects the
right-side panel with student/project details + Key numbers, and appends
three new charts to section 8.

Strategy
--------
1. Strip any output from a previous run so reruns are idempotent.
2. Replace the entire <style> block with a fully-dark version.
3. Use regex to replace every remaining inline light colour/background.
4. Inject the <aside class="rpanel"> into the .shell just before </div>.
5. Append three new chart cards to section 8 (before its closing </section>).
"""

import re
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# SOURCE  — always read the saved original so reruns are idempotent
# ─────────────────────────────────────────────────────────────
SRC = Path("report.html")
html = SRC.read_text(encoding="utf-8")

# ─────────────────────────────────────────────────────────────
# STEP 1 · Strip any output from previous runs (idempotent)
# ─────────────────────────────────────────────────────────────
# Remove any previously-injected dark CSS block
html = re.sub(
    r'\n\s*/\* ── DARK THEME.*?(?=</style>)',
    '',
    html,
    flags=re.DOTALL,
)
# Remove right panel in either form:
#   form A: <!-- ── RIGHT PANEL ── --> ... </aside>
#   form B: bare <aside class="rpanel"> ... </aside>  (externally modified file)
html = re.sub(
    r'\n?<!-- ── RIGHT PANEL ── -->.*?</aside>\n?',
    '',
    html,
    flags=re.DOTALL,
)
html = re.sub(
    r'\n?<aside class="rpanel">.*?</aside>\n?',
    '',
    html,
    flags=re.DOTALL,
)

# ─────────────────────────────────────────────────────────────
# STEP 2 · Replace the entire <style> block with the dark version
# ─────────────────────────────────────────────────────────────
DARK_STYLE = """\
<style>
  /* ── Reset ── */
  *{box-sizing:border-box;margin:0;padding:0}
  /* ── Base ── */
  body{font-family:-apple-system,"Segoe UI",system-ui,sans-serif;font-size:14px;
       line-height:1.6;background:#0e1117;color:#e6e6e6}
  a{color:#4da3ff;text-decoration:none}
  a:hover{text-decoration:underline}
  strong{color:#e6e6e6}
  code{background:#1a1d24;padding:1px 5px;border-radius:4px;font-size:12px;color:#a0aab4}
  /* ── Layout ── */
  .shell{display:flex;min-height:100vh}
  nav{width:220px;min-width:220px;background:#1a1d24;color:#e6e6e6;
      position:sticky;top:0;height:100vh;overflow-y:auto;padding:24px 0;
      flex-shrink:0;border-right:1px solid #2a3040}
  nav h2{font-size:13px;text-transform:uppercase;letter-spacing:.08em;
         color:#7c5cd8;padding:0 20px;margin-bottom:16px}
  nav ul{list-style:none}
  nav ul li a{display:block;padding:7px 20px;font-size:13px;color:#a0aab4;
              border-left:3px solid transparent;transition:all .15s}
  nav ul li a:hover,nav ul li a.active{color:#e6e6e6;background:#252d3d;
                                       border-left-color:#4da3ff}
  main{flex:1;padding:32px 36px;max-width:960px}
  /* ── Sections ── */
  section{margin-bottom:48px}
  h1{font-size:22px;font-weight:700;color:#e6e6e6;margin-bottom:4px}
  .sub{color:#a0aab4;font-size:13px;margin-bottom:28px}
  h2.sec{font-size:17px;font-weight:700;border-bottom:2px solid #2a3040;
         padding-bottom:8px;margin-bottom:20px;color:#e6e6e6}
  h3.card-title{font-size:14px;font-weight:600;margin-bottom:12px;color:#e6e6e6}
  /* ── KPI strip ── */
  .kpi-row{display:flex;gap:16px;flex-wrap:wrap;margin-bottom:28px}
  .kpi{background:#1a1d24;border:1px solid #2a3040;border-radius:8px;
       padding:16px 20px;flex:1;min-width:140px}
  .kpi .num{font-size:28px;font-weight:700;color:#4da3ff;line-height:1}
  .kpi .label{font-size:12px;color:#a0aab4;margin-top:4px}
  /* ── Cards ── */
  .card{background:#1a1d24;border:1px solid #2a3040;border-radius:8px;
        padding:20px;margin-bottom:20px}
  /* ── Tables ── */
  .tbl-wrap{overflow-x:auto}
  table{width:100%;border-collapse:collapse;font-size:13px;color:#e6e6e6}
  th{background:#1a1d24;text-align:left;padding:8px 10px;font-weight:600;
     color:#a0aab4;border-bottom:2px solid #2a3040}
  td{padding:7px 10px;border-bottom:1px solid #2a3040;vertical-align:top;
     color:#e6e6e6}
  tr:hover td{background:#202533}
  /* ── Badges ── */
  .badge{display:inline-block;padding:2px 8px;border-radius:12px;
         font-size:11px;font-weight:600}
  .badge-id {background:#1a2744;color:#4da3ff}
  .badge-num{background:#1a2d1e;color:#4ade80}
  .badge-cat{background:#2d2200;color:#f59e0b}
  .badge-ord{background:#2a1f3d;color:#a78bfa}
  .badge-txt{background:#1e2535;color:#a0aab4}
  /* ── Charts ── */
  .chart-grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}
  .chart-grid.single{grid-template-columns:1fr}
  .chart-wrap{background:#1a1d24;border:1px solid #2a3040;border-radius:8px;
              padding:16px;text-align:center}
  .chart-wrap img{max-width:100%;height:auto;border-radius:4px;
                  filter:brightness(0.92) contrast(1.05)}
  .chart-wrap p{font-size:12px;color:#a0aab4;margin-top:8px}
  /* ── Progress bars ── */
  .bar-row{display:flex;align-items:center;gap:10px;margin-bottom:8px}
  .bar-row .lbl{width:110px;font-size:12px;color:#a0aab4;text-align:right;
                flex-shrink:0}
  .bar-bg{flex:1;height:16px;background:#1e2535;border-radius:4px;overflow:hidden}
  .bar-fill{height:100%;border-radius:4px;transition:width .4s}
  .bar-row .val{width:44px;font-size:12px;font-weight:600;color:#e6e6e6}
  /* ── Insight cards ── */
  .insight{background:#1a1d24;border:1px solid #2a3040;border-left:4px solid #4da3ff;
           border-radius:8px;padding:16px 20px;margin-bottom:14px;display:flex;gap:16px}
  .insight .rank{font-size:28px;font-weight:700;color:#2a3040;flex-shrink:0;
                 line-height:1;padding-top:2px}
  .insight .finding{font-size:14px;font-weight:600;color:#e6e6e6;margin-bottom:4px}
  .insight .so-what{font-size:13px;color:#a0aab4}
  .insight .stat-tag{margin-top:6px;display:inline-block;font-size:11px;
                     background:#1a2744;color:#4da3ff;padding:2px 8px;border-radius:12px}
  /* ── Cleaning log ── */
  .log-item{display:flex;gap:12px;padding:10px 0;border-bottom:1px solid #2a3040}
  .log-item .icon{width:28px;height:28px;border-radius:50%;background:#1a2d1e;
                  color:#4ade80;display:flex;align-items:center;justify-content:center;
                  font-size:14px;flex-shrink:0}
  /* ── Heatmap ── */
  .hm-wrap{overflow-x:auto;margin-top:8px}
  .hm-table{border-collapse:collapse;font-size:11px}
  .hm-table th,.hm-table td{padding:5px 7px;text-align:center;min-width:60px}
  .hm-table th{font-weight:600;color:#a0aab4;background:#1a1d24}
  /* ── Coeff chart ── */
  .coeff-row{display:flex;align-items:center;gap:8px;margin-bottom:7px}
  .coeff-row .feat{width:120px;font-size:12px;text-align:right;flex-shrink:0;
                   color:#a0aab4}
  .coeff-mid{flex:1;position:relative;height:18px}
  .coeff-mid .zero{position:absolute;left:50%;top:0;bottom:0;width:1px;
                   background:#2a3040}
  .coeff-bar{position:absolute;height:100%;border-radius:3px}
  .coeff-row .cval{width:52px;font-size:12px;font-weight:600}
  /* ── Tabs ── */
  .tab-bar{display:flex;gap:0;border-bottom:2px solid #2a3040;margin-bottom:16px}
  .tab-btn{padding:8px 18px;font-size:13px;font-weight:500;border:none;
           background:none;cursor:pointer;color:#a0aab4;
           border-bottom:2px solid transparent;margin-bottom:-2px;transition:all .15s}
  .tab-btn.active{color:#4da3ff;border-bottom-color:#4da3ff}
  .tab-pane{display:none}.tab-pane.active{display:block}
  /* ── Misc ── */
  .answer-box{background:#1a2744;border:1px solid #2a4580;border-radius:8px;
              padding:16px 20px;font-size:14px;line-height:1.7;
              margin-bottom:20px;color:#e6e6e6}
  .limit-list,.rec-list{padding-left:18px}
  .limit-list li,.rec-list li{margin-bottom:6px;font-size:13px;color:#a0aab4}
  .rec-list li{color:#e6e6e6}
  footer{text-align:center;font-size:12px;color:#a0aab4;
         border-top:1px solid #2a3040;padding:20px 0;margin-top:40px}
  /* ── KPI cards (section 9) ── */
  .kpi-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));
            gap:16px;margin-bottom:8px}
  .kpi-card{background:#1a1d24;border:1px solid #2a3040;border-radius:10px;
            padding:18px 20px;position:relative;overflow:hidden}
  .kpi-card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px}
  .kpi-card.good::before{background:#4ade80}
  .kpi-card.bad::before{background:#e74c3c}
  .kpi-card.neutral::before{background:#4da3ff}
  .kpi-card .kc-label{font-size:11px;font-weight:600;text-transform:uppercase;
                      letter-spacing:.07em;color:#a0aab4;margin-bottom:8px}
  .kpi-card .kc-val{font-size:30px;font-weight:800;line-height:1;margin-bottom:4px}
  .kpi-card.good  .kc-val{color:#4ade80}
  .kpi-card.bad   .kc-val{color:#e74c3c}
  .kpi-card.neutral .kc-val{color:#4da3ff}
  .kpi-card .kc-sub{font-size:11px;color:#a0aab4}
  @media(max-width:720px){
    .shell{flex-direction:column}
    nav{width:100%;height:auto;position:static;padding:12px 0}
    nav ul{display:flex;flex-wrap:wrap;gap:4px;padding:0 12px}
    nav ul li a{padding:5px 10px;border-left:none;border-bottom:2px solid transparent}
    .chart-grid{grid-template-columns:1fr}
    main{padding:20px 16px}
  }
  /* ── Right panel — profile card ── */
  .rpanel{width:230px;min-width:230px;background:#1a1d24;
          border-left:1px solid #2a3040;position:sticky;top:0;height:100vh;
          overflow-y:auto;padding:0 0 24px;flex-shrink:0;font-size:12px;
          line-height:1.6;color:#a0aab4}
  /* avatar + name header */
  .rp-header{background:#111620;padding:22px 16px 16px;text-align:center;
             border-bottom:1px solid #2a3040}
  .rp-avatar{width:62px;height:62px;border-radius:50%;background:#c8a000;
             color:#111;font-size:22px;font-weight:800;line-height:62px;
             text-align:center;margin:0 auto 10px;letter-spacing:-1px;
             border:3px solid #e6b800}
  .rp-name{font-size:13px;font-weight:700;color:#e6e6e6;margin-bottom:2px}
  .rp-college{font-size:11px;color:#a0aab4}
  /* sections */
  .rp-section{padding:12px 16px 4px}
  .rp-section-title{font-size:10px;font-weight:700;text-transform:uppercase;
                    letter-spacing:.08em;color:#4da3ff;margin-bottom:8px}
  .rp-row{display:flex;justify-content:space-between;align-items:baseline;
          padding:4px 0;border-bottom:1px solid #1e2535}
  .rp-row:last-child{border-bottom:none}
  .rp-label{color:#a0aab4;font-size:11px;flex-shrink:0;margin-right:6px}
  .rp-val{color:#e6e6e6;font-size:11px;font-weight:600;text-align:right;
          word-break:break-word}
  .rp-val a{color:#4da3ff;text-decoration:none}
  .rp-val a:hover{text-decoration:underline}
  .rp-divider{border:none;border-top:1px solid #2a3040;margin:4px 0}
  /* key numbers — value in accent */
  .rp-kn .rp-val{color:#4da3ff}
  @media(max-width:1100px){.rpanel{display:none}}
</style>"""

html = re.sub(r'<style>.*?</style>', DARK_STYLE, html, count=1, flags=re.DOTALL)

# ─────────────────────────────────────────────────────────────
# STEP 3 · Replace inline light colours in style= attributes
# ─────────────────────────────────────────────────────────────

# Map: exact inline colour tokens → dark replacements
# Order matters: more specific first.
COLOUR_MAP = [
    # Light backgrounds
    (r'background:#f7f8fa',  'background:#1a1d24'),
    (r'background:#f9f9fb',  'background:#0e1117'),
    (r'background:#f0f1f3',  'background:#1a1d24'),
    (r'background:#f1f1f1',  'background:#1e2535'),
    (r'background:#fff3cd',  'background:#2d2200'),
    (r'background:#fce8ff',  'background:#2a1f3d'),
    (r'background:#e9f0ff',  'background:#1a2744'),
    (r'background:#e6f4ea',  'background:#1a2d1e'),
    (r'background:#c0d4f5',  'background:#2a4580'),
    (r'background:#fff',     'background:#1a1d24'),
    (r'background:#ffffff',  'background:#1a1d24'),
    (r'background:white',    'background:#1a1d24'),
    # iframe Plotly background (keep readable)
    (r'background:#fff(?=;)',  'background:#1a1d24'),
    # Light borders
    (r'border:1px solid #e5e7eb',  'border:1px solid #2a3040'),
    (r'border:2px solid #e5e7eb',  'border:2px solid #2a3040'),
    (r'border-bottom:2px solid #e5e7eb', 'border-bottom:2px solid #2a3040'),
    (r'border-bottom:1px solid #f0f1f3', 'border-bottom:1px solid #2a3040'),
    (r'border-bottom:1px solid #e5e7eb', 'border-bottom:1px solid #2a3040'),
    (r'border:1px solid #e5e7eb',        'border:1px solid #2a3040'),
    (r'border:1px solid #c0d4f5',        'border:1px solid #2a4580'),
    # Light text colours → muted light
    (r'color:#57606a',  'color:#a0aab4'),
    (r'color:#1f2328',  'color:#e6e6e6'),
    (r'color:#2a5faa',  'color:#4da3ff'),
    (r'color:#5b34b8',  'color:#a78bfa'),
    (r'color:#966a00',  'color:#f59e0b'),
    (r'color:#1a7f37',  'color:#4ade80'),
    (r'color:#1a7f37',  'color:#4ade80'),
    # Coloured table header backgrounds (data-type columns)
    (r'background:#e9f0ff;color:#2a5faa', 'background:#1a2744;color:#4da3ff'),
    (r'background:#fce8ff;color:#5b34b8', 'background:#2a1f3d;color:#a78bfa'),
    (r'background:#f1f1f1;color:#57606a', 'background:#1e2535;color:#a0aab4'),
    (r'background:#fff3cd;color:#966a00', 'background:#2d2200;color:#f59e0b'),
    (r'background:#e6f4ea;color:#1a7f37', 'background:#1a2d1e;color:#4ade80'),
    # Data-type legend swatches (the small coloured squares)
    (r'background:#e9f0ff;border:1px solid #3b82d4', 'background:#1a2744;border:1px solid #4da3ff'),
    (r'background:#e6f4ea;border:1px solid #1a7f37', 'background:#1a2d1e;border:1px solid #4ade80'),
    (r'background:#fff3cd;border:1px solid #d4a017', 'background:#2d2200;border:1px solid #f59e0b'),
    (r'background:#fce8ff;border:1px solid #7c5cd8', 'background:#2a1f3d;border:1px solid #a78bfa'),
    (r'background:#f1f1f1;border:1px solid #aaa',    'background:#1e2535;border:1px solid #555'),
    # iframe background
    (r'background:#fff(?=[";\s])',  'background:#1a1d24'),
    # ##1a1d24 typo from previous run
    (r'background:##1a1d24', 'background:#1a1d24'),
]

for pattern, replacement in COLOUR_MAP:
    html = re.sub(pattern, replacement, html)

# ─────────────────────────────────────────────────────────────
# STEP 4 · Inject right panel before closing .shell </div>
# ─────────────────────────────────────────────────────────────
RIGHT_PANEL = """
<!-- ── RIGHT PANEL ── -->
<aside class="rpanel">

  <!-- Avatar + name -->
  <div class="rp-header">
    <div class="rp-avatar">HK</div>
    <div class="rp-name">Hana Fathima Khaleel</div>
    <div class="rp-college">St. Aloysius</div>
  </div>

  <!-- Student details -->
  <div class="rp-section">
    <div class="rp-section-title">Student details</div>
    <div class="rp-row"><span class="rp-label">Roll</span><span class="rp-val">26250138</span></div>
    <div class="rp-row"><span class="rp-label">Branch</span><span class="rp-val">MCA</span></div>
    <div class="rp-row"><span class="rp-label">Year</span><span class="rp-val">1st year</span></div>
    <div class="rp-row"><span class="rp-label">Date</span><span class="rp-val">19/12/2026</span></div>
  </div>

  <hr class="rp-divider">

  <!-- Project -->
  <div class="rp-section">
    <div class="rp-section-title">Project</div>
    <div class="rp-row"><span class="rp-label">Title</span><span class="rp-val">Titanic: who survived?</span></div>
    <div class="rp-row"><span class="rp-label">About</span><span class="rp-val">Sex, class &amp; age vs survival</span></div>
    <div class="rp-row"><span class="rp-label">Source</span><span class="rp-val">Kaggle</span></div>
    <div class="rp-row"><span class="rp-label">Link</span><span class="rp-val"><a href="https://www.kaggle.com/competitions/titanic/data" target="_blank">kaggle.com/titanic</a></span></div>
  </div>

  <hr class="rp-divider">

  <!-- Key numbers -->
  <div class="rp-section">
    <div class="rp-section-title">Key numbers</div>
    <div class="rp-row rp-kn"><span class="rp-label">Passengers</span><span class="rp-val">891</span></div>
    <div class="rp-row rp-kn"><span class="rp-label">Survival rate</span><span class="rp-val">38.4%</span></div>
    <div class="rp-row rp-kn"><span class="rp-label">Median age</span><span class="rp-val">28.0</span></div>
    <div class="rp-row rp-kn"><span class="rp-label">Women</span><span class="rp-val">314</span></div>
    <div class="rp-row rp-kn"><span class="rp-label">1st class</span><span class="rp-val">216</span></div>
  </div>

</aside>
"""

# Insertion point may be </main>\n</div> or </main>\n\n</div> — handle both
_before = html
html = re.sub(
    r'(</main>\s*</div>)',
    "</main>\n" + RIGHT_PANEL.strip() + "\n</div>",
    html,
    count=1,
)
if html == _before:
    raise RuntimeError("Could not find insertion point for right panel")

# ─────────────────────────────────────────────────────────────
# STEP 5 · Append new section-8 charts (idempotent — strip first)
# ─────────────────────────────────────────────────────────────
# Strip previously-injected block so reruns don't duplicate it
html = re.sub(
    r'\n\s*<!-- ── NEW S8 CHARTS ──.*?<!-- ── END NEW S8 CHARTS ── -->',
    '',
    html,
    flags=re.DOTALL,
)

NEW_S8 = """
  <!-- ── NEW S8 CHARTS ── -->

  <!-- Chart A: Age histogram overlaid by Survived -->
  <div class="chart-grid single" style="margin-top:20px">
    <div class="chart-wrap">
      <img src="output/charts/viz_s8_age_hist.png"
           alt="Age histogram split by survival">
      <p><strong>Children and women boosted survivor ages</strong> — but most
      who died were also adults, the dominant group aboard. Survivors (blue)
      skew slightly younger; the overlap is substantial across all ages.</p>
    </div>
  </div>

  <!-- Chart B: Small multiples — sex × class -->
  <div class="chart-grid single" style="margin-top:20px">
    <div class="chart-wrap">
      <img src="output/charts/viz_s8_sex_class.png"
           alt="Survival rate by sex in each passenger class">
      <p><strong>Women out-survived men in every class</strong> — the gap is
      74 pp in 1st class (97 % vs 37 %) and still 55 pp in 3rd class
      (50 % vs 15 %). Being female mattered regardless of wealth.</p>
    </div>
  </div>

  <!-- Chart C: Sorted bars — age band survival rate -->
  <div class="chart-grid single" style="margin-top:20px">
    <div class="chart-wrap">
      <img src="output/charts/viz_s8_ageband_sorted.png"
           alt="Survival rate by age band, sorted, highest bar highlighted">
      <p><strong>Children are the only age group above 50%</strong> — confirming
      "women and children first" in practice. Seniors survived least (23 %).
      Bars are sorted descending; the highest bar is highlighted in blue.</p>
    </div>
  </div>

  <!-- ── END NEW S8 CHARTS ── -->"""

# Insert before the closing </section> of section 8
html = html.replace(
    "\n  </section>\n\n  <!-- ════ 9",
    NEW_S8 + "\n  </section>\n\n  <!-- ════ 9",
    1,
)

# ─────────────────────────────────────────────────────────────
# STEP 6 · Inject KPI section (s9) + renumber old s9 → s10
# ─────────────────────────────────────────────────────────────
import pandas as _pd

_df       = _pd.read_csv("train.csv")
_n        = len(_df)
_surv     = _df["Survived"].mean()
_w_surv   = _df[_df.Sex == "female"]["Survived"].mean()
_m_surv   = _df[_df.Sex == "male"]["Survived"].mean()
_c1_surv  = _df[_df.Pclass == 1]["Survived"].mean()
_c3_surv  = _df[_df.Pclass == 3]["Survived"].mean()
_med_age  = _df["Age"].median()
_avg_fare = _df["Fare"].mean()

def _card(label, value, colour, sub=""):
    sub_html = f'<div class="kc-sub">{sub}</div>' if sub else ""
    return (
        f'      <div class="kpi-card {colour}">\n'
        f'        <div class="kc-label">{label}</div>\n'
        f'        <div class="kc-val">{value}</div>\n'
        f'        {sub_html}\n'
        f'      </div>'
    )

KPI_SECTION = f"""
  <!-- ════ 9 · KEY PERFORMANCE INDICATORS ════ -->
  <section id="s9">
    <h2 class="sec">9 · Key Performance Indicators</h2>
    <div class="kpi-grid">
{_card("Passengers analysed", f"{_n:,}", "neutral", "training set rows")}
{_card("Overall survival rate", f"{_surv:.1%}", "bad", f"{round(_surv*_n):.0f} of {_n:,} survived")}
{_card("Women survival rate", f"{_w_surv:.1%}", "good", "women aboard: 314")}
{_card("Men survival rate", f"{_m_surv:.1%}", "bad", "men aboard: 577")}
{_card("1st class survival", f"{_c1_surv:.1%}", "good", "216 passengers")}
{_card("3rd class survival", f"{_c3_surv:.1%}", "bad", "491 passengers")}
{_card("Median age", f"{_med_age:.0f} yrs", "neutral", "age data: 714 rows")}
{_card("Average fare", f"£{_avg_fare:.2f}", "neutral", "highly right-skewed")}
    </div>
  </section>

"""

# Strip any previously-injected KPI section (idempotent)
html = re.sub(
    r'  <!-- ════ 9 · KEY PERFORMANCE.*?</section>\n\n',
    '',
    html,
    flags=re.DOTALL,
)

# Renumber old section 9 (Insights) → 10 in both HTML and nav.
# Do this BEFORE injecting the new s9, so the markers are unambiguous.
html = html.replace('<!-- ════ 9 · INSIGHTS ════ -->', '<!-- ════ 10 · INSIGHTS ════ -->')
html = html.replace('<section id="s9">\n    <h2 class="sec">9 · Insights', '<section id="s10">\n    <h2 class="sec">10 · Insights')
html = html.replace('<li><a href="#s9">9 · Insights</a></li>', '<li><a href="#s9">9 · KPIs</a></li>\n    <li><a href="#s10">10 · Insights</a></li>')

# Insert new KPI section before the (now-renumbered) Insights section
html = html.replace(
    '  <!-- ════ 10 · INSIGHTS ════ -->',
    KPI_SECTION + '  <!-- ════ 10 · INSIGHTS ════ -->',
    1,
)

# ─────────────────────────────────────────────────────────────
# STEP 7 · Write output
# ─────────────────────────────────────────────────────────────
SRC.write_text(html, encoding="utf-8")
print("✅  report.html updated — dark theme + right panel + s8 charts + KPI section.")
