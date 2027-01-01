import json,glob,math,statistics as st,itertools
B='/tmp/claude-0/bt'
days=json.load(open(f'{B}/days.json')); daily=json.load(open(f'{B}/daily.json'))
wl={}
for f in glob.glob('/home/user/trading/trader/state/watchlist-daily-2026*.json'):
    d=f[-13:-5]; d=f'{d[:4]}-{d[4:6]}-{d[6:]}'; wl[d]={h['symbol']:h for h in json.load(open(f))['hits']}
def hm(t): return (int(t[11:13])-5)*60+int(t[14:16])
DATA={}
for d,syms in sorted(days.items()):
    m5=json.load(open(f'{B}/m5-{d}.json'))
    DATA[d]={s:[x for x in m5.get(s,[]) if 570<=hm(x['t'])<960] for s in set(syms)}
    for s in DATA[d]:
        for x in DATA[d][s]: x['m']=hm(x['t'])
def run(orbars=3,stopmode='mid',tgtR=2.0,tmin=585,tmax=930,setup=None):
    out=[]
    for d,S in DATA.items():
        for s,bars in S.items():
            if setup and setup not in wl[d].get(s,{}).get('setups',[]): continue
            if len(bars)<20 or bars[0]['m']!=570 or bars[orbars-1]['m']!=570+5*(orbars-1): continue
            hi=max(x['h'] for x in bars[:orbars]); lo=min(x['l'] for x in bars[:orbars])
            trig=None
            for i in range(orbars,len(bars)):
                t=bars[i]['m']+5
                if t>tmax: break
                if t>=tmin and bars[i]['c']>hi: trig=i;break
                if bars[i]['c']>hi: break   # first breakout only (outside window -> skip)
            if trig is None or trig+1>=len(bars): continue
            entry=bars[trig+1]['o']
            stop=math.floor(((hi+lo)/2 if stopmode=='mid' else lo)*100)/100
            risk=entry-stop
            if risk<=0.01: continue
            tgt=entry+tgtR*risk if tgtR else 1e12; R=None
            for j in range(trig+1,len(bars)):
                b=bars[j]
                if b['l']<=stop: R=(min(stop,b['o'])-entry)/risk;break
                if b['h']>=tgt: R=(max(tgt,b['o'])-entry)/risk;break
                if b['m']>=950: R=(b['c']-entry)/risk;break
            if R is None: R=(bars[-1]['c']-entry)/risk
            out.append((d,R-0.0005*entry/risk))
    return out
def summ(o):
    a=[r for d,r in o if d<'2026-12-07']; b=[r for d,r in o if d>='2026-12-07']
    f=lambda v:f"{st.mean(v):+.3f} (n={len(v)})" if v else '-'
    return f"gesamt {f([r for d,r in o])} | 10.11.–4.12. {f(a)} | 7.–31.12. {f(b)}"
import sys
print('Basis (15-Min-OR, Stop Mitte, Ziel 2R):',summ(run()))
for t in [1.0,1.5,3.0,None]: print(f'Ziel {t}R:',summ(run(tgtR=t)))
print('Stop OR-Tief, 2R:',summ(run(stopmode='low')))
print('Stop OR-Tief, 1R:',summ(run(stopmode='low',tgtR=1.0)))
print('30-Min-OR, 2R:',summ(run(orbars=6,tmin=600)))
print('30-Min-OR, Stop Tief, kein Ziel:',summ(run(orbars=6,tmin=600,stopmode='low',tgtR=None)))
print('Trigger erst ab 11:30:',summ(run(tmin=690)))
print('Trigger ab 11:30, kein Ziel:',summ(run(tmin=690,tgtR=None)))
print('60-Min-OR (bis 10:30), 2R:',summ(run(orbars=12,tmin=630)))
for k in ['breakout_20d','bull_flag','reclaim_ma20','oversold','oversold_bounce']:
    print('Setup',k,':',summ(run(setup=k)))
