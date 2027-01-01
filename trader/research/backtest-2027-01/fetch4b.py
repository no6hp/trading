import json,os,urllib.request,urllib.parse,time,sys
from concurrent.futures import ThreadPoolExecutor
K=os.environ['ALPACA_API_KEY'];S=os.environ['ALPACA_SECRET_KEY']
ev=json.load(open('gapdays2.json'))
def off(d): return 4 if '2026-03-08'<=d<'2026-11-01' else 5
def one(d):
    syms=ev[d]; o=off(d); bars={};tok=None
    while True:
        p={'symbols':','.join(syms),'timeframe':'5Min','start':f'{d}T{13+o-4:02d}:30:00Z','end':f'{d}T{20+o-4:02d}:00:00Z','limit':10000,'feed':'sip','adjustment':'raw'}
        if tok:p['page_token']=tok
        for a in range(5):
            try: r=json.load(urllib.request.urlopen(urllib.request.Request('https://data.alpaca.markets/v2/stocks/bars?'+urllib.parse.urlencode(p),headers={'APCA-API-KEY-ID':K,'APCA-API-SECRET-KEY':S}),timeout=60));break
            except Exception as e: time.sleep(2*(a+1))
        for s,b in (r.get('bars') or {}).items(): bars.setdefault(s,[]).extend(b)
        tok=r.get('next_page_token')
        if not tok: return d,bars
out={}
with ThreadPoolExecutor(4) as ex:
    for d,b in ex.map(one,sorted(ev)): out[d]=b
json.dump(out,open('gap5b.json','w')); print(len(out),sum(len(v) for v in out.values()))
