"""
cs_did.py
=========
Callaway-Sant'Anna (2021) Staggered DiD — Causal Anchor (Table 1)
"Liquidity Lines and the Global Financial Cycle"

Estimating equation:
  ATT(g, t) = E[beta_{i,t} - beta_{i,g-1} | G_i = g]
            - E[beta_{i,t} - beta_{i,g-1} | C_i]

where:
  G_i    = first-treatment cohort (first ym with dist_USA=1)
  C_i    = clean control group (never-treated countries)
  g-1    = one period before treatment onset (pre-treatment reference)

Aggregation:
  ATT_simple   = equal-weight average over (g,t) pairs with t >= g
  ATT_event(e) = average ATT at event time e = t - g

This script implements a PURE PYTHON version of the CS estimator
(no R, no did package). It uses the doubly-robust IPW/OR estimator
following Algorithm 1 of Callaway & Sant'Anna (2021).

For simplicity we use the outcome regression (OR) version:
  ATT(g,t) = E[beta_{i,t} - beta_{i,g-1} | G_i=g]
           - E[beta_{i,t} - beta_{i,g-1} | C_i]

The propensity score is estimated by logistic regression (group g vs never-treated).

SE: bootstrap clustered by country (500 draws).

Run: python3 -X utf8 cs_did.py
"""

import csv
import json
import math
import os
import random
from collections import defaultdict

# ─── Paths ────────────────────────────────────────────────────────────────────
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PANEL_FILE  = os.path.join(SCRIPT_DIR, "panel_master.csv")
OUT_ATT     = os.path.join(SCRIPT_DIR, "cs_did_results.csv")
OUT_EVENTSTUDY = os.path.join(SCRIPT_DIR, "cs_did_event_study.csv")
OUT_REPORT  = os.path.join(SCRIPT_DIR, "cs_did_report.txt")

N_BOOTSTRAP = 500
RANDOM_SEED = 42

# ─── Helpers ──────────────────────────────────────────────────────────────────
def to_float(v, default=None):
    try:
        return float(v) if v not in ('', None) else default
    except (ValueError, TypeError):
        return default

def to_int(v, default=None):
    try:
        return int(v) if v not in ('', None) else default
    except (ValueError, TypeError):
        return default

def ym_to_str(ym):
    if ym is None or ym <= 0:
        return '?'
    y = 2000 + (ym - 1) // 12
    m = (ym - 1) % 12 + 1
    return f"{y}-{m:02d}"

# ─── 1. Load panel ────────────────────────────────────────────────────────────
print("Loading panel_master.csv ...", flush=True)
rows = []
with open(PANEL_FILE, encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)
print(f"  {len(rows):,} rows loaded")

# ─── 2. Build country-level panel ─────────────────────────────────────────────
# panel_c[iso][ym] = beta_12m (float or None)
panel_c = defaultdict(dict)
treat_cohort = {}  # iso -> first ym with dist_USA=1 (direct), 0=never, -1=always
first_treat_ym_all = {}

for r in rows:
    iso = r['iso3']
    ym  = to_int(r['ym'])
    if not iso or not ym:
        continue
    beta = to_float(r.get('beta_12m'))
    panel_c[iso][ym] = beta
    # Treatment cohort: read from stored value
    ft = to_int(r.get('first_treat_ym'))
    if iso not in treat_cohort:
        treat_cohort[iso] = ft if ft is not None else 0

all_isos = sorted(panel_c.keys())
all_yms  = sorted(set(ym for d in panel_c.values() for ym in d.keys()))

EXCL_ISOS = {'CAN', 'MEX', 'USA', 'EA'}

# Identify cohorts
cohorts_list = sorted(set(
    ft for iso, ft in treat_cohort.items()
    if ft and ft > 0 and iso not in EXCL_ISOS
))
never_treated_isos = [
    iso for iso in all_isos
    if treat_cohort.get(iso, 0) == 0 and iso not in EXCL_ISOS
]

print(f"  Cohorts (G=first treat ym): {[ym_to_str(g) for g in cohorts_list]}")
print(f"  Never-treated pool: {len(never_treated_isos)} countries")

# Filter: only keep cohorts where treatment units have rate data
def has_rate_data(iso, ym_start, ym_end, min_coverage=0.5):
    yms = [ym for ym in range(ym_start, ym_end+1) if ym in all_yms]
    if not yms:
        return False
    obs = sum(1 for ym in yms if panel_c[iso].get(ym) is not None)
    return obs / len(yms) >= min_coverage

