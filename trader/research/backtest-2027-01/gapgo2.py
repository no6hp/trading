import json,statistics as st,collections,math
B='/tmp/claude-0/bt'
D=json.load(open(f'{B}/dlong.json')); G=json.load(open(f'{B}/gapall.json'))
idx={s:{x[0]:i for i,x in enumerate(b)} for s,b in D.items()}
def off(d): return 4 if '2026-03-08'<=d<'2026-11-01' else 5
rows=[]
for d,S in G.items():
    for s,raw in S.items():
        i=idx[s].get(d); b=D[s]
        if i is None or i<21: continue
        pc=b[i-1][4]; g=b[i][1]/pc-1; adv=st.mean(x[5] for x in b[i-20:i])
        bars=[]
        for x in raw:
            m=(int(x['t'][11:13])-off(d))*60+int(x['t'][14:16])
            if 570<=m<960: x['m']=m; bars.append(x)
        if len(bars)<60 or bars[0]['m']!=570: continue
        v15=sum(x['v'] for x in bars[:3])/adv
        hi=max(x['h'] for x in bars[:3]); lo=min(x['l'] for x in bars[:3])
        for side in (1,):
            for i2 in range(3,len(bars)-1):
                if bars[i2]['m']+5>930: break
                if bars[i2]['c']>hi:
                    e=bars[i2+1]['o']
                    for stopmode in ('low','mid'):
                        stop=lo if stopmode=='low' else (hi+lo)/2; risk=e-stop
                        if risk<=0.01: continue
                        for tgtR in (2.0,None):
                            tgt=e+tgtR*risk if tgtR else 1e12; R=None
                            for x in bars[i2+1:]:
                                if x['l']<=stop: R=(min(stop,x['o'])-e)/risk;break
                                if x['h']>=tgt: R=(max(tgt,x['o'])-e)/risk;break
                                if x['m']>=950: R=(x['c']-e)/risk;break
                            if R is None: R=(bars[-1]['c']-e)/risk
                            rows.append(dict(d=d,s=s,g=g,v15=v15,t=bars[i2]['m']+5,stop=stopmode,tgt=tgtR,R=R-0.001*e/risk,riskpct=risk/e,price=e))
                    break
json.dump(rows,open(f'{B}/gaprows.json','w'))
def summ(o):
    if len(o)<15: return f'n={len(o)}'
    m=collections.defaultdict(list)
    for r in o: m[r['d'][:7]].append(r['R'])
    pos=sum(1 for v in m.values() if st.mean(v)>0)
    R=[r['R'] for r in o]; se=st.pstdev(R)/math.sqrt(len(R))
    h1=[r['R'] for r in o if r['d']<'2026-07-01']; h2=[r['R'] for r in o if r['d']>='2026-07-01']
    return f"Ø {st.mean(R):+.3f}R ±{se:.3f} n={len(o)} | H1 {st.mean(h1):+.3f} H2 {st.mean(h2):+.3f} | Monate + {pos}/{len(m)}"
print('(Kosten 0,1 % Round-Trip)')
for stop in ('low','mid'):
  for tgt in (2.0,None):
    base=[r for r in rows if r['stop']==stop and r['tgt']==tgt]
    print(f'== Stop {stop}, Ziel {tgt}')
    print('  Gap-up ≥4%, alle          ',summ([r for r in base if r['g']>=0.04]))
    print('  Gap-up ≥4%, v15≥10% ADV   ',summ([r for r in base if r['g']>=0.04 and r['v15']>=0.10]))
    print('  Gap-up ≥4%, v15≥20% ADV   ',summ([r for r in base if r['g']>=0.04 and r['v15']>=0.20]))
    print('  Gap-up ≥8%                ',summ([r for r in base if r['g']>=0.08]))
    print('  Gap-up ≥4%, Trigger ≤10:15',summ([r for r in base if r['g']>=0.04 and r['t']<=615]))
    print('  Gap-down ≤-4% (Rückerob.) ',summ([r for r in base if r['g']<=-0.04]))
    print('  Gap-down, v15≥20% ADV     ',summ([r for r in base if r['g']<=-0.04 and r['v15']>=0.20]))
