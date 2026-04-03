"""
download_rates.py
=================
Downloads 3-month interest rates for ~55 countries from FRED API.
Output: panel CSV with ISO3 country codes as columns, monthly dates as rows.
        Covers Jan 2000 – Dec 2025 (aligned with Bahaj-Reis network panel).

Usage:
    python download_rates.py

Outputs (in same directory):
    rates_raw.csv          — one column per country, monthly
    rates_long.csv         — tidy (date, ISO3, rate)
    rates_coverage.csv     — which countries were found, which series used
    rates_missing.csv      — countries attempted but not found on FRED

Author: Auto-generated for SwapLines_Paper project, 2026-03-31
"""

import os
import time
import requests
import pandas as pd

# ── Configuration ──────────────────────────────────────────────────────────────
FRED_API_KEY  = "2706decbb2ba10064336466163e84686"
FRED_BASE_URL = "https://api.stlouisfed.org/fred/series/observations"
START_DATE    = "2000-01-01"
END_DATE      = "2025-12-31"
SLEEP_BETWEEN = 0.12           # seconds between API calls (FRED limit: 120/min)
OUTPUT_DIR    = os.path.dirname(os.path.abspath(__file__))

# ── Country → FRED series mapping ──────────────────────────────────────────────
# Strategy:
#   primary   = OECD 3-month interbank rate (IR3TIB01 series, from BIS/OECD via FRED)
#   fallback  = IMF IFS 3-month money market or T-bill rate
#   note      = explanation where series differs from textbook 3-month rate
#
# Euro-area members share the ECB rate since Jan 1999; we use IR3TIB01EZM156N
# for all EA members and individual pre-1999 series when available.

