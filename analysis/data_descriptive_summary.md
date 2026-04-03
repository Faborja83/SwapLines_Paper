# Descriptive Data Summary
## Liquidity Lines and the Global Financial Cycle
### Last Updated: 2026-03-31

---

## Executive Summary

The Bahaj-Fuchs-Reis (2024) dataset provides **rich variation** for all four empirical designs:

- **1,642 deals** across 381 country pairs, with clear treatment timing waves (2008-09, 2010, 2014, 2020-21)
- **29 countries** change their `dist_USA` over time — sufficient for staggered DiD
- The network expanded dramatically: mean reachable nodes went from 0.08 (2000) to 23.9 (2021)
- GDP-weighted coverage via USA network grew from 21% (2000) to 76% (2025) at d≤3
- **128 unlimited deals** (7.8%) vs. 1,514 capped — enables unlimited vs. capped heterogeneity test
- USD dominates (743 deals, 45%) but CNY is substantial (158 deals, 9.6%) — enables currency heterogeneity
- 85 countries in the USA bilateral network panel, 312 months (Jan 2000 - Dec 2025)

**Key concern**: 15,068 of 23,088 obs (65%) have MISSING `dist_USA` — these are unconnected countries. This is the control group, not missing data.

---

## Dataset 1: liquidity_lines_0126.csv

### Overview
| Metric | Value |
|--------|-------|
| Total deals | 1,642 |
| Unique source countries | 58 |
| Unique recipient countries | 74 |
| Unique country pairs | 381 |
| Time span | 1978–2026 |

### Deal Type Distribution
| Type | Count | Share |
|------|-------|-------|
| Pooled fund | 767 | 46.7% |
| Reciprocal | 620 | 37.8% |
| Unidirectional | 255 | 15.5% |

**Note for paper**: Pooled funds (e.g., CMIM, FLAR) are multilateral; bilateral deals (reciprocal + unidirectional = 875) are the primary treatment for DiD. Decision needed: include pooled funds as treatment or exclude?

### Framework
| Framework | Count |
|-----------|-------|
| 0 (standalone) | 868 |
| 1 (multilateral framework) | 774 |

### Currency Distribution (Top 10)
| Currency | Count | Share |
|----------|-------|-------|
| USD | 743 | 45.2% |
| CNY | 158 | 9.6% |
| USD/JPY/EUR (multi-currency) | 90 | 5.5% |
| EUR | 82 | 5.0% |
| JPY | 39 | 2.4% |
| CHF | 37 | 2.3% |
| KRW | 36 | 2.2% |
| GBP | 25 | 1.5% |
| USD/JPY | 24 | 1.5% |
| IDR | 23 | 1.4% |

### Unlimited vs. Capped
| Type | Count | Share |
|------|-------|-------|
| Capped (0) | 1,514 | 92.2% |
| Unlimited (1) | 128 | 7.8% |

**Implication**: 128 unlimited deals is sufficient for Proposition 2 (unlimited vs. capped) heterogeneity test, though power may be limited in subsamples.

### Top Source Countries
| Country | Deals |
|---------|-------|
| China | 208 |
| USA | 142 |
| Japan | 119 |
| Indonesia | 93 |
| Singapore | 89 |
| South Korea | 86 |
| Malaysia | 78 |
| Thailand | 77 |
| EA (Euro Area) | 77 |
| Philippines | 69 |

### Top Recipient Countries
| Country | Deals |
|---------|-------|
| China | 193 |
| Japan | 111 |
| Indonesia | 104 |
| Singapore | 97 |
| South Korea | 96 |
| Malaysia | 82 |
| Thailand | 79 |
| Philippines | 72 |
| Lao PDR | 59 |
| Vietnam | 58 |

**Note**: ASEAN dominates both lists due to CMIM multilateral swap network. China is both the largest source and largest recipient — important for RMB network analysis.

### Treatment Timing — Deals by Year

Major activation waves:
| Wave | Years | Total Deals | Key Events |
|------|-------|-------------|------------|
| Pre-crisis baseline | 2000–2007 | 239 | CMIM creation (2000), gradual expansion |
| GFC response | 2008–2009 | 117 | Fed C5 swap lines (Dec 2007), expansion to 14 CBs (Oct 2008) |
| Post-GFC expansion | 2010–2011 | 257 | Major wave: 201 deals in 2010 alone |
| Institutionalization | 2012–2014 | 341 | Standing facilities established; 236 deals in 2014 |
| Steady state | 2015–2019 | 161 | Network maintenance |
| COVID response | 2020–2021 | 333 | Massive reactivation; 240 deals in 2021 |
| Post-COVID | 2022–2026 | 167 | Continued expansion |