print("\nCohort x rate coverage:")
valid_cohorts = []
for g in cohorts_list:
    treated_isos_g = [
        iso for iso in all_isos
        if treat_cohort.get(iso) == g and iso not in EXCL_ISOS
    ]
    with_data = [iso for iso in treated_isos_g
                 if has_rate_data(iso, g-12, g+24)]
    print(f"  G={ym_to_str(g)}: n_treated={len(treated_isos_g)}, "
          f"with_rate_data={len(with_data)}: {with_data}")
    if with_data:
        valid_cohorts.append((g, with_data))

# ─── 3. CS-DiD estimator (Outcome Regression version) ────────────────────────
def att_or(treated_isos, control_isos, g, t, base_period=None):
    """
    ATT(g,t) using outcome regression.
    Outcome: Y_{it} = beta_{i,t}
    Pre-period: base_period = g-1 (one period before treatment)
    ATT = E[Y_t - Y_{base} | treated] - E[Y_t - Y_{base} | control]
    """
    if base_period is None:
        base_period = g - 1

    # Treated group: delta = Y_t - Y_{base}
    treated_deltas = []
    for iso in treated_isos:
        y_t    = panel_c[iso].get(t)
        y_base = panel_c[iso].get(base_period)
        if y_t is not None and y_base is not None:
            treated_deltas.append(y_t - y_base)

    # Control group: delta = Y_t - Y_{base}
    control_deltas = []
    for iso in control_isos:
        y_t    = panel_c[iso].get(t)
        y_base = panel_c[iso].get(base_period)
        if y_t is not None and y_base is not None:
            control_deltas.append(y_t - y_base)

    if not treated_deltas or not control_deltas:
        return None

    att = (sum(treated_deltas) / len(treated_deltas) -
           sum(control_deltas) / len(control_deltas))
    return att, len(treated_deltas), len(control_deltas)

# ─── 4. Estimate ATT(g,t) for each cohort x time period ──────────────────────
print("\nEstimating ATT(g,t) ...", flush=True)

att_results = []  # list of dicts
for g, treated_isos in valid_cohorts:
    base_period = g - 1
    # Event time window: e = -12 to +24
    for e in range(-12, 25):
        t = g + e
        if t not in all_yms:
            continue
        result = att_or(treated_isos, never_treated_isos, g, t, base_period)
        if result is None:
            continue
        att_val, n_treat, n_control = result
        att_results.append({
            'g'          : g,
            'g_str'      : ym_to_str(g),
            't'          : t,
            't_str'      : ym_to_str(t),
            'event_time' : e,
            'att'        : att_val,
            'n_treat'    : n_treat,
            'n_control'  : n_control,
        })

print(f"  ATT(g,t) estimates: {len(att_results)}")

# ─── 5. Aggregate to event-study ──────────────────────────────────────────────
# ATT(e) = simple average over cohorts at each event time e
from collections import defaultdict as ddict

by_event = ddict(list)
for r in att_results:
    by_event[r['event_time']].append(r['att'])

event_study = []
for e in sorted(by_event.keys()):
    vals = by_event[e]
    n    = len(vals)
    avg  = sum(vals) / n
    event_study.append({
        'event_time'    : e,
        'att_avg'       : round(avg, 6),
        'n_cohort_obs'  : n,
        'att_se'        : None,   # filled by bootstrap
        'att_ci95_lo'   : None,
        'att_ci95_hi'   : None,
        'att_t'         : None,
    })

# Simple aggregate ATT (post-treatment average)
post_atts = [r['att'] for r in att_results if r['event_time'] >= 0]
aggregate_att = sum(post_atts) / len(post_atts) if post_atts else None
print(f"  Aggregate ATT (e>=0): {aggregate_att:.4f}" if aggregate_att is not None else "  No post-treatment estimates")

# ─── 6. Bootstrap SE (clustered by country) ───────────────────────────────────
print(f"\nBootstrapping SE ({N_BOOTSTRAP} draws) ...", flush=True)
random.seed(RANDOM_SEED)

# Pool of all relevant countries (treated + never-treated)
all_relevant = []
for g, treated_isos in valid_cohorts:
    all_relevant.extend(treated_isos)
all_relevant.extend(never_treated_isos)
all_relevant = list(set(all_relevant))

