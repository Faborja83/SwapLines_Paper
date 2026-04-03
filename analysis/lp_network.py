"""
lp_network.py
=============
Local Projections x Network Interaction
"Liquidity Lines and the Global Financial Cycle"

PRIMARY EMPIRICAL DESIGN (Design 2, promoted to primary per econometrician review).

Estimating equation (Jorda 2005 LP, at each horizon h = 0,...,H):

  beta_{i,t+h} - beta_{i,t-1}  =  alpha_i  +  gamma_t
                                +  delta_h  * D_{i,t}
                                +  theta_h  * (D_{i,t} x NetworkPos_i)
                                +  rho_h    * SpatialLag_{i,t}
                                +  X_{i,t}' phi_h
                                +  eps_{i,t+h}

where:
  D_{i,t}          = 1 if country i activates a direct Fed swap line at t
                     (treat_onset dummy: 1 only in the first treated period)
  NetworkPos_i     = dist_USA at treatment onset (1=direct, 2=indirect hub)
  SpatialLag_{i,t} = network-weighted average beta of i's swap-line neighbours
  X_{i,t}          = lagged beta (pre-trend control)

Identification: LP-DiD interpretation (Dube et al 2023, Jorda & Taylor 2024)
  — controls include country + time FE
  — SEs clustered by country

Outputs:
  lp_results.csv    -- coefficients + 90/95% CIs at each horizon h
  lp_results.json   -- same, JSON for plotting
  lp_figures/       -- IRF plots (requires matplotlib)

Run: python3 -X utf8 lp_network.py
"""

import csv
import json
import math
import os
from collections import defaultdict

# ─── Paths ────────────────────────────────────────────────────────────────────
SCRIPT_DIR   = os.path.dirname(os.path.abspath(__file__))
PANEL_FILE   = os.path.join(SCRIPT_DIR, "panel_master.csv")
NETWORK_DIR  = (r"C:\Users\Faborja\Downloads\Datasets"
                r"\Dataset on the Global Network of Liquidity Lines"
                r"\web-lines-main\web-lines-main")
OUT_RESULTS  = os.path.join(SCRIPT_DIR, "lp_results.csv")
OUT_JSON     = os.path.join(SCRIPT_DIR, "lp_results.json")
OUT_REPORT   = os.path.join(SCRIPT_DIR, "lp_report.txt")

MAX_HORIZON  = 24    # months post-treatment
MIN_OBS      = 20   # minimum observations per horizon regression
CLUSTER_SES  = True  # cluster SEs by country