**Critical for DiD**: The 2008–2009 and 2020–2021 waves provide the sharpest treatment timing variation. The 2010 and 2014 waves add additional staggered entry.

---

## Dataset 2: network_bilateral2025_USA.csv

### Panel Dimensions
| Metric | Value |
|--------|-------|
| Total observations | 23,088 |
| Unique countries | 85 |
| Time span | Jan 2000 – Dec 2025 |
| Unique year-months | 312 |
| Obs per country | ~272 (unbalanced) |

### Variables
| Variable | Description |
|----------|-------------|
| dist_USA | Shortest-path network distance to USA (1, 2, 3, 4, 5) |
| ceiling_USA | Size cap on swap line (in billions?) |
| reachable_nodes | Number of nodes reachable from this country |
| EA_inter_USA | =1 if Euro Area is intermediary on path to USA |
| UK_inter_USA | =1 if UK is intermediary |
| CHE_inter_USA | =1 if Switzerland is intermediary |
| JPN_inter_USA | =1 if Japan is intermediary |
| USA_inter_USA | Always 0 (USA is endpoint) |
| CHN_inter_EA | =1 if China is intermediary to EA |
| incloseness | In-closeness centrality |
| betweenness | Betweenness centrality |

### Network Distance Distribution (dist_USA)
| Distance | Obs | Share of connected |
|----------|-----|-------------------|
| d=0 (USA itself) | 312 | 3.9% |
| d=1 (direct line) | 2,291 | 28.5% |
| d=2 | 2,368 | 29.5% |
| d=3 | 2,628 | 32.7% |
| d=4 | 408 | 5.1% |
| d=5 | 13 | 0.2% |
| Unconnected (missing) | 15,068 | — |

**Note**: 65% of obs are unconnected. These serve as the **never-treated control group** for CS-DiD. The connected obs span d=1 to d=5 with good variation for heterogeneity analysis.

### Countries with Changing dist_USA (Critical for DiD Identification)
**29 countries** change their network distance over time. This is the treatment variation for Design 1.

| Country | Distance values observed | Interpretation |
|---------|------------------------|---------------|
| AUS | 1, 2, 3, 4 | Rich variation |
| BRA | 1, 3, 4 | Enters/exits |
| CHL | 1, 3 | Sharp jump |
| CHN | 2, 3 | Moderate |
| DNK | 1, 2 | Moderate |
| HKG | 1, 2, 3, 4 | Rich variation |
| IDN | 1, 2, 3 | Moderate |
| IND | 2, 4 | Sharp jump |
| KOR | 1, 2, 3 | Moderate |
| NZL | 1, 2, 3, 4, 5 | Maximum variation |
| SGP | 1, 2, 3, 4 | Rich variation |
| SWE | 1, 2 | Moderate |
| TUR | 2, 3, 4, 5 | Rich variation |

Plus: ALB, ARE, ARG, BLR, ISL, KAZ, LKA, MNG, MYS, NOR, PAK, QAT, SRB, THA, UKR, UZB.

**Assessment**: 29 changers with 85 total countries is excellent for CS-DiD. The never-treated pool (~56 countries) provides robust control groups. Countries like AUS, HKG, NZL, SGP show 4+ distance values — useful for dose-response analysis.

### Network Density Over Time
| Year | Mean reachable nodes |
|------|---------------------|
| 2000 | 0.08 |
| 2005 | 0.72 |
| 2007 | 0.84 |
| 2008 | 1.08 |
| 2009 | 5.31 |
| 2010 | 2.63 |
| 2015 | 17.64 |
| 2020 | 23.52 |
| 2021 | 23.93 |
| 2025 | 21.94 |

**Key pattern**: Massive jump in 2009 (GFC response), continued growth through 2015, stabilization 2020+. The 2009 jump is the sharpest — confirms the GFC as the primary treatment event.

---

## Dataset 3: bilateral_coverageGDP.csv

### Overview
- **312 monthly observations** (Jan 2000 – Dec 2025)
- GDP-weighted cumulative coverage at network distances 0, 1, 2, 3, 5 for USA, CHN, EA networks
- `Dist_noconnection` is always 100 — likely a scaling artifact or reference line

### Network Coverage Evolution (% of world GDP reachable at distance ≤ d)

