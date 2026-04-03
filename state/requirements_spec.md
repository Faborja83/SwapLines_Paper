# Requirements Specification
## "Liquidity Lines and the Global Financial Cycle: Shock Absorbers or Shock Transmitters?"
## Last Updated: 2026-03-31

---

## DESIGN DECISIONS (RESOLVED)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Primary outcome | Short-rate co-movement β | Maps directly to BN shadow price λ = i/(1+i); canonical trilemma measure |
| Mechanism outcome | Sovereign spread minus expectations component (residual LP^j) | Isolates BN liquidity premium LP^j from fundamental value F^j |
| Credibility outcome | Inflation disaster probabilities (US/EZ only) | Captures full asset price p^j response |
| Interest rate source | FRED (major economies) + BIS (broad panel) | JST too coarse for modern panel (17 countries, annual) |
| Historical parallel | YES — use GloCoBank (Oxford) when released May 2026 | Superior to Flandreau-Jobst proxy; only 1 month wait |
| Historical strategy | Architect the section NOW; populate with GloCoBank in May | Template ready to receive data; no wasted time |
| Coauthor (Dunia) | Contact after model sketch | Network diffusion component is her natural contribution |

---

## PHASED EXECUTION PLAN

### Phase 1 — Theory (Now → May 2026)
- [ ] BN (2019) liquidity kernel extended to cross-border swap lines (two-country model)
- [ ] López-Pintado network diffusion model on swap-line graph
- [ ] Derive testable predictions: threshold d*, contagion cascades, unlimited vs. capped
- [ ] Write Section 2 (Theory) completely

