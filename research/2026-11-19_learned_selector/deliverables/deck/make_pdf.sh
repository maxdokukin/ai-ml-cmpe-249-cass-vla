#!/bin/bash
# Needs a Chromium headless shell. Override the three paths with env vars if your copies live elsewhere:
#   CASSVLA_LIBS  directory with the missing system libraries (LD_LIBRARY_PATH)
#   CASSVLA_FONTS fontconfig file that points at Roboto
#   CHROME_SHELL  chrome-headless-shell binary (Playwright's chromium_headless_shell)
export LD_LIBRARY_PATH="${CASSVLA_LIBS:-$HOME/.local/share/cassvla-libs/usr/lib/x86_64-linux-gnu}"
export FONTCONFIG_FILE="${CASSVLA_FONTS:-$HOME/.local/share/cassvla-libs/fonts.conf}"
CHROME="${CHROME_SHELL:-$HOME/.cache/ms-playwright/chromium_headless_shell-1255/chrome-headless-shell-linux64/chrome-headless-shell}"
cd "$(dirname "$0")"
"$CHROME" --headless --no-sandbox --no-pdf-header-footer --virtual-time-budget=5000 --print-to-pdf=deck.pdf "file://$PWD/deck.html"
