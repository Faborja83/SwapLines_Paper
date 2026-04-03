---
METADATA
---
Template created: 2026-03-31
Authors: [paper authors]
Paper: "Liquidity Lines and the Global Financial Cycle: Shock Absorbers or Shock Transmitters?"
Section: 3 — Historical Parallel (Pre-1913 Correspondent Banking Era)

Data dependency:
  - PRIMARY: GloCoBank (Oxford, ERC Grant, PI: Catherine Schenk)
    - Expected release: May 2026
    - Coverage: bilateral correspondent banking relationships, 1870-2000, ~140,000 entries, ~140 countries
  - SECONDARY: JST Macrohistory Database (17 countries, annual, 1870-2016)
  - SECONDARY: Bank of England Bank Rate (public, 1694-present)

Fallback if GloCoBank delayed:
  - Use Flandreau & Jobst (2005) proxy for correspondent banking network
  - Limitation: less granular, ~30 countries only
  - Would reduce statistical power but preserve identification strategy

Status: TEMPLATE ONLY — all placeholders marked [TBD] or [PLACEHOLDER] await data
---


## Section 3: The Correspondent Banking Era (Pre-1913)


### 3.1 The Pre-1913 Correspondent Network

The pre-1913 international monetary system relied on a web of correspondent banking
relationships that served as the primary infrastructure for cross-border payments and
credit. Under the classical gold standard, banks in peripheral countries maintained
correspondent accounts — nostro and vostro balances — with banks in financial centers,
above all London. These relationships governed access to sterling liquidity, trade
finance (especially through the acceptance market), and, critically, the capacity to
weather monetary tightening emanating from the Bank of England.

The functional parallel to modern central bank swap lines is direct. Swap lines provide
a pre-committed channel through which a central bank can access foreign-currency
liquidity from the Federal Reserve; correspondent relationships provided a pre-existing
channel through which peripheral banks accessed sterling liquidity from London
intermediaries. In both cases, the key empirical question is whether proximity to the
hub — measured by network distance — amplifies or dampens the transmission of monetary
shocks originating at the center.

<!-- ============================================================ -->
<!-- PLACEHOLDER: GloCoBank data description                       -->
<!-- To fill when data is released (expected May 2026):            -->
<!--   - Exact N countries in sample                               -->
<!--   - Exact N bilateral correspondent relationships             -->
<!--   - Temporal coverage and granularity (annual? event-based?)  -->
<!--   - Definition of a "correspondent relationship" in the data  -->
<!--   - Source documents underlying the dataset                   -->
<!-- ============================================================ -->

**[PLACEHOLDER: GloCoBank Data Description]**

> We use the GloCoBank dataset (Schenk et al., 2026), which records [N] bilateral
> correspondent banking relationships among [N] countries over the period [YYYY]--[YYYY].
> The dataset is constructed from [source documents — TBD]. A correspondent link between
> country *i* and country *j* at time *t* is defined as [definition — TBD]. The dataset
> contains approximately 140,000 entries spanning roughly 140 countries.


#### TABLE 1 — Summary Statistics of the Correspondent Banking Network

**[PLACEHOLDER: TABLE 1]**

| Decade | N countries | N bilateral links | Mean connections/country | Median connections/country | Network density | Mean distance to London |
|--------|------------|-------------------|--------------------------|----------------------------|-----------------|-------------------------|
| 1870s  | [TBD]      | [TBD]             | [TBD]                    | [TBD]                      | [TBD]           | [TBD]                   |
| 1880s  | [TBD]      | [TBD]             | [TBD]                    | [TBD]                      | [TBD]           | [TBD]                   |
| 1890s  | [TBD]      | [TBD]             | [TBD]                    | [TBD]                      | [TBD]           | [TBD]                   |
| 1900s  | [TBD]      | [TBD]             | [TBD]                    | [TBD]                      | [TBD]           | [TBD]                   |
| 1910s  | [TBD]      | [TBD]             | [TBD]                    | [TBD]                      | [TBD]           | [TBD]                   |

*Notes: Network density = (actual links) / (possible links). Distance to London = shortest-path
length in the undirected network. Statistics computed at [frequency — TBD] and averaged within
decades. Source: GloCoBank.*