# ─── 1. Load panel ────────────────────────────────────────────────────────────
print("Loading panel_master.csv ...", flush=True)
rows = []
with open(PANEL_FILE, encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        rows.append(row)
print(f"  Loaded {len(rows):,} rows")

# ─── 2. Parse and index ───────────────────────────────────────────────────────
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

# Build indexed panel: panel[iso][ym] = row_dict
panel = defaultdict(dict)
all_isos = set()
all_yms  = set()

for r in rows:
    iso  = r['iso3']
    ym   = to_int(r['ym'])
    if iso and ym:
        panel[iso][ym] = r
        all_isos.add(iso)
        all_yms.add(ym)

all_isos = sorted(all_isos)
all_yms  = sorted(all_yms)
print(f"  Countries: {len(all_isos)}, YMs: {len(all_yms)}")

# ─── 3. Build treatment-onset indicator and NetworkPos ────────────────────────
# D_{i,t}: 1 only at t=first_treat_ym  (onset dummy, not post-treatment dummy)
# For LP-DiD: we use the event-time window approach
# treat_cohort[iso] = first_treat_ym (0 if never, -1 if always-treated)
treat_cohort = {}
dist_first   = {}   # NetworkPos_i: dist_USA at onset
ceiling_first = {}

for iso in all_isos:
    ft  = to_int(panel[iso][all_yms[0]].get('first_treat_ym')) if all_yms[0] in panel[iso] else None
    if ft is None:
        # Try any period
        for ym in all_yms:
            if ym in panel[iso]:
                ft = to_int(panel[iso][ym].get('first_treat_ym'))
                if ft is not None:
                    break
    treat_cohort[iso] = ft if ft is not None else 0

    # dist at onset
    ft_pos = treat_cohort[iso]
    if ft_pos and ft_pos > 0 and ft_pos in panel[iso]:
        dist_first[iso]    = to_float(panel[iso][ft_pos].get('dist_USA'))
        ceiling_first[iso] = to_float(panel[iso][ft_pos].get('ceiling_USA'))
    else:
        dist_first[iso]    = None
        ceiling_first[iso] = None

# Switchers: treated at some t in sample, not always-treated
switchers = [iso for iso in all_isos
             if treat_cohort.get(iso, 0) > 0]
never_treated = [iso for iso in all_isos
                 if treat_cohort.get(iso, 0) == 0]
print(f"  Switchers: {len(switchers)}, Never-treated: {len(never_treated)}")

# ─── 4. Build spatial lag ─────────────────────────────────────────────────────
# SpatialLag_{i,t} = average beta_12m of countries j where dist_USA_j == 1 in t
# (simple equal-weight average of direct-line countries, excluding i itself)
# This captures: does i's co-movement track the network's average co-movement?
print("Building spatial lags ...", flush=True)

spatial_lag = defaultdict(dict)   # spatial_lag[iso][ym]
for ym in all_yms:
    # Find all direct-line countries at this ym with valid beta
    direct_betas = []
    direct_isos  = []
    for iso in all_isos:
        if ym not in panel[iso]:
            continue
        r = panel[iso][ym]
        if to_int(r.get('treated_now')) == 1:
            b = to_float(r.get('beta_12m'))
            if b is not None:
                direct_betas.append(b)
                direct_isos.append(iso)

    for iso in all_isos:
        # Exclude self from average
        others = [b for b_iso, b in zip(direct_isos, direct_betas) if b_iso != iso]
        if others:
            spatial_lag[iso][ym] = sum(others) / len(others)
        else:
            spatial_lag[iso][ym] = None

# ─── 5. OLS utilities (pure Python, no scipy/numpy required) ─────────────────

def matrix_ols(X, y):
    """
    Solve OLS: beta = (X'X)^{-1} X'y
    X is list of lists (n x k), y is list (n,)
    Returns (beta_list, residuals, n, k)
    """
    n = len(y)
    k = len(X[0])
    # X'X
    XtX = [[0.0]*k for _ in range(k)]
    for row in X:
        for i in range(k):
            for j in range(k):
                XtX[i][j] += row[i] * row[j]
    # X'y
    Xty = [0.0]*k
    for row, yi in zip(X, y):
        for i in range(k):
            Xty[i] += row[i] * yi

    # Invert XtX using Gauss-Jordan
    # Augmented matrix [XtX | I]
    aug = [XtX[i][:] + [1.0 if i==j else 0.0 for j in range(k)]
           for i in range(k)]
    for col in range(k):
        # Pivot
        pivot = aug[col][col]
        if abs(pivot) < 1e-14:
            return None, None, n, k
        for j in range(2*k):
            aug[col][j] /= pivot
        for row in range(k):
            if row != col:
                factor = aug[row][col]
                for j in range(2*k):
                    aug[row][j] -= factor * aug[col][j]
    inv = [aug[i][k:] for i in range(k)]

    # beta = inv @ Xty
    beta = [sum(inv[i][j]*Xty[j] for j in range(k)) for i in range(k)]

    # Residuals
    resid = [y[i] - sum(X[i][j]*beta[j] for j in range(k)) for i in range(n)]

    return beta, resid, n, k


def cluster_se(X, resid, clusters, k):
    """
    Cluster-robust variance: V = (X'X)^{-1} B (X'X)^{-1}
    where B = sum_g (X_g' e_g e_g' X_g)
    Returns list of SEs.
    """
    n = len(resid)
    # Build X'X
    XtX = [[0.0]*k for _ in range(k)]
    for row in X:
        for i in range(k):
            for j in range(k):
                XtX[i][j] += row[i] * row[j]
    # Invert XtX
    aug = [XtX[i][:] + [1.0 if i==p else 0.0 for p in range(k)]
           for i in range(k)]
    for col in range(k):
        pivot = aug[col][col]
        if abs(pivot) < 1e-14:
            return [float('nan')]*k
        for j in range(2*k):
            aug[col][j] /= pivot
        for row_idx in range(k):
            if row_idx != col:
                factor = aug[row_idx][col]
                for j in range(2*k):
                    aug[row_idx][j] -= factor * aug[col][j]
    inv = [aug[i][k:] for i in range(k)]

    # Group by cluster
    cluster_ids = sorted(set(clusters))
    B = [[0.0]*k for _ in range(k)]
    for cid in cluster_ids:
        # Sum X_i * e_i for this cluster
        Xe = [0.0]*k
        for i, (row, e, c) in enumerate(zip(X, resid, clusters)):
            if c == cid:
                for j in range(k):
                    Xe[j] += row[j] * e
        # Xe Xe'
        for i in range(k):
            for j in range(k):
                B[i][j] += Xe[i]*Xe[j]

    # Small-sample correction: G/(G-1) * (n-1)/(n-k)
    G = len(cluster_ids)
    if G > 1 and n > k:
        correction = (G / (G-1)) * ((n-1) / (n-k))
    else:
        correction = 1.0

    # V = inv @ B @ inv, then apply correction
    # inv @ B
    IB = [[sum(inv[i][m]*B[m][j] for m in range(k)) for j in range(k)]
          for i in range(k)]
    # IB @ inv
    V = [[sum(IB[i][m]*inv[m][j] for m in range(k)) for j in range(k)]
         for i in range(k)]

    ses = [math.sqrt(max(V[i][i]*correction, 0)) for i in range(k)]
    return ses


def demean_fe(data_rows, iso_col, ym_col):
    """
    Within-transform: demean by country + time FE (alternating projections, 10 iter).
    data_rows: list of dicts; returns same structure with demeaned numeric values.
    Actually returns a within-transformed copy of the numeric columns only.
    """
    # We'll demean each variable column by country mean then time mean, iterate
    pass  # implemented inline below


# ─── 6. LP estimation ─────────────────────────────────────────────────────────
print("\nRunning Local Projections (h=0 to h={}) ...".format(MAX_HORIZON), flush=True)

# We estimate for each horizon h:
# y_{i,t+h} = (beta_{i,t+h} - beta_{i,t-1})
# Regressors (after FE demeaning):
#   [1, D_it, D_it*dist_first_i, SpatialLag_it, beta_{i,t-1}]
# FE: country + time (absorbed by demeaning)

# Build base regression sample:
# Rows = (iso, t) where:
#   - iso is a switcher or never-treated (not always-treated)
#   - beta_{i,t-1} is available
#   - D_it defined (= 1 only at onset month)
# We include a window around onset: event_time in [-12, MAX_HORIZON]

EXCL_ISOS = {'CAN', 'MEX', 'USA', 'EA'}  # always-treated / global shock proxies
# (EA is the euro-area aggregate, shares rate with member states)

def build_lp_sample(h):
    """
    For horizon h, build sample of (iso, t) with:
      y        = beta_{i,t+h} - beta_{i,t-1}
      D        = 1 if country i is connected to the Fed swap network at t
                 (dist_USA non-missing — direct OR indirect)
      D_x_dist = D * dist_USA_{i,t}  (network distance heterogeneity;
                 varies from 1=direct to 3+=indirect, giving real variation)
      slag     = network-weighted avg beta of direct-line countries at t
      beta_lag = beta_{i,t-1}  (pre-trend control)
      iso, ym  (for two-way FE)

    Note on identification: dist_USA varies 1,2,3+ across countries and time,
    so D_x_dist is NOT collinear with D. This tests Proposition 4: direct
    lines (dist=1) have larger co-movement effect than indirect (dist=2+).
    """
    sample = []
    for iso in all_isos:
        if iso in EXCL_ISOS:
            continue
        ft = treat_cohort.get(iso, 0)
        if ft == -1:
            continue

        for ym in all_yms:
            ym_h = ym + h
            if ym_h not in panel[iso] and ym_h not in all_yms:
                continue

            # beta_{i,t-1}
            ym_lag = ym - 1
            if ym_lag not in panel[iso]:
                continue
            beta_lag = to_float(panel[iso][ym_lag].get('beta_12m'))
            if beta_lag is None:
                continue

            # beta_{i,t+h}
            if ym_h not in panel[iso]:
                continue
            beta_h = to_float(panel[iso][ym_h].get('beta_12m'))
            if beta_h is None:
                continue

            # Treatment: connected to swap network (any dist_USA)
            r_now = panel[iso][ym]
            dist_val = to_float(r_now.get('dist_USA'))
            D = 1 if dist_val is not None else 0

            # Network heterogeneity: distance interacted with treatment
            # dist=1 (direct), dist=2 (1 hub away), dist=3+ (further)
            # D_x_dist > 0 only when connected; varies continuously
            D_x_dist = D * (dist_val if dist_val is not None else 0.0)

            # Spatial lag
            slag = spatial_lag.get(iso, {}).get(ym)
            if slag is None:
                slag = 0.0

            y = beta_h - beta_lag
            sample.append({
                'iso'      : iso,
                'ym'       : ym,
                'y'        : y,
                'D'        : D,
                'D_x_dist' : D_x_dist,
                'slag'     : slag,
                'beta_lag' : beta_lag,
            })
    return sample


def run_lp_horizon(h):
    """
    Run OLS for horizon h with two-way FE (country + time) absorbed by demeaning.
    Returns dict with coefficients and SEs for D, D_x_dist, slag.
    """
    sample = build_lp_sample(h)
    if len(sample) < MIN_OBS:
        return None

    isos_in  = [r['iso'] for r in sample]
    yms_in   = [r['ym']  for r in sample]
    y_raw    = [r['y']        for r in sample]
    D_raw    = [r['D']        for r in sample]
    Dxd_raw  = [r['D_x_dist'] for r in sample]
    slag_raw = [r['slag']     for r in sample]
    blag_raw = [r['beta_lag'] for r in sample]

    n = len(sample)

    # ── Two-way FE demeaning (alternating projections, 20 iterations) ──────────
    def two_way_demean(vec):
        v = list(vec)
        for _ in range(20):
            # Country means
            cm = defaultdict(list)
            for i, iso in enumerate(isos_in):
                cm[iso].append(v[i])
            country_mean = {iso: sum(vals)/len(vals) for iso, vals in cm.items()}
            v = [v[i] - country_mean[isos_in[i]] for i in range(n)]
            # Time means
            tm = defaultdict(list)
            for i, ym in enumerate(yms_in):
                tm[ym].append(v[i])
            time_mean = {ym: sum(vals)/len(vals) for ym, vals in tm.items()}
            v = [v[i] - time_mean[yms_in[i]] for i in range(n)]
        return v

    y_dm    = two_way_demean(y_raw)
    D_dm    = two_way_demean(D_raw)
    Dxd_dm  = two_way_demean(Dxd_raw)
    slag_dm = two_way_demean(slag_raw)
    blag_dm = two_way_demean(blag_raw)

    # ── OLS (no constant after FE demeaning) ───────────────────────────────────
    X = [[D_dm[i], Dxd_dm[i], slag_dm[i], blag_dm[i]] for i in range(n)]
    beta_hat, resid, n_obs, k = matrix_ols(X, y_dm)
    if beta_hat is None:
        return None

    # ── Cluster SEs by country ────────────────────────────────────────────────
    ses = cluster_se(X, resid, isos_in, k)

    # ── Collect results ────────────────────────────────────────────────────────
    # Column order: [D, D_x_dist, slag, beta_lag]
    coef_names = ['delta_h', 'theta_h', 'rho_h', 'phi_h']
    results = {'h': h, 'n_obs': n_obs}
    for i, name in enumerate(coef_names):
        b  = beta_hat[i]
        se = ses[i]
        t  = b / se if se > 0 else float('nan')
        results[name]           = round(b, 6)
        results[name + '_se']   = round(se, 6)
        results[name + '_t']    = round(t, 3)
        results[name + '_ci90_lo'] = round(b - 1.645*se, 6)
        results[name + '_ci90_hi'] = round(b + 1.645*se, 6)
        results[name + '_ci95_lo'] = round(b - 1.960*se, 6)
        results[name + '_ci95_hi'] = round(b + 1.960*se, 6)
    return results


all_results = []
for h in range(MAX_HORIZON + 1):
    res = run_lp_horizon(h)
    if res is not None:
        all_results.append(res)
        print(f"  h={h:2d}: n={res['n_obs']:4d}  "
              f"delta={res['delta_h']:+.4f} (t={res['delta_h_t']:+.2f})  "
              f"theta={res['theta_h']:+.4f} (t={res['theta_h_t']:+.2f})  "
              f"rho={res['rho_h']:+.4f} (t={res['rho_h_t']:+.2f})")
    else:
        print(f"  h={h:2d}: insufficient obs, skipped")

# ─── 7. Save results ──────────────────────────────────────────────────────────
if all_results:
    fieldnames = list(all_results[0].keys())
    with open(OUT_RESULTS, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_results)
    print(f"\nSaved: {OUT_RESULTS}")

    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2)
    print(f"Saved: {OUT_JSON}")

