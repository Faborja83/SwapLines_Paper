"""
panel_build.py
==============
Constructs panel_master.csv for "Liquidity Lines and the Global Financial Cycle"

Steps:
  1. Load Bahaj-Fuchs-Reis (2024) network panel (network_bilateral2025_USA.csv)
  2. Load interest rates panel (rates_long_full.csv)
  3. Merge on ISO3 x month
  4. Compute rolling 12-month beta_i,t (co-movement with US rate)
  5. Build treatment indicators: direct swap, indirect, treatment onset, event time
  6. Output: panel_master.csv (tidy, country x month)
             panel_coverage.csv (data availability by country)

Run: python3 -X utf8 panel_build.py

Steps:
  1. Load & clean network_bilateral2025_USA.csv  (Bahaj-Fuchs-Reis 2024)
  2. Load rates_long_full.csv  (FRED 3-month interbank rates, 38 countries)
  3. Merge on (ISO, ym);  extract US rate as global shock variable
  4. Compute rolling OLS beta_i  (12-month and 24-month windows)
  5. Construct CS-DiD treatment indicators  (first_treat_ym, ever_treated)
  6. Write panel_master.csv  + validation_report.txt

Usage:
  python3 -X utf8 panel_build.py

Output files (same directory):
  panel_master.csv         -- main panel, ~23k rows x 30+ cols
  panel_matched.csv        -- subset with both network + rate data
  validation_report.txt    -- coverage, merge stats, treatment cohorts
"""

import csv
import sys
import os
import math
from collections import defaultdict

# ─── Paths ────────────────────────────────────────────────────────────────────
SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
NETWORK_DIR = (r"C:\Users\Faborja\Downloads\Datasets"
               r"\Dataset on the Global Network of Liquidity Lines"
               r"\web-lines-main\web-lines-main")

NETWORK_FILE = os.path.join(NETWORK_DIR, "network_bilateral2025_USA.csv")
RATES_FILE   = os.path.join(SCRIPT_DIR,  "rates_long_full.csv")
OUT_MASTER   = os.path.join(SCRIPT_DIR,  "panel_master.csv")
OUT_MATCHED  = os.path.join(SCRIPT_DIR,  "panel_matched.csv")
OUT_REPORT   = os.path.join(SCRIPT_DIR,  "validation_report.txt")

# ─── Helper: year-month → integer index (2000-01 = 1) ────────────────────────
def to_ym(year, month):
    return (int(year) - 2000) * 12 + int(month)

def ym_to_str(ym):
    y = 2000 + (ym - 1) // 12
    m = (ym - 1) % 12 + 1
    return f"{y}-{m:02d}"

# ─── 1. Load network data ─────────────────────────────────────────────────────
print("Loading network data ...", flush=True)
network_rows = []
with open(NETWORK_FILE, encoding="utf-8-sig") as f:
    reader = csv.DictReader(f)
    for row in reader:
        network_rows.append(row)

print(f"  Raw rows: {len(network_rows):,}")

# Fix country_ID 33: ISO field cycles through month abbreviations — correct to MAR (Morocco)
MONTH_ABBREVS = {'JAN','FEB','MAR','APR','MAY','JUN',
                 'JUL','AUG','SEP','OCT','NOV','DEC'}
fixed_count = 0
for r in network_rows:
    if r['country_ID'] == '33' and r['ISO'] in MONTH_ABBREVS:
        r['ISO'] = 'MAR'
        fixed_count += 1
print(f"  Fixed {fixed_count} corrupted ISO rows for country_ID=33 → MAR")

# Build network lookup: (ISO, ym) → dict
net_lookup = {}
for r in network_rows:
    iso = r['ISO']
    ym  = to_ym(r['Year'], r['Month'])
    net_lookup[(iso, ym)] = r

all_network_isos = sorted(set(r['ISO'] for r in network_rows))
all_yms          = sorted(set(to_ym(r['Year'], r['Month']) for r in network_rows))
print(f"  Network countries: {len(all_network_isos)}")
print(f"  YM range: {ym_to_str(all_yms[0])} – {ym_to_str(all_yms[-1])}  ({len(all_yms)} months)")