#### FIGURE 1 — Network Maps: Correspondent Banking (c. 1900) vs. Swap Lines (c. 2023)

**[PLACEHOLDER: FIGURE 1]**

> **Panel A**: Correspondent banking network circa 1900. Nodes = countries. Edges = bilateral
> correspondent relationships. Node size proportional to degree centrality. London highlighted
> as hub. Layout: geographic projection with edge bundling.
>
> **Panel B**: Central bank swap-line network circa 2023. Same visualization conventions.
> Federal Reserve highlighted as hub. Include standing (permanent) and temporary lines.
>
> *Notes: [TBD — data sources, network construction details, software used for visualization.]*


#### Network Variables to Construct (Historical Analogs of Modern Measures)

The following network variables will be computed from GloCoBank and used as regressors,
paralleling the modern swap-line network measures in Section 5:

| Historical variable       | Definition                                                        | Modern analog (Section 5)   |
|---------------------------|-------------------------------------------------------------------|-----------------------------|
| `dist_London_{i,t}`      | Shortest-path distance from country *i* to London in the correspondent network at time *t* | `dist_USA_{i,t}` |
| `reachable_London_{i,t}` | Number of nodes reachable from *i* via London's network component | `reachable_Fed_{i,t}` |
| `incloseness_{i,t}`      | In-closeness centrality of country *i* (directed network)         | `incloseness_{i,t}` |
| `betweenness_{i,t}`      | Betweenness centrality of country *i*                             | `betweenness_{i,t}` |
| `connected_{i,t}`        | = 1 if country *i* has a direct correspondent link to London      | Direct swap-line dummy |
| `Paris_inter_London_{i,t}` | = 1 if shortest path from *i* to London passes through Paris    | Intermediary dummies |
| `Berlin_inter_London_{i,t}` | = 1 if shortest path from *i* to London passes through Berlin  | Intermediary dummies |

<!-- NOTE: Check whether GloCoBank provides directed or undirected links. -->
<!-- If directed, use directed shortest paths; if undirected, adjust centrality definitions. -->


---


### 3.2 The Bank of England as the Global Fed

Under the classical gold standard, the Bank of England's Bank Rate served as the
effective global policy rate — the pre-1913 analog of the modern Federal Funds Rate.
When the BoE raised its discount rate, it triggered gold flows toward London, forcing
peripheral central banks and treasuries to raise their own rates or face reserve losses.
The mechanism was direct: higher BoE rates increased the opportunity cost of holding
balances abroad, tightened the London acceptance market, and raised the cost of trade
credit globally.

**Literature supporting the analogy:**

- Flandreau & Jobst (2005): document the structure of the pre-1913 international
  monetary network and London's central role as a hub for correspondent relationships
  and trade finance.
- Accominotti et al. (various): [TBD — specific cite on BoE transmission to periphery].
- Eichengreen (1992): *Golden Fetters* — the institutional constraints of the gold
  standard that amplified BoE shock transmission.
- Obstfeld, Shambaugh & Taylor (2005): trilemma constraints and interest-rate
  co-movement under the gold standard.

<!-- PLACEHOLDER: Add full bibliography entries and verify specific claims. -->


#### FIGURE 2 — Bank of England Bank Rate, 1870--1913

**[PLACEHOLDER: FIGURE 2]**

> Time series plot of the BoE Bank Rate (weekly or monthly, annualized) over the period
> 1870--1913. Vertical lines / shaded regions for major events:
>
> - 1873: Long Depression onset
> - 1890: Baring Crisis
> - 1893: US banking panic / silver crisis
> - 1900: South African War / gold discoveries
> - 1907: Knickerbocker Crisis
>
> *Notes: BoE Bank Rate from [source — TBD, likely Bank of England historical statistics].
> [TBD: decide weekly vs. annual frequency for this plot vs. regression sample.]*


**Why the analogy works — structural parallels:**

1. **Hub-and-spoke topology**: Both networks are organized around a single dominant
   financial center (London / New York) with the dominant currency (sterling / dollar).

2. **Liquidity provision mechanism**: Correspondent balances in London served the same
   function as swap-line drawings — providing access to the dominant currency in stress.

