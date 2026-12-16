"""Run Max's make_figures.py unchanged, except that save() writes vector PDFs to paper/figures/.

Default: all figures at their original size (13.33 in wide).
With --1col: only f1_pareto_mid and f2_unsafe_mid, as *_1col.pdf with a one-column figsize and smaller
fonts/markers (output format only; the data and curves are the same). The originals are not touched.
"""
import re, sys
R = "/home/user/CASS-VLA"
src = open(f"{R}/research/2026-11-19_learned_selector/deliverables/figures/make_figures.py").read()
old = '''    for ext in ("png", "svg"):
        fig.savefig(f"{OUT}/{name}.{ext}", dpi=200)'''
assert old in src
src = src.replace('"svg.fonttype": "none"', '"svg.fonttype": "none", "pdf.fonttype": 42')
if "--1col" in sys.argv:
    new = '''    if name in ("f1_pareto_mid", "f2_unsafe_mid"):
        fig.savefig(f"{R}/paper/figures/{name}_1col.pdf")'''
    src = src.replace(old, new)
    src = src.replace('"font.size": 15, "axes.titlesize": 18, "axes.labelsize": 16, "xtick.labelsize": 14,\n    "ytick.labelsize": 14, "legend.fontsize": 14',
                      '"font.size": 7, "axes.titlesize": 8, "axes.labelsize": 7, "xtick.labelsize": 6.5,\n    "ytick.labelsize": 6.5, "legend.fontsize": 6')
    src = src.replace("figsize=(13.33, 7.5)", "figsize=(3.45, 2.6)")
    src = re.sub(r"fontsize=\d+", "fontsize=6", src)
    src = src.replace("ms=7, lw=2.5", "ms=3, lw=1.3").replace("ms=20", "ms=9").replace("lw=1.8", "lw=1.0").replace("ls=\":\", lw=2)", "ls=\":\", lw=1)")
    src = src.replace('ax.set_title(title, loc="left", color=INK)', "pass")
    src = re.sub(r'    ax\.text\(1\.1, 0\.35.*\n', "    pass  # 0.6 note goes in the caption\n", src)
    src = src.replace('"calls per decision (selectors: budget, max 1; always_on: 3)"', '"calls per decision (selectors: budget, max 1; always_on: 3)"')
else:
    new = '''    fig.savefig(f"{R}/paper/figures/{name}.pdf")'''
    src = src.replace(old, new)
exec(compile(src, "make_figures.py", "exec"), {"__name__": "__main__"})
