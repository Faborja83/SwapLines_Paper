"""
download_rates_bis.py
=====================
Downloads 3-month/short-term interest rates for countries NOT covered by FRED.
Uses the BIS Data Portal API (free, no key required).

Target countries (all in Bahaj-Reis network data but missing from FRED):
  THA, MYS, SGP, HKG, ARG, PHL, PAK, NGA, EGY, QAT, ARE,
  KAZ, UKR, SRB, ALB, MNG, LKA

BIS endpoint: https://data.bis.org/api/data/{dataset}/{query}?format=csv&startPeriod=...
Dataset used: WS_CBPOL_D (central bank policy rates — daily → aggregate monthly)
              WS_CBPOL_M (central bank policy rates — monthly, where available)

Note: Policy rates are not identical to 3-month interbank rates, but for most
of these countries policy rates are the best available monthly proxy on a
publicly accessible API.  Where money-market / 3M T-bill rates are available
from BIS, those are preferred.

Outputs (appended to FRED files):
    rates_raw_full.csv      — wide panel including BIS countries
    rates_long_full.csv     — tidy format including BIS countries
    rates_source.csv        — which source (FRED/BIS) used per country

Run AFTER download_rates.py (reads rates_raw.csv as base).

Usage:
    python download_rates_bis.py

Author: Auto-generated for SwapLines_Paper project, 2026-04-01
"""

import os
import time
import requests
import pandas as pd
import io

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
START_DATE = "2000-01"
END_DATE   = "2025-12"

# ── BIS WebStat API helpers ────────────────────────────────────────────────────
BIS_BASE  = "https://data.bis.org/api/data"

# BIS SDMX dataset + series key for central bank policy rates
# Format: {FREQ}.{COUNTRY_ISO2}.{RATE_TYPE}
# WS_CBPOL = central bank policy rate (good monthly proxy for short-term rates)

BIS_COUNTRIES = {
    # ISO3 : (BIS ISO2, description)
    "THA":  ("TH", "Thailand"),
    "MYS":  ("MY", "Malaysia"),
    "SGP":  ("SG", "Singapore"),
    "HKG":  ("HK", "Hong Kong SAR"),
    "ARG":  ("AR", "Argentina"),
    "PHL":  ("PH", "Philippines"),
    "PAK":  ("PK", "Pakistan"),
    "NGA":  ("NG", "Nigeria"),
    "EGY":  ("EG", "Egypt"),
    "QAT":  ("QA", "Qatar"),
    "ARE":  ("AE", "UAE"),
    "KAZ":  ("KZ", "Kazakhstan"),
    "UKR":  ("UA", "Ukraine"),
    "SRB":  ("RS", "Serbia"),
    "ALB":  ("AL", "Albania"),
    "MNG":  ("MN", "Mongolia"),
    "LKA":  ("LK", "Sri Lanka"),
    "VNM":  ("VN", "Vietnam"),
    "BGD":  ("BD", "Bangladesh"),
}

ISO3_TO_ISO2_BIS = {iso3: v[0] for iso3, v in BIS_COUNTRIES.items()}


