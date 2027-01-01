import json,os,glob,urllib.request,urllib.parse,time,sys
K=os.environ['ALPACA_API_KEY'];S=os.environ['ALPACA_SECRET_KEY']
OUT='/tmp/claude-0/bt'
def get(params):
    bars={};tok=None
    while True:
        p=dict(params); p['limit']=10000; p['feed']='sip'; p['adjustment']='raw'
        if tok: p['page_token']=tok
        u='https://data.alpaca.markets/v2/stocks/bars?'+urllib.parse.urlencode(p)
        for a in range(4):
            try:
                r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'APCA-API-KEY-ID':K,'APCA-API-SECRET-KEY':S}),timeout=60));break
            except Exception as e:
                print('retry',e,file=sys.stderr);time.sleep(3*(a+1))
        for s,b in (r.get('bars') or {}).items(): bars.setdefault(s,[]).extend(b)
        tok=r.get('next_page_token')
        if not tok: return bars
files=sorted(glob.glob('/home/user/trading/trader/state/watchlist-daily-2026*.json'))
allsym=set()
days={}
for f in files:
    d=f[-13:-5]; d=f'{d[:4]-0 if False else d[:4]}-{d[4:6]}-{d[6:]}'
    hs=json.load(open(f))['hits']; days[d]=[h['symbol'] for h in hs]; allsym|=set(days[d])
json.dump(days,open(f'{OUT}/days.json','w'))
extra=['GLD','IAU','GLDM','SPY','QQQ']
allsym=sorted(allsym|set(extra))
if not os.path.exists(f'{OUT}/daily.json'):
    daily={}
    for i in range(0,len(allsym),200):
        daily.update(get({'symbols':','.join(allsym[i:i+200]),'timeframe':'1Day','start':'2026-09-15','end':'2026-12-31'}))
    json.dump(daily,open(f'{OUT}/daily.json','w')); print('daily',len(daily))
for d,syms in days.items():
    fn=f'{OUT}/m5-{d}.json'
    if os.path.exists(fn): continue
    syms=sorted(set(syms)|set(extra)); b={}
    for i in range(0,len(syms),200):
        b.update(get({'symbols':','.join(syms[i:i+200]),'timeframe':'5Min','start':f'{d}T13:30:00Z','end':f'{d}T21:00:00Z'}))
    json.dump(b,open(fn,'w')); print(d,len(b),flush=True)