3. **Shock transmission channel**: BoE rate hikes tightened global liquidity via the
   correspondent network, just as Fed tightening transmits via dollar funding markets
   and swap lines.

4. **Network heterogeneity**: Not all countries had equal access to London, just as not
   all countries have swap lines. This heterogeneity is the source of identification.

**Where the analogy has limits:**

- The gold standard imposed an automatic adjustment mechanism (gold flows) absent in
  the modern fiat system.
- Correspondent banking was private-sector; swap lines are intergovernmental.
- The pre-1913 system lacked a formal lender of last resort at the international level.
- These differences are addressed in Section 3.6 (mechanism persistence).


---


### 3.3 Data Construction

#### TABLE 2 — Variable Definitions and Sources

**[PLACEHOLDER: TABLE 2]**

| Variable               | Definition                                              | Source         | Modern Analog (Section 5)          |
|------------------------|---------------------------------------------------------|----------------|------------------------------------|
| $r_{i,t}$             | Country *i* short-term interest rate, annual            | JST Macrohistory | 3-month rate (FRED/BIS)          |
| $r_{BoE,t}$           | Bank of England Bank Rate, annual average               | BoE archives   | Federal Funds Rate                 |
| $\Delta r_{BoE,t}$    | Change in BoE Bank Rate                                 | BoE archives   | $\Delta FF_t$                      |
| $dist\_London_{i,t}$  | Shortest-path network distance to London                | GloCoBank      | $dist\_USA_{i,t}$                  |
| $connected_{i,t}$     | = 1 if direct correspondent link to London              | GloCoBank      | Direct swap-line dummy             |
| $incloseness_{i,t}$   | In-closeness centrality                                 | GloCoBank      | In-closeness centrality            |
| $betweenness_{i,t}$   | Betweenness centrality                                  | GloCoBank      | Betweenness centrality             |
| $gold_{i,t}$          | = 1 if country *i* on gold standard at *t*              | Obstfeld-Shambaugh-Taylor / Meissner | Exchange-rate regime   |
| $trade\_open_{i,t}$   | (Exports + Imports) / GDP                               | JST            | Trade openness                     |
| $\log GDP_{i,t}$      | Log real GDP                                            | JST            | Log real GDP                       |
| $CPI_{i,t}$           | Consumer price index                                    | JST            | CPI                                |
| $CA_{i,t}/GDP$        | Current account / GDP                                   | JST            | Current account / GDP              |
| [TBD: additional]     | [TBD]                                                   | [TBD]          | [TBD]                              |

*Notes: JST = Jorda-Schularick-Taylor Macrohistory Database (17 advanced economies, annual,
1870--2016). GloCoBank coverage and variable construction details [TBD pending data release].*


#### Sample Restrictions

- **Time period**: 1870--1913 (classical gold standard era). Justification: relatively
  stable institutional framework; avoids WWI disruption and interwar instability.
- **Country sample**: 17 JST countries (constrained by interest-rate availability).
  Countries: [TBD — list the 17 JST countries and confirm all appear in GloCoBank].
- **Frequency**: Annual (constrained by JST).
- **Balanced vs. unbalanced**: [TBD — depends on data availability in both sources].

<!-- NOTE: If GloCoBank provides more countries than JST, we can expand the sample -->
<!-- for network statistics (Table 1, Figure 1) even if the regression sample is -->
<!-- restricted to 17 JST countries. Document this clearly. -->


#### TABLE 3 — Country-Year Panel Summary Statistics

**[PLACEHOLDER: TABLE 3]**

| Variable                | N     | Mean   | SD     | Min    | Max    | Countries | Years     |
|-------------------------|-------|--------|--------|--------|--------|-----------|-----------|
| $r_{i,t}$              | [TBD] | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]    | [TBD]     |
| $\Delta r_{BoE,t}$     | [TBD] | [TBD]  | [TBD]  | [TBD]  | [TBD]  | --        | [TBD]     |
| $dist\_London_{i,t}$   | [TBD] | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]    | [TBD]     |
| $connected_{i,t}$      | [TBD] | [TBD]  | [TBD]  | 0      | 1      | [TBD]    | [TBD]     |
| $incloseness_{i,t}$    | [TBD] | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]    | [TBD]     |
| $betweenness_{i,t}$    | [TBD] | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]    | [TBD]     |
| $gold_{i,t}$           | [TBD] | [TBD]  | [TBD]  | 0      | 1      | [TBD]    | [TBD]     |
| $trade\_open_{i,t}$    | [TBD] | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]    | [TBD]     |
| $\log GDP_{i,t}$       | [TBD] | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]    | [TBD]     |

