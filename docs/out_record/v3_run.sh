#!/bin/bash
cd ~/CASS-VLA
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
.venv/bin/python scripts/run_sweep.py --out out/v3_final --start-seed 760 --seeds 100 --procs 14 > out/v3_final.log 2>&1
.venv/bin/python scripts/run_sweep.py --out out/v3_extra --start-seed 860 --seeds 200 --procs 14 > out/v3_extra.log 2>&1
echo done > out/v3_run.done
