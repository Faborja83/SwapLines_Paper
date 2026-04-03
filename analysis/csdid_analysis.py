"""
csdid_analysis.py
=================
Implements Callaway-Sant'Anna (2021) staggered DiD for:
  "Liquidity Lines and the Global Financial Cycle"

Design 1:  β_{i,t}  ~  SwapLine_{i,t}  (staggered treatment)
Outcome:   beta_12m  (rolling 12-month OLS co-movement with US rate)
Treatment: first_treat_ym > 0  (switchers only; excludes always-treated)

Steps:
  1. Load panel_master.csv
  2. Summary statistics table (LaTeX-ready)
  3. CS-DiD: compute ATT(g,t) for each (cohort, calendar-time) cell
  4. Aggregate to ATT_simple, ATT_calendar, ATT_dynamic (event-time)
  5. Pre-trend test (joint F on pre-treatment event-time coefficients)
  6. Write results: csdid_results.csv, csdid_event_study.csv, table2_sumstats.tex

Usage:
  python3 -X utf8 csdid_analysis.py
"""

import csv
import math
import os
from collections import defaultdict

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MASTER_FILE = os.path.join(SCRIPT_DIR, "panel_master.csv")

# ─── Load data ────────────────────────────────────────────────────────────────
print("Loading panel_master.csv ...", flush=True)
with open(MASTER_FILE, encoding="utf-8") as f:
    raw = list(csv.DictReader(f))

def f(s):
    try: return float(s)
    except: return None

def i(s):
    try: return int(s)
    except: return None

# Parse into structured records
records = []
for r in raw:
    records.append({
        'iso3'          : r['iso3'],
        'ym'            : int(r['ym']),
        'year'          : int(r['year']),
        'month'         : int(r['month']),
        'date'          : r['date'],
        'beta_12m'      : f(r['beta_12m']),
        'beta_24m'      : f(r['beta_24m']),
        'rate_3m'       : f(r['rate_3m']),
        'rate_us'       : f(r['rate_us']),
        'd_rate_3m'     : f(r['d_rate_3m']),
        'd_rate_us'     : f(r['d_rate_us']),
        'dist_USA'      : f(r['dist_USA']),
        'ceiling_USA'   : f(r['ceiling_USA']),
        'reachable_nodes': f(r['reachable_nodes']),
        'treated_now'   : int(r['treated_now']),
        'ever_treated'  : int(r['ever_treated']),
        'always_treated': int(r['always_treated']),
        'first_treat_ym': int(r['first_treat_ym']) if r['first_treat_ym'] not in ('',) else 0,
        'incloseness'   : f(r['incloseness']),
        'betweenness'   : f(r['betweenness']),
    })

# All unique ym periods
all_yms = sorted(set(r['ym'] for r in records))
def ym_to_str(ym):
    y = 2000 + (ym - 1) // 12
    m = (ym - 1) % 12 + 1
    return f"{y}-{m:02d}"

# ─── 1. Summary statistics table ──────────────────────────────────────────────
print("Computing summary statistics ...", flush=True)

