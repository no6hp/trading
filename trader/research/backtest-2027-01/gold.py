import json,math,statistics as st,collections
B='/tmp/claude-0/bt'
def off(d): return 4 if '2026-03-08'<=d<'2026-11-01' else 5
g=json.load(open(f'{B}/gold5.json'))
def days(sym):
    D=collections.defaultdict(list)
    for x in g[sym]:
        d=x['t'][:10]; x['m']=(int(x['t'][11:13])-off(d))*60+int(x['t'][14:16]); D[d].append(x)
    return D
for sym in ['GLD','IAU']:
    D=days(sym)
    # volume profile
    vp=collections.defaultdict(list)
    for d,b in D.items():
        for x in b: vp[x['m']//60].append(x['v'])
    hv={h:sum(v)/len(D) for h,v in vp.items()}
    print(sym,'Ø Stück/Stunde ET:',' '.join(f"{h}h:{hv.get(h,0)/1000:.0f}k" for h in range(4,16)))
    first=[b for d,b in sorted(D.items())]; print(sym,'Kurs',first[0][0]['o'],'->',first[-1][-1]['c'])
def orb(D,side,orbars=3,tgt=2.0):
    out=[]
    for d,bars in D.items():
        b=[x for x in bars if 570<=x['m']<960]
        if len(b)<60 or b[0]['m']!=570: continue
        hi=max(x['h'] for x in b[:orbars]); lo=min(x['l'] for x in b[:orbars]); trig=None
        for i in range(orbars,len(b)):
            if b[i]['m']+5>930: break
            if (side>0 and b[i]['c']>hi) or (side<0 and b[i]['c']<lo): trig=i;break
        if trig is None or trig+1>=len(b): continue
        e=b[trig+1]['o']; mid=(hi+lo)/2; risk=side*(e-mid)
        if risk<=0.005: continue
        R=None
        for x in b[trig+1:]:
            if (side>0 and x['l']<=mid) or (side<0 and x['h']>=mid): R=-1.0;break
            if (side>0 and x['h']>=e+tgt*risk) or (side<0 and x['l']<=e-tgt*risk): R=tgt;break
            if x['m']>=950: R=side*(x['c']-e)/risk;break
        if R is None: continue
        out.append((d,R-0.0004*e/risk,risk/e))
    return out
def london(D,side,r0=180,r1=300,t_end=565,tgt=2.0,cost=0.0015):
    # Range 03:00-05:00 ET (09-11 DE), Einstieg 05:00-t_end, raus t_end
    out=[]
    for d,bars in D.items():
        rb=[x for x in bars if r0<=x['m']<r1]; tb=[x for x in bars if r1<=x['m']<=t_end]
        if len(rb)<12 or len(tb)<10: continue
        hi=max(x['h'] for x in rb); lo=min(x['l'] for x in rb); trig=None
        for i,x in enumerate(tb):
            if (side>0 and x['c']>hi) or (side<0 and x['c']<lo): trig=i;break
        if trig is None or trig+1>=len(tb): continue
        e=tb[trig+1]['o']; mid=(hi+lo)/2; risk=side*(e-mid)
        if risk<=0.005: continue
        R=side*(tb[-1]['c']-e)/risk
        for x in tb[trig+1:]:
            if (side>0 and x['l']<=mid) or (side<0 and x['h']>=mid): R=-1.0;break
            if (side>0 and x['h']>=e+tgt*risk) or (side<0 and x['l']<=e-tgt*risk): R=tgt;break
        out.append((d,R-cost*e/risk,risk/e))
    return out
def summ(o):
    if not o: return '-'
    m=collections.defaultdict(list)
    for d,r,_ in o: m[d[:7]].append(r)
    pos=sum(1 for v in m.values() if st.mean(v)>0)
    return f"Ø {st.mean(r for d,r,_ in o):+.3f} R (n={len(o)}, Risiko Ø {st.mean(x for *_,x in o):.2%}) | Monate positiv {pos}/{len(m)}"
D=days('GLD')
print('GLD ORB long  (Regulär, 15 Min, 2R):',summ(orb(D,1)))
print('GLD ORB short (Regulär, 15 Min, 2R):',summ(orb(D,-1)))
print('GLD ORB long  30-Min-Range        :',summ(orb(D,1,orbars=6)))
for cost in [0.0005,0.0015]:
  print(f'-- Vormittag: Range 03–05 ET (9–11 DE), Ausbruch 05–09:25 ET, Kosten {cost:.2%}')
  print('   long :',summ(london(D,1,cost=cost)))
  print('   short:',summ(london(D,-1,cost=cost)))
  print('   long, raus 11:00 ET:',summ(london(D,1,t_end=660,cost=cost)))
  print('   short, raus 11:00 ET:',summ(london(D,-1,t_end=660,cost=cost)))
