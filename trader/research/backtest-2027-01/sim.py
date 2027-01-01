import json,glob,math,statistics as st
B='/tmp/claude-0/bt'
days=json.load(open(f'{B}/days.json')); daily=json.load(open(f'{B}/daily.json'))
wl={}
for f in glob.glob('/home/user/trading/trader/state/watchlist-daily-2026*.json'):
    d=f[-13:-5]; d=f'{d[:4]}-{d[4:6]}-{d[6:]}'
    wl[d]={h['symbol']:h for h in json.load(open(f))['hits']}
def atr_prev(sym,d):
    b=[x for x in daily.get(sym,[]) if x['t'][:10]<d]
    if len(b)<16: return None,None
    tr=[max(b[i]['h']-b[i]['l'],abs(b[i]['h']-b[i-1]['c']),abs(b[i]['l']-b[i-1]['c'])) for i in range(len(b)-14,len(b))]
    return sum(tr)/14,b[-1]['c']
def hm(t): # UTC -> ET minutes (EST)
    h=int(t[11:13]);m=int(t[14:16]); return (h-5)*60+m
rows=[]
for d,syms in sorted(days.items()):
    m5=json.load(open(f'{B}/m5-{d}.json'))
    spy=m5.get('SPY',[])
    spyb=[x for x in spy if 570<=hm(x['t'])<960]
    spyhi=max(x['h'] for x in spyb[:3]) if len(spyb)>=3 else None
    for s in set(syms):
        bars=[x for x in m5.get(s,[]) if 570<=hm(x['t'])<960]
        if len(bars)<20 or [hm(x['t']) for x in bars[:3]]!=[570,575,580]: continue
        hi=max(x['h'] for x in bars[:3]); lo=min(x['l'] for x in bars[:3])
        trig=None
        for i in range(3,len(bars)):
            t=hm(bars[i]['t'])
            if t+5>930: break
            if bars[i]['c']>hi: trig=i;break
        if trig is None or trig+1>=len(bars): continue
        tb=bars[trig]; eb=bars[trig+1]
        entry=eb['o']; stop=math.floor((hi+lo)/2*100)/100; risk=entry-stop
        if risk<=0.01: continue
        tgt=entry+2*risk; R=None; ex=None
        for j in range(trig+1,len(bars)):
            b=bars[j]; t=hm(b['t'])
            if b['l']<=stop: R=(min(stop,b['o'])-entry)/risk; ex='stop';break
            if b['h']>=tgt: R=(max(tgt,b['o']) if b['o']>tgt else tgt); R=(R-entry)/risk; ex='target';break
            if t>=950: R=(b['c']-entry)/risk; ex='close';break
        if R is None: R=(bars[-1]['c']-entry)/risk; ex='close'
        atr,pc=atr_prev(s,d)
        h=wl[d].get(s,{})
        vol0=sum(x['v'] for x in bars[:3])/3
        spy_above = (spyhi is not None and any(hm(x['t'])==hm(tb['t']) and x['c']>spyhi for x in spyb))
        rows.append(dict(d=d,s=s,t=hm(tb['t'])+5,entry=entry,risk=risk,riskpct=risk/entry,R=R,ex=ex,
            atrr=(risk/atr if atr else None),pct_over=tb['c']/hi-1,orw=(hi-lo)/lo,gap=(bars[0]['o']/pc-1) if pc else None,
            setups=h.get('setups',[]),rsi=h.get('rsi'),dv=h.get('price',0)*h.get('volume',0),rv=tb['v']/vol0 if vol0 else None,
            spy=spy_above,slipR=0.0005*entry/risk))
json.dump(rows,open(f'{B}/rows.json','w'))
print(len(rows))