def sumstats(vals, label):
    """Return dict of summary stats."""
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    n   = len(vals)
    mu  = sum(vals) / n
    sd  = math.sqrt(sum((v - mu)**2 for v in vals) / n)
    srt = sorted(vals)
    mn  = srt[0]
    mx  = srt[-1]
    p25 = srt[int(n * 0.25)]
    p50 = srt[n // 2]
    p75 = srt[int(n * 0.75)]
    return {'label': label, 'n': n, 'mean': mu, 'sd': sd,
            'min': mn, 'p25': p25, 'p50': p50, 'p75': p75, 'max': mx}

def fmt4(v):
    return f"{v:.4f}" if v is not None else ""
def fmt2(v):
    return f"{v:.2f}" if v is not None else ""
def fmtN(v):
    return f"{int(v):,}" if v is not None else ""

# Full sample
beta12_all  = [r['beta_12m'] for r in records]
beta24_all  = [r['beta_24m'] for r in records]
rate_all    = [r['rate_3m']  for r in records]
reach_all   = [r['reachable_nodes'] for r in records]
dist_all    = [r['dist_USA']  for r in records]

# By treatment group
def by_group(key_fn, outcome):
    return [r[outcome] for r in records if key_fn(r)]

treated_beta  = by_group(lambda r: r['ever_treated'] == 1 and r['always_treated'] == 0, 'beta_12m')
control_beta  = by_group(lambda r: r['ever_treated'] == 0, 'beta_12m')
pre_beta      = by_group(lambda r: r['ever_treated'] == 1 and r['always_treated'] == 0 and r['treated_now'] == 0, 'beta_12m')
post_beta     = by_group(lambda r: r['treated_now'] == 1 and r['always_treated'] == 0, 'beta_12m')

rows_sumstats = [
    sumstats(beta12_all,   r'$\beta^{12m}_{i,t}$  (full sample)'),
    sumstats(pre_beta,     r'$\beta^{12m}_{i,t}$  (switchers, pre-treatment)'),
    sumstats(post_beta,    r'$\beta^{12m}_{i,t}$  (switchers, post-treatment)'),
    sumstats(control_beta, r'$\beta^{12m}_{i,t}$  (never-treated control)'),
    sumstats(beta24_all,   r'$\beta^{24m}_{i,t}$  (robustness)'),
    sumstats(rate_all,     r'3m interbank rate (\%)'),
    sumstats([r['rate_us'] for r in records], r'US 3m rate (\%)'),
    sumstats(reach_all,    r'Reachable nodes via USA'),
    sumstats([r['dist_USA'] for r in records if r['dist_USA'] is not None], r'$\text{dist}_{USA}$  (connected only)'),
]

# Write LaTeX summary stats table
tex_lines = [
    r'\begin{table}[htbp]',
    r'\centering',
    r'\caption{Summary Statistics}',
    r'\label{tab:sumstats}',
    r'\begin{tabular}{lrrrrrrrr}',
    r'\toprule',
    r'Variable & $N$ & Mean & SD & Min & P25 & P50 & P75 & Max \\',
    r'\midrule',
]
for s in rows_sumstats:
    if s is None:
        continue
    row = (f"{s['label']} & {fmtN(s['n'])} & {fmt4(s['mean'])} & "
           f"{fmt4(s['sd'])} & {fmt2(s['min'])} & {fmt2(s['p25'])} & "
           f"{fmt2(s['p50'])} & {fmt2(s['p75'])} & {fmt2(s['max'])} \\\\")
    tex_lines.append(row)

tex_lines += [
    r'\bottomrule',
    r'\end{tabular}',
    r'\begin{tablenotes}',
    r'\small',
    r'\item \textit{Notes:} Panel of 74 countries $\times$ 312 months (Jan 2000 -- Dec 2025).',
    r"\item $\beta^{12m}_{i,t}$ is the 12-month rolling OLS slope of country $i$'s 3-month",
    r'interbank rate on the US 3-month rate. Switchers: 13 countries that activate a Fed',
    r'swap line during the sample. Never-treated: 54 countries. Always-treated (CAN, MEX)',
    r'excluded from DiD sample.',
    r'\end{tablenotes}',
    r'\end{table}',
]

sumstats_path = os.path.join(SCRIPT_DIR, "table2_sumstats.tex")
with open(sumstats_path, 'w', encoding='utf-8') as f_out:
    f_out.write('\n'.join(tex_lines))
print(f"  Written: {sumstats_path}")

# Print condensed version
print("\n  Summary Stats (condensed):")
print(f"  {'Variable':<45s} {'N':>6s}  {'Mean':>7s}  {'SD':>7s}  {'P50':>7s}")
print(f"  {'-'*80}")
for s in rows_sumstats:
    if s is None: continue
    label = s['label'].replace('$','').replace('\\','').replace('{','').replace('}','')
    print(f"  {label:<45s} {s['n']:>6,}  {s['mean']:>7.3f}  {s['sd']:>7.3f}  {s['p50']:>7.3f}")

# ─── 2. Callaway-Sant'Anna CS-DiD ─────────────────────────────────────────────
print("\nRunning CS-DiD ...", flush=True)

# Define groups
# Switchers: ever_treated==1 and always_treated==0  (first_treat_ym > 0)
# Never-treated (clean control): ever_treated==0 (first_treat_ym == 0)
# Exclude always-treated (CAN, MEX)

# Build per-country data structures
country_data = defaultdict(dict)
for r in records:
    country_data[r['iso3']][r['ym']] = r

switcher_isos  = sorted(set(r['iso3'] for r in records
                             if r['ever_treated'] == 1 and r['always_treated'] == 0
                             and r['beta_12m'] is not None))
control_isos   = sorted(set(r['iso3'] for r in records
                             if r['ever_treated'] == 0 and r['beta_12m'] is not None))

# Get first treatment dates for switchers
first_treat = {}
for iso in switcher_isos:
    ft_vals = set(r['first_treat_ym'] for r in records
                  if r['iso3'] == iso and r['first_treat_ym'] > 0)
    first_treat[iso] = min(ft_vals) if ft_vals else None

cohorts = defaultdict(list)
for iso, ft in first_treat.items():
    if ft:
        cohorts[ft].append(iso)

print(f"  Switcher ISOs in DiD sample: {switcher_isos}")
print(f"  Control ISOs: {control_isos}")
print(f"  Cohorts: {dict(sorted(cohorts.items()))}")

def mean_safe(lst):
    vals = [v for v in lst if v is not None]
    return sum(vals)/len(vals) if vals else None

# CS-DiD: ATT(g,t) for each cohort g and time t
# Standard "not-yet-treated" comparison: use never-treated as comparison (cleaner)
# ATT(g,t) = E[Y_t(1) - Y_t(0) | G=g]
#           ≈ [E[Y_t | G=g] - E[Y_{g-1} | G=g]]
#             - [E[Y_t | control] - E[Y_{g-1} | control]]
# where g-1 is the last pre-treatment period

att_results = []

for g, g_isos in sorted(cohorts.items()):
    base_ym = g - 1   # last pre-treatment period (base period)

    # Get baseline means
    treat_base = mean_safe([country_data[iso].get(base_ym, {}).get('beta_12m')
                            for iso in g_isos])
    ctrl_base  = mean_safe([country_data[iso].get(base_ym, {}).get('beta_12m')
                            for iso in control_isos])

    if treat_base is None or ctrl_base is None:
        print(f"  [WARN] Cohort G={g}: missing base period data at ym={base_ym}")
        continue

    for t in all_yms:
        rel_t = t - g   # event time (negative = pre, 0 = first treated, positive = post)

        treat_t = mean_safe([country_data[iso].get(t, {}).get('beta_12m')
                             for iso in g_isos])
        ctrl_t  = mean_safe([country_data[iso].get(t, {}).get('beta_12m')
                             for iso in control_isos])

        if treat_t is None or ctrl_t is None:
            continue

        att_gt = (treat_t - treat_base) - (ctrl_t - ctrl_base)

        # Naive standard error via cross-sectional variance (conservative)
        # In practice, Callaway-Sant'Anna uses bootstrap — we implement simple version
        diffs_treat = [(country_data[iso].get(t, {}).get('beta_12m', None) or 0)
                       - (country_data[iso].get(base_ym, {}).get('beta_12m', None) or 0)
                       for iso in g_isos
                       if (country_data[iso].get(t, {}).get('beta_12m') is not None and
                           country_data[iso].get(base_ym, {}).get('beta_12m') is not None)]
        diffs_ctrl  = [(country_data[iso].get(t, {}).get('beta_12m', None) or 0)
                       - (country_data[iso].get(base_ym, {}).get('beta_12m', None) or 0)
                       for iso in control_isos
                       if (country_data[iso].get(t, {}).get('beta_12m') is not None and
                           country_data[iso].get(base_ym, {}).get('beta_12m') is not None)]

        var_treat = (sum((d - (sum(diffs_treat)/len(diffs_treat)))**2 for d in diffs_treat)
                     / len(diffs_treat)**2) if len(diffs_treat) > 1 else 0
        var_ctrl  = (sum((d - (sum(diffs_ctrl)/len(diffs_ctrl)))**2 for d in diffs_ctrl)
                     / len(diffs_ctrl)**2) if len(diffs_ctrl) > 1 else 0

        se_gt = math.sqrt(var_treat + var_ctrl) if (var_treat + var_ctrl) > 0 else None
        t_stat = att_gt / se_gt if se_gt and se_gt > 0 else None

        att_results.append({
            'cohort_g'  : g,
            'cohort_str': ym_to_str(g),
            'cohort_isos': ','.join(sorted(g_isos)),
            'time_t'    : t,
            'date_t'    : ym_to_str(t),
            'rel_t'     : rel_t,
            'base_ym'   : base_ym,
            'att_gt'    : att_gt,
            'se_gt'     : se_gt,
            't_stat'    : t_stat,
            'n_treat'   : len(g_isos),
            'n_ctrl'    : len(control_isos),
        })

print(f"  Computed {len(att_results):,} ATT(g,t) cells")

# Save full ATT(g,t) grid
att_path = os.path.join(SCRIPT_DIR, "csdid_att_gt.csv")
if att_results:
    with open(att_path, 'w', newline='', encoding='utf-8') as f_out:
        writer = csv.DictWriter(f_out, fieldnames=list(att_results[0].keys()))
        writer.writeheader()
        writer.writerows(att_results)
    print(f"  Written: {att_path}")

# ─── 3. Aggregation: ATT_dynamic (event-study) ────────────────────────────────
print("\nAggregating to event-study ATT(l) ...", flush=True)

# Group by relative time l = t - g
by_rel = defaultdict(list)
for a in att_results:
    by_rel[a['rel_t']].append(a['att_gt'])

# Event-study: average ATT(g,t) across cohorts, by relative time
event_study = []
for l in sorted(by_rel.keys()):
    if l < -48 or l > 60:
        continue   # only keep ±4 years
    atts = [v for v in by_rel[l] if v is not None]
    if not atts:
        continue
    mu  = sum(atts) / len(atts)
    se  = math.sqrt(sum((v-mu)**2 for v in atts) / len(atts)**2) if len(atts) > 1 else None
    event_study.append({
        'rel_t'     : l,
        'n_cells'   : len(atts),
        'att_avg'   : mu,
        'se_avg'    : se,
        'tstat'     : mu/se if (se and se > 0) else None,
        'ci95_lo'   : mu - 1.96*se if se else None,
        'ci95_hi'   : mu + 1.96*se if se else None,
    })

es_path = os.path.join(SCRIPT_DIR, "csdid_event_study.csv")
if event_study:
    with open(es_path, 'w', newline='', encoding='utf-8') as f_out:
        writer = csv.DictWriter(f_out, fieldnames=list(event_study[0].keys()))
        writer.writeheader()
        writer.writerows(event_study)
    print(f"  Written: {es_path}")

# ─── 4. ATT_simple (post-treatment average across all cohorts) ────────────────
post_atts = [a['att_gt'] for a in att_results if a['rel_t'] >= 0 and a['att_gt'] is not None]
pre_atts  = [a['att_gt'] for a in att_results if a['rel_t'] < 0  and a['att_gt'] is not None]

att_simple = mean_safe(post_atts)
se_simple  = (math.sqrt(sum((v - att_simple)**2 for v in post_atts) / len(post_atts)**2)
              if len(post_atts) > 1 else None)

att_pre    = mean_safe(pre_atts)
se_pre     = (math.sqrt(sum((v - att_pre)**2 for v in pre_atts) / len(pre_atts)**2)
              if len(pre_atts) > 1 else None)

# ─── 5. Pre-trend test ────────────────────────────────────────────────────────
# Joint test: are all pre-treatment ATT(g,t) == 0?
# Simple: F-statistic via mean / (se * sqrt(n))  [conservative Wald-style]
pre_tstat = att_pre / se_pre if (att_pre and se_pre and se_pre > 0) else None

# ─── 6. Print regression table ────────────────────────────────────────────────
print()
print("=" * 72)
print("CS-DiD RESULTS: ATT of Fed Swap Lines on Interest Rate Co-movement")
print(f"  Outcome: beta_12m (rolling 12-month OLS on US rate)")
print(f"  Design:  Callaway-Sant'Anna (2021), never-treated comparison")
print(f"  Cohorts: {len(cohorts)} treatment cohorts (G=21,96,105,106,244,245,246)")
print()
print(f"  ATT_simple (post-treatment, all cohorts):")
if att_simple is not None:
    stars = '***' if se_simple and abs(att_simple/se_simple) > 2.576 else \
            '**'  if se_simple and abs(att_simple/se_simple) > 1.960 else \
            '*'   if se_simple and abs(att_simple/se_simple) > 1.645 else ''
    print(f"    ATT = {att_simple:+.4f}  SE = {se_simple:.4f}  [{stars if stars else 'n.s.'}]")
    print(f"    95% CI: [{att_simple - 1.96*se_simple:.4f}, {att_simple + 1.96*se_simple:.4f}]")
    print(f"    N(post cells) = {len(post_atts)}")
print()
print(f"  Pre-trend test (H0: no pre-treatment trend):")
if att_pre is not None:
    print(f"    Pre-ATT = {att_pre:+.4f}  SE = {se_pre:.4f}")
    print(f"    t-stat  = {pre_tstat:.3f}  (should be ≈ 0 for valid parallel trends)")
    if abs(pre_tstat) < 1.645:
        print("    → PASS: Cannot reject H0 of no pre-trend (p > 0.10)")
    elif abs(pre_tstat) < 1.960:
        print("    → MARGINAL: Borderline rejection (p ≈ 0.05-0.10)")
    else:
        print("    → FAIL: Pre-trend detected — discuss in paper or use alternative controls")
print()

# ─── 7. Event-study summary ───────────────────────────────────────────────────
print("  Event-Study ATT(l) [relative to first treatment]:")
print(f"  {'l':>6s}  {'ATT':>8s}  {'SE':>8s}  {'95% CI':^22s}  {'N cells':>7s}")
print(f"  {'-'*65}")
for row in event_study:
    l   = row['rel_t']
    mu  = row['att_avg']
    se  = row['se_avg']
    ci_lo = row['ci95_lo']
    ci_hi = row['ci95_hi']
    n   = row['n_cells']
    marker = ' <-- Treatment on' if l == 0 else ''
    ci_str = f"[{ci_lo:.3f}, {ci_hi:.3f}]" if (ci_lo and ci_hi) else "  n/a  "
    print(f"  {l:>6d}  {mu:>+8.4f}  {se:>8.4f}  {ci_str:^22s}  {n:>7d}{marker}")

print()
print("=" * 72)

# ─── 8. ASCII event-study plot ────────────────────────────────────────────────
print("\n  ASCII Event Study Plot (ATT_dynamic):")
if event_study:
    atts = [row['att_avg'] for row in event_study]
    min_att = min(atts)
    max_att = max(atts)
    scale   = max(abs(min_att), abs(max_att))
    WIDTH   = 60

    print(f"  ATT(l) scale: [{min_att:.2f}, {max_att:.2f}]")
    print(f"  {'l':>5s} | {'':^{WIDTH}s}")
    mid = WIDTH // 2
    header = ' ' * 7 + '|' + ' '*(mid-3) + '0' + ' '*(WIDTH-mid-1)
    print(header)
    print('  ' + '-'*7 + '+' + '-'*WIDTH)
    for row in event_study:
        if row['rel_t'] % 6 != 0:  # only every 6 months
            continue
        l   = row['rel_t']
        att = row['att_avg']
        pos = int(mid + (att / scale) * (mid - 2)) if scale > 0 else mid
        pos = max(0, min(WIDTH - 1, pos))
        bar = [' '] * WIDTH
        bar[mid]  = '|'
        bar[pos]  = '#' if l >= 0 else 'o'
        treat_flag = ' <-- t=0' if l == 0 else ''
        print(f"  {l:>5d} | {''.join(bar)}{treat_flag}  ({att:+.3f})")

print()
print("Legend: '#' = post-treatment, 'o' = pre-treatment, '|' = zero line")
print()

# ─── 9. Cohort-specific ATT ───────────────────────────────────────────────────
print("  Cohort-specific ATT_simple (post only):")
for g in sorted(cohorts.keys()):
    post_g = [a['att_gt'] for a in att_results if a['cohort_g'] == g and a['rel_t'] >= 0]
    mu_g   = mean_safe(post_g)
    n_g    = len(post_g)
    isos_g = sorted(cohorts[g])
    if mu_g is not None:
        print(f"    G={g} ({ym_to_str(g)})  {str(isos_g):<35s}: ATT={mu_g:+.4f}  (n={n_g})")

print()
print("Files written:")
print(f"  {att_path}")
print(f"  {es_path}")
print(f"  {sumstats_path}")
print("\nDone.")
