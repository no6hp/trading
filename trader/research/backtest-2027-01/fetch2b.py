import json,os,urllib.request,urllib.parse,time,sys
K=os.environ['ALPACA_API_KEY'];S=os.environ['ALPACA_SECRET_KEY'];OUT='/tmp/claude-0/bt'
def get(params):
    bars={};tok=None
    while True:
        p=dict(params,limit=10000,feed='sip',adjustment='raw')
        if tok: p['page_token']=tok
        u='https://data.alpaca.markets/v2/stocks/bars?'+urllib.parse.urlencode(p)
        for a in range(5):
            try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'APCA-API-KEY-ID':K,'APCA-API-SECRET-KEY':S}),timeout=90));break
            except Exception as e: print('retry',e,file=sys.stderr);time.sleep(3*(a+1))
        for s,b in (r.get('bars') or {}).items(): bars.setdefault(s,[]).extend(b)
        tok=r.get('next_page_token')
        if not tok: return bars
daily=json.load(open(f'{OUT}/daily.json'))
def dv(s): b=[x for x in daily[s] if x['t'][:10]<='2026-11-07'][-20:]; return sum(x['c']*x['v'] for x in b)/max(len(b),1)
top=sorted([s for s in daily if s not in('SPY','QQQ','GLD','IAU','GLDM') and len(daily[s])>40],key=dv,reverse=True)[:100]
json.dump(top,open(f'{OUT}/top100.json','w'))
# gold with extended hours, long history
if not os.path.exists(f'{OUT}/gold5.json'):
    g=get({'symbols':'GLD,IAU,GLDM','timeframe':'5Min','start':'2026-01-02T09:00:00Z','end':'2026-12-31T23:00:00Z'})
    json.dump(g,open(f'{OUT}/gold5.json','w')); print('gold',{k:len(v) for k,v in g.items()},flush=True)
for m in [('2026-01-01','2026-02-01'),('2026-02-01','2026-03-01'),('2026-03-01','2026-04-01'),('2026-04-01','2026-05-01'),('2026-05-01','2026-06-01'),('2026-06-01','2026-07-01'),('2026-11-10','2027-01-01')]:
    fn=f'{OUT}/top-{m[0]}.json'
    if os.path.exists(fn): continue
    b={}
    for i in range(0,100,50):
        b.update(get({'symbols':','.join(top[i:i+50]),'timeframe':'5Min','start':m[0]+'T13:00:00Z','end':m[1]+'T00:00:00Z'}))
    json.dump(b,open(fn,'w')); print(m,len(b),flush=True)
# daily for atr of top + SPY longer
if not os.path.exists(f'{OUT}/daily2.json'):
    json.dump(get({'symbols':','.join(top+['SPY','GLD','IAU']),'timeframe':'1Day','start':'2026-05-01','end':'2026-12-31'}),open(f'{OUT}/daily2.json','w'))
