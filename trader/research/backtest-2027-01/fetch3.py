import json,os,urllib.request,urllib.parse,time,sys
K=os.environ['ALPACA_API_KEY'];S=os.environ['ALPACA_SECRET_KEY'];OUT='/tmp/claude-0/bt'
def get(params):
    bars={};tok=None
    while True:
        p=dict(params,limit=10000,feed='sip',adjustment='all')
        if tok: p['page_token']=tok
        u='https://data.alpaca.markets/v2/stocks/bars?'+urllib.parse.urlencode(p)
        for a in range(5):
            try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'APCA-API-KEY-ID':K,'APCA-API-SECRET-KEY':S}),timeout=90));break
            except Exception as e: print('retry',e,file=sys.stderr);time.sleep(3*(a+1))
        for s,b in (r.get('bars') or {}).items(): bars.setdefault(s,[]).extend([[x['t'][:10],x['o'],x['h'],x['l'],x['c'],x['v']] for x in b])
        tok=r.get('next_page_token')
        if not tok: return bars
syms=sorted(json.load(open(f'{OUT}/daily.json')).keys())
out={}
for i in range(0,len(syms),200):
    out.update(get({'symbols':','.join(syms[i:i+200]),'timeframe':'1Day','start':'2024-10-01','end':'2026-12-31'})); print(i,flush=True)
json.dump(out,open(f'{OUT}/dlong.json','w'))
