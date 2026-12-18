import sys,time; sys.path.insert(0,'/home/user/CASS-VLA')
from cassvla.planning import Oracle
o=Oracle("lead_brake_cutin",start_seed=3,num_scenarios=1)
for t in (3.0,3.0,3.0,15.0,15.0,15.0,0.5):
    t0=time.time(); r=o.label(3,t); print(t,round(time.time()-t0,2),"s", sum(m['steps'] for m in r['metrics'].values()),"rollout steps")
o.close()