*Notes: Sample: [TBD] country-year observations, [TBD] countries, 1870--1913. [TBD: note any
missing data patterns.]*


---


### 3.4 Empirical Strategy

The empirical design mirrors the modern analysis in Section 5, with the Bank of England
replacing the Federal Reserve as the source of global monetary shocks, and correspondent
banking network distance replacing swap-line network distance as the measure of
proximity to the liquidity hub.


#### Local Projections (Analog of Section 5, Design 2)

For each horizon $h = 0, 1, 2, 3, 5$ years:

$$
r_{i,t+h} - r_{i,t-1} = \alpha_h \cdot \Delta r_{BoE,t} + \beta_h \cdot \left( \Delta r_{BoE,t} \times dist\_London_{i,t} \right) + \gamma_h' \mathbf{X}_{i,t} + \mu_i + \varepsilon_{i,t+h}
$$

where:
- $r_{i,t+h} - r_{i,t-1}$: cumulative change in country *i*'s short-term rate from $t-1$ to $t+h$
- $\Delta r_{BoE,t}$: change in the Bank of England Bank Rate
- $dist\_London_{i,t}$: shortest-path distance from country *i* to London in the correspondent network
- $\mathbf{X}_{i,t}$: vector of controls (see below)
- $\mu_i$: country fixed effects


**Interpretation of $\beta_h$:**

- $\beta_h < 0$: **Absorption** — countries more distant from London experience *smaller*
  interest-rate responses to BoE shocks. The network absorbs shocks for the periphery.
- $\beta_h > 0$: **Transmission** — countries more distant from London experience *larger*
  interest-rate responses. The network transmits (amplifies) shocks to the periphery.
- $\beta_h = 0$: Distance is irrelevant; BoE shocks transmit uniformly.


**Note on Design 1 (Difference-in-Differences):**

The DiD design from Section 5 exploits discrete changes in swap-line access (e.g., the
2008 and 2020 expansions). An analogous design for the pre-1913 era would require
discrete, large changes in correspondent banking relationships. This may not be feasible
if the correspondent network evolved slowly. [TBD: Inspect GloCoBank for sufficient
within-country variation in network position. If there are sharp changes (e.g., a country
gaining/losing a direct London connection), a DiD design may be viable.]


#### Controls ($\mathbf{X}_{i,t}$)

| Control variable          | Rationale                                                  |
|---------------------------|------------------------------------------------------------|
| $gold_{i,t}$             | Gold standard membership constrains monetary autonomy      |
| $trade\_open_{i,t}$      | Trade exposure affects shock transmission                  |
| $CA_{i,t}/GDP$           | External balance affects vulnerability to capital flows    |
| $\log GDP_{i,t}$         | Country size affects financial integration                 |
| Lagged $r_{i,t-1}$       | Controls for interest-rate convergence dynamics            |
| [TBD: capital openness]  | Trilemma constraint — if available in JST or other source  |

<!-- PLACEHOLDER: Specification details pending data inspection -->
<!-- Key decisions to make after data access:                    -->
<!--   1. Fixed effects: country FE, year FE, or both?          -->
<!--      (Year FE would absorb alpha_h — need to think about   -->
<!--       identification if including year FE.)                 -->
<!--   2. Clustering: by country? Two-way (country and year)?   -->
<!--   3. Newey-West / Driscoll-Kraay for LP standard errors?   -->
<!--   4. Sample splits: core gold standard vs. periphery?      -->
<!--   5. Robustness to alternative network measures             -->
<!--      (centrality instead of distance, connected dummy, etc.)-->


#### Identification Concerns

1. **Endogeneity of network position**: Countries closer to London may differ
   systematically (richer, more financially developed). Country FE partially address
   this. [TBD: Consider instruments — e.g., geographic distance to London as IV for
   network distance, following gravity-model logic.]

