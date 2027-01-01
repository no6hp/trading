import json,statistics as st,collections
D=json.load(open('/tmp/claude-0/bt/dlong.json'))
def rsi(c,n=14):
    if len(c)<n+1: return None
    g=[max(0,c[i]-c[i-1]) for i in range(1,len(c))]; l=[max(0,c[i-1]-c[i]) for i in range(1,len(c))]
    ag,al=sum(g[:n])/n,sum(l[:n])/n
    for i in range(n,len(g)): ag=(ag*(n-1)+g[i])/n; al=(al*(n-1)+l[i])/n
    return 100-100/(1+ag/al) if al else 100
res=collections.defaultdict(lambda: collections.defaultdict(list)); base=collections.defaultdict(lambda: collections.defaultdict(list))
for s,b in D.items():
    if s in('SPY','QQQ','GLD','IAU','GLDM'): continue
    c=[x[4] for x in b]
    # incremental wilder rsi
    rs=[None]*len(c)
    if len(c)<40: continue
    g=[0]+[max(0,c[i]-c[i-1]) for i in range(1,len(c))]; l=[0]+[max(0,c[i-1]-c[i]) for i in range(1,len(c))]
    ag=sum(g[1:15])/14; al=sum(l[1:15])/14
    for i in range(15,len(c)):
        ag=(ag*13+g[i])/14; al=(al*13+l[i])/14; rs[i]=100-100/(1+ag/al) if al else 100
    for i in range(30,len(c)-6):
        if c[i]<5 or b[i][5]<1e6: continue
        d=b[i][0]; m=d[:7]
        tags=[]
        if rs[i-1] is not None and rs[i-1]<30 and c[i]>c[i-1]: tags.append('oversold_bounce')
        if rs[i] is not None and rs[i]<30: tags.append('oversold')
        if c[i]>max(c[i-20:i]): tags.append('breakout_20d')
        for H in (1,3,5):
            r=c[i+H]/b[i+1][1]-1-0.001
            base[H][d].append(r)
            for t in tags: res[(t,H)][d].append(r)
def agg(byday,base_by_day):
    # equal weight per signal day, excess vs all-liquid baseline of same day
    ex=[];raw=[];months=collections.defaultdict(list);n=0
    for d,v in byday.items():
        a=st.mean(v); bb=st.mean(base_by_day[d]); ex.append(a-bb); raw.append(a); months[d[:7]].append(a-bb); n+=len(v)
    pos=sum(1 for v in months.values() if st.mean(v)>0)
    return f"Ø {st.mean(raw):+.2%} roh, {st.mean(ex):+.2%} über Markt | Tage {len(byday)}, Trades {n} | Monate besser als Markt: {pos}/{len(months)}"
for H in (1,3,5):
    allr=[r for v in base[H].values() for r in v]
    print(f'=== Halten {H} Tag(e): Basis alle liquiden Aktien Ø {st.mean(allr):+.2%}')
    for t in ['oversold_bounce','oversold','breakout_20d']:
        for per,(a,b_) in {'Okt24–Dez25':('2024','2025-12-31'),'2026':('2026','2026-12-31')}.items():
            sub={d:v for d,v in res[(t,H)].items() if a<=d<=b_}
            print(f'  {t:16s} {per:11s} {agg(sub,base[H])}')
