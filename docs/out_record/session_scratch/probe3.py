import sys; sys.path.insert(0,'/home/user/CASS-VLA')
import numpy as np
from cassvla.planning.oracle import Oracle
o=Oracle("lead_brake_cutin",start_seed=1,num_scenarios=1)
def y(): 
    h=o.env.hazards.hazards[0]; return tuple(np.round(h.obj.position,3)), round(h.speed,3)
print("fresh prefix 2.0 ->", (o._prefix(1,2.0), y())[1])
print("again prefix 2.0 ->", (o._prefix(1,2.0), y())[1])
print("prefix 0.5 ->", (o._prefix(1,0.5), y())[1])
print("prefix 1.0 ->", (o._prefix(1,1.0), y())[1])
print("prefix 2.0 ->", (o._prefix(1,2.0), y())[1])
for t in (0.5,1.0,2.0):
    r=o.label(1,t); print("label",t,r['hazards']['hazards']['cutter']['position'])
    print("  after label y()", y())
    o._prefix(1,t); print("  prefix after", y())
o.close()