2. **Common shocks**: Gold standard members face correlated shocks beyond BoE rate
   changes. [TBD: Include controls for global commodity prices, terms-of-trade shocks.]

3. **Anticipation effects**: BoE rate changes may be anticipated. [TBD: Consider using
   BoE rate surprises if identifiable from historical narrative.]


---


### 3.5 Results

#### TABLE 4 — Local Projection Results: Historical Panel (1870--1913)

**[PLACEHOLDER: TABLE 4]**

Dependent variable: $r_{i,t+h} - r_{i,t-1}$ (cumulative change in short-term rate)

|                                           | h=0    | h=1    | h=2    | h=3    | h=5    |
|-------------------------------------------|--------|--------|--------|--------|--------|
| **Panel A: Baseline**                     |        |        |        |        |        |
| $\Delta r_{BoE,t}$                        | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]  |
|                                           | (s.e.) | (s.e.) | (s.e.) | (s.e.) | (s.e.) |
| **Panel B: With distance interaction**    |        |        |        |        |        |
| $\Delta r_{BoE,t}$                        | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]  |
|                                           | (s.e.) | (s.e.) | (s.e.) | (s.e.) | (s.e.) |
| $\Delta r_{BoE,t} \times dist\_London$    | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]  |
|                                           | (s.e.) | (s.e.) | (s.e.) | (s.e.) | (s.e.) |
| **Panel C: With centrality interaction**  |        |        |        |        |        |
| $\Delta r_{BoE,t}$                        | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]  |
|                                           | (s.e.) | (s.e.) | (s.e.) | (s.e.) | (s.e.) |
| $\Delta r_{BoE,t} \times incloseness$     | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]  |
|                                           | (s.e.) | (s.e.) | (s.e.) | (s.e.) | (s.e.) |
| Country FE                                | Yes    | Yes    | Yes    | Yes    | Yes    |
| Controls                                  | Yes    | Yes    | Yes    | Yes    | Yes    |
| N (country-years)                         | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]  |
| Countries                                 | [TBD]  | [TBD]  | [TBD]  | [TBD]  | [TBD]  |

*Notes: Driscoll-Kraay / clustered standard errors in parentheses. [TBD: specify exact
clustering and HAC choices.] Controls include gold standard dummy, trade openness,
log GDP, lagged interest rate. \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.*


#### FIGURE 3 — Impulse Response Functions: Historical vs. Modern

**[PLACEHOLDER: FIGURE 3]**

> **Panel A (Historical)**: Local projection impulse response of country *i*'s interest
> rate to a 1 percentage point BoE rate increase, evaluated at:
>   - Low network distance (10th percentile of $dist\_London$)
>   - High network distance (90th percentile of $dist\_London$)
> Horizons: h = 0, 1, 2, 3, 4, 5 years. 90% confidence bands.
>
> **Panel B (Modern)**: Same specification from Section 5, response to Fed shock,
> evaluated at low/high $dist\_USA$. Same horizons and confidence bands.
>
> *Notes: [TBD — construction details, confidence interval method, sample periods.
> Ensure identical y-axis scale across panels if magnitudes are comparable.]*


#### TABLE 5 — Cross-Era Coefficient Comparison

**[PLACEHOLDER: TABLE 5]**

| Coefficient                                    | Pre-1913 (BoE) | 2000--2025 (Fed) | Difference | p-value (equality) |
|------------------------------------------------|-----------------|------------------|------------|---------------------|
| $\beta_h$ (h=0, distance interaction)          | [TBD]           | [from Sec. 5]    | [TBD]      | [TBD]               |
| $\beta_h$ (h=1, distance interaction)          | [TBD]           | [from Sec. 5]    | [TBD]      | [TBD]               |
| $\beta_h$ (h=2, distance interaction)          | [TBD]           | [from Sec. 5]    | [TBD]      | [TBD]               |
| $\beta_h$ (h=3, distance interaction)          | [TBD]           | [from Sec. 5]    | [TBD]      | [TBD]               |
| $\beta_h$ (h=5, distance interaction)          | [TBD]           | [from Sec. 5]    | [TBD]      | [TBD]               |
| $\beta_h$ (h=0, centrality interaction)        | [TBD]           | [from Sec. 5]    | [TBD]      | [TBD]               |
| $\beta_h$ (h=1, centrality interaction)        | [TBD]           | [from Sec. 5]    | [TBD]      | [TBD]               |