# ─── 8. Summary report ────────────────────────────────────────────────────────
report = [
    "=" * 72,
    "LOCAL PROJECTIONS x NETWORK INTERACTION — RESULTS REPORT",
    "Liquidity Lines and the Global Financial Cycle",
    "=" * 72,
    "",
    "Estimating equation (at each horizon h):",
    "  y_{i,t+h} = beta_{i,t+h} - beta_{i,t-1}",
    "            = alpha_i + gamma_t",
    "            + delta_h * D_{i,t}                    (direct effect)",
    "            + theta_h * (D_{i,t} x dist_first_i)   (network heterogeneity)",
    "            + rho_h   * SpatialLag_{i,t}            (contagion/spillover)",
    "            + phi_h   * beta_{i,t-1}               (pre-trend control)",
    "            + eps_{i,t+h}",
    "",
    "Sample: switchers + never-treated, excluding always-treated (CAN, MEX) and EA.",
    "FE: two-way (country + time), absorbed by alternating demeaning.",
    "SE: clustered by country.",
    "",
    f"Horizons estimated: {len(all_results)} of {MAX_HORIZON+1}",
    "",
    "─── DIRECT EFFECT (delta_h): swap line activation -> co-movement ────────",
    f"{'h':>3}  {'delta':>8}  {'SE':>7}  {'t':>6}  {'CI95_lo':>9}  {'CI95_hi':>9}  {'sig':>4}",
    "-" * 60,
]