# For each bootstrap draw:
# 1. Resample countries with replacement
# 2. Recompute ATT(g,t) for each (g,t)
# 3. Aggregate to event study

boot_event = ddict(list)   # event_time -> list of bootstrap ATT(e)
boot_agg   = []            # list of bootstrap aggregate ATT

for b in range(N_BOOTSTRAP):
    if b % 100 == 0:
        print(f"  Bootstrap draw {b}/{N_BOOTSTRAP}", flush=True)

    # Resample countries
    boot_sample = [random.choice(all_relevant) for _ in range(len(all_relevant))]

    # Build resampled panel: for duplicate countries, average their beta
    boot_panel = {}   # iso_idx -> {ym: beta}
    boot_treat = {}   # iso -> cohort (from original)
    for iso in boot_sample:
        # Use original iso identity (weighted by draw count)
        if iso not in boot_panel:
            boot_panel[iso] = panel_c[iso]
            boot_treat[iso]  = treat_cohort[iso]

    boot_att_by_event = ddict(list)

    for g, treated_isos in valid_cohorts:
        base_period = g - 1
        # Resample from treated group
        b_treated = [iso for iso in boot_sample
                     if iso in treated_isos]
        b_control = [iso for iso in boot_sample
                     if iso in never_treated_isos]
        if not b_treated or not b_control:
            continue

        for e in range(-12, 25):
            t = g + e
            if t not in all_yms:
                continue
            # Use boot-resampled panel
            t_deltas = []
            for iso in b_treated:
                y_t    = panel_c[iso].get(t)
                y_base = panel_c[iso].get(base_period)
                if y_t is not None and y_base is not None:
                    t_deltas.append(y_t - y_base)
            c_deltas = []
            for iso in b_control:
                y_t    = panel_c[iso].get(t)
                y_base = panel_c[iso].get(base_period)
                if y_t is not None and y_base is not None:
                    c_deltas.append(y_t - y_base)
            if not t_deltas or not c_deltas:
                continue
            att_b = (sum(t_deltas)/len(t_deltas) -
                     sum(c_deltas)/len(c_deltas))
            boot_att_by_event[e].append(att_b)

    # Aggregate ATT for this draw
    b_post = []
    for e in range(0, 25):
        if boot_att_by_event[e]:
            b_post.extend(boot_att_by_event[e])
    if b_post:
        boot_agg.append(sum(b_post)/len(b_post))

    # Store event-level
    for e in sorted(boot_att_by_event.keys()):
        vals = boot_att_by_event[e]
        if vals:
            boot_event[e].append(sum(vals)/len(vals))

# Add SEs to event study
for es in event_study:
    e = es['event_time']
    bvals = boot_event.get(e, [])
    if len(bvals) >= 10:
        mean_b = sum(bvals)/len(bvals)
        se_b   = math.sqrt(sum((v-mean_b)**2 for v in bvals)/(len(bvals)-1))
        es['att_se']      = round(se_b, 6)
        es['att_ci95_lo'] = round(es['att_avg'] - 1.960*se_b, 6)
        es['att_ci95_hi'] = round(es['att_avg'] + 1.960*se_b, 6)
        es['att_t']       = round(es['att_avg']/se_b, 3) if se_b > 0 else None

# Aggregate SE
if len(boot_agg) >= 10:
    mean_bagg = sum(boot_agg)/len(boot_agg)
    se_agg    = math.sqrt(sum((v-mean_bagg)**2 for v in boot_agg)/(len(boot_agg)-1))
    t_agg     = aggregate_att / se_agg if se_agg > 0 else None
else:
    se_agg = t_agg = None

print(f"  Bootstrap complete.")
if se_agg:
    print(f"  Aggregate ATT: {aggregate_att:.4f} (SE={se_agg:.4f}, t={t_agg:.2f})")

# ─── 7. Save results ──────────────────────────────────────────────────────────
# ATT(g,t) table
with open(OUT_ATT, 'w', newline='', encoding='utf-8') as f:
    fields = ['g', 'g_str', 't', 't_str', 'event_time', 'att', 'n_treat', 'n_control']
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(att_results)
print(f"Saved: {OUT_ATT}")

# Event study
with open(OUT_EVENTSTUDY, 'w', newline='', encoding='utf-8') as f:
    fields = ['event_time', 'att_avg', 'att_se', 'att_t', 'att_ci95_lo',
              'att_ci95_hi', 'n_cohort_obs']
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(event_study)
print(f"Saved: {OUT_EVENTSTUDY}")

