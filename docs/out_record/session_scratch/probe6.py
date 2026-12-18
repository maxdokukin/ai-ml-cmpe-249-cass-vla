import sys; sys.path.insert(0,'/home/user/CASS-VLA')
import numpy as np
from cassvla.scenarios import make_env
env=make_env("lead_brake_cutin",seed=1)
env.reset(seed=1)
h=env.hazards.hazards[0]
for _ in range(3): env.step([0,0])
eng=env.engine
orig=eng.step_physics_world
log=[]
def wrapped():
    log.append(("pre",float(h.obj.position[0]),float(h.obj.velocity[0])))
    orig()
    log.append(("post",float(h.obj.position[0]),float(h.obj.velocity[0])))
eng.step_physics_world=wrapped
env.step([0,0])
for l in log: print(l)
env.close()
