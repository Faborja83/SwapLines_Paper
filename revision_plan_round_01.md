# Revision Plan Round 01

## Objective

Convert the manuscript from an internally coherent draft into a self-contained circulation paper by removing unfinished-work signals and replacing meta-draft language with standard academic prose.

## Revision Map

| Issue | Severity | File / Section | Edit Action | Verification Rule |
|---|---|---|---|---|
| Draft watermark and title-page draft language | Major | `paper/main.tex` | Remove watermark package and draft wording from title page | Validation PDF should have no `DRAFT` watermark or draft-focused title text |
| Visible appendix TODO blocks | Major | `paper/main.tex` | Remove unfinished appendix placeholders from the compiled manuscript | Validation build should contain no `TODO` text |
| Intro narrates drafting process | Major | `paper/section1_intro.tex` | Rewrite meta paragraphs into substantive "main findings" and "scope" paragraphs | Search should return no `current draft`, `earlier project`, or `reviewer` language |
| Data section sounds like project documentation | Minor | `paper/section4_data.tex` | Rewrite into standard paper language and neutral extension language | Search should return no `project-built`, `workspace`, or `trimmed main draft` language |
| Results section explains internal editorial choices | Major | `paper/section5_results.tex` | Rename and rewrite the scope subsection to state interpretation limits without process language | Search should return no `headline`, `trimmed`, or similar internal framing |
| Conclusion reads like a revision memo | Major | `paper/section7_conclusion.tex` | Rewrite as a direct paper conclusion with neutral future-work language | Search should return no `this revision`, `current draft`, or `project workspace` language |

## Execution Order

1. Fix `paper/main.tex`.
2. Rewrite intro, results scope, and conclusion.
3. Rewrite the data section.
4. Recompile and re-review.
