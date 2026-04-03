"""
jk_shock_lp.py
==============
Shock-identified local projections using the Jarocinski-Karadi monthly
surprise series.

Purpose:
  Test whether countries with direct or indirect access to the Fed swap-line
  network respond differently to US monetary shocks once we absorb country and
  month fixed effects.

Design:
  y_{i,t+h} = r_{i,t+h} - r_{i,t-1}
            = alpha_i + gamma_t
            + beta_h  * (shock_t x direct_now_{i,t})
            + theta_h * (shock_t x indirect_now_{i,t})
            + phi_h   * r_{i,t-1}
            + eps_{i,t+h}

where:
  - direct_now = 1 if dist_USA == 1 in month t
  - indirect_now = 1 if dist_USA >= 2 in month t
  - shock_t is one of the Jarocinski-Karadi monthly components

Implementation:
  - pandas for data handling
  - linearmodels.PanelOLS for two-way fixed effects
  - standard errors clustered by country

Outputs:
  jk_shock_lp_results.csv
  jk_shock_lp_report.txt

Run:
  python -X utf8 jk_shock_lp.py
"""

from pathlib import Path

import pandas as pd
from linearmodels.panel import PanelOLS


SCRIPT_DIR = Path(__file__).resolve().parent
PANEL_FILE = SCRIPT_DIR / "panel_master.csv"
SHOCK_FILE = SCRIPT_DIR / "jk_shocks_panel.csv"
OUT_RESULTS = SCRIPT_DIR / "jk_shock_lp_results.csv"
OUT_REPORT = SCRIPT_DIR / "jk_shock_lp_report.txt"

MAX_HORIZON = 12
SELECTED_HORIZONS = (0, 1, 3, 6, 12)
EXCL_ISOS = {"CAN", "MEX", "USA", "EA"}

SHOCK_LABELS = {
    "MP_pm": "Monetary-policy shock (path-factor decomposition)",
    "CBI_pm": "Central-bank information shock (path-factor decomposition)",
    "MP_median": "Monetary-policy shock (median decomposition)",
    "CBI_median": "Central-bank information shock (median decomposition)",
}


def load_analysis_panel():
    panel = pd.read_csv(PANEL_FILE)
    shocks = pd.read_csv(SHOCK_FILE)

    panel["ym"] = pd.to_numeric(panel["ym"], errors="coerce")
    shocks["ym"] = pd.to_numeric(shocks["ym"], errors="coerce")

    keep_cols = ["ym", *SHOCK_LABELS.keys()]
    df = panel.merge(shocks[keep_cols], on="ym", how="left")

    df["rate_3m"] = pd.to_numeric(df["rate_3m"], errors="coerce")
    df["dist_USA_num"] = pd.to_numeric(df["dist_USA"], errors="coerce")
    df["ym"] = df["ym"].astype("Int64")

    df = df[df["iso3"].notna()].copy()
    df = df[~df["iso3"].isin(EXCL_ISOS)].copy()
    df = df[df["rate_3m"].notna()].copy()

    df["direct_now"] = (df["dist_USA_num"] == 1).astype(int)
    df["indirect_now"] = df["dist_USA_num"].ge(2).fillna(False).astype(int)

    df = df.sort_values(["iso3", "ym"]).copy()
    df["rate_lag1"] = df.groupby("iso3")["rate_3m"].shift(1)

    for shock in SHOCK_LABELS:
        df[shock] = pd.to_numeric(df[shock], errors="coerce").fillna(0.0)
        df[f"{shock}_direct"] = df[shock] * df["direct_now"]
        df[f"{shock}_indirect"] = df[shock] * df["indirect_now"]

    return df


def run_lp(df, shock_name, horizon):
    cols = [
        "iso3",
        "ym",
        "rate_3m",
        "rate_lag1",
        f"{shock_name}_direct",
        f"{shock_name}_indirect",
    ]
    tmp = df[cols].copy()
    tmp["rate_future"] = tmp.groupby("iso3")["rate_3m"].shift(-horizon)
    tmp["y"] = tmp["rate_future"] - tmp["rate_lag1"]
    tmp = tmp.dropna(subset=["y", "rate_lag1"])

    if tmp.empty:
        return None

    tmp = tmp.set_index(["iso3", "ym"])
    exog = tmp[[f"{shock_name}_direct", f"{shock_name}_indirect", "rate_lag1"]]

    model = PanelOLS(
        tmp["y"],
        exog,
        entity_effects=True,
        time_effects=True,
        drop_absorbed=True,
    )
    res = model.fit(cov_type="clustered", cluster_entity=True)

    out = {
        "shock": shock_name,
        "shock_label": SHOCK_LABELS[shock_name],
        "h": horizon,
        "n_obs": int(res.nobs),
        "n_countries": int(tmp.index.get_level_values(0).nunique()),
    }

    for var, stem in (
        (f"{shock_name}_direct", "direct"),
        (f"{shock_name}_indirect", "indirect"),
        ("rate_lag1", "lag_rate"),
    ):
        coef = float(res.params[var])
        se = float(res.std_errors[var])
        tstat = float(res.tstats[var])
        out[f"coef_{stem}"] = round(coef, 6)
        out[f"se_{stem}"] = round(se, 6)
        out[f"t_{stem}"] = round(tstat, 3)
        out[f"ci95_lo_{stem}"] = round(coef - 1.96 * se, 6)
        out[f"ci95_hi_{stem}"] = round(coef + 1.96 * se, 6)

    return out


