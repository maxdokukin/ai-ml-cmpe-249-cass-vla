import sys; sys.path.insert(0,'/home/user/CASS-VLA')
import numpy as np
from cassvla.planning.oracle import Oracle
from cassvla.planning.candidates import cruise_candidate
from cassvla.planning.control import Tracker
o=Oracle("lead_brake_cutin",start_seed=0,num_scenarios=1)
env=o.env; env.reset(seed=0)
rn=env.engine.current_map.road_network
for k in range(3):
    l=rn.get_lane((">>",">>>",k)); print(k,type(l).__name__,l.length,l.position(0,0),l.position(40,0), l.local_coordinates([65,0]), l.width_at(0))
tr=Tracker(cruise_candidate(env,o.cruise,31.0),env.agent)
h=env.hazards.hazards[0]
prev=None
for k in range(120):
    pos0=np.array(h.obj.position); 
    env.step(tr.act(env.agent))
    pos1=np.array(h.obj.position)
    if k in (10,30,50,70,76,77,78,79,80,82,85,90,100):
        lon,lat=h.lane.local_coordinates(h.obj.position)
        print(k, "disp/step",(pos1-pos0)/0.1, "cmd",h.speed, "obj.speed",h.obj.speed, "vel",np.round(h.obj.velocity,2),"lane",h.lane_index,"lon,lat",round(lon,2),round(lat,2),"head",round(h.obj.heading_theta,3))
o.close()
