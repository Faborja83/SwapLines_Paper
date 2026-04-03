# Literature Review: First-Mover Check & Gap Analysis
## Liquidity Lines and the Global Financial Cycle
### Last Updated: 2026-03-31

---

## 1. FIRST-MOVER STATUS: **YES — The Core Question is UNTAKEN**

**Verdict**: No published or working paper tests whether central bank swap lines affect short-rate co-movement (β_i) with the US using the Bahaj-Fuchs-Reis (2024) dataset and Callaway-Sant'Anna staggered DiD. The combination of:
- (a) BN (2019) equivalence as the theoretical null
- (b) Bahaj-Reis network data as the treatment source
- (c) Short-rate β as the outcome (trilemma/dilemma measure)
- (d) CS-DiD for identification

...appears to be **genuinely novel**. This is a first-mover opportunity.

### What Bahaj-Fuchs-Reis (2024) themselves do:
- The data paper ("The Global Network of Liquidity Lines," CEPR DP19070) is descriptive + CIP ceiling theory
- They show that the network expanded in three waves (2008-10, 2010-15, 2020)
- They test whether swap lines put a ceiling on CIP deviations (covered interest parity)
- They do NOT test β co-movement, monetary autonomy, or the trilemma
- They do NOT use DiD or local projections

### What Bahaj & Reis (2022, *REStud*) do:
- "Central Bank Swap Lines: Evidence on the Effects of the Lender of Last Resort"
- Focus on bank lending (credit channel), not interest rate pass-through
- Identification: DiD around 2008 swap line activation
- Outcome: CDS spreads, bank lending — NOT interest rate co-movement
- This is our closest competitor but addresses a **different question** (bank credit vs. monetary autonomy)

---

## 2. CLOSEST COMPETITORS (ranked by overlap)

### Tier 1: High Overlap (same data or same question)

**1. Bahaj & Reis (2022, REStud)** — *Overlap: 60%*
- Same data source (earlier vintage), same treatment (swap activation)
- Different outcome (CDS + bank lending, not β_i), different mechanism (credit channel, not liquidity kernel)
- Our paper complements this by testing the monetary transmission channel

**2. Kloks (2025, Boston Fed WP)** — *Overlap: 45%*
- "Swap Line Dollar Supply" — uses novel CLS settlement data
- Tests how swap lines affect FX swap market flows and spreads
- Finds substitution + lending channels for dollar supply
- Different outcome (FX swap spreads, not short-rate β), different identification
- **Must cite**: confirms the mechanism (swap lines ease offshore USD funding) but does not test β co-movement

**3. Ferrara et al. (2022, BIS)** — *Overlap: 40%*
- "Central Bank Swap Lines: Micro-Level Evidence"
- Micro-level (bank) evidence on swap line effects
- Different unit of analysis (banks vs. countries), different outcome

### Tier 2: Same Broad Question (different data/method)

**4. Miranda-Agrippino & Rey (2020, REStud)** — *Overlap: 35%*
- Establishes the global financial cycle and its determinants
- Does NOT test swap lines as a moderating institution
- Our paper is the natural next step: if the GFC exists, do swap lines insulate against it?

**5. Obstfeld, Shambaugh & Taylor (2005)** — *Overlap: 30%*
- Classic trilemma tests with interest rate co-movement
- No swap-line variation (pre-dates network expansion)
- We use their outcome variable (β) but with novel treatment variation

**6. BU Global Development Policy Center — PBOC Swap Lines (2025)** — *Overlap: 25%*
- Tests whether PBOC swap lines substitute for IMF lending
- Focus on RMB internationalization, not monetary autonomy
- Different framing (geopolitics) but overlapping data
- **Must cite**

### Tier 3: Methodological Overlap Only

**7. Goldberg & Ravazzolo (2022)** — Already in literature spine
**8. Aizenman & Pasricha (2010)** — Already in literature spine

---

## 3. GAPS CONFIRMED: What This Paper Does That Nobody Has

| Gap | Status | Our Paper |
|-----|--------|-----------|
| Swap lines → β co-movement (trilemma test) | UNTAKEN | Design 1 (CS-DiD) primary result |
| BN equivalence as theoretical null for swap lines | UNTAKEN | Proposition 1: irrelevance iff L^{b^F,H} non-binding |
| Network distance as heterogeneity dimension | UNTAKEN | Prediction 2: attenuation by dist_USA |
| Historical parallel (correspondent banking) | UNTAKEN | Section 3 (pending GloCoBank) |
| López-Pintado network diffusion for swap lines | UNTAKEN | Section 2.5 |
| Unlimited vs. capped theoretical distinction via BN | UNTAKEN | Proposition 2 |
| Inflation disaster event study for swap lines | UNTAKEN | Design 4 |

---

## 4. MISSING CITATIONS (Must Add)

### HIGH PRIORITY — Papers not in the literature spine that referees will expect:

1. **Kloks (2025)** — "Swap Line Dollar Supply" — directly relevant mechanism evidence
2. **Du, Tepper & Verdelhan (2018, JF)** — "Deviations from Covered Interest Parity" — our CIP basis interpretation of λ^{b^F,H} requires citing this
3. **Ivashina, Scharfstein & Stein (2015, JFE)** — "Dollar Funding and the Lending Behavior of Global Banks" — cross-border dollar liquidity constraint
4. **BU GFSN Tracker (2024-2025)** — Global Financial Safety Net Tracker — broader context
5. **Bauer & Swanson (2023, AER)** — "An Alternative Explanation for the Fed Information Effect" — if using monetary surprises
6. **Perks et al. (2021, IMF)** — Earlier swap-line dataset that Bahaj-Reis extended
7. **Cerutti, Claessens & Rose (2019, IMF ER)** — "How Important is the Global Financial Cycle?" — counter to Rey
8. **Han & Wei (2018, JIE)** — "International Transmissions of Monetary Shocks" — trilemma empirics
9. **Eichengreen (1992)** — *Golden Fetters* — for historical section
10. **Chinn & Ito (2006)** — Capital account openness measure — may need as control

