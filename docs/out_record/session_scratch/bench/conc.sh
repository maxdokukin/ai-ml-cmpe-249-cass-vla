#!/bin/bash
N=$1; B=/tmp/claude-1000/-home-user-CASS-VLA/c2831ba1-703e-4bb6-9be2-db96585b6de4/scratchpad/bench
cd /home/user/CASS-VLA; export PYTHONPATH=$PWD
rm -rf $B/c$N; mkdir -p $B/c$N
vmstat 5 > $B/c$N/vmstat.txt & VM=$!
(while true; do free -m | awk 'NR==2{print $3}' >> $B/c$N/mem.txt; sleep 3; done) & MM=$!
S=$(date +%s.%N); PIDS=""
for i in $(seq 0 $((N-1))); do
  if [ $((i%2)) -eq 0 ]; then F=lane_blockage; T="1.5 2.5 3.0 4.0"; else F=lead_brake_cutin; T="4.0 8.0 12.0 18.0"; fi
  timeout 300 .venv/bin/python $B/wrap.py $B/c$N/rep$i.txt scripts/run_oracle.py --family $F --seeds 5 --start-seed $((i*5)) --t $T --out $B/c$N/p$i.jsonl > $B/c$N/log$i.txt 2>&1 &
  PIDS="$PIDS $!"
done
wait $PIDS
E=$(date +%s.%N); kill $VM $MM
echo "N=$N wall=$(python3 -c "print(round($E-$S,1))")" | tee $B/c$N/summary.txt
