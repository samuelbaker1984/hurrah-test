"""B130 and B172 point 4 (Samuel, 27 Dec morning update, build chat 08:04): hostel guide prices from hostelz.com's city averages (low season
January and February, high season July and August), and the January hotel prices as a floor for winter stays in nine ski resorts, both as a guide."""
import sys
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    def setp(where, month): E(f"(() => {{ __t.st.d = {{...__t.st.d, where: {where!r}, month: {month!r}}}; __t.st.date = null; }})()")
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    setp('Edinburgh', 'January'); r = E("__t.stayRate('hostel')")
    ok(abs(r - 38) < 0.01, f"B130: an Edinburgh hostel bed is about £38 a night, not £66 ({r})")
    setp('Barcelona', 'February'); lo = E("__t.stayRate('hostel')"); setp('Barcelona', 'August'); hi = E("__t.stayRate('hostel')"); setp('Barcelona', 'May'); mid = E("__t.stayRate('hostel')")
    ok(lo == 26 and hi == 48 and mid == 37, f"B130: Barcelona: £26 in February, £48 in August, halfway in May ({lo}, {hi}, {mid})")
    setp('Krakow', 'March'); h3 = E("__t.stayRate('h3')")
    ok(h3 > 30, f"B130: hotels are unchanged ({h3})")
    setp('Val Thorens', 'January'); v4 = E("__t.stayRate('h4')"); v3 = E("__t.stayRate('h3')")
    ok(v4 >= 200 and v3 >= 160, f"B172.4: Val Thorens in January: at least £200 (4-star) and £160 (3-star) each a night ({v4}, {v3})")
    setp("Val d'Isère", 'February'); vd = E("__t.stayRate('h4')")
    ok(vd >= 175, f"B172.4: Val d'Isère (with its accent) in February: at least £175 ({vd})")
    setp('Val Thorens', 'July'); vs = E("__t.stayRate('h4')")
    ok(vs < 200, f"B172.4: no winter floor in July ({vs})")
    setp('Bansko', 'January'); bk = E("__t.stayRate('h3')")
    ok(bk >= 45, f"B172.4: Bansko 3-star in January at least £45 ({bk})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