### MEDIUM PRIORITY:
11. **Brauning & Ivashina (2020, JFE)** — Monetary policy and cross-border bank lending
12. **Cetorelli & Goldberg (2012, AER)** — Banking globalization and monetary transmission
13. **Degasperi, Hong & Ricco (2024)** — "The Global Transmission of US Monetary Policy" — recent comprehensive evidence

---

## 5. POSITIONING RISKS

### Risk 1: "Just a reduced-form exercise" (AER/QJE referee)
**Concern**: Without a fully solved structural model, the BN extension is a mapping exercise, not a new theorem.
**Mitigation**: The BN cross-border extension generates sharp predictions (Propositions 1-2) that are testable and falsifiable. The value is in the mapping + empirics, not in the proofs alone. Frame as "applied theory + empirics" in the Nakamura-Steinsson tradition.

### Risk 2: "Swap lines are endogenous" (Referee 2)
**Concern**: Countries that get swap lines differ systematically from those that don't.
**Mitigation**: CS-DiD with never-treated controls + parallel trends tests. The 2008 expansion was a response to the GFC (common shock), not country-specific conditions. Unlimited lines (C5) were based on pre-existing relationships, not contemporaneous shocks. The network distance variation (d=1 vs d=2) is particularly clean — it's determined by the structure of intermediary relationships, not country characteristics.

### Risk 3: "Overlap with Bahaj & Reis (2022)" (Referee 3)
**Concern**: Same data, same treatment, so how is this different?
**Mitigation**: Different question (monetary autonomy vs. bank lending), different outcome (β_i vs. CDS/credit), different theory (BN equivalence vs. lender-of-last-resort). Explicitly position as complementary: "Bahaj & Reis (2022) show swap lines affect bank lending; we show they affect the price of monetary autonomy."

### Risk 4: "β_i is a noisy measure" (Econometrician referee)
**Concern**: Rolling 12-month β estimated with noise; measurement error in dependent variable.
**Mitigation**: (a) Multiple outcome variables (β, sovereign spread residual, inflation disasters); (b) Local projections avoid pre-estimating β; (c) Placebo tests with non-affected rates.

### Risk 5: "Network distance is mechanical" (Theory referee)
**Concern**: If d=1 countries get more swap line dollars, the distance result is trivial.
**Mitigation**: The theoretical contribution is precisely to show WHY it's non-trivial via BN: it's not the dollars per se, it's the change in the liquidity kernel Λ. Capped vs. unlimited heterogeneity tests this.

---

## 6. RECOMMENDED POSITIONING STATEMENT

> "This paper provides the first causal test of whether central bank liquidity lines — the primary institutional response to the global financial cycle — absorb or transmit monetary shocks from the center to the periphery. We ground our analysis in the Brunnermeier-Niepelt (2019) equivalence theorem, showing that a swap line is a cross-border open-market operation that breaks equivalence when it relaxes a binding cross-border liquidity constraint. Using the comprehensive Bahaj-Fuchs-Reis (2024) network dataset and a staggered difference-in-differences design, we find [results]. Our findings speak directly to the trilemma-versus-dilemma debate (Rey 2013) by identifying the institutional mechanism through which monetary autonomy can be partially restored."

---

## Sources

- [Bahaj & Reis (2022) - Central Bank Swap Lines, REStud](https://academic.oup.com/restud/article/89/4/1654/6423219)
- [Bahaj, Fuchs & Reis (2024) - Global Network of Liquidity Lines](https://www.lse.ac.uk/CFM/assets/pdf/CFM-Discussion-Papers-2024/CFMDP2024-23-Paper.pdf)
- [Bahaj-Fuchs-Reis Dataset](https://r2rsquaredlse.github.io/web-lines/)
- [Kloks (2025) - Swap Line Dollar Supply](https://www.bostonfed.org/-/media/Documents/events/2025/stress-testing-research-conference/Kloks_SwapLines.pdf)
- [Kloks (2025) - Swap Line Arbitrage](https://www.eba.europa.eu/sites/default/files/2025-11/799a0bb7-2a69-4aad-9010-b7796a217996/1.1._peteris_kloks.pdf)
- [BU GFSN - PBOC Swap Lines (2025)](https://www.bu.edu/gdp/2025/04/28/pboc-swap-lines-and-the-imf-in-the-global-financial-architecture-competition-or-cooperation/)
- [Rey (2013) - Dilemma not Trilemma](https://www.kansascityfed.org/Jackson%20Hole/documents/4575/2013Rey.pdf)
- [Ferrara et al. (2022) - Swap Lines Micro Evidence](https://www.bis.org/events/221213_bis_bdi_ecb_exchange_rates/paper_ferrara.pdf)
- [BIS WP 851 - Central Bank Swaps Then and Now](https://www.bis.org/publ/work851.pdf)
- [Richmond Fed (2024) - Dollar Liquidity Swap Lines](https://www.richmondfed.org/publications/research/econ_focus/2024/q4_federal_reserve)
