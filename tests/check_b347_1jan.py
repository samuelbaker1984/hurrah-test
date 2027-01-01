"""B347 (Samuel, Fri 1 Jan): Budapest's average hotel room is £125, not £165, with the same 0.8, 1.0 and 1.8 for the stars. A Friday or Saturday in an
average month then shows £50 to £60 each for 3-star, £60 to £75 for 4-star and £110 to £140 for 5-star. No other city changes."""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m, flush=True)
    if not c: FAILS.append(m)
ALL = {'prague': 125, 'liverpool': 113, 'benidorm': 110, 'newcastle': 135, 'albufeira': 95, 'edinburgh': 204, 'dublin': 185, 'cardiff': 110, 'amsterdam': 200, 'bristol': 104, 'manchester': 143, 'brighton': 110, 'bournemouth': 103, 'blackpool': 87, 'leeds': 99,
       'nottingham': 102, 'bath': 168, 'york': 131, 'birmingham': 106, 'london': 281, 'budapest': 125, 'krakow': 110, 'riga': 81, 'barcelona': 193, 'berlin': 129, 'magaluf': 114, 'marbella': 284, 'tallinn': 92, 'bratislava': 102, 'ibiza': 170}
src = open(os.environ.get('HURRAH_INDEX') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'index.html'), encoding='utf-8').read()
tab = dict(re.findall(r"(\w+):\[(\d+),[\d.]+,\[\d+,-?[\d.]+\]", src[src.index('const STAYPX = {'):src.index('const SRAT = {')]))
ok({k: int(v) for k, v in tab.items()} == ALL, f"Budapest's room is £125 and no other city has changed ({[k for k in ALL if int(tab.get(k, 0)) != ALL[k]]})")
ok('const SRAT = {hostel:0.56, h2:0.67, h3:0.8, h4:1, h5:1.8, apt:0.8};' in src, "the stars keep 0.8, 1.0 and 1.8")
with sync_playwright() as p:
    br, pg, errs = new_page(p); E = pg.evaluate
    def guide(month, where='Budapest', n=8):
        E("([w, m]) => { const s = __t.st; s.d = s.d || {}; s.d.where = w; s.d.month = m; s.d.day = null; s.date = null; }", [where, month])
        return E("['h3', 'h4', 'h5'].map(t => __t.stayRange(__t.stayRate(t), t))")
    for m in ('July', 'September', 'October'): g = guide(m); ok(g == [[50, 60], [60, 75], [110, 140]], f"{m}: £50 to £60, £60 to £75 and £110 to £140 each a night ({g})")
    # Samuel, by pop-up, 1 Jan: May's rise is 20%, not 79% (the Champions League final was in Budapest on 30 May 2026)
    g = guide('May'); ok(g == [[60, 75], [75, 90], [130, 165]], f"May, 20% up: {g}")
    g = guide('June'); ok(g == [[55, 70], [65, 85], [120, 150]], f"June, half of May's rise: {g}")
    g = guide('March'); ok(g == [[30, 40], [40, 50], [70, 90]], f"March, the cheapest month: {g}")
    g = guide('July', 'Krakow'); ok(g[1] == [60, 80], f"Krakow as before ({g})")
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