def build_report(df_results, df):
    lines = [
        "=" * 72,
        "JK SHOCK-IDENTIFIED LOCAL PROJECTIONS - REPORT",
        "Liquidity Lines and the Global Financial Cycle",
        "=" * 72,
        "",
        "Design:",
        "  y_{i,t+h} = r_{i,t+h} - r_{i,t-1}",
        "            = alpha_i + gamma_t",
        "            + beta_h  * (shock_t x direct_now_{i,t})",
        "            + theta_h * (shock_t x indirect_now_{i,t})",
        "            + phi_h   * r_{i,t-1}",
        "            + eps_{i,t+h}",
        "",
        "Sample restrictions:",
        "  - Countries with usable monthly short-rate data",
        "  - Excludes CAN, MEX, USA, and EA",
        "  - direct_now = 1 if dist_USA == 1",
        "  - indirect_now = 1 if dist_USA >= 2",
        "",
        f"Base sample countries: {df['iso3'].nunique()}",
        f"Base sample rows: {len(df):,}",
        f"Rows with direct Fed access: {int(df['direct_now'].sum()):,}",
        f"Rows with indirect network access: {int(df['indirect_now'].sum()):,}",
        "",
    ]

    for shock_name, label in SHOCK_LABELS.items():
        subset = df_results[df_results["shock"] == shock_name].copy()
        lines.extend(
            [
                "-" * 72,
                f"{shock_name}: {label}",
                f"{'h':>3}  {'direct':>9}  {'t(dir)':>7}  {'indirect':>10}  {'t(ind)':>7}  {'n':>6}",
                "-" * 72,
            ]
        )
        for h in SELECTED_HORIZONS:
            row = subset.loc[subset["h"] == h].iloc[0]
            lines.append(
                f"{h:>3}  {row['coef_direct']:+9.3f}  {row['t_direct']:+7.2f}  "
                f"{row['coef_indirect']:+10.3f}  {row['t_indirect']:+7.2f}  "
                f"{int(row['n_obs']):>6}"
            )
        lines.append("")

    mp = df_results[df_results["shock"].isin(["MP_pm", "MP_median"])]
    cbi = df_results[df_results["shock"].isin(["CBI_pm", "CBI_median"])]
    short_mp = mp[mp["h"].isin([0, 1, 3])]
    short_cbi = cbi[cbi["h"].isin([0, 1])]

    mp_support = short_mp[
        (short_mp["coef_direct"] < 0) & (short_mp["t_direct"] <= -1.96)
    ]
    cbi_warning = short_cbi[
        (short_cbi["coef_direct"] > 0) & (short_cbi["t_direct"] >= 1.96)
    ]
    strongest_mp = mp.loc[mp["t_direct"].abs().idxmax()]
    strongest_cbi = cbi.loc[cbi["t_direct"].abs().idxmax()]

    lines.extend(
        [
            "-" * 72,
            "Editorial readout",
            "-" * 72,
            (
                "Monetary-policy components (MP_pm, MP_median) are directionally "
                "negative for direct-access countries at many horizons, but the "
                "estimates remain too imprecise to strengthen the paper's causal "
                "story."
            ),
            (
                "Strongest direct monetary-policy coefficient: "
                f"{strongest_mp['shock']} at h={int(strongest_mp['h'])}, "
                f"coef={strongest_mp['coef_direct']:+.3f}, "
                f"t={strongest_mp['t_direct']:+.2f}."
            ),
            (
                "Information-shock components are a warning sign rather than a "
                "confirmation: the direct coefficient turns positive on impact "
                "for the median decomposition, which looks more like information "
                "effects than clean liquidity insurance."
            ),
            (
                "Strongest direct information-shock coefficient: "
                f"{strongest_cbi['shock']} at h={int(strongest_cbi['h'])}, "
                f"coef={strongest_cbi['coef_direct']:+.3f}, "
                f"t={strongest_cbi['t_direct']:+.2f}."
            ),
        ]
    )

    if mp_support.empty:
        lines.append(
            "No short-horizon monetary-policy interaction reaches conventional "
            "statistical significance in the absorber direction."
        )
    if not cbi_warning.empty:
        lines.append(
            "At least one short-horizon information-shock interaction is positive "
            "and statistically significant for direct-access countries."
        )

    lines.extend(
        [
            "",
            "Recommendation:",
            (
                "Keep the JK shock design out of the main draft for now. Revisit "
                "it only after tightening the design with cleaner outcome "
                "construction, CIP-basis controls, or a narrower event sample."
            ),
            "",
            f"Saved results: {OUT_RESULTS}",
        ]
    )

    return "\n".join(lines) + "\n"


def main():
    df = load_analysis_panel()
    results = []

    print("Running JK shock LPs...", flush=True)
    for shock_name in SHOCK_LABELS:
        for horizon in range(MAX_HORIZON + 1):
            out = run_lp(df, shock_name, horizon)
            if out is None:
                continue
            results.append(out)
            print(
                f"  {shock_name:10s} h={horizon:2d}  "
                f"direct={out['coef_direct']:+.3f} (t={out['t_direct']:+.2f})  "
                f"indirect={out['coef_indirect']:+.3f} (t={out['t_indirect']:+.2f})",
                flush=True,
            )

    df_results = pd.DataFrame(results)
    df_results.to_csv(OUT_RESULTS, index=False)

    report = build_report(df_results, df)
    OUT_REPORT.write_text(report, encoding="utf-8")

    print(f"Saved: {OUT_RESULTS}", flush=True)
    print(f"Saved: {OUT_REPORT}", flush=True)


if __name__ == "__main__":
    main()
