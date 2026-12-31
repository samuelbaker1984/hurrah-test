"""B344 (Samuel, Thu 31 Dec, 18:10): money, round 1. A saving put into the kitty always comes back, a bill keeps its amount and name when you change who paid,
and "the 1 person still to pay". Parts: nokitty late one bill words"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flow import *
from check_trip_real_29dec import real, opened, save
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m, flush=True)
    if not c: FAILS.append(m)
want = lambda k: len(sys.argv) < 2 or k in sys.argv[1:]
def nets(pg):
    n = {}
    for z in pg.evaluate("__t.PAYS().map(z => ({from: z.from, to: z.to, g: z.g}))"): n[z['from']] = n.get(z['from'], 0) - z['g']; n[z['to']] = n.get(z['to'], 0) + z['g']
    return n
def booked(p, frac=.8):
    """everyone's deposit in, everything booked at 80% of the plan, the saving into the kitty, every balance paid"""
    g, s = real(p); pg = opened(g, s, '2026-12-29'); g.page = pg; g.E = pg.evaluate; E = pg.evaluate
    g.send('askdep'); fr = g.fr(); g.dep(*fr); n = E("__t.goingIds().length")
    for k, nm, px in g.items(): g.book(k, round(px * n * frac, 2))
    sv = E("__t.saving()"); E("__t.ACT.credit('kitty')"); g.send('balance'); g.bal(*fr); return g, fr, sv
