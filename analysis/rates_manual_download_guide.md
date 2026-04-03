# Manual Download Guide — Missing Interest Rate Countries
## Last Updated: 2026-04-01

The following 16 treatment-changer countries cannot be retrieved via automated API
(FRED, OECD, BIS) because their interest rate series are not hosted on free APIs.

---

## Priority 1: Most Important for DiD (direct swap-line recipients)

### SGP — Singapore (3-Month SIBOR)
- **Source**: Monetary Authority of Singapore
- **URL**: https://eservices.mas.gov.sg/statistics/msb/release.aspx?tableSetID=I
- **Series**: Table I.8 "Interbank Offer Rates" → 3-Month SIBOR
- **Format**: Excel download
- **Notes**: Monthly, Jan 2000–present

### HKG — Hong Kong (3-Month HIBOR)
- **Source**: Hong Kong Monetary Authority
- **URL**: https://www.hkma.gov.hk/eng/data-publications-and-research/data-and-statistics/daily-monetary-statistics/
- **Series**: 3-Month HIBOR
- **Format**: Excel download, monthly averages
- **Notes**: Monthly, Jan 2000–present

### MYS — Malaysia (3-Month KLIBOR)
- **Source**: Bank Negara Malaysia
- **URL**: https://www.bnm.gov.my/publications/mab
- **Series**: "Monthly Statistical Bulletin" → Table 1.7 Money Market Rates
- **Alt**: Also on BNM API: https://api.bnm.gov.my/public/msb/1.7
- **Format**: JSON or Excel

### THA — Thailand (3-Month BIBOR / RP rate)
- **Source**: Bank of Thailand
- **URL**: https://www.bot.or.th/English/Statistics/FinancialMarkets/InterestRates/
- **Series**: "Interest rates in financial markets" → 3-Month BIBOR or BOT policy rate
- **Format**: Excel download

---

## Priority 2: Important for indirect effects (d≥2 treatment changers)

### ARG — Argentina (Call Money / Badlar rate)
- **Source**: Banco Central de la República Argentina
- **URL**: https://www.bcra.gob.ar/PublicacionesEstadisticas/Datos_estadisticos_i.asp
- **Series**: Tasa Badlar bancos privados (monthly average)
- **Notes**: High volatility; use with care for comparisons

### UKR — Ukraine (Interbank rate)
- **Source**: National Bank of Ukraine
- **URL**: https://bank.gov.ua/en/statistic/sector-financial/data-sector-financial#3
- **Series**: Interbank market (overnight weighted average → use as proxy)

### KAZ — Kazakhstan (TONIA / policy rate)
- **Source**: National Bank of Kazakhstan
- **URL**: https://www.nationalbank.kz/en/news/monetary_policy/base-interest-rate
- **Series**: Base interest rate (monthly)

### SRB — Serbia (BELIBOR 3M or NBS key rate)
- **Source**: National Bank of Serbia
- **URL**: https://www.nbs.rs/en/financial_institutions/monetary_statistics/index.jsp
- **Series**: BELIBOR 3-Month or NBS key policy rate

---

## Priority 3: Smaller/more peripheral countries

### ALB — Albania
- Bank of Albania: https://www.bankofalbania.org/Statistics/

### ARE — UAE
- Central Bank UAE: https://www.centralbank.ae/en/statistics
- **Note**: UAE rates closely track USD (currency peg) → can approximate with US rate

### BLR — Belarus
- National Bank of Belarus: https://www.nbrb.by/statistics/MonetaryPolicyInstruments/
- **Note**: Limited monetary autonomy; may be uninformative

### QAT — Qatar
- Qatar Central Bank: https://www.qcb.gov.qa/English/Statistics/

### PAK — Pakistan (T-bill rate)
- State Bank of Pakistan: https://www.sbp.org.pk/stats/index2.asp

### LKA — Sri Lanka
- Central Bank of Sri Lanka: https://www.cbsl.gov.lk/en/statistics/economic-indicators/interest-rates

### MNG — Mongolia
- Bank of Mongolia: https://www.mongolbank.mn/eng/p/35

### UZB — Uzbekistan
- Central Bank of Uzbekistan: https://cbu.uz/en/statistics/

---

## Quick-Copy FRED Addition (After Manual Download)

Once downloaded, add to `rates_raw_full.csv` by running:

```python
import pandas as pd

df = pd.read_csv('rates_raw_full.csv', index_col=0)

# Example: add Singapore SIBOR
sg_data = pd.read_excel('SGP_SIBOR_3M.xlsx', index_col=0, parse_dates=True)
sg_monthly = sg_data['3M SIBOR'].resample('ME').mean()
df['SGP'] = sg_monthly.reindex(pd.DatetimeIndex(df.index + '-01') + pd.offsets.MonthEnd(0))

df.to_csv('rates_raw_full.csv')
```

---

## Assessment for the Paper

**Good news**: The 13 treatment changers currently covered include all the MOST IMPORTANT
ones for the main Fed swap-line result:

| Country | Distance change | Importance |
|---------|----------------|------------|
| AUS | 4→3→2→1 | High — one of the C5 standing lines |
| KOR | 3→2→1 | High — major 2008 Fed recipient |
| NZL | 5→4→3→2→1 | High — C5 standing line |
| DNK | 2→1 | High — ECB intermediary then direct |
| NOR | 2→1 | High — similar to Denmark |
| SWE | 2→1 | High — similar to Denmark |
| ISL | 4→3→2 | Medium — 2008 GFC |
| IDN | 3→2→1 | Medium — BoK then PBoC intermediary |
| CHN | 3→2 | Medium — enters via EA intermediary |
| BRA | 4→3→1 | Medium |
| TUR | 5→4→3→2 | Medium |
| CHL | 3→1 | Medium |
| IND | 4→2 | Lower — 2011 obs only |

The 16 missing changers are mostly at d≥2 or d≥3 (ASEAN/Central Asia/Balkans)
and are more relevant for the **indirect effect / network transmission** analysis
than the primary absorption test.

**Recommendation**: Proceed with 38 FRED countries for first-pass regressions.
Add SGP, HKG, MYS, THA for the mechanism/heterogeneity section (manually, ~1 hour
per country from central bank websites).
