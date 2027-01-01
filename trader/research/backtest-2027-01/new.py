import json,glob,math,statistics as st,collections
B='/tmp/claude-0/bt'
def off(d): return 4 if '2026-03-08'<=d<'2026-11-01' else 5
def load(rows,D):
    for x in rows:
        d=x['t'][:10]; m=(int(x['t'][11:13])-off(d))*60+int(x['t'][14:16])
        if 570<=m<960: x['m']=m; D[d].append(x)
top=json.load(open(f'{B}/top100.json'))
DATA=collections.defaultdict(lambda: collections.defaultdict(list))
for f in sorted(glob.glob(f'{B}/top-*.json')):
    for s,rows in json.load(open(f)).items():
        if s in top:
            tmp=collections.defaultdict(list); load(rows,tmp)
            for d,v in tmp.items(): DATA[d][s]=v
SPY=collections.defaultdict(list); load(json.load(open(f'{B}/spy5.json')),SPY)
days=sorted(d for d in DATA if d in SPY)
print('Tage',len(days),days[0],days[-1])
prevc={}; first15v=collections.defaultdict(list)
for i,d in enumerate(days):
    for s,b in DATA[d].items():
        if i>0 and s in DATA[days[i-1]] and DATA[days[i-1]][s]: prevc[(s,d)]=DATA[days[i-1]][s][-1]['c']
def exitR(bars,j0,entry,stop,tgt):
    risk=entry-stop
    for b in bars[j0:]:
        if b['l']<=stop: return (min(stop,b['o'])-entry)/risk
        if b['h']>=tgt: return (max(tgt,b['o'])-entry)/risk
        if b['m']>=950: return (b['c']-entry)/risk
    return (bars[-1]['c']-entry)/risk
def vwap_pullback(minup=0.015,tgtR=2.0,tmax=870):
    out=[]
    for d in days:
        for s,b in DATA[d].items():
            pc=prevc.get((s,d))
            if not pc or len(b)<70 or b[0]['m']!=570: continue
            pv=0;vv=0;vw=[]
            for x in b: pv+=x['vw']*x['v'] if 'vw' in x else (x['h']+x['l']+x['c'])/3*x['v']; vv+=x['v']; vw.append(pv/vv if vv else x['c'])
            k=[i for i,x in enumerate(b) if x['m']==625]
            if not k: continue
            k=k[0]
            if not(b[k]['c']/pc-1>=minup and b[k]['c']>vw[k] and b[k]['c']>b[0]['o']): continue
            for i in range(k+1,len(b)-1):
                if b[i]['m']+5>tmax: break
                if b[i]['l']<=vw[i] and b[i]['c']>vw[i]:
                    e=b[i+1]['o']; stop=b[i]['l']-0.01; risk=e-stop
                    if risk<=0.01 or risk/e>0.03: break
                    R=exitR(b,i+1,e,stop,e+tgtR*risk if tgtR else 1e12)
                    out.append((d,R-0.0005*e/risk,risk/e)); break
                if b[i]['c']<vw[i]*0.995: break
    return out
def rel_strength(n=5,top=True,at=600):
    out=[]
    for d in days:
        sp=SPY[d]; spo=sp[0]['o'] if sp and sp[0]['m']==570 else None
        spa=[x for x in sp if x['m']==at-5]
        if not spo or not spa: continue
        sr=spa[0]['c']/spo-1; cand=[]
        for s,b in DATA[d].items():
            if len(b)<70 or b[0]['m']!=570: continue
            a=[i for i,x in enumerate(b) if x['m']==at-5]
            if not a or a[0]+1>=len(b): continue
            i=a[0]; cand.append((b[i]['c']/b[0]['o']-1-sr,s,i))
        cand.sort(reverse=top)
        for r,s,i in cand[:n]:
            b=DATA[d][s]; e=b[i+1]['o']; x=[y for y in b if y['m']<=950][-1]['c']
            out.append((d,(x/e-1-0.0005)*100,0))
    return out
def gap_go(mingap=0.04,volx=3,tgtR=2.0,direction=1):
    out=[]; hist=collections.defaultdict(list)
    for d in days:
        for s,b in DATA[d].items():
            if len(b)<70 or b[0]['m']!=570: continue
            v15=sum(x['v'] for x in b[:3]); h=hist[s]; avg=st.mean(h[-20:]) if len(h)>=10 else None; h.append(v15)
            pc=prevc.get((s,d))
            if not pc or not avg: continue
            g=b[0]['o']/pc-1
            if (direction>0 and g<mingap) or (direction<0 and g>-mingap) or v15<volx*avg: continue
            hi=max(x['h'] for x in b[:3]); lo=min(x['l'] for x in b[:3])
            for i in range(3,len(b)-1):
                if b[i]['m']+5>930: break
                if b[i]['c']>hi:
                    e=b[i+1]['o']; stop=lo; risk=e-stop
                    if risk<=0.01: break
                    R=exitR(b,i+1,e,stop,e+tgtR*risk if tgtR else 1e12); out.append((d,R-0.0005*e/risk,risk/e)); break
    return out
def summ(o,unit='R'):
    if len(o)<10: return f'n={len(o)} zu wenig'
    m=collections.defaultdict(list)
    for d,r,_ in o: m[d[:7]].append(r)
    pos=sum(1 for v in m.values() if st.mean(v)>0)
    h1=[r for d,r,_ in o if d<'2026-07-01']; h2=[r for d,r,_ in o if d>='2026-07-01']
    se=st.pstdev([r for _,r,_ in o])/math.sqrt(len(o))
    return f"Ø {st.mean(r for _,r,_ in o):+.3f}{unit} ±{se:.3f} (n={len(o)}) | H1 {st.mean(h1) if h1 else 0:+.3f} H2 {st.mean(h2) if h2 else 0:+.3f} | Monate positiv {pos}/{len(m)}"
print('VWAP-Pullback (+1,5% um 10:30, Ziel 2R)   ',summ(vwap_pullback()))
print('VWAP-Pullback (+1,5%, kein Ziel, bis Schluss)',summ(vwap_pullback(tgtR=None)))
print('VWAP-Pullback (+3% um 10:30, Ziel 2R)     ',summ(vwap_pullback(minup=0.03)))
print('Rel. Stärke Top 5 ab 10:00 bis Schluss    ',summ(rel_strength(),' %'))
print('Rel. Stärke Top 5 ab 10:30 bis Schluss    ',summ(rel_strength(at=630),' %'))
print('Rel. Schwäche Bottom 5 ab 10:00 (Rebound) ',summ(rel_strength(top=False),' %'))
print('Gap-and-Go ≥4% + 3x Volumen, ORB, 2R      ',summ(gap_go()))
print('Gap-and-Go ≥4% + 3x Volumen, kein Ziel    ',summ(gap_go(tgtR=None)))
print('Gap ≥2% + 2x Volumen, ORB, 2R             ',summ(gap_go(mingap=0.02,volx=2)))
print('Gap-down ≥4% + 3x Vol, Rückeroberung ORB-Hoch',summ(gap_go(direction=-1)))
