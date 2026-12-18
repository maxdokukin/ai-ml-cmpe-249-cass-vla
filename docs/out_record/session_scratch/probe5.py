import sys; sys.path.insert(0,'/home/user/CASS-VLA')
import numpy as np
from cassvla.scenarios import make_env
env=make_env("lead_brake_cutin",seed=1)
env.reset(seed=1)
h=env.hazards.hazards[0]
for _ in range(3): env.step([0,0])
w=env.engine.physics_world.dynamic_world
ps=[]
h.obj.set_velocity([1,0],8.0)
x0=h.obj.position[0]
for i in range(5):
    w.doPhysics(0.02,1,0.02); ps.append(round(float(h.obj.position[0]-x0),4)); print(i,ps[-1],"vel",round(float(h.obj.velocity[0]),3))
env.close()
