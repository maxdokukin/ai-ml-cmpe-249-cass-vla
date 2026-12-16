# Environment baseline (S0, 2026-11-27)

## Python
- `/home/user/CASS-VLA/.venv/bin/python` -> uv-managed CPython 3.11.18 (`~/.local/share/uv/python/cpython-3.11.18-linux-x86_64-gnu`).
- uv 0.13.10 in `~/.local/bin` (installed with the official installer; `export PATH=$HOME/.local/bin:$PATH`).
- Versions: metadrive-simulator 0.4.3 (git pin), numpy 2.4.6, opencv-python 5.1.0.95, scikit-learn 1.9.1, pytest 9.2.0,
  python-pptx 1.0.2, cairosvg 2.9.1, playwright 1.65.2 (Chromium headless shell 159.0.8154.6, build 1255), PyMuPDF 2.2. No torch.
- `setup.sh` was run with `SETUP_LOG_DIR=/tmp/claude-1000/setuplog` (default log dir is a Mac path). Its cv2 check FAILED at first
  (`ImportError: libxcb.so.1`): the machine has no system libs. Fixed with the user-space libs below; `import metadrive, cassvla, numpy, cv2` then works.
  `scripts/check_setup.py` was not re-run.
- PyMuPDF: `import pymupdf` (the `fitz` name prints a deprecation warning).

## User-space system libraries (no root)
Debs fetched with `apt-get download` (works without root), unpacked with `dpkg -x` into `~/.local/share/cassvla-libs`
(libxcb, libGL/glvnd, X11 libs, glib, nss/nspr, atk, gbm, xkbcommon, asound, cairo, pixman, freetype, fontconfig, harfbuzz, png,
fonts-dejavu-core, fonts-roboto-unhinted, and their deps). Fonts config: `~/.local/share/cassvla-libs/fonts.conf`.

Env vars needed for EVERY python run (cv2/metadrive, cairosvg, chromium):
```
export PATH=$HOME/.local/bin:$PATH
export LD_LIBRARY_PATH=$HOME/.local/share/cassvla-libs/usr/lib/x86_64-linux-gnu
export FONTCONFIG_FILE=$HOME/.local/share/cassvla-libs/fonts.conf   # needed for Chromium text; without it PDFs have no text
export OMP_NUM_THREADS=1
```

## Chromium to PDF (works)
Playwright (python):
```
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); pg.goto("file:///abs/x.html"); pg.pdf(path="x.pdf"); b.close()
```
Verified: output PDF has 1 page and extractable text "Hello\ntest". Direct binary also available:
`~/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell --headless --no-sandbox --no-pdf-header-footer --virtual-time-budget=5000 --print-to-pdf=out.pdf file:///abs/x.html`
(same two env vars). `make_pdf.sh` still points to a dead scratchpad; override the two vars to the paths above.
cairosvg SVG->PDF verified (needs LD_LIBRARY_PATH).

## tectonic (works)
`~/.local/bin/tectonic`, 0.17.0 (musl x86_64 release). Verified: minimal `\documentclass[conference]{IEEEtran}` with title, section,
`\cite` + one-entry .bib (`IEEEtran` bibstyle) compiled with `tectonic main.tex` to a 10.7 KiB PDF (packages downloaded on first build,
needs internet; test dir /tmp/claude-1000/ieee). No env vars needed.

## Tests (one file at a time, OMP_NUM_THREADS=1, 8 GB box)
| file | result |
|---|---|
| test_ablations | 4 passed |
| test_eval | 6 passed |
| test_eval_voi | 6 passed |
| test_figures | 1 passed |
| test_frames | **1 failed, 4 errors** (see below) |
| test_hazards | 11 passed (244 s) |
| test_hypotheses | 18 passed |
| test_joint_deliverables | 3 skipped ("VoI result files in out/ are not on this machine") |
| test_make_voi_page | 1 passed |
| test_oracle | 4 passed |
| test_scenarios | 7 passed |
| test_tools | 6 passed |
| test_vlm_probe | 2 passed |
| test_vlm | 19 passed |
| test_vlm_yesno | 3 passed |
| test_voi_diagnosis | 2 passed |
| test_voi_figures | 1 passed |
| test_voi | 12 passed |
| test_voi_scripts | 7 passed |
| test_windows | 2 passed |

Total: 113 passed, 1 failed, 4 errors, 3 skipped.

## Not working
- `tests/test_frames.py` (offscreen 3D rendering): `Exception: Could not open window.` (panda3d ShowBase.py:806) in all 5 tests.
  The machine has no display/GL. Not investigated further (would need a virtual X server / EGL, not available in user space here).
- `tests/test_joint_deliverables.py` is skipped entirely until Eshan's `out/voi_eval` files exist here. Items 7/8 cannot be verified by it on this machine.
