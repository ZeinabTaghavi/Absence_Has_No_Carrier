import json,collections,sys
def summ(P, label):
    g=collections.defaultdict(collections.Counter)
    for p in P:
        g[('as' if p['assessed'] else 'un', p['polarity'], p.get('correct_kind',''))][p['answer']]+=1
    print(label)
    for k in sorted(g):
        c=g[k]; n=sum(c.values()); print('  ',k,n,{a:round(c[a]/n,3) for a in ('neg','pos','unk','invalid')})
def majority(P):
    g=collections.defaultdict(list)
    for p in P: g[(p['text_id'],p['member'])].append(p)
    out=[]
    for k,v in g.items():
        c=collections.Counter(p['answer'] for p in v); a,n=c.most_common(1)[0]
        q=dict(v[0]); q['answer']=a if n>=2 else 'unk'; out.append(q)
    return out
for f in sys.argv[1:]:
    P=[json.loads(l) for l in open(f)]
    if 'rot3' in f:
        summ(P, f.split('/')[-1]+' (each rotation)'); summ(majority(P), f.split('/')[-1]+' (majority of 3)')
    else: summ(P, f.split('/')[-1])