**USA Network:**
| Date | d=0 | d≤1 | d≤2 | d≤3 | d≤5 |
|------|-----|-----|-----|-----|-----|
| Jan 2000 | 17.3% | 21.1% | 21.1% | 21.1% | 21.1% |
| Jan 2005 | 16.6% | 20.1% | 20.1% | 20.1% | 20.1% |
| Jan 2010 | 14.9% | 44.6% | 65.5% | 66.5% | 66.5% |
| Jan 2015 | 14.3% | 35.5% | 59.9% | 72.9% | 72.9% |
| Jan 2020 | 13.6% | 33.2% | 63.7% | 73.4% | 73.4% |
| Dec 2025 | 13.2% | 36.5% | 68.4% | 76.0% | 76.0% |

**China Network:**
| Date | d=0 | d≤1 | d≤2 | d≤3 |
|------|-----|-----|-----|-----|
| Jan 2000 | 5.6% | 5.6% | 5.6% | 5.6% |
| Jan 2010 | 11.1% | 22.0% | 42.1% | 65.4% |
| Jan 2020 | 16.5% | 50.4% | 73.4% | 73.4% |
| Dec 2025 | 17.7% | 49.6% | 75.1% | 76.0% |

**EA Network:**
| Date | d=0 | d≤1 | d≤2 | d≤3 |
|------|-----|-----|-----|-----|
| Jan 2000 | 15.7% | 15.7% | 15.7% | 15.7% |
| Jan 2010 | 12.9% | 29.5% | 45.7% | 65.5% |
| Jan 2020 | 11.0% | 49.0% | 73.0% | 73.4% |
| Dec 2025 | 10.2% | 48.7% | 75.3% | 76.0% |

**Key findings for the paper**:
1. USA network exploded in 2008-2010 (d≤1 jumped from 20% to 45% of world GDP)
2. China overtook the USA at d≤1 by 2015 (46% vs 36%) — RMB internationalization
3. All three networks converge to ~76% at d≤3 by 2025 — near-complete global coverage
4. The marginal reach of additional distance (d=2 vs d=1) is where most GDP sits — confirms theoretical importance of indirect connections

---

## Implications for Empirical Design

### Design 1 (CS-DiD): FEASIBLE
- 29 countries change treatment status (dist_USA) — good stagger
- ~56 never-treated countries provide control group
- Multiple treatment waves (2008, 2009, 2010, 2014, 2020, 2021)
- **Recommendation**: Define treatment as `dist_USA` first becoming non-missing (entering the network)

### Design 2 (Local Projections × Network Position): FEASIBLE
- Continuous variation in dist_USA (1–5), incloseness, betweenness
- Time-varying network position for 29 countries enables within-country variation
- 312 months provides adequate horizon for LP (h = 0, 3, 6, 12, 24 months)

### Design 3 (Spatial Lag): FEASIBLE
- Adjacency matrix W_t can be constructed from the bilateral network files
- Time-varying W_t available monthly
- Need to decide: binary adjacency vs. weighted (by ceiling_USA)?

### Design 4 (Inflation Disasters): FEASIBLE
- US and EZ estimates available in .dta format
- Key events identifiable: Dec 2007, Oct 2008, May 2010, Mar 2020

---

## Data Limitations and Concerns

1. **Pooled funds dominate**: 767/1642 deals are pooled funds (CMIM, etc.) — these have different activation mechanisms than bilateral swap lines. Need clear treatment definition.

2. **end_date = "12/31/9999"**: Indicates ongoing deals. Not a data error — these are standing facilities. Must be handled correctly in panel construction.

3. **Annual frequency in JST**: The historical parallel (Section 3) is limited to annual data. Modern section uses monthly — magnitudes not directly comparable without adjustment.

4. **Missing interest rate data**: The network data covers 85 countries, but FRED/BIS may not have 3-month rates for all. Data collection phase will determine actual sample size.

5. **.dta format**: Inflation disasters data requires Stata or Python (statsmodels/pandas) to read. No Stata license detected — use Python pandas.read_stata().

---

## Citable Numbers for Section 4 (Data)

> "The Bahaj-Fuchs-Reis (2024) dataset records 1,642 liquidity line agreements across 381 country pairs, involving 58 source and 74 recipient countries, spanning 1978-2026."

> "USD-denominated agreements account for 45% of all deals; CNY accounts for 10%. Of all agreements, 7.8% are unlimited."

> "The USA bilateral swap-line network panel covers 85 countries over 312 months (January 2000 to December 2025). By December 2025, countries within three steps of the USA account for 76% of world GDP."

> "29 countries experience changes in their network distance to the USA over the sample period, providing the treatment timing variation for our staggered difference-in-differences design."

> "The network expanded dramatically during the Global Financial Crisis: mean reachable nodes rose from 0.84 (2007) to 5.31 (2009), and GDP-weighted coverage within one step of the USA jumped from 20% to 45%."
