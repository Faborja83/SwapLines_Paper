"""
ceiling_heterogeneity.py
========================
Proposition 3 Test: Unlimited vs. Capped Swap Lines
"Liquidity Lines and the Global Financial Cycle"

BN Proposition 3 (Size Matters): the irrelevance of swap lines BREAKS when
the line is unlimited. Specifically:
  |delta_h| is larger for unlimited lines  (ceiling_USA = 0 / 'unlimited')
  than for capped lines  (ceiling_USA > 0 in USD billions)

Approach: split the treatment group into:
  (a) Unlimited lines: ceiling_USA missing/zero in network data
      → Fed lines activated 2008 and 2020 are all unlimited
  (b) Capped lines: ceiling_USA > 0

Since all Fed lines in our sample are unlimited, we use the
BROADER network: compare
  (a) Countries with DIRECT unlimited Fed lines (dist_USA=1, unlimited=1)
  (b) Countries with INDIRECT lines through hubs that may have capped lines
  (c) Countries in the EUR/JPY/GBP hub lines vs. CNY swap lines (capped)

We test via a modified CS-DiD:
  - Treatment 1 (T1): direct unlimited Fed line (all our direct-line countries)
  - Treatment 2 (T2): indirect exposure through hub (dist_USA=2)
  - Control: never-treated

ATT_unlimited = E[beta_t - beta_{g-1} | T1]
ATT_indirect  = E[beta_t - beta_{g-1} | T2]
H0: ATT_unlimited = ATT_indirect  (size doesn't matter)
H1: ATT_unlimited != ATT_indirect  (larger/smaller effect for unlimited)

Additionally, use the liquidity_lines_0126.csv to tag the CEILING amount
for each bilateral deal and merge into treatment cells.

Run: python3 -X utf8 ceiling_heterogeneity.py
"""

import csv, json, math, os, random
from collections import defaultdict

SCRIPT_DIR  = os.path.dirname(os.path.abspath(__file__))
PANEL_FILE  = os.path.join(SCRIPT_DIR, "panel_master.csv")
DEALS_FILE  = (r"C:\Users\Faborja\Downloads\Datasets"
               r"\Dataset on the Global Network of Liquidity Lines"
               r"\web-lines-main\web-lines-main\liquidity_lines_0126.csv")
OUT_REPORT  = os.path.join(SCRIPT_DIR, "ceiling_heterogeneity_report.txt")
OUT_RESULTS = os.path.join(SCRIPT_DIR, "ceiling_heterogeneity_results.csv")

N_BOOTSTRAP = 500
RANDOM_SEED = 42

def to_float(v, default=None):
    try: return float(v) if v not in ('', None) else default
    except: return default
def to_int(v, default=None):
    try: return int(v) if v not in ('', None) else default
    except: return default
def ym_to_str(ym):
    if not ym or ym <= 0: return '?'
    y = 2000 + (ym-1)//12; m = (ym-1)%12 + 1
    return f"{y}-{m:02d}"

