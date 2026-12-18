#!/bin/bash
cd ~/CASS-VLA
export DISPLAY=:99 OMP_NUM_THREADS=1
.venv/bin/python scripts/render_frames.py --data out/v2_final_ds --split final --out out/v2_frames --procs 1 >> out/v2_frames.log 2>&1
.venv/bin/python scripts/render_frames.py --data out/v2_dataset --split test --out out/v2_frames --procs 1 >> out/v2_frames.log 2>&1
.venv/bin/python scripts/render_frames.py --data out/v2_dataset --split val --out out/v2_frames --procs 1 >> out/v2_frames.log 2>&1
echo done > out/v2_frames.done
