#!/bin/bash
# usage: job.sh dir fam start seeds tmax
cd /home/user/CASS-VLA
d=$1; fam=$2; st=$3; n=$4; tmax=$5
export OMP_NUM_THREADS=1
if [ "$tmax" = "win" ]; then T=""; else T="--t $(seq -s' ' 0.5 0.5 $tmax)"; fi
.venv/bin/python scripts/run_oracle.py --family $fam --start-seed $st --seeds $n $T --out out/$d/${fam}_${st}.jsonl > out/$d/${fam}_${st}.log 2>&1
