import json,math,statistics as st,sys
rows=json.load(open('/tmp/claude-0/bt/rows.json'))
for r in rows:
    r['Rn']=r['R']-r['slipR']
    sh=math.floor(750/r['entry']); r['usd']=sh*(r['R']*r['risk'])-0.0005*sh*r['entry'] if sh>0 else None
def rep(name,sub):
    if len(sub)<15: print(f'{name:38s} n={len(sub):5d}  (zu wenig)');return
    R=[x['Rn'] for x in sub]; u=[x['usd'] for x in sub if x['usd'] is not None]
    w=sum(1 for x in sub if x['R']>0)/len(sub)
    se=st.pstdev(R)/math.sqrt(len(R))
    print(f"{name:38s} n={len(sub):5d} avgR={st.mean(R):+.3f}±{se:.3f} win={w:.0%} tgt={sum(x['ex']=='target' for x in sub)/len(sub):.0%} $/trade={st.mean(u):+6.2f}")
A=rows
rep('ALLE (netto 0,05% Kosten)',A)
print('-- ATR-Verhältnis (Stop/ATR14)')
for a,b in [(0,.15),(.15,.25),(.25,.35),(.35,.5),(.5,.75),(.75,9)]:
    rep(f'  {a}-{b}',[x for x in A if x['atrr'] is not None and a<=x['atrr']<b])
print('-- Triggerzeit ET')
for a,b in [(585,600),(600,630),(630,690),(690,780),(780,935)]:
    rep(f'  {a//60}:{a%60:02d}-{b//60}:{b%60:02d}',[x for x in A if a<=x['t']<b])
print('-- Setup (Daily)')
for k in ['20-day closing-high breakout','bull flag','reclaimed the 20-day average','oversold','oversold bounce']:
    rep('  '+k,[x for x in A if k in x['setups']])
print('-- Opening-Range-Breite %')
for a,b in [(0,.005),(.005,.01),(.01,.02),(.02,.04),(.04,9)]:
    rep(f'  {a:.1%}-{b:.1%}',[x for x in A if a<=x['orw']<b])
print('-- Gap')
for a,b in [(-9,-.01),(-.01,0),(0,.01),(.01,.03),(.03,9)]:
    rep(f'  {a:+.0%}..{b:+.0%}',[x for x in A if x['gap'] is not None and a<=x['gap']<b])
print('-- rel. Volumen Triggerbar')
for a,b in [(0,.5),(.5,1),(1,2),(2,99)]:
    rep(f'  {a}-{b}',[x for x in A if x['rv'] is not None and a<=x['rv']<b])
print('-- SPY über eigener OR')
rep('  ja',[x for x in A if x['spy']]); rep('  nein',[x for x in A if not x['spy']])
print('-- Risiko % vom Kurs')
for a,b in [(0,.003),(.003,.006),(.006,.01),(.01,.02),(.02,9)]:
    rep(f'  {a:.1%}-{b:.1%}',[x for x in A if a<=x['riskpct']<b])
print('-- Liquidität (Dollarvolumen Vortag)')
for a,b in [(0,5e7),(5e7,2e8),(2e8,1e9),(1e9,1e13)]:
    rep(f'  {a:.0e}-{b:.0e}',[x for x in A if a<=x['dv']<b])
