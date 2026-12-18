#!/bin/bash
# stop frame rendering if available memory gets low; exits when the render chain ends
while pgrep -f "^/bin/bash out/v2_frames_run.sh" >/dev/null; do
  avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  if [ "$avail" -lt 700 ]; then
    kill $(pgrep -f "^/bin/bash out/v2_frames_run.sh")
    P=$(pgrep -f "^.venv/bin/python scripts/render_frames.py")
    for p in $P; do for c in $(pgrep -P $p); do kill $c; done; kill $p; done
    echo "$(date) killed render at ${avail} MB available" >> out/v2_frames_guard.log
    exit 1
  fi
  sleep 5
done
echo "$(date) render chain ended" >> out/v2_frames_guard.log
