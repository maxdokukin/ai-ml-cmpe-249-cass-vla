#!/bin/bash
cd ~/CASS-VLA
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python scripts/run_sweep.py --out out/v2_sweep --start-seed 100 --seeds 300 --procs 16 > out/v2_sweep.log 2>&1
.venv/bin/python scripts/run_sweep.py --out out/v2_final --start-seed 400 --seeds 60 --procs 16 > out/v2_final.log 2>&1
echo done > out/v2_run.done
