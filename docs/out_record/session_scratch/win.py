import json,glob,math,collections
ts=collections.defaultdict(list)
for f in glob.glob('/home/user/CASS-VLA/out/phase2_tune/*.jsonl'):
    for l in open(f):
        r=json.loads(l)
        if r.get('retained'): ts[r['family']].append(r['t_dec'])
for fam,v in sorted(ts.items()):
    v=sorted(v); n=len(v); need=math.ceil(0.95*n); best=None
    for i in range(n-need+1):
        span=v[i+need-1]-v[i]
        if best is None or span<best[0]: best=(span,v[i],v[i+need-1])
    lo,hi=best[1],best[2]
    print(fam,"n",n,"need",need,"window",(lo,hi),"holds",sum(lo<=x<=hi for x in v),f"{sum(lo<=x<=hi for x in v)/n:.3f}")