def fetch_bis_policy_rate(iso2: str, iso3: str) -> pd.Series | None:
    """
    Fetch central bank policy rate from BIS WebStat API.
    Returns monthly pd.Series or None.
    """
    # Try monthly dataset first
    for dataset, freq in [("WS_CBPOL_M", "M"), ("WS_CBPOL_D", "D")]:
        url = f"{BIS_BASE}/{dataset}/M.{iso2}?format=csv&startPeriod={START_DATE}&endPeriod={END_DATE}"
        try:
            resp = requests.get(url, timeout=30)
            if resp.status_code != 200:
                continue
            text = resp.text
            if len(text) < 50 or "No results" in text:
                continue

            # Parse CSV: BIS returns a multi-row header CSV
            df = pd.read_csv(io.StringIO(text), header=0)

            # Find the data row(s) — BIS format varies
            # Typically: columns are dates (YYYY-MM), rows are series
            # Try to find numeric columns
            date_cols = [c for c in df.columns if len(c) == 7 and c[4] == "-"]
            if not date_cols:
                # Try transposed format
                df2 = pd.read_csv(io.StringIO(text), index_col=0, header=None).T
                df2.columns = df2.iloc[0]
                df2 = df2.drop(df2.index[0])
                date_cols = [c for c in df2.columns if isinstance(c, str) and len(c) == 7 and c[4:5] == "-"]
                if date_cols:
                    vals = pd.to_numeric(df2[date_cols].iloc[0], errors="coerce")
                    s = pd.Series(vals.values, index=pd.to_datetime(date_cols + "-01"))
                    s = s.dropna()
                    if len(s) > 12:
                        s.index = s.index + pd.offsets.MonthEnd(0)
                        return s
                continue

            vals = pd.to_numeric(df[date_cols].iloc[0], errors="coerce")
            s = pd.Series(vals.values, index=pd.to_datetime([d + "-01" for d in date_cols]))
            s = s.dropna()
            if len(s) > 12:
                s.index = s.index + pd.offsets.MonthEnd(0)
                return s

        except Exception as e:
            print(f"    BIS error ({dataset}, {iso2}): {e}")
            continue

    return None


def fetch_bis_sdmx(iso2: str) -> pd.Series | None:
    """
    Alternative: fetch via BIS SDMX REST API (JSON format).
    Tries the policy rate dataflow.
    """
    # BIS SDMX 2.1 REST API
    url = (f"https://stats.bis.org/api/v1/data/WS_CBPOL_D/D.{iso2}"
           f"?startPeriod={START_DATE}&endPeriod={END_DATE}&format=jsondata")
    try:
        resp = requests.get(url, timeout=30)
        if resp.status_code != 200:
            return None
        data = resp.json()
        # Navigate SDMX-JSON structure
        ds = data["data"]["dataSets"][0]
        obs = list(ds["series"].values())
        if not obs:
            return None
        observations = obs[0]["observations"]
        # Time dimension values
        time_vals = data["data"]["structure"]["dimensions"]["observation"][0]["values"]
        records = {}
        for idx_str, val_list in observations.items():
            idx = int(idx_str)
            t_id = time_vals[idx]["id"]    # e.g. "2020-01-15"
            val  = val_list[0]
            if val is not None:
                records[pd.to_datetime(t_id)] = float(val)
        if not records:
            return None
        s = pd.Series(records)
        # Resample daily to monthly average
        s = s.resample("ME").mean()
        s = s[(s.index >= pd.Timestamp(START_DATE + "-01")) &
              (s.index <= pd.Timestamp(END_DATE + "-01") + pd.offsets.MonthEnd(0))]
        return s.dropna() if len(s) > 0 else None
    except Exception as e:
        return None


