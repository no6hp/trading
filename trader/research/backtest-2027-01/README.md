# Backtest 01.01.2027: ORB, Gold und Swing-Setups

Skripte der Auswertung vom 01.01.2027. Daten (Alpaca SIP, 5-Min und Tageskerzen) werden
nach `/tmp/claude-0/bt` geladen und nicht ins Repo committet. Reihenfolge:
`fetch.py` → `sim.py` → `an.py` / `sim2.py`; `fetch2.py` → `sim3.py`, `gold.py`;
`swing.py`; `fetch3.py` → `swing2.py`.

Annahmen: Einstieg zur Eröffnung der Kerze nach dem Trigger, 0,05 % Kosten (Gold vorbörslich
zusätzlich 0,15 %), Stop und Ziel in derselben Kerze zählen als Stop, flat 15:55 ET.
Nicht simulierbar: der Timemachine-Teil des Qualitätsfilters. Universum = Symbole aus den
Daily-Listen ab 10.11.2026 (Überlebens-Verzerrung möglich).

Ergebnis in Kürze: ORB long (15-Min-Range, Stop Mitte, 2R) −0,18 R/Trade (10.11.–31.12.),
−0,10 R bei den Top-100-Aktien Juli–Dez, jeder Monat negativ. Keine getestete Variante und
kein Gold-Setup robust positiv. Oversold-Bounce (3–5 Tage halten) nur 2026 leicht über Markt,
Okt 2024–Dez 2025 darunter.

## Runde 2 (01.01.2027): neue Setups über 12 Monate (2026)
- VWAP-Pullback in starken Aktien (Top 100): −0,30 bis −0,40 R, 0/12 Monate positiv.
- Relative Stärke Top 5 ab 10:00 bis Schluss: +0,03 % ±0,09, H1 +0,36 %, H2 −0,29 %.
- Gap-and-Go (Gap ≥4 %, Kauf beim Bruch des 15-Min-Hochs), breites Universum, 4.605 Trades:
  ±0,00 R. Achtung: Eine erste Version (gapgo.py) hatte Look-ahead (Tagesvolumen als Filter)
  und zeigte fälschlich +0,07 bis +0,13 R. Die korrigierte Version ist gapgo2.py.
  Bester Teilbereich (Trigger ≤10:15, Stop Range-Tief) +0,035 R ±0,017: zu schwach und
  nach vielen getesteten Varianten wahrscheinlich Zufall.