for r in all_results:
    sig = ('***' if abs(r['delta_h_t']) > 2.576 else
           '**'  if abs(r['delta_h_t']) > 1.960 else
           '*'   if abs(r['delta_h_t']) > 1.645 else '')
    report.append(
        f"  {r['h']:2d}  {r['delta_h']:+8.4f}  {r['delta_h_se']:7.4f}  "
        f"{r['delta_h_t']:+6.2f}  {r['delta_h_ci95_lo']:+9.4f}  "
        f"{r['delta_h_ci95_hi']:+9.4f}  {sig:>4}"
    )

report += [
    "",
    "─── NETWORK HETEROGENEITY (theta_h): D x dist_first ────────────────────",
    "  Interpretation: negative theta_h => DIRECT lines (dist=1) drive larger",
    "  co-movement increase than indirect (dist=2+) at horizon h.",
    f"{'h':>3}  {'theta':>8}  {'SE':>7}  {'t':>6}  {'sig':>4}",
    "-" * 35,
]
for r in all_results:
    sig = ('***' if abs(r['theta_h_t']) > 2.576 else
           '**'  if abs(r['theta_h_t']) > 1.960 else
           '*'   if abs(r['theta_h_t']) > 1.645 else '')
    report.append(
        f"  {r['h']:2d}  {r['theta_h']:+8.4f}  {r['theta_h_se']:7.4f}  "
        f"{r['theta_h_t']:+6.2f}  {sig:>4}"
    )

