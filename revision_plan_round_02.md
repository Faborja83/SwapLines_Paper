# Revision Plan Round 02

## Executed Revision Map

1. Issue: visible draft machinery in the manuscript front matter and back matter.
   - Severity: major
   - Files: `paper/main.tex`
   - Revision executed: removed draft watermarking, simplified the date block, removed unfinished appendix placeholders, and normalized page-anchor handling for the title page.
   - Verification rule: source no longer contains draft markers or appendix TODO text, and `paper/main_check.pdf` compiles successfully.
   - Status: resolved

2. Issue: prose narrated the drafting process instead of presenting the paper as a finished argument.
   - Severity: major
   - Files: `paper/section1_intro.tex`, `paper/section4_data.tex`, `paper/section5_results.tex`, `paper/section7_conclusion.tex`
   - Revision executed: rewrote section headers and transitional prose to remove process language, internal-status language, and meta-editorial framing.
   - Verification rule: targeted search across the edited files returns no draft/process phrases, and the revised sections read as standard paper prose.
   - Status: resolved

3. Issue: contribution and interpretive scope needed tighter alignment with the evidence.
   - Severity: major
   - Files: `paper/section1_intro.tex`, `paper/section5_results.tex`, `paper/section7_conclusion.tex`
   - Revision executed: kept the staggered DiD as the causal anchor, retained the network result as reduced-form evidence, and left fragile extensions outside the main claim.
   - Verification rule: introduction, results, conclusion, and abstract state the same two findings with the same causal discipline.
   - Status: resolved

4. Issue: manuscript needed a verified post-revision build.
   - Severity: major
   - Files: `paper/main.tex`, `paper/main_check.pdf`, `paper/main_check.log`
   - Revision executed: ran repeated `pdflatex` validation builds after the edits and checked the resulting log.
   - Verification rule: build succeeds and no undefined citations or unresolved references remain.
   - Status: resolved

## Remaining Non-Blocking Cleanup

1. Issue: overfull boxes in theory equation and wide tables.
   - Severity: minor
   - Files: `paper/section2_theory.tex`
   - Suggested action: wrap or resize the wide theory tables and revisit the friction-wedge equation layout if a production pass is desired.
   - Verification rule: `paper/main_check.log` shows no overfull-box warnings from those lines.
   - Status: optional

2. Issue: hyperlink warnings tied to theory footnotes.
   - Severity: minor
   - Files: `paper/section2_theory.tex`
   - Suggested action: clean the two footnote anchors if a fully warning-free submission package is needed.
   - Verification rule: `paper/main_check.log` no longer reports `Hfootnote` destination warnings.
   - Status: optional

## Stop Decision

The loop stops after Round 02 because the manuscript is below the desk-reject target and no critical or major issues remain. Additional work is now optional strengthening rather than required triage.
