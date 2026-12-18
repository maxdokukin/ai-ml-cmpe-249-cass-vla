import sys,json
sys.path.insert(0,'.')
from cassvla.planning import Oracle
from cassvla.scenarios import make_env
import numpy as np
fam,seed,t=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); n=int(sys.argv[4])
o=Oracle(fam,start_seed=0,num_scenarios=20)
for i in range(n):
    o.label(seed,4.0+i*0.5)
r=o.label(seed,t)
print(json.dumps(dict(prior=n,c_star=r.get('c_star'),n_safe=r.get('n_safe'),ego=r.get('ego',{}).get('position'),hz=str(r.get('hazards',{}))[:150],scores={k:v['score'] for k,v in r.get('metrics',{}).items()})))
o.close()