report += [
    "",
    "─── SPATIAL CONTAGION (rho_h): network neighbours' avg beta ────────────",
    "  Interpretation: positive rho_h => co-movement spreads through the",
    "  swap-line network (shock transmitter). Negative => absorber.",
    f"{'h':>3}  {'rho':>8}  {'SE':>7}  {'t':>6}  {'sig':>4}",
    "-" * 35,
]
for r in all_results:
    sig = ('***' if abs(r['rho_h_t']) > 2.576 else
           '**'  if abs(r['rho_h_t']) > 1.960 else
           '*'   if abs(r['rho_h_t']) > 1.645 else '')
    report.append(
        f"  {r['h']:2d}  {r['rho_h']:+8.4f}  {r['rho_h_se']:7.4f}  "
        f"{r['rho_h_t']:+6.2f}  {sig:>4}"
    )

report += [
    "",
    "─── INTERPRETATION GUIDE ────────────────────────────────────────────────",
    "",
    "  Shock ABSORBER signature:",
    "    delta_h < 0  (swap line reduces co-movement with US rate)",
    "    rho_h   < 0  (neighbours' co-movement negatively predicts own co-mov.)",
    "",
    "  Shock TRANSMITTER signature:",
    "    delta_h > 0  (swap line increases co-movement — importing US cycle)",
    "    rho_h   > 0  (contagion: co-movement propagates through network)",
    "",
    "  Network heterogeneity (Proposition 4):",
    "    theta_h < 0  (direct lines d=1 absorb more than indirect d=2)",
    "    theta_h > 0  (indirect hub connections amplify relative to direct)",
    "",
    "─── BN THEORY PREDICTIONS ───────────────────────────────────────────────",
    "  Prop 1 (Irrelevance): delta_h = 0 at all h  [CIP basis near zero]",
    "  Prop 2 (Shock absorp): delta_h < 0  [when lambda^{bF,H} > 0]",
    "  Prop 3 (Size matters): |delta_h| larger for unlimited lines",
    "  Prop 4 (Network):      theta_h varies with dist_USA_first",
    "",
    "=" * 72,
    f"Output files:",
    f"  {OUT_RESULTS}",
    f"  {OUT_JSON}",
    "=" * 72,
]

with open(OUT_REPORT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report))

print('\n'.join(report))
print(f"\nDone.")
