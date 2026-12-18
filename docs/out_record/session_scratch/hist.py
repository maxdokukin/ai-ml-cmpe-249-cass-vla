import sys,math
sys.path.insert(0,'.')
import numpy as np
from cassvla.scenarios import hazards as H
from cassvla.planning import Oracle
mode=sys.argv[1]
if mode=='flip':
    def _drive(self,dt):
        if self.speed<self.target_speed: self.speed=min(self.target_speed,self.speed+self.accel*dt)
        elif self.speed>self.target_speed: self.speed=max(self.target_speed,self.speed-self.accel*dt)
        lon,lat=self.lane.local_coordinates(self.obj.position)
        lon=float(np.clip(lon,0.0,self.lane.length))
        h=self.lane.heading_theta_at(lon)
        fwd=np.array([math.cos(h),math.sin(h)]); left=np.array([-math.sin(h),math.cos(h)])
        d=fwd-0.25*(self.target_lat-lat)*left
        d/=np.linalg.norm(d)
        self.obj.set_velocity(d,self.speed,in_local_frame=False)
        self.obj.set_heading_theta(math.atan2(d[1],d[0]))
    H.KinematicVehicle._drive=_drive
o=Oracle('occluded_cross_traffic',start_seed=0,num_scenarios=5)
grid=[round(float(t),2) for t in np.arange(0.5,12.01,0.5)]
for seed in (0,1):
    for t in grid:
        r=o.label(seed,t)
        if 'skipped' in r: break
for t in [x for x in grid if x<=4.0]:
    r=o.label(2,t)
print('RES',mode,'n_safe',r['n_safe'],'c*',r['c_star'],{k:v['score'] for k,v in r['metrics'].items()},'closest',r['metrics']['keep']['closest_actor'])
o.close()
