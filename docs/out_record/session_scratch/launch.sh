#!/bin/bash
cd /home/user/CASS-VLA
f=$1
s=$(date +%s.%N)
timeout 900 .venv/bin/python scripts/run_oracle.py --family $f --seeds 3 --out out/baseline/$f.jsonl > out/baseline/$f.log 2>&1
rc=$?
e=$(date +%s.%N)
echo "exit=$rc wall=$(echo "$e - $s" | bc)" > out/baseline/$f.time
