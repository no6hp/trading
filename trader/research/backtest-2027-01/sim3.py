import json,glob,math,statistics as st,collections
B='/tmp/claude-0/bt'
def off(d): return 4 if '2026-03-08'<=d<'2026-11-01' else 5
def hm(t): return (int(t[11:13])-off(t[:10]))*60+int(t[14:16])
DATA=collections.defaultdict(dict)
for f in sorted(glob.glob(f'{B}/top-*.json')):
    for s,bars in json.load(open(f)).items():
        for x in bars:
            x['m']=hm(x['t']); d=x['t'][:10]
            if 570<=x['m']<960: DATA[d].setdefault(s,[]).append(x)
# also Nov10-Dec31 for same top100 from m5 files
top=set(json.load(open(f'{B}/top100.json')))
for f in sorted(glob.glob(f'{B}/m5-*.json')):
    d=f[-15:-5]
    for s,bars in json.load(open(f)).items():
        if s in top:
            for x in bars:
                x['m']=hm(x['t'])
                if 570<=x['m']<960: DATA[d].setdefault(s,[]).append(x)
print('Tage',len(DATA))
def run(orbars=3,stopmode='mid',tgtR=2.0,tmin=585,tmax=930):
    out=[]
    for d,S in DATA.items():
        for s,bars in S.items():
            if len(bars)<20 or bars[0]['m']!=570 or bars[orbars-1]['m']!=570+5*(orbars-1): continue
            hi=max(x['h'] for x in bars[:orbars]); lo=min(x['l'] for x in bars[:orbars]); trig=None
            for i in range(orbars,len(bars)):
                t=bars[i]['m']+5
                if t>tmax: break
                if bars[i]['c']>hi:
                    if t>=tmin: trig=i
                    break
            if trig is None or trig+1>=len(bars): continue
            entry=bars[trig+1]['o']; stop=math.floor(((hi+lo)/2 if stopmode=='mid' else lo)*100)/100; risk=entry-stop
            if risk<=0.01: continue
            tgt=entry+tgtR*risk if tgtR else 1e12; R=None
            for b in bars[trig+1:]:
                if b['l']<=stop: R=(min(stop,b['o'])-entry)/risk;break
                if b['h']>=tgt: R=(max(tgt,b['o'])-entry)/risk;break
                if b['m']>=950: R=(b['c']-entry)/risk;break
            if R is None: R=(bars[-1]['c']-entry)/risk
            out.append((d,R-0.0005*entry/risk))
    return out
def summ(o):
    m=collections.defaultdict(list)
    for d,r in o: m[d[:7]].append(r)
    return f"gesamt {st.mean(r for d,r in o):+.3f} (n={len(o)}) | "+' '.join(f"{k[5:]}:{st.mean(v):+.2f}" for k,v in sorted(m.items()))
print('Basis 15-Min, Mitte, 2R:',summ(run()))
print('Stop Tief, 2R          :',summ(run(stopmode='low')))
print('30-Min, Tief, kein Ziel:',summ(run(orbars=6,tmin=600,stopmode='low',tgtR=None)))
print('60-Min, Mitte, 2R      :',summ(run(orbars=12,tmin=630)))
print('ab 11:30, Mitte, 2R    :',summ(run(tmin=690)))
d2=json.load(open(f'{B}/daily2.json'))['SPY']; print('SPY Monatsende:',[(x['t'][:10],x['c']) for x in d2 if x['t'][8:10]>='27'][::3])
print('==== Alternativen (top100, Jul–Dez) ====')
dd={s:{x['t'][:10]:x for x in v} for s,v in json.load(open(f'{B}/daily2.json')).items()}
def prevc(s,d):
    ks=sorted(k for k in dd.get(s,{}) if k<d); return dd[s][ks[-1]]['c'] if ks else None
def short_orb():
    out=[]
    for d,S in DATA.items():
        for s,bars in S.items():
            if len(bars)<20 or bars[0]['m']!=570 or bars[2]['m']!=580: continue
            hi=max(x['h'] for x in bars[:3]); lo=min(x['l'] for x in bars[:3]); trig=None
            for i in range(3,len(bars)):
                if bars[i]['m']+5>930: break
                if bars[i]['c']<lo: trig=i;break
            if trig is None or trig+1>=len(bars): continue
            e=bars[trig+1]['o']; stop=math.ceil((hi+lo)/2*100)/100; risk=stop-e
            if risk<=0.01: continue
            tgt=e-2*risk;R=None
            for b in bars[trig+1:]:
                if b['h']>=stop: R=-(max(stop,b['o'])-e)/risk;break
                if b['l']<=tgt: R=(e-min(tgt,b['o']))/risk;break
                if b['m']>=950: R=(e-b['c'])/risk;break
            if R is None: R=(e-bars[-1]['c'])/risk
            out.append((d,R-0.0005*e/risk))
    return out
print('ORB short (Bruch unter Range-Tief):',summ(short_orb()))
def gap(lo_,hi_,side):
    out=[]
    for d,S in DATA.items():
        for s,bars in S.items():
            pc=prevc(s,d)
            if not pc or len(bars)<70 or bars[0]['m']!=570: continue
            g=bars[0]['o']/pc-1
            if not(lo_<=g<hi_): continue
            e=bars[1]['o']; x=[b for b in bars if b['m']<=950][-1]['c']
            out.append((d,(side*(x/e-1)-0.0005)*100))   # in % not R
    return out
def summp(o):
    m=collections.defaultdict(list)
    for d,r in o: m[d[:7]].append(r)
    return f"Ø {st.mean(r for d,r in o):+.3f} % (n={len(o)}) | "+' '.join(f"{k[5:]}:{st.mean(v):+.2f}" for k,v in sorted(m.items()))
print('Gap-down >2%, kaufen 9:35, raus 15:55:',summp(gap(-9,-0.02,1)))
print('Gap-up >2%, short 9:35, raus 15:55   :',summp(gap(0.02,9,-1)))
print('Gap-up >2%, kaufen 9:35 (Momentum)   :',summp(gap(0.02,9,1)))
print('Alle, kaufen 9:35, raus 15:55        :',summp(gap(-9,9,1)))
