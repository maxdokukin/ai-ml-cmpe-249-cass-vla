import sys; sys.path.insert(0,'/home/user/CASS-VLA')
import numpy as np
from cassvla.planning.oracle import Oracle
from cassvla.planning.candidates import cruise_candidate
from cassvla.planning.control import Tracker
o=Oracle("lead_brake_cutin",start_seed=0,num_scenarios=3)
for seed in (0,1,2):
    env=o.env; env.reset(seed=seed)
    tr=Tracker(cruise_candidate(env,o.cruise,31.0),env.agent)
    prev=None
    print("seed",seed, env.hazards.get_state()['hazards'])
    for k in range(300):
        _,_,term,trunc,info=env.step(tr.act(env.agent))
        h=list(env.hazards.hazards)[0]
        if k%10==9 or h.fired and k%2==0 and len(h.fired)==1 and k<400 and False:
            st=h.state()
            print(f"t={(k+1)/10:.1f} ego=({env.agent.position[0]:.1f},{env.agent.position[1]:.2f}) v={env.agent.speed:.2f} {h.name}=({st['position'][0]:.1f},{st['position'][1]:.2f}) sp={st['speed']} fired={st['fired']}")
        if term or trunc:
            print("END",k+1,{x:info.get(x) for x in ('arrive_dest','crash_vehicle','out_of_road','max_step')}); break
o.close()