def main():
    print("=" * 60)
    print("BIS Interest Rate Download (supplemental)")
    print(f"  Countries targeted : {len(BIS_COUNTRIES)}")
    print(f"  Sample             : {START_DATE} to {END_DATE}")
    print("=" * 60)

    # Load FRED base
    fred_path = os.path.join(OUTPUT_DIR, "rates_raw.csv")
    if os.path.exists(fred_path):
        df_fred = pd.read_csv(fred_path, index_col=0)
        print(f"\nLoaded FRED base: {df_fred.shape}")
    else:
        df_fred = pd.DataFrame()
        print("WARNING: rates_raw.csv not found — run download_rates.py first")

    target_idx = pd.date_range(
        START_DATE + "-01", END_DATE + "-01", freq="ME"
    )
    target_strs = [d.strftime("%Y-%m") for d in target_idx]

    results_bis = {}
    coverage_log = []

    for iso3, (iso2, name) in BIS_COUNTRIES.items():
        print(f"\n[{iso3}] {name}  (BIS code: {iso2})")

        # Try SDMX JSON API first (more reliable)
        s = fetch_bis_sdmx(iso2)
        time.sleep(0.3)

        source = "BIS-SDMX"
        if s is None or len(s) < 12:
            # Try BIS WebStat CSV
            s = fetch_bis_policy_rate(iso2, iso3)
            source = "BIS-WebStat"
            time.sleep(0.3)

        if s is None or len(s) < 12:
            print(f"       NO DATA from BIS")
            coverage_log.append({"iso3": iso3, "iso2": iso2, "status": "MISSING",
                                  "source": "", "n_obs": 0,
                                  "first_obs": "", "last_obs": "",
                                  "note": "Not available on BIS or FRED"})
            continue

        # Align to target monthly index
        s_aligned = s.reindex(pd.DatetimeIndex(target_idx), method="nearest",
                               tolerance=pd.Timedelta("31D"))
        n_obs = s_aligned.notna().sum()
        first_obs = s_aligned.first_valid_index()
        last_obs  = s_aligned.last_valid_index()
        print(f"       {source}: {n_obs} obs  ({first_obs:%Y-%m} to {last_obs:%Y-%m})")

        results_bis[iso3] = s_aligned.values
        coverage_log.append({
            "iso3": iso3, "iso2": iso2, "status": "found",
            "source": source, "n_obs": n_obs,
            "first_obs": str(first_obs)[:7] if first_obs else "",
            "last_obs":  str(last_obs)[:7]  if last_obs  else "",
            "note": "Policy rate (CB rate, best available for BIS countries)"
        })

    # ── Merge BIS with FRED ─────────────────────────────────────────────────
    df_bis = pd.DataFrame(results_bis, index=target_strs)
    df_bis.index.name = "date"

    if not df_fred.empty:
        # Align indexes
        df_bis = df_bis.reindex(df_fred.index)
        df_full = pd.concat([df_fred, df_bis], axis=1)
        df_full = df_full.loc[:, ~df_full.columns.duplicated()]
    else:
        df_full = df_bis

    # ── Long format ─────────────────────────────────────────────────────────
    df_long_full = (
        df_full.reset_index()
               .melt(id_vars="date", var_name="iso3", value_name="rate_3m")
               .dropna(subset=["rate_3m"])
               .sort_values(["iso3", "date"])
               .reset_index(drop=True)
    )
    # Tag source
    fred_countries = set(df_fred.columns) if not df_fred.empty else set()
    df_long_full["source"] = df_long_full["iso3"].apply(
        lambda x: "FRED" if x in fred_countries else "BIS"
    )

    # ── Coverage summary ─────────────────────────────────────────────────────
    df_cov_bis = pd.DataFrame(coverage_log)

    # ── Save ─────────────────────────────────────────────────────────────────
    df_full.to_csv(os.path.join(OUTPUT_DIR, "rates_raw_full.csv"))
    df_long_full.to_csv(os.path.join(OUTPUT_DIR, "rates_long_full.csv"), index=False)
    df_cov_bis.to_csv(os.path.join(OUTPUT_DIR, "rates_coverage_bis.csv"), index=False)

    # ── Summary ──────────────────────────────────────────────────────────────
    n_found = len(results_bis)
    n_miss  = len(BIS_COUNTRIES) - n_found
    print("\n" + "=" * 60)
    print("BIS DOWNLOAD COMPLETE")
    print(f"  BIS found   : {n_found}")
    print(f"  BIS missing : {n_miss}")
    print(f"  Full panel  : {df_full.shape}  (months x countries)")
    print(f"\n  rates_raw_full.csv   -> {os.path.join(OUTPUT_DIR, 'rates_raw_full.csv')}")
    print(f"  rates_long_full.csv  -> {os.path.join(OUTPUT_DIR, 'rates_long_full.csv')}")
    print("=" * 60)

    # ── Completeness ─────────────────────────────────────────────────────────
    completeness = df_full.notna().mean().sort_values(ascending=False)
    print("\nFull panel completeness (% months with data):")
    for iso, pct in completeness.items():
        bar = "#" * int(pct * 20)
        src = "F" if iso in fred_countries else "B"
        print(f"  [{src}] {iso:4s} {bar:<20s} {pct*100:.0f}%")

    return df_full, df_long_full


if __name__ == "__main__":
    df_full, df_long = main()