COUNTRIES = {
    # ── G10 + OECD core ─────────────────────────────────────────────────────
    "USA": {
        "primary":  "IR3TIB01USM156N",
        "fallback": "DTB3",
        "note":     "OECD 3M interbank; fallback = 3M T-bill (DTB3)"
    },
    "GBR": {
        "primary":  "IR3TIB01GBM156N",
        "fallback": "IR3TIB01GBM156N",
        "note":     "OECD 3M interbank"
    },
    "JPN": {
        "primary":  "IR3TIB01JPM156N",
        "fallback": "INTGSFJPM193N",
        "note":     "OECD 3M interbank"
    },
    "CAN": {
        "primary":  "IR3TIB01CAM156N",
        "fallback": "IR3TIB01CAM156N",
        "note":     "OECD 3M interbank"
    },
    "CHE": {
        "primary":  "IR3TIB01CHM156N",
        "fallback": "IR3TIB01CHM156N",
        "note":     "OECD 3M interbank"
    },
    "AUS": {
        "primary":  "IR3TIB01AUM156N",
        "fallback": "IR3TIB01AUM156N",
        "note":     "OECD 3M interbank"
    },
    "NZL": {
        "primary":  "IR3TIB01NZM156N",
        "fallback": "IR3TIB01NZM156N",
        "note":     "OECD 3M interbank"
    },
    "SWE": {
        "primary":  "IR3TIB01SEM156N",
        "fallback": "IR3TIB01SEM156N",
        "note":     "OECD 3M interbank"
    },
    "NOR": {
        "primary":  "IR3TIB01NOM156N",
        "fallback": "IR3TIB01NOM156N",
        "note":     "OECD 3M interbank"
    },
    "DNK": {
        "primary":  "IR3TIB01DKM156N",
        "fallback": "IR3TIB01DKM156N",
        "note":     "OECD 3M interbank"
    },
    "ISL": {
        "primary":  "IR3TIB01ISM156N",
        "fallback": "IR3TIB01ISM156N",
        "note":     "OECD 3M interbank"
    },
    # ── Euro Area (single ECB rate for all members) ─────────────────────────
    # EA is treated as a single entity in the Bahaj-Reis network data.
    # Individual EA country rates are included as supplementary.
    "EA":  {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01EZM156N",
        "note":     "Euro Area 3M EURIBOR"
    },
    "DEU": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01DEM156N",
        "note":     "EA rate; pre-1999 fallback = German DM interbank"
    },
    "FRA": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01FRM156N",
        "note":     "EA rate; pre-1999 fallback = French franc interbank"
    },
    "ITA": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01ITM156N",
        "note":     "EA rate"
    },
    "ESP": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01ESM156N",
        "note":     "EA rate"
    },
    "NLD": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01NLM156N",
        "note":     "EA rate"
    },
    "BEL": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01BEM156N",
        "note":     "EA rate"
    },
    "AUT": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01ATM156N",
        "note":     "EA rate"
    },
    "FIN": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01FIM156N",
        "note":     "EA rate"
    },
    "PRT": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01PTM156N",
        "note":     "EA rate"
    },
    "IRL": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01IEM156N",
        "note":     "EA rate"
    },
    "GRC": {
        "primary":  "IR3TIB01EZM156N",
        "fallback": "IR3TIB01GRM156N",
        "note":     "EA rate (Greece joined Jan 2001)"
    },
    # ── Non-EA OECD ──────────────────────────────────────────────────────────
    "KOR": {
        "primary":  "IR3TIB01KRM156N",
        "fallback": "INTGSTORM193N",
        "note":     "OECD 3M interbank"
    },
    "MEX": {
        "primary":  "IR3TIB01MXM156N",
        "fallback": "INTGSTMXM193N",
        "note":     "OECD 3M interbank"
    },
    "POL": {
        "primary":  "IR3TIB01PLM156N",
        "fallback": "INTGSTPLM193N",
        "note":     "OECD 3M interbank"
    },
    "CZE": {
        "primary":  "IR3TIB01CZM156N",
        "fallback": "INTGSTCZM193N",
        "note":     "OECD 3M interbank"
    },
    "HUN": {
        "primary":  "IR3TIB01HUM156N",
        "fallback": "INTGSTHU193N",
        "note":     "OECD 3M interbank"
    },
    "TUR": {
        "primary":  "IR3TIB01TRM156N",
        "fallback": "INTGSTTUM193N",
        "note":     "OECD 3M interbank"
    },
    "CHL": {
        "primary":  "IR3TIB01CLM156N",
        "fallback": "INTGSTCLM193N",
        "note":     "OECD 3M interbank (member since 2010)"
    },
    "ISR": {
        "primary":  "IR3TIB01ILM156N",
        "fallback": "INTGSTILM193N",
        "note":     "OECD 3M interbank"
    },
    # ── Emerging markets (IMF IFS / BIS via FRED) ────────────────────────────
    "CHN": {
        "primary":  "IR3TIB01CNM156N",
        "fallback": "IRSTCI01CNM156N",
        "note":     "OECD 3M interbank (to 2026); fallback = call money rate"
    },
    "IND": {
        "primary":  "INDIR3TIB01STM",
        "fallback": "IRSTCI01INM156N",
        "note":     "OECD 3M interbank (from 2011); fallback = call money"
    },
    "BRA": {
        "primary":  "INTGSTBRM193N",
        "fallback": "BRACBIS3Q",
        "note":     "IFS money market rate"
    },
    "IDN": {
        "primary":  "IR3TIB01IDM156N",
        "fallback": "IR3OBD01IDM156N",
        "note":     "OECD 3M interbank (to 2025); fallback = 3M bank deposit"
    },
    "TUR": {
        "primary":  "IRSTCI01TRM156N",
        "fallback": "IR3TIB01TRM156N",
        "note":     "Call money rate (to 2026); fallback = 3M interbank (to 2008)"
    },
    "RUS": {
        "primary":  "IRSTCI01RUM156N",
        "fallback": "IR3TIB01RUM156N",
        "note":     "Call money rate (to 2025); fallback = 3M interbank (gaps post-2022)"
    },
    "ZAF": {
        "primary":  "INTGSTZAM193N",
        "fallback": "INTGSTZAM193N",
        "note":     "IFS money market rate"
    },
    "SAU": {
        "primary":  "INTGSTSAM193N",
        "fallback": "INTGSTSAM193N",
        "note":     "IFS money market rate"
    },
    # ── Countries not on FRED — need BIS supplemental download ──────────────
    # THA, MYS, SGP, HKG, ARG, PHL, PAK, NGA, EGY, QAT, ARE, KAZ, UKR,
    # SRB, ALB, MNG, LKA → see download_rates_bis.py for these
}

