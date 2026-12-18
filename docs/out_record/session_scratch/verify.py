import json,glob,collections,sys
sys.path.insert(0,'.')
from cassvla.scenarios.families import FAMILIES
def load(pat):
    d={}
    for p in glob.glob(pat):
        for l in open(p):
            r=json.loads(l); d[(r['family'],r['seed'],r['t_dec'])]=r
    return d
for name,pat in (('tune','out/phase2_tune/*.jsonl'),('val','out/phase2_val/*.jsonl')):
    d=load(pat); c=collections.defaultdict(lambda:[0,0,0])
    for (f,s,t),r in d.items():
        lo,hi=FAMILIES[f].t_window
        if not lo<=t<=hi: continue
        if 'skipped' in r: c[f][1]+=1; continue
        c[f][0]+=1; c[f][2]+=bool(r['retained'])
    print(name,dict(c))
b=load('out/baseline/*.jsonl'); t=load('out/phase2_tune/*.jsonl')
tot=diff_star=diff_safe=diff_ret=0; maxd=collections.Counter(); ex=[]
for k,r in b.items():
    q=t.get(k)
    if not q or 'skipped' in r or 'skipped' in q: continue
    tot+=1
    sa={n:m['safe'] for n,m in r['metrics'].items()}; sb={n:m['safe'] for n,m in q['metrics'].items()}
    if r['c_star']!=q['c_star']: diff_star+=1
    if sa!=sb: diff_safe+=1; ex.append((k,r['n_safe'],q['n_safe']))
    if r['retained']!=q['retained']: diff_ret+=1
    for n in r['metrics']:
        d=abs(r['metrics'][n]['score']-q['metrics'][n]['score'])
        if d>maxd[k[0]]: maxd[k[0]]=round(d,2)
print('baseline vs tune, same (family,seed,t):',tot,'c_star differs',diff_star,'safe flags differ',diff_safe,'retained differs',diff_ret)
print('max score diff',dict(maxd)); print(ex[:12])