with sync_playwright() as p:
    if want('nokitty'):
        g, fr, sv = booked(p); ok(sv > 5, f"1: a saving to give back (£{sv} each)"); paid = {i: g.E(f"__t.paidOf('{i}')") for i in fr}; sh = g.share()
        ok(all(abs(paid[i] - sh - sv) < .011 for i in fr), "1: each friend paid their share and the saving"); s = save(g.page)
        pg = opened(g, s, '2027-05-15'); pg.evaluate("__t.go('kitty')"); t = J(pg.inner_text('#view')); ok('× £' not in t.split('Spent so far')[0] and f"£{sv * (len(fr) + 1):,.2f}" in t, f"1: the Kitty page counts only the savings, nobody's £40 ({t[:260]})"); s = save(pg)
        pg = opened(g, s, '2027-05-17'); n = nets(pg); ok(all(abs(paid[i] - n.get(i, 0) - sh) < .011 for i in fr), f"1: with no kitty ever set up, everyone ends having paid exactly their share (£{sh}: {({i: round(paid[i] - n.get(i, 0), 2) for i in fr})})")
        pg.evaluate("__t.go('settle')"); t = J(pg.inner_text('#view')); ok('All settled' not in t, f"1: Settle up isn't “All settled” while you hold their money ({t[:200]})"); ok(not pg.errs, f"1: no page errors ({pg.errs[:1]})"); g.close()
    if want('late'):
        g, fr, sv = booked(p); paid = {i: g.E(f"__t.paidOf('{i}')") for i in fr}; sh = g.share(); g.sheet('kittyset'); g.tapS('[data-act="kittySave"]'); amt = g.E("__t.st.kitty.amt"); mem = [i for i in g.E("__t.kMem()") if i != 'SB']; late = fr[0]; said = fr[1]
        pg = opened(g, save(g.page), '2027-05-15'); [pg.evaluate("i => __t.ACT.kFirstOk(i)", i) for i in mem if i not in (late, said)]; pg.evaluate("i => { __t.st.kFirst = {...(__t.st.kFirst || {}), [i]: 'said'}; }", said)
        kin = pg.evaluate("__t.kIn()"); a = round(kin / 3, 2); pg.evaluate("a => { __t.st.kSp = [{id: 'z1', i: 'moon', t: 'Round', e: a, who: null, when: ''}]; }", a); left = pg.evaluate("__t.kIn() - __t.kSpent()")
        pg = opened(g, save(pg), '2027-05-17'); n = nets(pg); ok(abs(n.get(late, 0) - sv) < .011, f"2: someone who never put their own in gets their saving back (£{sv}: {n.get(late, 0):.2f})"); ok(abs(n.get(said, 0) - sv) < .011, f"2: and so does someone whose money you haven't confirmed ({n.get(said, 0):.2f})")
        i = fr[2]; share = pg.evaluate("i => __t.kShare(i)", i); ok(abs(n.get(i, 0) - (amt + sv - share)) < .011, f"2: anyone in it still gets what's left of theirs ({n.get(i, 0):.2f})"); ok(not pg.errs, f"2: no page errors ({pg.errs[:1]})"); g.close()
    if want('one'):
        g, fr, sv = booked(p); pg = opened(g, save(g.page), '2027-05-15'); pg.evaluate("__t.ACT.kittyEnd('spend')"); pg = opened(g, save(pg), '2027-05-17'); n = nets(pg); ok(all(abs(n.get(i, 0)) < .011 for i in fr), f"1: “spend it together” still gives nothing back ({n})"); g.close()
    if want('bill'):
        g, s = real(p); pg = opened(g, s, '2027-05-15'); pg.evaluate("__t.go('bills')"); tap(pg, '#view [data-act="openAdd"]', wait=250)
        if pg.locator('#view [data-act="abType"]').count(): tap(pg, '#view [data-act="abType"]')
        pg.fill('#abAmt', '119.11'); pg.fill('#abWhat', 'Pub round'); pg.locator('#view [data-sheet="abPaid"]').first.click(); pg.wait_for_timeout(150); by = pg.locator('div.sheet [data-act="abBy"]').nth(2); i = by.get_attribute('data-arg'); by.click(); pg.wait_for_timeout(200)
        t = J(pg.inner_text('#view')); ok('119.11' in t + str(pg.evaluate("(document.getElementById('abAmt') || {}).value || ''")), f"3: the amount is still there after changing who paid ({t[:240]})"); ok(not pg.locator('#abAdd').is_disabled(), "3: and it can be added straight away"); tap(pg, '#abAdd', wait=250)
        b = pg.evaluate("(__t.st.extraBills || []).map(x => [x.t, x.e, x.by])"); ok(b and b[-1][0].startswith('Pub round') and abs(b[-1][1] - 119.11) < .001 and b[-1][2] == i, f"3: it's saved with its name, amount and who paid ({b})")
        pg.evaluate("__t.go('bills')"); tap(pg, '#view [data-act="openAdd"]', wait=250); pg.locator('#view [data-act="abType"]').count() and tap(pg, '#view [data-act="abType"]'); pg.fill('#abWhat', 'Taxi home'); pg.locator('#view [data-sheet="abPaid"]').first.click(); pg.wait_for_timeout(150); pg.locator('div.sheet [data-act="abBy"]').nth(2).click(); pg.wait_for_timeout(200)
        v = pg.evaluate("(document.getElementById('abWhat') || {}).value"); ok(v == 'Taxi home' or 'Taxi home' in pg.inner_text('#view'), f"3: a name typed before the amount is kept too ({v})"); ok(not pg.errs, f"3: no page errors ({pg.errs[:1]})"); g.close()
    if want('words'):
        g, s = real(p); pg = opened(g, s, '2026-12-29'); g.page = pg; g.E = pg.evaluate; g.send('askdep'); fr = g.fr(); g.dep(*fr); n = g.E("__t.goingIds().length"); [g.book(k, round(px * n * .8, 2)) for k, nm, px in g.items()]; g.E("__t.ACT.credit('kitty')"); g.send('balance'); g.bal(*fr[1:]); g.E("(() => { __t.st.bal.SB = 'paid'; })()")
        t = J(g.tab('money') + ' | ' + g.sheet('moneyHow')); g.E("(() => { const b = __t.st.bal; })()"); w = g.E("__t.kitTotTxt()"); ok('each of the 1 ' not in w + t and 'the 1 person still to pay' in w, f"4: one person still to pay reads properly ({w})"); g.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