# ── ISO3 → ISO2 crosswalk (for merging with network data) ─────────────────────
ISO3_TO_ISO2 = {
    "USA": "US", "GBR": "GB", "JPN": "JP", "CAN": "CA", "CHE": "CH",
    "AUS": "AU", "NZL": "NZ", "SWE": "SE", "NOR": "NO", "DNK": "DK",
    "ISL": "IS", "EA": "EA",
    "DEU": "DE", "FRA": "FR", "ITA": "IT", "ESP": "ES", "NLD": "NL",
    "BEL": "BE", "AUT": "AT", "FIN": "FI", "PRT": "PT", "IRL": "IE",
    "GRC": "GR",
    "KOR": "KR", "MEX": "MX", "POL": "PL", "CZE": "CZ", "HUN": "HU",
    "TUR": "TR", "CHL": "CL", "ISR": "IL",
    "CHN": "CN", "IND": "IN", "BRA": "BR", "IDN": "ID", "THA": "TH",
    "MYS": "MY", "SGP": "SG", "HKG": "HK", "ARG": "AR", "ZAF": "ZA",
    "RUS": "RU", "PHL": "PH", "PAK": "PK", "NGA": "NG", "EGY": "EG",
    "QAT": "QA", "ARE": "AE", "SAU": "SA", "KAZ": "KZ", "UKR": "UA",
    "SRB": "RS", "ALB": "AL", "MNG": "MN", "LKA": "LK",
}