*Notes: p-values from [TBD — Hausman-type test, or stacked regression with era interaction
terms]. Coefficients from the modern sample are taken from Section 5, Table [TBD].
Standard errors [TBD — bootstrap or analytical, accounting for cross-sample independence].*


---


### 3.6 Mechanism Persistence

The central question this section addresses is whether the absorption/transmission
dichotomy documented in the modern era (Section 5) is a **structural property** of
international liquidity networks or an **institutional artifact** of central bank swap
lines specifically.

**Interpreting the cross-era comparison:**

- **If $\beta_h$ coefficients are similar across eras** (Table 5, p-values of equality
  tests fail to reject): The absorption/transmission mechanism is a structural feature
  of hub-and-spoke liquidity networks, invariant to the specific institutional form
  (correspondent banking vs. swap lines). This implies that the global financial safety
  net's effectiveness depends on network topology, not on whether liquidity provision is
  private (correspondent) or public (swap lines).

- **If $\beta_h$ coefficients differ significantly across eras**: Institutional features
  matter. Possible interpretations:
  - If modern $|\beta_h|$ > historical: Central bank swap lines amplify the network
    effect (either more absorption or more transmission) relative to private
    correspondent banking.
  - If modern $|\beta_h|$ < historical: Central bank intervention dampens the network
    effect, suggesting swap lines serve as a moderating institution.


#### Formal Test of Coefficient Equality

**[PLACEHOLDER: Formal test]**

> **Approach 1 — Stacked regression**: Pool the historical and modern samples. Include
> an era dummy ($Post_{t}$ = 1 if $t > 1913$) and interact it with $\Delta r_{hub,t}
> \times dist\_hub_{i,t}$. The triple interaction ($\Delta r_{hub} \times dist\_hub
> \times Post$) tests whether the network-distance effect differs across eras.
>
> **Approach 2 — Hausman-type test**: Estimate $\beta_h$ separately in each era and
> test equality using a Wald test, accounting for the independence of the two samples.
>
> [TBD: Choose approach after inspecting data. Approach 1 requires harmonizing variables
> across eras. Approach 2 is simpler but less powerful.]


#### Implications for Global Financial Safety Net Design

[PLACEHOLDER: 2-3 paragraphs interpreting results for policy, conditional on findings.]

> - If structural: Policy should focus on network topology (expanding connections) rather
>   than the specific institutional form of liquidity provision.
> - If institutional: The design of swap lines (conditionality, maturity, access criteria)
>   matters independently of network structure.
> - Either way: Historical evidence [supports/qualifies] the view that liquidity networks
>   are inherently [absorbers/transmitters] of center-country monetary shocks.


---


### Data Requirements Checklist (for May 2026)

- [ ] Download GloCoBank dataset when released (Oxford, PI: Catherine Schenk)
- [ ] Inspect data structure: unit of observation, temporal frequency, link definition
- [ ] Construct bilateral adjacency matrix (country x country x year)
- [ ] Compute shortest-path network distance to London for each country-year
- [ ] Compute centrality measures (in-closeness, betweenness) for each country-year
- [ ] Identify intermediary nodes (Paris, Berlin) on shortest paths to London
- [ ] Merge GloCoBank network variables with JST Macrohistory interest rates
- [ ] Verify that the 17 JST countries appear in GloCoBank (flag any missing)
- [ ] Download and clean Bank of England Bank Rate series (1870-1913, annual average)
- [ ] Construct gold-standard membership variable (cross-check with Meissner 2005)
- [ ] Verify sufficient within-country, over-time variation in network distance for LP identification
- [ ] Assess feasibility of DiD design (are there sharp changes in network connections?)
- [ ] Run baseline LP specifications parallel to Section 5
- [ ] Run cross-era comparison (Table 5) and formal equality tests
- [ ] Produce Figures 1-3 and Tables 1-5
- [ ] Write up results narrative and Section 3.6 interpretation
