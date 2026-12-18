import json,glob,sys,collections
d=sys.argv[1]
recs=collections.defaultdict(list)
for f in sorted(glob.glob(f'/home/user/CASS-VLA/out/{d}/*.jsonl')):
    for l in open(f):
        r=json.loads(l); recs[r['family']].append(r)
for fam,rs in recs.items():
    lab=[r for r in rs if 'skipped' not in r]; sk=[r for r in rs if 'skipped' in r]
    ret=[r for r in lab if r['retained']]
    seeds=sorted({r['seed'] for r in rs})
    zero=[s for s in seeds if not any(r['retained'] for r in lab if r['seed']==s)]
    ts=sorted(r['t_dec'] for r in ret)
    print(fam,"labelled",len(lab),"skipped",len(sk),"retained",len(ret),f"rate {len(ret)/max(1,len(lab)):.2f}","zero-seeds",zero,"seeds",len(seeds))
    print("   retained t range",ts[:1],ts[-1:], "t hist", dict(sorted(collections.Counter(ts).items())))
