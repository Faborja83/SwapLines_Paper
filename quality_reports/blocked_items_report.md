# Blocked Items Report
## Last Updated: 2026-04-03

---

## 1. CIRCULATION STATUS

- **Core draft status**: READY TO CIRCULATE INTERNALLY
- **Why**: The trimmed manuscript now compiles, the bibliography resolves, and the main empirical narrative is internally consistent.
- **What changed**: The paper is no longer blocked on references, and the JK-shock extension has now been tested rather than left as a placeholder.

---

## 2. LIVE ISSUES

### ISSUE-1: Three remaining direct switchers still lack usable rates
- **Status**: PARTIAL
- **Countries**: `COL`, `GHA`, `LKA`
- **Impact**: The benchmark DiD already runs, but the sample is still thinner than it should be for a paper built around direct Federal Reserve recipients.
- **Priority**: MEDIUM

### ISSUE-2: Shock-identified mechanism tested, but not strong enough for the main draft
- **Status**: TESTED / DEFERRED
- **Files**: `analysis/jk_shock_lp.py`, `analysis/jk_shock_lp_results.csv`, `analysis/jk_shock_lp_report.txt`
- **Current finding**:
  the monetary-policy components of the JK decomposition lean in the absorber direction, but remain too imprecise to strengthen the main claim.
- **Additional warning**:
  the information-shock component turns positive on impact for direct-access countries, which makes the extension vulnerable to information-effect objections.
- **Editorial decision**:
  keep this design out of the main text until it is redesigned with cleaner outcome construction, CIP-basis controls, or a narrower event sample.
- **Priority**: MEDIUM

### ISSUE-3: Inflation-disaster extension remains optional, not urgent
- **Status**: OPEN
- **Impact**: This is now an expansion option, not a blocker, because the core modern-panel paper stands without it.
- **Priority**: LOW

---

## 3. RESOLVED SINCE THE PREVIOUS REPORT

### RESOLVED-1: Bibliography consolidation
- `paper/swaplines.bib` now contains live entries for the manuscript.
- Method references that reviewers expect are now cited explicitly in the draft.
- BibTeX resolves successfully in the validation build.

### RESOLVED-2: Shock-design ambiguity
- The JK surprise series is no longer an untested placeholder.
- A preliminary shock-identified LP pass has been run and documented.
- Outcome:
  the design does not currently earn a place in the paper's headline results.

### RESOLVED-3: Main manuscript remains trimmed to defensible claims
- Direct-line DiD stays the causal anchor.
- Reduced-form network LP stays in the paper with narrower language.
- Capped-versus-unlimited and the historical template remain out of the main draft.

---

## 4. REVIEWER-RISK DECISIONS

### DECISION-1: Keep the bibliography clean and methodologically complete
- **Action taken**: Added the live references plus method citations for Callaway-Sant'Anna and Jord\`a.
- **Reviewer value**: Removes an easy professionalism and credibility complaint.

### DECISION-2: Do not promote the JK-shock design prematurely
- **Action taken**: Built and ran the extension, then kept it out of the main draft.
- **Reviewer value**: Avoids introducing a weakly identified mechanism section just to appear more ambitious.

### DECISION-3: Keep the paper centered on the result that survives scrutiny
- **Action taken**: Preserve the direct-line null plus reduced-form network dynamics as the core narrative.
- **Reviewer value**: The paper now reads as disciplined rather than overextended.

---

## 5. CURRENT CRITICAL PATH

```text
PHASE 1: NOW COMPLETE
|- Theory section drafted
|- Matched modern panel built
|- Direct-line DiD benchmark selected
|- Reduced-form network LP retained
|- Bibliography consolidated
|- Core manuscript validated through LaTeX/BibTeX build
|
PHASE 2: NEXT HIGH-VALUE TASKS
|- Recover remaining direct-switcher rate series (COL, GHA, LKA)
|- Decide whether to circulate the trimmed core draft immediately
|- If the mechanism extension is reopened:
|    redesign the JK-shock specification with tighter identification
|
PHASE 3: OPTIONAL EXTENSIONS
|- Inflation-disaster design (US/EZ)
|- Historical parallel once GloCoBank is available
|- Appendix-only heterogeneity cuts if they survive scrutiny
```

---

## 6. RECOMMENDED NEXT STEPS

### If the goal is circulation fast
1. Circulate the trimmed draft as it stands.
2. Treat the JK-shock exercise as an internal appendix-level diagnostic, not a selling point.
3. Recover `COL`, `GHA`, and `LKA` only if the data search is cheap.

### If the goal is a stronger next revision
4. Redesign the JK-shock LP with CIP-basis controls or a narrower event sample.
5. Convert the inflation-disaster files into an analysis-ready panel.
6. Revisit appendix-only heterogeneity cuts after the core paper has feedback.