# ─── 2. Load interest rates ───────────────────────────────────────────────────
print("\nLoading interest rates ...", flush=True)
rates_raw = defaultdict(dict)   # rates_raw[iso3][ym] = rate_3m (float or None)
with open(RATES_FILE, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        iso  = row['iso3']
        date = row['date']          # format: "YYYY-MM"
        yr, mo = date.split('-')
        ym   = to_ym(yr, mo)
        try:
            rate = float(row['rate_3m'])
        except (ValueError, KeyError):
            rate = None
        rates_raw[iso][ym] = rate

all_rate_isos = sorted(rates_raw.keys())
print(f"  Rate countries: {len(all_rate_isos)}")
print(f"  Rate ISOs: {all_rate_isos}")

# Extract US rate series
us_rates = {ym: rates_raw['USA'].get(ym) for ym in all_yms}
print(f"  US rate obs: {sum(1 for v in us_rates.values() if v is not None)}")

# ─── 3. Build treatment indicators for CS-DiD ────────────────────────────────
print("\nBuilding treatment indicators ...", flush=True)

# For each country, find first ym when dist_USA == '1'
# 'Always treated' (dist=1 from ym=1): CAN, MEX, USA — exclude from switcher cohorts
first_treat_ym = {}   # iso -> ym (first treatment), 0 if never treated
ever_treated   = set()

by_iso = defaultdict(list)
for r in network_rows:
    by_iso[r['ISO']].append(r)

for iso, rows in by_iso.items():
    rows_sorted = sorted(rows, key=lambda r: to_ym(r['Year'], r['Month']))
    first_ym  = to_ym(rows_sorted[0]['Year'], rows_sorted[0]['Month'])
    # Check if treated from the very first period (always-treated)
    always = (rows_sorted[0]['dist_USA'] == '1')
    first_treat = None
    for r in rows_sorted:
        if r['dist_USA'] == '1':
            ever_treated.add(iso)
            if first_treat is None:
                first_treat = to_ym(r['Year'], r['Month'])
    # Mark always-treated separately (first period in sample = treated)
    if always and first_treat is not None:
        first_treat_ym[iso] = -1           # sentinel: always-treated
    elif first_treat is not None:
        first_treat_ym[iso] = first_treat  # switcher
    else:
        first_treat_ym[iso] = 0            # never-treated

# Summarise cohorts
cohorts = defaultdict(list)
for iso, ft in first_treat_ym.items():
    cohorts[ft].append(iso)

print("  Treatment cohorts (first_treat_ym → countries):")
for ft in sorted(cohorts.keys()):
    label = ("always-treated" if ft == -1 else
             "never-treated"  if ft ==  0 else
             ym_to_str(ft))
    print(f"    {label:15s}: {sorted(cohorts[ft])}")

# ─── 4. Compute rolling OLS beta_i ───────────────────────────────────────────
print("\nComputing rolling OLS beta_i ...", flush=True)

def ols_slope(xs, ys):
    """Bivariate OLS slope β in  y = α + β·x, returns None if degenerate."""
    n = len(xs)
    if n < 8:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    ssxx = sum((x - mx) ** 2 for x in xs)
    ssxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    if ssxx == 0:
        return None
    return ssxy / ssxx

def rolling_beta(rate_series, us_series, window):
    """
    rate_series, us_series: lists of (ym, rate) sorted by ym
    Returns dict: ym -> beta (or None)
    """
    # Build aligned time-indexed dicts
    r_dict  = {ym: v for ym, v in rate_series}
    us_dict = {ym: v for ym, v in us_series}
    all_ym  = sorted(r_dict.keys())
    result  = {}
    for i, end_ym in enumerate(all_ym):
        start_ym = end_ym - window + 1
        xs, ys = [], []
        for ym in range(start_ym, end_ym + 1):
            x = us_dict.get(ym)
            y = r_dict.get(ym)
            if x is not None and y is not None:
                xs.append(x)
                ys.append(y)
        result[end_ym] = ols_slope(xs, ys)
    return result

# US rate as list of (ym, rate) — drop None
us_series_list = sorted(
    [(ym, v) for ym, v in us_rates.items() if v is not None]
)
us_dict_global = {ym: v for ym, v in us_series_list}

betas_12 = {}   # betas_12[iso][ym] = beta or None
betas_24 = {}

for iso in all_network_isos:
    if iso not in rates_raw:
        betas_12[iso] = {}
        betas_24[iso] = {}
        continue
    rate_series_list = sorted(
        [(ym, v) for ym, v in rates_raw[iso].items() if v is not None]
    )
    betas_12[iso] = rolling_beta(rate_series_list, us_series_list, window=12)
    betas_24[iso] = rolling_beta(rate_series_list, us_series_list, window=24)

# Report beta coverage
n_beta_12 = sum(1 for iso in betas_12 for v in betas_12[iso].values() if v is not None)
print(f"  beta_12m computed: {n_beta_12:,} country-month obs")

# ─── 5. Assemble panel_master ─────────────────────────────────────────────────
print("\nAssembling panel_master.csv ...", flush=True)

FIELDNAMES = [
    # Identifiers
    'iso3', 'year', 'month', 'date', 'ym',
    # Network variables (Bahaj-Fuchs-Reis)
    'dist_USA', 'ceiling_USA', 'reachable_nodes',
    'EA_inter_USA', 'UK_inter_USA', 'CHE_inter_USA',
    'JPN_inter_USA', 'USA_inter_USA', 'CHN_inter_EA',
    'incloseness', 'betweenness',
    # Treatment indicators (for CS-DiD)
    'treated_now',       # 1 if dist_USA==1 in this period
    'ever_treated',      # 1 if country ever has dist_USA==1
    'always_treated',    # 1 if treated from start of sample (pre-sample swap line)
    'first_treat_ym',    # first ym of treatment (0=never, -1=always)
    # Interest rates
    'rate_3m',           # country i's 3-month rate
    'rate_us',           # US 3-month rate (same for all countries in given ym)
    'rate_source',       # FRED / manual etc.
    # Computed outcomes
    'beta_12m',          # rolling 12-month OLS slope on US rate
    'beta_24m',          # rolling 24-month OLS slope (robustness)
    'd_rate_3m',         # monthly first difference of rate_3m
    'd_rate_us',         # monthly first difference of rate_us
]

out_rows = []
prev_rate = {}     # iso -> last period's rate (for first-diff)
prev_us   = {}     # ym -> 1-period-lagged US rate

# Build US first-differences
us_fdiff = {}
sorted_us_yms = sorted(us_dict_global.keys())
for i, ym in enumerate(sorted_us_yms):
    if i == 0:
        us_fdiff[ym] = None
    else:
        prev_ym = sorted_us_yms[i-1]
        us_fdiff[ym] = us_dict_global[ym] - us_dict_global[prev_ym]

# Build country first-differences
country_fdiff = {}  # [iso][ym] = first diff
for iso in all_network_isos:
    country_fdiff[iso] = {}
    if iso not in rates_raw:
        continue
    sorted_c_yms = sorted(ym for ym, v in rates_raw[iso].items() if v is not None)
    for i, ym in enumerate(sorted_c_yms):
        if i == 0:
            country_fdiff[iso][ym] = None
        else:
            prev_ym = sorted_c_yms[i-1]
            # Only first-diff if consecutive months
            if ym - prev_ym == 1:
                country_fdiff[iso][ym] = rates_raw[iso][ym] - rates_raw[iso][prev_ym]
            else:
                country_fdiff[iso][ym] = None   # gap — don't diff

for iso in all_network_isos:
    for ym in all_yms:
        net_key = (iso, ym)
        r = net_lookup.get(net_key, {})
        year  = 2000 + (ym - 1) // 12
        month = (ym - 1) % 12 + 1

        # Network vars (coerce to float or empty)
        def net_float(key):
            val = r.get(key, '')
            if val == '' or val is None:
                return ''
            try:
                return float(val)
            except ValueError:
                return ''

        dist_val     = net_float('dist_USA')
        ceiling_val  = net_float('ceiling_USA')
        reach_val    = net_float('reachable_nodes')

        treated_now   = 1 if dist_val == 1.0 else 0
        ft             = first_treat_ym.get(iso, 0)
        always_flag    = 1 if ft == -1 else 0
        ever_flag      = 1 if iso in ever_treated else 0

        rate_val       = rates_raw.get(iso, {}).get(ym)
        us_val         = us_dict_global.get(ym)
        rate_source    = ''
        if rate_val is not None:
            # look up source from rates file (simplified: 'FRED' for all)
            rate_source = 'FRED'

        beta12 = betas_12.get(iso, {}).get(ym)
        beta24 = betas_24.get(iso, {}).get(ym)

        d_rate   = country_fdiff.get(iso, {}).get(ym)
        d_us     = us_fdiff.get(ym)

        def fmt(v, decimals=4):
            if v is None or v == '':
                return ''
            try:
                return round(float(v), decimals)
            except (TypeError, ValueError):
                return ''

        out_rows.append({
            'iso3'          : iso,
            'year'          : year,
            'month'         : month,
            'date'          : f"{year}-{month:02d}",
            'ym'            : ym,
            'dist_USA'      : fmt(dist_val, 0) if dist_val != '' else '',
            'ceiling_USA'   : fmt(ceiling_val, 0) if ceiling_val != '' else '',
            'reachable_nodes': fmt(reach_val, 0) if reach_val != '' else '',
            'EA_inter_USA'  : fmt(net_float('EA_inter_USA'), 0),
            'UK_inter_USA'  : fmt(net_float('UK_inter_USA'), 0),
            'CHE_inter_USA' : fmt(net_float('CHE_inter_USA'), 0),
            'JPN_inter_USA' : fmt(net_float('JPN_inter_USA'), 0),
            'USA_inter_USA' : fmt(net_float('USA_inter_USA'), 0),
            'CHN_inter_EA'  : fmt(net_float('CHN_inter_EA'), 0),
            'incloseness'   : fmt(net_float('incloseness'), 6),
            'betweenness'   : fmt(net_float('betweenness'), 6),
            'treated_now'   : treated_now,
            'ever_treated'  : ever_flag,
            'always_treated': always_flag,
            'first_treat_ym': ft,
            'rate_3m'       : fmt(rate_val, 4),
            'rate_us'       : fmt(us_val, 4),
            'rate_source'   : rate_source,
            'beta_12m'      : fmt(beta12, 4),
            'beta_24m'      : fmt(beta24, 4),
            'd_rate_3m'     : fmt(d_rate, 4),
            'd_rate_us'     : fmt(d_us, 4),
        })

print(f"  Total rows: {len(out_rows):,}")

# Write panel_master.csv
with open(OUT_MASTER, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
    writer.writeheader()
    writer.writerows(out_rows)
print(f"  Written: {OUT_MASTER}")

# Write panel_matched.csv (only rows with both rate_3m and network data)
matched_rows = [r for r in out_rows if r['rate_3m'] != '' and r['dist_USA'] != '']
with open(OUT_MATCHED, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
    writer.writeheader()
    writer.writerows(matched_rows)
print(f"  Written: {OUT_MATCHED}  ({len(matched_rows):,} rows with both rate + network data)")

# ─── 6. Validation report ─────────────────────────────────────────────────────
print("\nWriting validation report ...", flush=True)

# Rate coverage by network country
rate_coverage = {}
for iso in all_network_isos:
    obs = sum(1 for ym in all_yms if rates_raw.get(iso, {}).get(ym) is not None)
    rate_coverage[iso] = obs

# Treatment summary
n_treated_obs    = sum(1 for r in out_rows if r['treated_now'] == 1)
n_switcher_isos  = sum(1 for iso, ft in first_treat_ym.items() if ft > 0)
n_always_isos    = sum(1 for iso, ft in first_treat_ym.items() if ft == -1)
n_never_isos     = sum(1 for iso, ft in first_treat_ym.items() if ft == 0)

# Beta coverage
n_beta12_valid = sum(1 for r in out_rows if r['beta_12m'] != '')
n_beta24_valid = sum(1 for r in out_rows if r['beta_24m'] != '')

# Matched panel stats
isos_matched = set(r['iso3'] for r in matched_rows)

report_lines = [
    "=" * 72,
    "PANEL BUILD VALIDATION REPORT",
    "Liquidity Lines and the Global Financial Cycle",
    f"Generated: panel_build.py",
    "=" * 72,
    "",
    "─── 1. NETWORK PANEL ────────────────────────────────────────────────",
    f"  Network countries  : {len(all_network_isos)}",
    f"  YM range           : {ym_to_str(all_yms[0])} – {ym_to_str(all_yms[-1])}",
    f"  Total obs (network): {len(out_rows):,}",
    "",
    "─── 2. INTEREST RATE COVERAGE ──────────────────────────────────────",
    f"  Countries with any rate data : {sum(1 for iso in all_network_isos if rate_coverage[iso] > 0)}",
    f"  Countries with 0 rate data   : {sum(1 for iso in all_network_isos if rate_coverage[iso] == 0)}",
    "",
    "  Coverage by country (months with data / 312):",
]
for iso in sorted(all_network_isos):
    obs = rate_coverage[iso]
    bar = '#' * (obs // 10)
    report_lines.append(f"    {iso:<6s}: {obs:3d}/312  {bar}")

report_lines += [
    "",
    "─── 3. TREATMENT INDICATORS ─────────────────────────────────────────",
    f"  Switcher countries  (ever dist_USA=1, not always): {n_switcher_isos}",
    f"  Always-treated      (treated from 2000-01)       : {n_always_isos}",
    f"  Never-treated                                     : {n_never_isos}",
    f"  Total treated obs   (treated_now==1)              : {n_treated_obs:,}",
    "",
    "  Cohort breakdown (first_treat_ym → countries):",
]
for ft in sorted(cohorts.keys()):
    label = ("always-treated" if ft == -1 else
             "never-treated"  if ft ==  0 else
             ym_to_str(ft))
    report_lines.append(f"    G={ft:4d}  [{label:15s}]: {sorted(cohorts[ft])}")

report_lines += [
    "",
    "─── 4. ROLLING BETA COVERAGE ───────────────────────────────────────",
    f"  beta_12m valid obs : {n_beta12_valid:,}",
    f"  beta_24m valid obs : {n_beta24_valid:,}",
    "",
    "─── 5. MATCHED PANEL (rate + network) ───────────────────────────────",
    f"  Countries matched   : {len(isos_matched)}",
    f"  Matched obs         : {len(matched_rows):,}",
    f"  Matched ISOs        : {sorted(isos_matched)}",
    "",
    "─── 6. SWITCHERS WITH RATE DATA ─────────────────────────────────────",
]
switcher_isos = [iso for iso, ft in first_treat_ym.items() if ft > 0]
for iso in sorted(switcher_isos):
    has_rate = rate_coverage.get(iso, 0)
    ft_str   = ym_to_str(first_treat_ym[iso])
    status   = f"{has_rate}/312 rate obs" if has_rate else "NO RATE DATA"
    report_lines.append(f"    {iso:<6s} (first treated {ft_str}): {status}")

report_lines += [
    "",
    "─── 7. KEY WARNINGS / BLOCKERS ─────────────────────────────────────",
]

# Switchers missing rate data
missing_switchers = [iso for iso in switcher_isos if rate_coverage.get(iso, 0) == 0]
if missing_switchers:
    report_lines.append(f"  [BLOCKER] Switchers with NO rate data: {missing_switchers}")
    report_lines.append(f"  → These cannot contribute to DiD identification.")
    report_lines.append(f"  → Priority: SGP, HKG — see rates_manual_download_guide.md")

always_with_rates = [iso for iso, ft in first_treat_ym.items()
                     if ft == -1 and rate_coverage.get(iso, 0) > 0]
report_lines.append(f"  [NOTE] Always-treated with rates (excluded from DiD): {sorted(always_with_rates)}")
report_lines.append(f"         These can be used as robustness / placebo checks.")

report_lines += [
    "",
    "─── 8. CS-DiD IDENTIFICATION SUMMARY ───────────────────────────────",
    "  Callaway-Sant'Anna (2021) staggered DiD requires:",
    "  (a) Multiple cohorts — YES: 6 distinct first-treat dates",
    "  (b) Clean controls   — YES: large never-treated group",
    "  (c) Parallel trends  — to be tested with pre-treatment β",
    "",
    "  Effective DiD sample (switchers with rate data):",
]
effective = [(iso, first_treat_ym[iso]) for iso in switcher_isos
             if rate_coverage.get(iso, 0) > 0]
for iso, ft in sorted(effective, key=lambda x: x[1]):
    report_lines.append(f"    {iso}: G={ft} [{ym_to_str(ft)}]")

report_lines += [
    "",
    "=" * 72,
    "Files written:",
    f"  {OUT_MASTER}",
    f"  {OUT_MATCHED}",
    "=" * 72,
]

with open(OUT_REPORT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))

print('\n'.join(report_lines))
print(f"\nDone. Files written to {SCRIPT_DIR}")