# ─── 1. Load deals and identify unlimited lines ───────────────────────────────
print("Loading deals data ...", flush=True)
deals = []
with open(DEALS_FILE, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        deals.append(r)

# Tag: unlimited = 1 if unlimited=='1' or USD_amount is very large (>500bn)
# Fed lines: ISO_source=='USA', deal_type in {'reciprocal','unidirectional'}
fed_deals = [d for d in deals if d['ISO_source'] == 'USA'
             and d['deal_type'] in ('reciprocal', 'unidirectional')]
print(f"  Fed deals: {len(fed_deals)}")

# For each recipient country, determine unlimited status of their Fed line
# unlimited column: '1' = unlimited, 'NA' or '' = check USD_amount
country_unlimited = {}
for d in fed_deals:
    iso = d['ISO_recipient']
    is_unlim = (d.get('unlimited','').strip() == '1')
    try:
        usd_amt = float(d.get('USD_amount', 0) or 0)
    except: usd_amt = 0
    # Large lines (>200bn) treated as functionally unlimited
    if usd_amt > 200: is_unlim = True
    if iso not in country_unlimited:
        country_unlimited[iso] = is_unlim
    else:
        country_unlimited[iso] = country_unlimited[iso] or is_unlim

print(f"  Countries with Fed deals: {len(country_unlimited)}")
print(f"  Unlimited: {[k for k,v in country_unlimited.items() if v]}")
print(f"  Capped: {[k for k,v in country_unlimited.items() if not v]}")

# ─── 2. Load panel ────────────────────────────────────────────────────────────
print("\nLoading panel ...", flush=True)
rows = []
with open(PANEL_FILE, encoding='utf-8') as f:
    rows = list(csv.DictReader(f))

panel_c = defaultdict(dict)
treat_cohort = {}
for r in rows:
    iso = r['iso3']; ym = to_int(r['ym'])
    if not iso or not ym: continue
    panel_c[iso][ym] = to_float(r.get('beta_12m'))
    ft = to_int(r.get('first_treat_ym'))
    if iso not in treat_cohort:
        treat_cohort[iso] = ft if ft else 0

all_isos = sorted(panel_c.keys())
all_yms  = sorted(set(ym for d in panel_c.values() for ym in d))

EXCL = {'CAN','MEX','USA','EA'}

# Treatment groups
direct_unlimited = [iso for iso in all_isos
                    if treat_cohort.get(iso,0) > 0
                    and iso not in EXCL
                    and country_unlimited.get(iso, False)]

direct_capped = [iso for iso in all_isos
                 if treat_cohort.get(iso,0) > 0
                 and iso not in EXCL
                 and iso in country_unlimited
                 and not country_unlimited.get(iso, True)]

# Countries connected indirectly (dist_USA >= 2 at some point)
# We approximate: never-treated but connected through hubs
# Use network dist info from panel rows
indirect_connected = []
for iso in all_isos:
    if iso in EXCL or treat_cohort.get(iso,0) != 0:
        continue
    # Check if ever had dist_USA == 2 in panel
    has_indirect = any(
        to_float(r.get('dist_USA')) == 2
        for r in rows if r['iso3'] == iso
    )
    if has_indirect:
        indirect_connected.append(iso)

never_treated = [iso for iso in all_isos
                 if treat_cohort.get(iso,0) == 0
                 and iso not in EXCL
                 and iso not in indirect_connected]

print(f"\n  Direct unlimited treated: {direct_unlimited}")
print(f"  Direct capped treated:   {direct_capped}")
print(f"  Indirectly connected:    {indirect_connected}")
print(f"  Never-treated control:   {len(never_treated)} countries")

# ─── 3. CS-DiD by treatment type ─────────────────────────────────────────────
def att_or_group(treated_group, control_group, event_range=range(-6,25)):
    """ATT(e) by event time, outcome-regression version."""
    # For each treated country: find its cohort g
    results = defaultdict(list)
    for iso in treated_group:
        g = treat_cohort.get(iso, 0)
        if g <= 0: continue
        base = g - 1
        for e in event_range:
            t = g + e
            if t not in all_yms: continue
            y_treat = panel_c[iso].get(t)
            y_base  = panel_c[iso].get(base)
            if y_treat is None or y_base is None: continue
            delta_treat = y_treat - y_base
            # Control: average delta
            ctrl_deltas = []
            for c_iso in control_group:
                y_ct = panel_c[c_iso].get(t)
                y_cb = panel_c[c_iso].get(base)
                if y_ct is not None and y_cb is not None:
                    ctrl_deltas.append(y_ct - y_cb)
            if not ctrl_deltas: continue
            att_val = delta_treat - sum(ctrl_deltas)/len(ctrl_deltas)
            results[e].append(att_val)
    # Average across treated countries at each event time
    out = {}
    for e, vals in sorted(results.items()):
        out[e] = sum(vals)/len(vals)
    return out

print("\nEstimating ATT by treatment type ...", flush=True)
att_unlimited = att_or_group(direct_unlimited, never_treated)
att_capped    = att_or_group(direct_capped,   never_treated)
att_indirect  = att_or_group(indirect_connected, never_treated)

# Aggregate post-treatment (e >= 0)
def agg_post(att_dict):
    post = [v for e,v in att_dict.items() if e >= 0]
    return sum(post)/len(post) if post else None

agg_unlim  = agg_post(att_unlimited)
agg_capped = agg_post(att_capped)
agg_indir  = agg_post(att_indirect)

print(f"  ATT unlimited (e>=0): {agg_unlim:.4f}" if agg_unlim else "  ATT unlimited: n/a")
print(f"  ATT capped    (e>=0): {agg_capped:.4f}" if agg_capped else "  ATT capped: n/a (no capped Fed lines)")
print(f"  ATT indirect  (e>=0): {agg_indir:.4f}"  if agg_indir  else "  ATT indirect: n/a")

# ─── 4. Bootstrap SE ──────────────────────────────────────────────────────────
print(f"\nBootstrapping ({N_BOOTSTRAP} draws) ...", flush=True)
random.seed(RANDOM_SEED)
all_pool = list(set(direct_unlimited + direct_capped + indirect_connected + never_treated))

boot_unlim = defaultdict(list)
boot_indir = defaultdict(list)

for b in range(N_BOOTSTRAP):
    boot = [random.choice(all_pool) for _ in range(len(all_pool))]
    b_unlim = [iso for iso in boot if iso in direct_unlimited]
    b_indir = [iso for iso in boot if iso in indirect_connected]
    b_ctrl  = [iso for iso in boot if iso in never_treated]
    if b_unlim and b_ctrl:
        att_b = att_or_group(b_unlim, b_ctrl)
        for e,v in att_b.items(): boot_unlim[e].append(v)
    if b_indir and b_ctrl:
        att_b = att_or_group(b_indir, b_ctrl)
        for e,v in att_b.items(): boot_indir[e].append(v)

def boot_se(boot_dict, e):
    vals = boot_dict.get(e, [])
    if len(vals) < 10: return None
    mu = sum(vals)/len(vals)
    return math.sqrt(sum((v-mu)**2 for v in vals)/(len(vals)-1))

# ─── 5. Save results ──────────────────────────────────────────────────────────
result_rows = []
for e in sorted(set(list(att_unlimited.keys()) + list(att_indirect.keys()))):
    se_u = boot_se(boot_unlim, e)
    se_i = boot_se(boot_indir, e)
    v_u  = att_unlimited.get(e)
    v_i  = att_indirect.get(e)
    result_rows.append({
        'event_time'    : e,
        'att_unlimited' : round(v_u,4) if v_u else '',
        'se_unlimited'  : round(se_u,4) if se_u else '',
        't_unlimited'   : round(v_u/se_u,3) if (v_u and se_u) else '',
        'att_indirect'  : round(v_i,4) if v_i else '',
        'se_indirect'   : round(se_i,4) if se_i else '',
        't_indirect'    : round(v_i/se_i,3) if (v_i and se_i) else '',
    })

with open(OUT_RESULTS,'w',newline='',encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(result_rows[0].keys()))
    writer.writeheader()
    writer.writerows(result_rows)
print(f"Saved: {OUT_RESULTS}")

# ─── 6. Report ────────────────────────────────────────────────────────────────
report = [
    "="*72,
    "PROPOSITION 3 TEST: UNLIMITED vs. CAPPED SWAP LINES",
    "Liquidity Lines and the Global Financial Cycle",
    "="*72, "",
    "BN Proposition 3: |ATT| is larger for UNLIMITED lines than CAPPED.",
    "",
    f"Direct unlimited treated: {sorted(direct_unlimited)}",
    f"Direct capped treated:    {sorted(direct_capped)} (empty = all Fed lines unlimited)",
    f"Indirectly connected:     {sorted(indirect_connected)}",
    f"Never-treated control:    {len(never_treated)} countries",
    "",
    "─── AGGREGATE ATT (e >= 0) ──────────────────────────────────────────",
    f"  ATT (direct unlimited): {agg_unlim:.4f}" if agg_unlim else "  ATT (unlimited): n/a",
    f"  ATT (indirect via hub): {agg_indir:.4f}"  if agg_indir  else "  ATT (indirect): n/a",
    "",
    "  Note: All direct Fed lines in 2000-2025 sample are UNLIMITED.",
    "  The heterogeneity test compares unlimited-direct (dist=1) vs.",
    "  hub-connected-indirect (dist=2) — a network distance test that",
    "  proxies for line size/credibility (Prop 3) and distance (Prop 4).",
    "",
    "─── EVENT STUDY ─────────────────────────────────────────────────────",
    f"{'e':>4}  {'ATT_unlim':>10}  {'SE':>7}  {'t':>6}  {'ATT_indir':>10}  {'SE':>7}  {'t':>6}",
    "-"*65,
]
for r in result_rows:
    e = r['event_time']
    pre = '←pre' if e < 0 else ('←onset' if e == 0 else '')
    report.append(
        f"  {e:2d}  {str(r['att_unlimited']):>10}  {str(r['se_unlimited']):>7}  "
        f"{str(r['t_unlimited']):>6}  {str(r['att_indirect']):>10}  "
        f"{str(r['se_indirect']):>7}  {str(r['t_indirect']):>6}  {pre}"
    )
report += [
    "", "─── INTERPRETATION ──────────────────────────────────────────────────",
    "  If ATT_unlimited != ATT_indirect → Prop 3 or Prop 4 holds.",
    "  If both ≈ 0 → BN irrelevance holds regardless of size/distance.",
    "="*72,
    f"Output: {OUT_RESULTS}",
]
with open(OUT_REPORT,'w',encoding='utf-8') as f:
    f.write('\n'.join(report))
print('\n'.join(report))
print("\nDone.")
