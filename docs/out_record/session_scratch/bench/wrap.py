import sys, runpy, resource, time, os
rep = sys.argv[1]; sys.argv = sys.argv[2:]
t0 = time.time()
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
finally:
    with open(rep, "w") as f:
        f.write(f"wall={time.time()-t0:.1f} maxrss_mb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024:.0f} child_maxrss_mb={resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss/1024:.0f}\n")
