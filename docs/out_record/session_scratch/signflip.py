import sys,json,math
sys.path.insert(0,'.')
import numpy as np
from cassvla.scenarios import hazards as H
from cassvla.planning import Oracle
mode,fam,seed,t,prior=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5])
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
o=Oracle(fam,start_seed=0,num_scenarios=20)
for i in range(prior): o.label(seed,2.0+i*0.5)
r=o.label(seed,t)
hz=r['hazards']['hazards'] if 'hazards' in r else {}
print(mode,fam,'s',seed,'t',t,'prior',prior,'c*',r.get('c_star'),'n_safe',r.get('n_safe'),'ret',r.get('retained'),{k:v['position'] for k,v in hz.items()},{k:v['score'] for k,v in r.get('metrics',{}).items()})
env=o.env
o.close()
