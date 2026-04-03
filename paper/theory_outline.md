# Section 2: Theory — Liquidity Lines and the Global Financial Cycle

## Overview

This section extends the Brunnermeier and Niepelt (2019, *JME*) framework — hereafter BN — to a two-country setting with cross-border central bank swap lines. The core analytical move is to reinterpret the swap line as a cross-border open-market operation (OMO) within the BN equivalence framework, then identify the precise conditions under which that operation is *irrelevant* (in the BN sense) versus *relevant*. Irrelevance breaks down when the swap line alters the cross-border liquidity kernel, yielding four testable predictions.

**Roadmap**: 2.1 sets up the two-country model. 2.2 defines the swap line as a cross-border OMO. 2.3 states the equivalence result and characterizes its failure. 2.4 derives testable predictions. 2.5 embeds the bilateral mechanism in a network diffusion model. 2.6 maps every theoretical object to an observable.

---

## 2.1 Setup: Two-Country BN Economy

### Purpose
Establish notation and primitives. The reader should see that each country is a self-contained BN economy, with the sole addition of cross-border asset holdings and a currency-denomination friction.

### Formal Setup

**Agents.** Two countries $k \in \{H, F\}$. Each country $k$ has households $h^k$, firms $f^k$, banks $b^k$, and a central bank $c^k$, exactly as in BN Section II.

**Preferences and budget constraints.** Each household $h^k$ maximizes

$$U^{h^k} = E_0 \sum_{t=0}^{\infty} \beta^t u(c_t^{h^k})$$

subject to the budget constraint (BN Eq. 4) and a *domestic* liquidity constraint:

$$L_t^{h^k,k} \geq 0 \quad \text{(liquidity constraint in own currency)}.$$

- *Directly from BN*: agent optimization, budget constraint structure, liquidity constraint form.

**Cross-border holdings.** Agents in country $k$ may hold assets denominated in currency $k' \neq k$. The portfolio vector $\mathbf{a}_t^{i,k}$ includes domestic assets and foreign-currency assets. Define $\mathbf{a}_t^{i,k \to k'}$ as country-$k$ agent $i$'s holdings of country-$k'$ assets.

**Key addition: Cross-border liquidity constraint.** Foreign banks $b^F$ that engage in international transactions (trade finance, USD-denominated lending) face an *additional* liquidity constraint in the Home currency:

$$L_t^{b^F, H} \geq 0,$$

where $L_t^{b^F, H}$ depends on $b^F$'s holdings of Home-currency liquid assets. This is the critical new object. It captures the empirical reality that non-US banks need dollar liquidity for international operations but have limited direct access to Fed facilities.

- *Original*: The cross-border liquidity constraint $L_t^{b^F,H} \geq 0$ does not appear in BN, which is a closed economy. This is the minimal extension needed to make swap lines non-trivial.

**Frictions on cross-border holdings.** Cross-border positions enter the liquidity constraint with a *friction wedge* $\phi \in [0,1]$:

$$L_t^{b^F, H} = \sum_j \ell_j \cdot a_t^{b^F, j \in H\text{-assets}} - \phi \cdot (\text{FX transaction costs, collateral haircuts, timezone/legal frictions}).$$

When $\phi = 0$, foreign banks face no additional friction and the closed-economy BN result applies country-by-country. When $\phi > 0$, cross-border liquidity is scarce and the swap line can be relevant.

**Asset pricing.** In each country, the BN asset pricing equation (Eq. 13) holds:

$$p_t^{j,k} = E_t\left[\mu_{t,t+1}^{h^k} \cdot \Lambda_{t,t+1}^{j,h^k} \cdot \left(p_{t+1}^{j,k} + z_{t+1}^{j,k}\right)\right],$$

where the liquidity kernel (BN Eq. 14) is:

$$\Lambda_{t,t+1}^{j,h^k} = \frac{1 + \lambda_{t+1}^{h^k} \cdot \frac{\partial L_{t+1}^{h^k}}{\partial a_{t+1}^j}}{1 - \lambda_t^{h^k} \cdot \frac{\partial L_t^{h^k}}{\partial a_t^j}}.$$

- *Directly from BN*: Equations 13 and 14 applied country-by-country.

**Cross-border kernel.** For a Home-currency asset $j$ held by a Foreign agent, define the *cross-border liquidity kernel*:

$$\Lambda_{t,t+1}^{j, b^F \to H} = \frac{1 + \lambda_{t+1}^{b^F, H} \cdot \frac{\partial L_{t+1}^{b^F, H}}{\partial a_{t+1}^j}}{1 - \lambda_t^{b^F, H} \cdot \frac{\partial L_t^{b^F, H}}{\partial a_t^j}}.$$

This kernel governs the liquidity premium that Foreign banks assign to Home-currency assets. It is the object that the swap line modifies.

- *Original*: This cross-border kernel is new. It is the theoretical object that maps to the empirical $\beta_h$ (rate shock pass-through coefficient).

**Shadow price observable.** Following BN, the shadow price of the cross-border constraint is pinned down by the cross-currency basis:

$$\lambda^{b^F, H} = \frac{i^{CIP}_{t} - i^{covered}_{t}}{1 + i^{CIP}_{t}},$$

where $i^{CIP}_t$ is the implied dollar rate from covered interest parity and $i^{covered}_t$ is the actual dollar rate. When CIP holds, $\lambda^{b^F,H} = 0$ and the constraint is slack. CIP deviations signal a binding cross-border liquidity constraint.

- *Original interpretation*: BN show $\lambda = i/(1+i)$ for the domestic constraint. Mapping $\lambda^{b^F,H}$ to the CIP basis is our contribution; it connects BN to the Ivashina-Scharfstein-Stein (2015) and Du-Tepper-Verdelhan (2018) literatures.

