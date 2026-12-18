import sys, time, resource, os
sys.path.insert(0, os.getcwd())
from cassvla.planning import Oracle
o = Oracle("lane_blockage", start_seed=0, num_scenarios=5)
ts = []
for i in range(100):
    t0 = time.time(); o.label(i % 5, 1.5 + 0.5 * (i % 5)); ts.append(time.time() - t0)
    if i in (49, 99) or i % 10 == 9:
        print(i + 1, f"rss={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:.0f}MB", f"mean_last10={sum(ts[-10:])/10:.2f}", flush=True)
f, l = ts[:50], ts[50:]
print(f"first50 mean={sum(f)/50:.2f}s last50 mean={sum(l)/50:.2f}s")
o.close()
