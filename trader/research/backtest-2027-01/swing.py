import json,glob,statistics as st,collections
B='/tmp/claude-0/bt'
daily={s:sorted(v,key=lambda x:x['t']) for s,v in json.load(open(f'{B}/daily.json')).items()}
idx={s:{x['t'][:10]:i for i,x in enumerate(v)} for s,v in daily.items()}
res=collections.defaultdict(list); base=collections.defaultdict(list)
for f in sorted(glob.glob('/home/user/trading/trader/state/watchlist-daily-2026*.json')):
    d=f[-13:-5]; d=f'{d[:4]}-{d[4:6]}-{d[6:]}'
    for h in json.load(open(f))['hits']:
        s=h['symbol']; i=idx.get(s,{}).get(d)
        if i is None: continue
        v=daily[s]
        for H in (1,3,5):
            if i+H-1<len(v) and v[i+H-1]['t'][:10]<='2026-12-31':
                r=v[i+H-1]['c']/v[i]['o']-1-0.001
                for k in h['setups']: res[(k,H)].append((d,r))
                base[H].append((d,r))
spy=daily['SPY']
for H in (1,3,5):
    print(f'--- Kauf zur Eröffnung, Verkauf nach {H} Tag(en) (netto 0,1 %)')
    print(f"  alle Treffer        Ø {st.mean(r for _,r in base[H]):+.2%} n={len(base[H])}")
    for k in ['breakout_20d','bull_flag','reclaim_ma20','oversold','oversold_bounce']:
        v=res[(k,H)]; a=[r for d,r in v if d<'2026-12-07']; b=[r for d,r in v if d>='2026-12-07']
        print(f"  {k:18s}  Ø {st.mean(r for _,r in v):+.2%} n={len(v)} | bis 4.12. {st.mean(a):+.2%} | ab 7.12. {st.mean(b):+.2%}")