# ── FRED API helper ─────────────────────────────────────────────────────────────
def fetch_series(series_id: str) -> pd.Series | None:
    """
    Downloads a FRED series and returns a monthly pd.Series indexed by date.
    Returns None if the series is not found or has no data in the sample window.
    """
    params = {
        "series_id":        series_id,
        "api_key":          FRED_API_KEY,
        "file_type":        "json",
        "observation_start": START_DATE,
        "observation_end":  END_DATE,
        "frequency":        "m",          # monthly
        "aggregation_method": "avg",      # average within month
        "units":            "lin",        # levels (not logs or growth)
    }
    try:
        resp = requests.get(FRED_BASE_URL, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        obs = data.get("observations", [])
        if not obs:
            return None
        records = {}
        for o in obs:
            if o["value"] == ".":        # FRED uses "." for missing
                continue
            records[pd.to_datetime(o["date"])] = float(o["value"])
        if not records:
            return None
        s = pd.Series(records, name=series_id)
        s.index = pd.DatetimeIndex(s.index).to_period("M").to_timestamp("M")
        return s
    except Exception as e:
        print(f"    ERROR fetching {series_id}: {e}")
        return None


# ── Main download loop ─────────────────────────────────────────────────────────
def main():
    print("=" * 60)
    print("FRED Interest Rate Download")
    print(f"  Countries targeted : {len(COUNTRIES)}")
    print(f"  Sample             : {START_DATE} to {END_DATE}")
    print("=" * 60)

    # Target date index: monthly, end-of-month
    target_idx = pd.date_range(START_DATE, END_DATE, freq="ME")

    results      = {}   # ISO3 → pd.Series (monthly rate)
    coverage_log = []   # one row per country
    missing      = []   # ISO3 codes where BOTH primary and fallback failed

    for iso3, info in COUNTRIES.items():
        primary  = info["primary"]
        fallback = info["fallback"]
        note     = info["note"]

        print(f"\n[{iso3}]  primary={primary}")
        s = fetch_series(primary)
        time.sleep(SLEEP_BETWEEN)

        series_used = primary
        status      = "primary"

        if s is None or len(s) < 12:
            if fallback != primary:
                print(f"       → primary empty/short; trying fallback={fallback}")
                s = fetch_series(fallback)
                time.sleep(SLEEP_BETWEEN)
                series_used = fallback
                status      = "fallback"
            if s is None or len(s) < 12:
                print(f"       ✗ NO DATA")
                missing.append(iso3)
                coverage_log.append({
                    "iso3": iso3, "iso2": ISO3_TO_ISO2.get(iso3, ""),
                    "status": "MISSING", "series_used": "",
                    "n_obs": 0, "first_obs": "", "last_obs": "", "note": note
                })
                continue

        # Reindex to target monthly index, forward-fill up to 1 month (for end-of-month alignment)
        s_aligned = s.reindex(target_idx, method="nearest", tolerance=pd.Timedelta("31D"))
        n_obs     = s_aligned.notna().sum()
        first_obs = s_aligned.first_valid_index()
        last_obs  = s_aligned.last_valid_index()

        print(f"       ✓ {status}: {n_obs} obs  ({first_obs:%Y-%m} → {last_obs:%Y-%m})")

        results[iso3] = s_aligned
        coverage_log.append({
            "iso3":       iso3,
            "iso2":       ISO3_TO_ISO2.get(iso3, ""),
            "status":     status,
            "series_used": series_used,
            "n_obs":      n_obs,
            "first_obs":  str(first_obs)[:7] if first_obs else "",
            "last_obs":   str(last_obs)[:7]  if last_obs  else "",
            "note":       note,
        })

    # ── Assemble wide panel ─────────────────────────────────────────────────
    df_wide = pd.DataFrame(results, index=target_idx)
    df_wide.index.name = "date"
    df_wide.index = df_wide.index.strftime("%Y-%m")

    # ── Long format ─────────────────────────────────────────────────────────
    df_long = (
        df_wide.reset_index()
               .melt(id_vars="date", var_name="iso3", value_name="rate_3m")
               .dropna(subset=["rate_3m"])
               .sort_values(["iso3", "date"])
               .reset_index(drop=True)
    )
    df_long["iso2"] = df_long["iso3"].map(ISO3_TO_ISO2)

    # ── Coverage report ─────────────────────────────────────────────────────
    df_cov  = pd.DataFrame(coverage_log)
    df_miss = pd.DataFrame({"iso3": missing})

    # ── Save ────────────────────────────────────────────────────────────────
    wide_path = os.path.join(OUTPUT_DIR, "rates_raw.csv")
    long_path = os.path.join(OUTPUT_DIR, "rates_long.csv")
    cov_path  = os.path.join(OUTPUT_DIR, "rates_coverage.csv")
    miss_path = os.path.join(OUTPUT_DIR, "rates_missing.csv")

    df_wide.to_csv(wide_path)
    df_long.to_csv(long_path, index=False)
    df_cov.to_csv(cov_path, index=False)
    df_miss.to_csv(miss_path, index=False)

    # ── Summary ─────────────────────────────────────────────────────────────
    n_found   = len(results)
    n_missing = len(missing)
    print("\n" + "=" * 60)
    print("DOWNLOAD COMPLETE")
    print(f"  Found   : {n_found} countries")
    print(f"  Missing : {n_missing} countries → {missing}")
    print(f"\n  rates_raw.csv      → {wide_path}")
    print(f"  rates_long.csv     → {long_path}")
    print(f"  rates_coverage.csv → {cov_path}")
    print(f"  rates_missing.csv  → {miss_path}")
    print("=" * 60)

    # ── Quick diagnostics ───────────────────────────────────────────────────
    if not df_wide.empty:
        print(f"\nPanel shape : {df_wide.shape}  (months × countries)")
        print(f"Date range  : {df_wide.index[0]} → {df_wide.index[-1]}")
        completeness = df_wide.notna().mean().sort_values(ascending=False)
        print("\nData completeness by country (% of months with data):")
        for iso, pct in completeness.items():
            bar = "█" * int(pct * 20)
            print(f"  {iso:4s} {bar:<20s} {pct*100:.0f}%")

    return df_wide, df_long, df_cov


if __name__ == "__main__":
    df_wide, df_long, df_cov = main()
