# S1: report harm-maximum fix (item 8)

Change: `2026-11-19_learned_selector/deliverables/report/report.tmpl.md:226`
- old: `... its harm rate at mid noise was at most 0.0117 over budgets 0.1 to 0.5 (section 6.2).`
- new: `... its harm rate at mid noise was at most 0.0133 (at budget 0.3) over budgets 0.1 to 0.5 (section 6.2).`
The template pulls only tables from JSON (`{{T:...}}`), not scalars, so the number is typed. SOURCES.md row 6.2 already states 0.0133 at budget 0.3, so it is unchanged.

JSON check: `out/v4_eval/final_geom.json` results["final/mid"]["signed"]["harm"] = {0.1: 0.002, 0.2: 0.0084, 0.3: 0.0133, 0.5: 0.0117}. Max 0.0133 at 0.3.

Other occurrences of 0.0117 as a harm maximum in deliverables/ (report, deck, SOURCES, slides.py): none besides the generated report files and the AUDIT/SOURCES notes that describe the error. Deck: no occurrence, nothing for S2.

Rebuild (env vars from ENV.md): `cd .../deliverables/report && .venv/bin/python build.py` ("built 8197 words"), then playwright Chromium `page.pdf(path="report.pdf")` on report.html (default page settings, same as the appendix command's defaults; --no-sandbox). PyMuPDF check: report.pdf contains "0.0133 (at budget 0.3)" and no "at most 0.0117". Regenerated: report.md, report.html, report.pdf.

Anchor check (static) of docs/final/build_joint_report.py `_one` anchors: the first line, "\n\nSeveral limits matter.", "\n\n## 2 Related work", "\n\n## 3 Setup", "\n## 7 Limitations\n", "\n## 8 Next steps\n", "\n## Appendix A Reproducibility\n". None is in or near line 226; the edit touches only one sentence in 6.4. Not run (out/voi_eval missing).

Left: whoever has Eshan's out/voi_eval runs `docs/final/build_joint_report.py` to regenerate the joint report from this report.md.
