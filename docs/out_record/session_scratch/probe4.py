import sys; sys.path.insert(0,'/home/user/CASS-VLA')
import numpy as np
from cassvla.scenarios import make_env
env=make_env("lead_brake_cutin",seed=1)
env.reset(seed=1)
gc=env.engine.global_config
print("dt",gc["physics_world_step_size"],"repeat",gc["decision_repeat"])
l=env.engine.current_map.road_network.get_lane((">>",">>>",1))
print("position(20,1.0)",l.position(20,1.0),"local_coordinates of (20,4.5)",l.local_coordinates([20,4.5]),"of (20,2.5)",l.local_coordinates([20,2.5]))
h=env.hazards.hazards[0]
for k in range(40):
    p0=np.array(h.obj.position); env.step([0,0]); p1=np.array(h.obj.position)
    if k in (0,1,2,3,10,30): print(k,"disp/dt",np.round((p1-p0)/0.1,3),"cmd",round(h.speed,3),"ratio",round(((p1-p0)/0.1)[0]/h.speed,3))
env.close()