### Phase 2 — Modern Empirics (Now → May 2026)
- [ ] Collect country 3-month rates: FRED + BIS (~55 countries, monthly, 2000-2025)
- [ ] Collect US monetary surprises: Jarociński-Karadi (2020) or Bauer-Swanson (2023)
- [ ] Build panel: merge Bahaj-Reis network files + interest rates
- [ ] Design 1: Staggered DiD (Callaway-Sant'Anna)
- [ ] Design 2: Local projections × network position
- [ ] Design 3: Spatial lag network contagion regression
- [ ] Design 4: Inflation disaster event study (US-EZ synthetic control)
- [ ] Write Sections 4-6 (Data, Results, Mechanisms) completely

### Phase 3 — Literature + Writing (Now → May 2026)
- [ ] Full literature review
- [ ] Section 1: Introduction (draft)
- [ ] Section 3 TEMPLATE: Historical parallel (shell with empty tables/figures)
- [ ] Section 7: Conclusion (draft)

### Phase 4 — Historical Parallel (May 2026, GloCoBank release)
- [ ] Download GloCoBank bilateral correspondent network data (1870-2000)
- [ ] Match to JST interest rates (17 countries, annual, 1870-1913)
- [ ] Global shock variable: Bank of England rate (pre-1913 analog to Fed funds)
- [ ] Run pre-1913 parallel to Design 1 (staggered DiD) and Design 2 (LP)
- [ ] Test: did countries connected to London's correspondent network absorb or transmit BoE shocks?
- [ ] Populate Section 3 template

### Phase 5 — Full Draft + Circulation (June 2026)
- [ ] Integrate historical section
- [ ] Internal consistency check
- [ ] Contact Dunia López-Pintado (if theory model needs network expertise)
- [ ] Circulate to 2-3 colleagues for feedback

---

## HISTORICAL PARALLEL — PRE-BUILT TEMPLATE STRUCTURE

**When GloCoBank releases (May 2026), this section needs:**

```
Section 3: The Correspondent Banking Era (Pre-1913)

3.1 The Pre-1913 Correspondent Network
    - GloCoBank data: bilateral correspondent relationships, 1870-1913
    - Network construction: same variables as modern panel
      (dist_London, reachable_nodes, centrality measures)
    - [TABLE: Summary statistics — connections, distances, coverage]
    - [FIGURE: Network map 1900 vs. modern swap-line network]

3.2 The Bank of England as the Global Fed
    - BoE Bank Rate as the pre-1913 global monetary shock
    - Justification: Flandreau & Jobst (2005), Accominotti et al. (various)
    - [FIGURE: BoE rate variation 1870-1913]

3.3 Empirical Analysis
    - Outcome: co-movement of country i's short rate with BoE rate
      (parallel to modern β_i)
    - Data: JST Macrohistory (17 countries), supplemented where possible
    - Design: same LP interaction specification as Design 2
      y_{i,t+h} = α_h·BoE_shock_t + β_h·(BoE_shock_t × network_dist_i) + controls
    - [TABLE: LP results — historical vs. modern comparison]

3.4 Mechanism Persistence
    - Compare β_h coefficients: 1870-1913 vs. 2000-2025
    - If mechanism is structural (not institutional), coefficients should be similar
    - Interpretation: the absorption/transmission dichotomy is not a feature of
      central banking — it is a property of ANY international liquidity network
```

---

## MUST (Non-Negotiable)

| ID  | Requirement | Clarity | Notes |
|-----|-------------|---------|-------|
| M1  | Enter Rey (2013) trilemma-vs-dilemma debate with causal evidence | CLEAR | Core framing for top-5 |
| M2  | Use Bahaj-Reis (2024) liquidity lines dataset as primary source | CLEAR | First-mover advantage |
| M3  | Staggered DiD (Callaway-Sant'Anna 2021) | CLEAR | Clean identification from activation timing |
| M4  | Theory grounded in BN (2019) — equivalence theorem as null | CLEAR | Swap line = cross-border OMO; breaks down when LP^j affected |
| M5  | Primary outcome: short-rate co-movement β | CLEAR | Rolling 12-month β from Δr_i on Δr_US |
| M6  | Mechanism outcome: sovereign spread residual (LP^j isolation) | CLEAR | Strip expectations using forward rates |
| M7  | Heterogeneity by network distance d (direct d=1 vs. indirect d≥2) | CLEAR | Core theoretical prediction |
| M8  | Collect country 3-month rates: FRED + BIS (~55 countries) | CLEAR | Panel backbone |
| M9  | Historical parallel using GloCoBank (May 2026) | CLEAR | Pre-build template NOW; populate in May |

## SHOULD (Highly Desirable)

| ID  | Requirement | Clarity | Notes |
|-----|-------------|---------|-------|
| S1  | Network diffusion model (López-Pintado 2008) | ASSUMED | Contact Dunia after model sketch |
| S2  | Local projections × network position | CLEAR | Design 2 |
| S3  | Spatial lag network contagion regression | CLEAR | Design 3 |
| S4  | Inflation disaster event study (US-EZ) | CLEAR | Design 4 |
| S5  | Heterogeneity: unlimited vs. capped, USD vs. RMB | CLEAR | Mechanism/dose-response |
| S6  | Policy implications for global financial safety net design | CLEAR | Conclusion |

## MAY (Optional)

| ID  | Requirement | Clarity | Notes |
|-----|-------------|---------|-------|
| O1  | Shift-share IV for network centrality | ASSUMED | Strengthens if first stage passes |
| O2  | Welfare analysis from model | ASSUMED | Only if theory sufficiently developed |
| O3  | RMB network standalone case study | CLEAR | China political motivation = exogenous variation |

---

## KEY THEORETICAL MAPPING (BN 2019 → Empirics)

```
BN Object                    Observable                    Empirical Design
─────────────────────────────────────────────────────────────────────────
Shadow price λ = i/(1+i)     Short-term interest rate      Design 1 (DiD), Design 2 (LP)
Liquidity kernel Λ           Amplification of rate shocks  Design 2 interaction coefficient
Liquidity premium LP^j       Sovereign spread residual     Mechanism test
Asset price p^j              Full sovereign yield          Secondary outcome
Equivalence breakdown        β ≠ 0                         Main result
Contagion cascade            Nonlinear β by distance       Design 3 (spatial ρ)
```

---

## DATA INVENTORY

### Available Now
| File | Location | Status |
|------|----------|--------|
| network_bilateral2025_USA/EA/CHN.csv | Bahaj-Reis folder | Ready |
| liquidity_lines_0126.csv | Bahaj-Reis folder | Ready |
| bilateral_coverageGDP.csv | Bahaj-Reis folder | Ready |
| USwestimates.dta / EZwestimates.dta | Inflation Disasters folder | Ready |

### To Collect (Phase 2)
| Data | Source | Priority |
|------|--------|----------|
| Country 3-month rates (~55 countries) | FRED + BIS | HIGH |
| US monetary surprises | Jarociński-Karadi (2020) | HIGH |
| Sovereign CDS spreads | Bloomberg/Markit | MEDIUM |
| Exchange rates bilateral vs. USD | BIS/FRED | MEDIUM |
| Capital flows | BIS locational banking stats | LOW |

### Awaiting Release (May 2026)
| Data | Source | Status |
|------|--------|--------|
| GloCoBank bilateral correspondent network 1870-2000 | Oxford (Schenk team) | ERC release May 2026 |
| JST Macrohistory (historical rates, already owned?) | Jordà-Schularick-Taylor | Check if available |
| Bank of England rate history 1870-1913 | BoE/NBER | Public |

---

## LITERATURE SPINE

### Core Debate
Rey (2013), Miranda-Agrippino & Rey (2020), Obstfeld-Shambaugh-Taylor (2005), Brunnermeier & Niepelt (2019)

### Data / Institutional
Bahaj-Fuchs-Reis (2024), Hilscher-Raviv-Reis (2025)

### Methods
Callaway-Sant'Anna (2021), Sun-Abraham (2021), Jordà (2005), Nagel (2016)

### Network Theory
López-Pintado (2008 GEB), López-Pintado & Jackson (2013), López-Pintado (2006 IJGT)

### Historical
GloCoBank / Schenk et al. (forthcoming 2026), Flandreau & Jobst (2005), JST Macrohistory, "Taming the Global Financial Cycle" (C:\Users\Faborja\Downloads\Sherman_Silver_Purhcase\)

### Swap Lines
Aizenman & Pasricha (2010), Bahaj & Reis (2022), Goldberg & Ravazzolo (2022)