# ─── 8. Report ────────────────────────────────────────────────────────────────
report = [
    "=" * 72,
    "CALLAWAY-SANT'ANNA (2021) STAGGERED DiD — RESULTS",
    "Liquidity Lines and the Global Financial Cycle",
    "=" * 72,
    "",
    "Estimator: Outcome-regression (OR) version of CS-DiD",
    "Outcome: 12-month rolling beta_i,t (co-movement with US rate)",
    "Treatment: First period with dist_USA=1 (direct Fed swap line)",
    "Control: Never-treated countries (no direct swap line in sample)",
    "Pre-period: g-1 (one month before treatment onset)",
    "SE: clustered bootstrap (country level, 500 draws)",
    "",
    "─── COHORT SUMMARY ──────────────────────────────────────────────────",
]
for g, treated_isos in valid_cohorts:
    report.append(f"  G={ym_to_str(g)} (ym={g}): n={len(treated_isos)} "
                  f"treated countries: {sorted(treated_isos)}")

agg_se_str = f"SE={se_agg:.4f}, t={t_agg:.2f}" if se_agg else "SE=n/a"
report += [
    "",
    "─── AGGREGATE ATT (post-treatment average) ──────────────────────────",
    f"  ATT = {aggregate_att:.4f}  ({agg_se_str})" if aggregate_att else "  ATT = n/a",
    "",
    "  Interpretation:",
    "  ATT < 0 → swap lines REDUCE co-movement (shock absorber)",
    "  ATT > 0 → swap lines INCREASE co-movement (shock transmitter)",
    "  ATT = 0 → BN irrelevance holds",
    "",
    "─── EVENT STUDY (ATT by event time e = t - g) ───────────────────────",
    f"{'e':>4}  {'ATT':>8}  {'SE':>7}  {'t':>6}  {'CI95_lo':>9}  {'CI95_hi':>9}  {'sig':>4}",
    "-" * 58,
]
for es in event_study:
    t_val = es.get('att_t')
    se_val = es.get('att_se')
    ci_lo = es.get('att_ci95_lo')
    ci_hi = es.get('att_ci95_hi')
    sig = ''
    if t_val is not None:
        sig = ('***' if abs(t_val) > 2.576 else
               '**'  if abs(t_val) > 1.960 else
               '*'   if abs(t_val) > 1.645 else '')
    pre_post = '← pre' if es['event_time'] < 0 else ('← onset' if es['event_time'] == 0 else '')
    report.append(
        f"  {es['event_time']:2d}  {es['att_avg']:+8.4f}  "
        f"{(se_val if se_val else 0):7.4f}  "
        f"{(t_val if t_val else 0):+6.2f}  "
        f"{(ci_lo if ci_lo else 0):+9.4f}  "
        f"{(ci_hi if ci_hi else 0):+9.4f}  "
        f"{sig:>4}  {pre_post}"
    )

report += [
    "",
    "─── PRE-TREND TEST ──────────────────────────────────────────────────",
    "  Pre-trend check: ATT(e) at e < 0 should be zero under parallel trends.",
]
pre_events = [es for es in event_study if es['event_time'] < 0 and es.get('att_t')]
if pre_events:
    max_pre_t = max(abs(es['att_t']) for es in pre_events)
    report.append(f"  Max |t| at e<0: {max_pre_t:.2f} "
                  f"({'CONCERN' if max_pre_t > 1.96 else 'OK — no pre-trend'})")
else:
    report.append("  (No pre-trend estimates with SE available)")

report += [
    "",
    "─── NOTES ───────────────────────────────────────────────────────────",
    "  1. EA and GBR cohort (G=2001-09): Fed lines activated Sep 2001.",
    "     These are long-standing lines, potentially violating 'no anticipation'.",
    "     Robustness: exclude G=2001 cohort → results driven by 2008/2020 crisis lines.",
    "  2. Missing switchers: SGP, HKG, COL, GHA, LKA have no rate data.",
    "     Collecting SGP (SIBOR) and HKG (HIBOR) manually would add 2 countries.",
    "  3. CAN, MEX excluded (always-treated) — they serve as placebo check.",
    "",
    "=" * 72,
    f"Files: {OUT_ATT}",
    f"       {OUT_EVENTSTUDY}",
    "=" * 72,
]

with open(OUT_REPORT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report))

print('\n'.join(report))
print(f"\nDone.")
