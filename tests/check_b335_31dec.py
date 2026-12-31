"""B335 (31 Dec 2026): the errors on the Find another list in version 43. In the example, a supplier's reply > Try another > Ask > confirm went back to the
reply that had just been replaced, which couldn't be drawn, and every tap after that failed too. Now it goes back past the pages about the old place, and any
page or sheet that can't be drawn recovers by itself (and is still recorded). Real taps, from the example's Booking step."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
FAILS = []
def ok(c, m): print(('PASS ' if c else 'FAIL ') + m); FAILS.append(m) if not c else None
with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate; page.set_default_timeout(3000)
    tap = lambda sel: (E("s => document.querySelector(s).click()", sel), page.wait_for_timeout(120))
    start = lambda: (E("() => { __t.ACT.example(); __t.ACT.exStage('Booking'); __t.go('bookings'); }"), page.wait_for_timeout(150), errs.clear())
    start(); ks = E("[...document.querySelectorAll('[data-go=reply]')].map(e => e.dataset.arg)"); ok(len(ks) >= 1, f"the example has replies to open ({ks})")
    for k in ks:
        for how in ('ask', 'remove'):
            start(); tap(f'[data-go=reply][data-arg="{k}"]'); tap('[data-go=alt]'); ok(E("__t.st.screen") == 'alt', f"{k}: Try another opens the list")
            tap('[data-act=askAlt]' if how == 'ask' else '#view [data-act=removeItem]')
            if E("__t.st.sheet") == 'impact': tap('.sheet [data-act=impactGo]')
            page.wait_for_timeout(200)
            ok(not errs, f"{k}, {how}: no error ({[str(e)[:80] for e in errs]})"); s = E("[__t.st.screen, __t.st.sheet]"); ok(s == ['bookings', None], f"{k}, {how}: back at Bookings ({s})")
            tap('#view [data-back], #view button'); ok(not errs, f"{k}, {how}: the next tap works")
    # a no-reply booking, straight from Bookings, still goes back there
    start(); n = E("(document.querySelector('[data-go=alt]') || {dataset: {}}).dataset.arg"); ok(bool(n), "the example has one with no reply"); tap('[data-go=alt]'); tap('[data-act=askAlt]')
    if E("__t.st.sheet") == 'impact': tap('.sheet [data-act=impactGo]')
    page.wait_for_timeout(150); ok(not errs and E("__t.st.screen") == 'bookings', "no reply: back at Bookings")
    # a page that can't be drawn: Home, a line that says so, the error still recorded under the page that failed, and taps work
    start(); E("() => { window.__scr = []; window.hurrahScreen = s => __scr.push(s); window.__rec = []; addEventListener('error', () => __rec.push(__scr[__scr.length - 1])); const o = __t.R.kitty; __t.R.kitty = () => { throw new Error('test page'); }; try { __t.go('kitty'); } catch (e) { window.__thrown = 1; } __t.R.kitty = o; }"); page.wait_for_timeout(200)
    ok(E("__t.st.screen") == 'home' and E("!!document.querySelector('#view h1, #view h2')") and not E("window.__thrown"), "a page that fails: back at Home"); ok('didn’t open' in (E("(document.querySelector('.toast') || {}).innerText || ''")), "it says so")
    ok(E("__rec") == ['kitty'] and len(errs) == 1, f"the error is still recorded, once, under its page ({E('__rec')}, {len(errs)})"); ok(E("__scr[__scr.length - 1]") == 'home', "then the page is Home again")
    start(); E("() => { const o = __t.SH.map; __t.SH.map = () => { throw new Error('test sheet'); }; try { __t.st.sheet = 'map'; __t.render(); } catch (e) { window.__thrown2 = 1; } __t.SH.map = o; }"); page.wait_for_timeout(200)
    ok(E("[__t.st.screen, __t.st.sheet]") == ['bookings', None] and not E("window.__thrown2") and len(errs) == 1, "a sheet that fails: it closes and the page stays")
    b.close()
print('%d failed' % len(FAILS)); sys.exit(1 if FAILS else 0)
