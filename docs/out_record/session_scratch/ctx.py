import sys,json
sys.path.insert(0,'.')
from cassvla.planning import Oracle
ss,n,seed,t=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4])
o=Oracle('occluded_cross_traffic',start_seed=ss,num_scenarios=n)
r=o.label(seed,t)
print('RES start_seed',ss,'num',n,'n_safe',r['n_safe'],'c*',r['c_star'],{k:v['position'] for k,v in r['hazards']['hazards'].items()},{k:v['score'] for k,v in r['metrics'].items()})
o.close()