### Key Definitions to State Formally
- **Definition 1** (Two-Country BN Economy): The tuple $\mathcal{E} = \{(h^k, f^k, b^k, c^k, L^k, L^{k \to k'})_{k \in \{H,F\}}\}$.
- **Definition 2** (Cross-Border Liquidity Constraint): $L_t^{b^F,H} \geq 0$ with the friction wedge $\phi$.

---

## 2.2 The Swap Line as Cross-Border OMO

### Purpose
Define the swap line formally within the BN apparatus. BN Definition 3 characterizes an OMO as a set of asset swaps $\{\Delta a^{j,i}\}$ across agents. We extend this to a cross-border transaction.

### Formal Setup

**BN Definition 3 (OMO), restated.** An open-market operation is a set of simultaneous asset trades $\{\Delta a_t^{j,i}\}_{j,i}$ conducted by the central bank, where $\sum_i \Delta a_t^{j,i} = 0$ for each asset $j$ (market clearing for each asset is preserved).

**Definition 3' (Cross-Border OMO / Swap Line).** A swap line activated at date $t$ is a cross-border OMO consisting of the following simultaneous transactions:

1. **Leg 1 (CB-to-CB):** Home central bank $c^H$ creates Home-currency reserves $\Delta M^H > 0$ and transfers them to Foreign central bank $c^F$. Simultaneously, $c^F$ transfers Foreign-currency collateral $\Delta M^F_{\text{collateral}}$ to $c^H$.

   Formally:
   - $\Delta a_t^{M^H, c^H} = -\Delta M^H$ (Home CB's money holdings fall; it has lent reserves)
   - $\Delta a_t^{M^H, c^F} = +\Delta M^H$ (Foreign CB receives Home reserves)
   - $\Delta a_t^{M^F, c^F} = -\Delta M^F_{\text{collateral}}$ (Foreign CB pledges collateral)
   - $\Delta a_t^{M^F, c^H} = +\Delta M^F_{\text{collateral}}$ (Home CB receives collateral)

2. **Leg 2 (CB-to-Banks):** Foreign central bank $c^F$ re-lends the Home-currency reserves to Foreign banks $b^F$ via a domestic facility (e.g., repo, auction).

   Formally:
   - $\Delta a_t^{M^H, c^F} = -\Delta M^H$ (Foreign CB passes through the reserves)
   - $\Delta a_t^{M^H, b^F} = +\Delta M^H$ (Foreign banks receive Home-currency liquidity)
   - $\Delta a_t^{D^{b^F}, c^F} = +\Delta M^H$ (Foreign CB holds a claim on its banks)

3. **Maturity:** At $t+\tau$, all positions unwind at the pre-agreed exchange rate.

**Mapping to BN notation.** The net effect on Foreign banks:
- $\Delta a_t^{M^H, b^F} = +\Delta M^H$ (gain Home-currency liquid asset)
- $\Delta a_t^{D^{b^F}, c^F} = +\Delta M^H$ (gain a liability to Foreign CB)

This is exactly a BN-style OMO — a swap of money for deposits — but conducted *across the border*. The critical difference: the asset gained ($M^H$, Home-currency reserves) enters the *cross-border* liquidity constraint $L^{b^F,H}$, not the domestic constraint $L^{b^F,F}$.

- *Extends BN*: BN Definition 3 is domestic. Definition 3' is the cross-border analog. The formal structure is identical; only the identity of agents and constraints differs.

**Unlimited vs. capped lines.** Define:
- *Unlimited*: $\Delta M^H$ is endogenous; $c^F$ can draw any amount. The constraint $L^{b^F,H} \geq 0$ can be fully relaxed.
- *Capped*: $\Delta M^H \leq \bar{M}$. The constraint may remain binding if $\bar{M}$ is insufficient.

### Key Result for This Subsection
- **Lemma 1** (Swap Line as OMO): A swap line $(\Delta M^H, \Delta M^F_{\text{collateral}}, \tau)$ is a cross-border open-market operation in the sense of BN Definition 3, with the modification that it alters the cross-border liquidity constraint $L^{b^F,H}$ rather than a domestic constraint.

### Empirical Mapping
- $\Delta M^H$: Observable as swap line drawdowns (Fed H.4.1 release, ECB weekly financial statements).
- Unlimited vs. capped: Observable in the swap line agreements themselves.
- Legs 1 and 2 are separately identifiable in central bank balance sheet data.

---

## 2.3 Equivalence Conditions for Swap Lines

### Purpose
This is the analytical core. Apply BN Theorem 1 to the cross-border OMO and identify when equivalence *fails*. The failure condition is the source of all testable predictions.

### Formal Setup

**BN Theorem 1, restated.** An OMO is irrelevant if it is simultaneously:
- (a) **Wealth neutral**: No agent's financial wealth changes.
- (b) **Liquidity neutral**: For every agent $i$ and date $t$, the liquidity constraint values $L_t^i$ and $L_{t+1}^i$ are unchanged.
- (c) **Span neutral**: The set of attainable portfolios is unchanged.

**Application to swap lines.** Consider the swap line $(\Delta M^H, \Delta M^F_{\text{collateral}}, \tau)$.

*Condition (a): Wealth neutrality.* The swap line is a collateralized transaction at market terms. If the exchange rate used for the collateral leg is the market rate and the interest rate charged on the draw is the Home policy rate (as in actual Fed swap lines), then no agent's net financial wealth changes. **Wealth neutrality holds generically.**

- *Directly from BN*: Same logic as BN's compensating transfers.

*Condition (c): Span neutrality.* The swap line does not introduce a new asset class — it merely redistributes existing Home-currency reserves. The asset span is unchanged. **Span neutrality holds generically.**

- *Directly from BN*: Same argument.

*Condition (b): Liquidity neutrality.* **This is where equivalence breaks.** The swap line changes the cross-border liquidity constraint:

$$\Delta L_t^{b^F, H} = \frac{\partial L_t^{b^F,H}}{\partial a_t^{M^H, b^F}} \cdot \Delta M^H > 0.$$

Before the swap line, if $L_t^{b^F,H}$ was binding (i.e., $\lambda_t^{b^F,H} > 0$), the swap line relaxes it. This changes the cross-border liquidity kernel:

$$\Delta \Lambda_{t,t+1}^{j, b^F \to H} \neq 0 \quad \text{when} \quad \lambda_t^{b^F,H} > 0.$$

**Liquidity neutrality fails when the cross-border constraint is binding.**

- *Original*: The identification of condition (b) as the point of failure for cross-border OMOs is the core theoretical contribution. BN do not consider cross-border operations.

### Key Propositions

**Proposition 1** (Swap Line Irrelevance). A swap line $(\Delta M^H, \Delta M^F_{\text{collateral}}, \tau)$ is irrelevant in the BN sense if and only if the cross-border liquidity constraint $L_t^{b^F,H} \geq 0$ is non-binding at all dates $t, \ldots, t+\tau$ — i.e., $\lambda_s^{b^F,H} = 0$ for all $s \in [t, t+\tau]$.

*Proof sketch*: Wealth and span neutrality hold generically (see above). Liquidity neutrality holds iff $\Delta L_s^{b^F,H}$ does not change the constraint value, which requires $\lambda_s^{b^F,H} = 0$ (constraint slack). When the constraint is slack, relaxing it further has no effect on any agent's optimization. Apply BN Theorem 1. $\square$

**Corollary 1.1** (Swap Line Relevance). When $\lambda_t^{b^F,H} > 0$ (binding cross-border constraint), the swap line:
- (i) Reduces $\lambda_t^{b^F,H}$, lowering the shadow price of cross-border liquidity.
- (ii) Reduces $\Lambda_{t,t+1}^{j, b^F \to H}$ for Home-currency assets held by Foreign banks.
- (iii) Reduces the liquidity premium $LP^{j,F \to H}$ on Home-currency assets in Foreign markets.
- (iv) Reduces the pass-through of Home interest rate shocks to Foreign interest rates (the absorption channel).

*Mechanism for (iv)*: In the absence of the swap line, a Home rate hike increases the return required on Home-currency liquid assets. Foreign banks, facing a binding $L^{b^F,H}$, must adjust their domestic lending rates to maintain their Home-currency liquidity buffer — this is the *transmission* channel. The swap line, by relaxing $L^{b^F,H}$, breaks this link — this is the *absorption* channel.

**Proposition 2** (Unlimited vs. Capped). Let $\bar{\lambda}_t^{b^F,H}$ denote the pre-swap shadow price.

- (i) An *unlimited* swap line sets $\lambda_t^{b^F,H} = 0$ (fully relaxes the constraint). The cross-border liquidity kernel collapses to $\Lambda^{j, b^F \to H} = 1$, and pass-through is identical to a world with no cross-border friction ($\phi = 0$).
- (ii) A *capped* swap line at $\bar{M}$ sets $\lambda_t^{b^F,H} = \max\{0, \bar{\lambda}_t^{b^F,H} - g(\bar{M})\}$ where $g(\cdot)$ is increasing. Pass-through is partially reduced.

- *Original*: Propositions 1 and 2 are new. They embed the empirical distinction between unlimited and capped swap lines in BN's equivalence framework.

### Empirical Mapping
- Proposition 1 maps to the **main DiD result**: $\beta \neq 0$ post-treatment implies equivalence breakdown (binding constraint).
- Corollary 1.1(iv) maps to the **sign prediction**: $\beta$ should fall (absorption) post-swap-line activation.
- Proposition 2 maps to the **unlimited vs. capped heterogeneity test**.

---

## 2.4 Testable Predictions

### Purpose
Translate Propositions 1--2 and Corollary 1.1 into four sharp, testable predictions with explicit functional forms for the empirical specifications.

### Prediction 1: Absorption Effect (Primary)

**Statement.** Let $\beta_t^F$ denote the coefficient from regressing Foreign interest rate changes on Home interest rate changes at date $t$. If the swap line relaxes a binding cross-border liquidity constraint at date $t^*$, then:

$$\beta_t^F = \begin{cases} \beta^{\text{pre}} & \text{for } t < t^* \\ \beta^{\text{pre}} - \delta & \text{for } t \geq t^* \end{cases}$$

where $\delta > 0$ is increasing in the pre-swap shadow price $\lambda_{t^*-1}^{b^F,H}$.

**Derivation.** From the BN asset pricing equation (Eq. 13), the Foreign interest rate $i_t^F$ on a Home-currency asset satisfies:

$$1 + i_t^F = \frac{1}{E_t[\mu_{t,t+1}^F \cdot \Lambda_{t,t+1}^{j, b^F \to H}]}.$$

A Home rate shock $\Delta i_t^H$ passes through to $i_t^F$ via $\Lambda$. The swap line reduces $\Lambda$, dampening pass-through. The reduction in $\beta$ is:

$$\delta = \frac{\partial \beta^F}{\partial \Lambda^{b^F \to H}} \cdot \frac{\partial \Lambda^{b^F \to H}}{\partial \lambda^{b^F,H}} \cdot \frac{\partial \lambda^{b^F,H}}{\partial (\text{swap line activation})}.$$

Each factor is positive (the first by the asset pricing equation, the second by the definition of $\Lambda$, the third by Corollary 1.1), so $\delta > 0$.

**Empirical specification.**

$$\Delta i_{c,t} = \alpha_c + \beta_h \cdot \Delta i_{t}^{US} + \gamma \cdot \text{Post}_{c,t} + \delta \cdot (\Delta i_t^{US} \times \text{Post}_{c,t}) + \varepsilon_{c,t}.$$

Prediction 1 implies $\hat{\delta} < 0$.

- *Maps to*: Main DiD coefficient in the empirical section.

### Prediction 2: Network Distance Attenuation

**Statement.** Let $d(c, H)$ denote the network distance from country $c$ to the Home country in the swap-line graph $G$. The absorption effect $\delta(d)$ satisfies:

$$\delta(d) = \begin{cases} \delta_0 > 0 & \text{if } d = 1 \text{ (direct swap line)} \\ \delta_0 \cdot \rho^{d-1} & \text{if } d \geq 2, \text{ with } \rho \in (0,1) \end{cases}$$

and there exists a threshold $d^*$ such that $\delta(d) \approx 0$ for $d > d^*$.

**Derivation.** At $d = 1$, the swap line directly enters $L^{b^F,H}$. At $d = 2$, country $c$ must obtain Home currency via a $d=1$ intermediary. This introduces an additional friction $\phi_2$ and a second liquidity constraint. The cross-border kernel for the $d=2$ country is:

$$\Lambda^{d=2} = \Lambda^{d=1} \cdot \Lambda^{\text{intermediary}},$$

and since $\Lambda^{\text{intermediary}} > 1$ (due to the intermediary's own liquidity constraint), the absorption effect is attenuated. Iterating, $\delta(d)$ decays geometrically with rate $\rho = 1/\Lambda^{\text{intermediary}} < 1$.

**Empirical specification.**

$$\Delta i_{c,t} = \cdots + \delta_1 \cdot (\Delta i_t^{US} \times \text{Post}_{c,t} \times \mathbf{1}[d_c = 1]) + \delta_2 \cdot (\Delta i_t^{US} \times \text{Post}_{c,t} \times \mathbf{1}[d_c \geq 2]) + \varepsilon_{c,t}.$$

Prediction 2 implies $|\hat{\delta}_1| > |\hat{\delta}_2|$, with $\hat{\delta}_2$ possibly insignificant.

- *Maps to*: Heterogeneity analysis by `dist_USA` variable.

### Prediction 3: Unlimited vs. Capped

**Statement.** Let $\delta^U$ and $\delta^C$ denote the absorption effect for countries with unlimited and capped swap lines, respectively. Then:

$$\delta^U > \delta^C > 0.$$

Moreover, $\delta^U$ is independent of the pre-swap shadow price $\lambda_{t^*-1}^{b^F,H}$ (the unlimited line fully eliminates the constraint), while $\delta^C$ is decreasing in the severity of the pre-swap liquidity shortage (larger shocks can exhaust the cap).

**Derivation.** Directly from Proposition 2. An unlimited line sets $\lambda = 0$; a capped line sets $\lambda = \max\{0, \bar{\lambda} - g(\bar{M})\}$. When $\bar{\lambda} > g(\bar{M})$, the constraint remains partially binding under a capped line.

**Empirical specification.**

$$\Delta i_{c,t} = \cdots + \delta^U \cdot (\Delta i_t^{US} \times \text{Post}_{c,t} \times \text{Unlimited}_c) + \delta^C \cdot (\Delta i_t^{US} \times \text{Post}_{c,t} \times \text{Capped}_c) + \varepsilon_{c,t}.$$

Prediction 3 implies $|\hat{\delta}^U| > |\hat{\delta}^C|$.

- *Maps to*: Heterogeneity analysis by swap line type.

### Prediction 4: State Dependence (Stress vs. Calm)

**Statement.** The absorption effect $\delta_t$ is larger when the cross-border liquidity constraint is binding more severely:

$$\frac{\partial \delta_t}{\partial \lambda_t^{b^F,H}} > 0.$$

Since $\lambda_t^{b^F,H}$ is unobservable, we use observable stress indicators $S_t$ (VIX, TED spread, CIP basis) as proxies for $\lambda_t^{b^F,H}$.

**Derivation.** From Corollary 1.1, $\delta$ is increasing in the pre-swap $\lambda$. In calm periods, $\lambda \approx 0$ (constraint slack), so the swap line is approximately irrelevant (Proposition 1). In stress periods, $\lambda \gg 0$ (constraint binding), and the swap line has a large effect. This generates the interaction.

**Empirical specification.**

$$\Delta i_{c,t} = \cdots + \delta \cdot (\Delta i_t^{US} \times \text{Post}_{c,t}) + \eta \cdot (\Delta i_t^{US} \times \text{Post}_{c,t} \times S_t) + \varepsilon_{c,t}.$$

Prediction 4 implies $\hat{\eta} < 0$ (the absorption effect is *stronger* — more negative $\delta$ — when stress $S_t$ is high).

- *Maps to*: Interaction with VIX/TED spread in empirical section.

---

## 2.5 Network Diffusion Extension

### Purpose
Embed the bilateral swap-line mechanism (Sections 2.2--2.4) in a network structure. This generates predictions about system-level properties: contagion, amplification, and the absorption-vs-transmission threshold. This subsection outlines the key propositions; full development is deferred to a companion paper or appendix.

### Formal Setup

**Network.** The swap-line network is a directed graph $G = (V, E, W)$ where:
- $V$ is the set of countries.
- $E$ is the set of swap-line agreements (directed: $H \to F$ means $H$ provides its currency to $F$).
- $W: E \to \{\text{unlimited}, \text{capped}(\bar{M})\}$ assigns a type to each edge.

**Diffusion process.** Following Lopez-Pintado (2008, *Games and Economic Behavior*), define a *liquidity diffusion process* on $G$:

- Each node $v$ has a liquidity state $\lambda_t^v \geq 0$ (shadow price of its cross-border constraint).
- A shock to the hub node (US rate change) propagates through the network.
- Nodes at distance $d$ from the hub receive the shock attenuated by $\rho^d$ (from Prediction 2) *if they have a swap line*; otherwise, they receive the full shock (transmission).

**Threshold structure.** Define the *critical network distance* $d^*$ as:

$$d^* = \min\{d : \delta(d) < \bar{\delta}\}$$

where $\bar{\delta}$ is the minimum absorption effect needed to offset the direct financial-linkage transmission. For $d < d^*$, the swap line absorbs shocks. For $d \geq d^*$, the attenuation is too weak and the node behaves as if it has no swap line.

### Key Propositions (To Be Developed)

**Proposition 3** (Absorption vs. Transmission Threshold). In a hub-and-spoke network centered on $H$:
- (i) Nodes at $d \leq d^*$ are net *absorbers*: their $\beta$ falls post-swap-line.
- (ii) Nodes at $d > d^*$ are net *transmitters*: their $\beta$ is unchanged or rises (if the swap line creates a false sense of liquidity security that increases leverage).

**Proposition 4** (Network Topology Matters). Compare two network structures with the same number of edges $|E|$:
- (a) *Hub-and-spoke* (star graph centered on $H$): All $d=1$ nodes get full absorption. No $d \geq 2$ attenuation chain. Clean separation.
- (b) *Distributed* (random graph with average degree $\bar{k}$): Some nodes at $d=1$, others at $d \geq 2$. Average absorption effect is lower. But contagion cascades — the failure of a $d=1$ intermediary can propagate to its $d=2$ dependents.

**Proposition 5** (Contagion Cascade). In the distributed network, if a $d=1$ intermediary country loses its swap line (or its banking system fails to pass through the liquidity), all $d=2$ countries that depend on it experience a discrete jump in $\lambda^{b,H}$. The cascade condition (adapting Lopez-Pintado 2008, Proposition 2) is:

$$\bar{k} \cdot (1 - \rho) > 1 \quad \implies \quad \text{cascade possible.}$$

- *Extends*: Lopez-Pintado (2008) studies diffusion of behavior in networks. We adapt her threshold model to diffusion of *liquidity* (a continuous rather than binary state). The connection to BN is that the "adoption threshold" in Lopez-Pintado maps to the binding/non-binding threshold for $L^{b^F,H}$.

### Note on Development Status
Propositions 3--5 are stated here in reduced form. Full proofs require specifying the stochastic process for shocks on the network and the equilibrium concept for multi-country liquidity provision. This is marked for development with a coauthor specializing in network economics. The bilateral results (Propositions 1--2, Predictions 1--4) are self-contained and do not depend on this subsection.

---

## 2.6 Mapping Theory to Empirics

### Purpose
Provide an explicit, exhaustive mapping from every theoretical object to an observable quantity and an empirical design element. This table serves as the bridge between Section 2 and Section 3 (Empirical Strategy).

### Mapping Table

| # | Theoretical Object | Symbol | Observable / Proxy | Data Source | Empirical Design Element |
|---|---|---|---|---|---|
| 1 | Shadow price of domestic liquidity | $\lambda^{h^k} = \frac{i^k}{1+i^k}$ | 3-month policy rate or interbank rate | Central bank data, FRED | Dependent variable $\Delta i_{c,t}$ |
| 2 | Shadow price of cross-border liquidity | $\lambda^{b^F,H}$ | CIP basis (3M), cross-currency swap spread | Bloomberg, Du et al. data | Mechanism test; proxy for binding constraint |
| 3 | Cross-border liquidity kernel | $\Lambda^{j, b^F \to H}$ | Amplification of US rate shocks to foreign rates | Constructed from regression coefficients | Pass-through coefficient $\beta_h$ |
| 4 | Liquidity premium on foreign assets | $LP^{j, F \to H}$ | Sovereign spread residual after controlling for credit risk | Sovereign CDS, spread decompositions | Mechanism test (does LP fall post-swap?) |
| 5 | Swap line activation | $\Delta M^H > 0$ | Swap line announcement / drawdown date | Fed, ECB announcements; H.4.1 data | Treatment indicator $\text{Post}_{c,t}$ |
| 6 | Equivalence breakdown | $\delta \neq 0$ in Prediction 1 | $\beta$ changes post-treatment | DiD regression output | Main result: $\hat{\delta} \neq 0$ |
| 7 | Unlimited vs. capped | $\bar{M} = \infty$ vs. $\bar{M} < \infty$ | Swap line agreement terms | Central bank press releases | Heterogeneity: $\hat{\delta}^U$ vs. $\hat{\delta}^C$ |
| 8 | Network distance | $d(c, H)$ in graph $G$ | `dist_USA`: shortest path in swap-line network | Constructed from agreement data | Heterogeneity: $\hat{\delta}_1$ vs. $\hat{\delta}_2$ |
| 9 | Binding constraint indicator | $\lambda_t^{b^F,H} > 0$ | VIX > threshold, TED spread, CIP basis > 0 | CBOE, Bloomberg | Interaction term: $\hat{\eta}$ in Prediction 4 |
| 10 | Friction wedge | $\phi$ | Cross-border banking integration, legal distance | BIS locational banking statistics | Cross-sectional control / heterogeneity |
| 11 | Cascade condition | $\bar{k}(1-\rho) > 1$ | Average swap-line degree $\times$ attenuation | Network data | Suggestive evidence in network analysis |

### Identification Strategy Implied by Theory

The theory delivers a precise identification strategy:

1. **Treatment**: Swap line activation is the event that changes $L^{b^F,H}$.
2. **Control**: Countries without swap lines (or with $d > d^*$) serve as the counterfactual.
3. **Parallel trends**: Required by the theory — in the absence of treatment, $\beta^F$ should be stable (the cross-border liquidity kernel does not change).
4. **Exclusion restriction**: The swap line affects Foreign interest rates *only* through the cross-border liquidity channel (Corollary 1.1). Alternative channels (signaling, fiscal backing) would violate wealth or span neutrality — testable via placebo checks.
5. **Mechanism**: The CIP basis ($\lambda^{b^F,H}$) and the sovereign spread residual ($LP^j$) should move first, with interest rates adjusting second. This pins down the causal chain: swap line $\to$ $\lambda$ falls $\to$ $\Lambda$ falls $\to$ $LP$ falls $\to$ $\beta$ falls.

---

## Summary of Theoretical Contributions

| Result | BN Foundation | Our Extension |
|---|---|---|
| Proposition 1 (Irrelevance) | Theorem 1 (equivalence) | Cross-border version; failure through $L^{b^F,H}$ |
| Corollary 1.1 (Relevance) | Liquidity kernel $\Lambda$ (Eq. 14) | Cross-border kernel $\Lambda^{b^F \to H}$; absorption mechanism |
| Proposition 2 (Unlimited/Capped) | OMO definition (Def. 3) | Heterogeneous OMOs with capacity constraints |
| Predictions 1--4 | Asset pricing (Eq. 13), $\lambda = i/(1+i)$ | Mapping to DiD, heterogeneity, interactions |
| Propositions 3--5 (Network) | Not in BN | New; adapts Lopez-Pintado (2008) to liquidity diffusion |
| CIP basis as $\lambda^{b^F,H}$ | $\lambda = i/(1+i)$ (BN Eq. 6) | Cross-border reinterpretation connecting to Du-Tepper-Verdelhan |

---

*End of Section 2 Outline. Last updated: 2026-03-31.*
