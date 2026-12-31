"""B345 (Samuel, Thu 31 Dec, about 21:55: "Yes, fix all three"), from the independent money check of v226. Parts: dates friend unpaid kitty said extra"""
import sys, os, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flow import *
from check_trip_real_29dec import real, opened, save
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m, flush=True)
    if not c: FAILS.append(m)
want = lambda k: len(sys.argv) < 2 or k in sys.argv[1:]
BR = "Hen do for Nadia in Brighton, {n} of us, May 2027, 3 nights, £450 each. Cocktails and brunch."
def nets(pg):
    n = {}
    for z in pg.evaluate("__t.PAYS().map(z => ({from: z.from, to: z.to, g: z.g}))"): n[z['from']] = n.get(z['from'], 0) - z['g']; n[z['to']] = n.get(z['to'], 0) + z['g']
    return n
def start(p, frac, credit=None, by=None, hold=(), brief=BR):
    g, s = real(p, brief=brief); pg = opened(g, s, '2026-12-29'); g.page = pg; g.E = pg.evaluate; g.send('askdep'); fr = g.fr(); g.dep(*fr); n = g.E("__t.goingIds().length"); tot = {}
    for k, nm, px in g.items(): tot[k] = round(px * n * frac, 2); g.book(k, tot[k], by=by[1] if by and by[0] == k else 'SB')
    if credit: g.E("__t.ACT.credit('kitty')")
    g.send('balance'); g.bal(*[i for i in fr if i not in hold]); return g, fr, tot
def shorter(g, a='2027-05-14', b='2027-05-15'):
    g.E("__t.go('invite')"); g.page.wait_for_timeout(200); g.page.locator('#view [data-go="datesQ"]').first.click(); g.page.wait_for_timeout(300); g.page.fill('#fixDate', a); g.page.fill('#fixDep', b); g.page.wait_for_timeout(150); tap(g.page, '#view [data-act="datesSet"]', wait=700); g.x()
with sync_playwright() as p:
    if want('dates'):
        g, fr, tot = start(p, 1); k0 = {k for k, _, _ in g.items()}; pay = len(g.ids()); all_ = sum(tot.values()); sv = g.E('__t.saving()'); shorter(g); k1 = {k for k, _, _ in g.items()}; gone = k0 - k1; T = sum(tot[k] for k in gone)
        ok(gone and T > 5, f"1: shorter dates take a paid booking out of the plan ({gone}, £{T:.2f})"); other = g.E("__t.total()") * g.E("__t.goingIds().length") - sum(tot[k] for k in k1); ok(abs(g.share() - round((all_ + other) / pay, 2)) < .02, f"1: what was paid for it stays in everyone's share (£{g.share()}, should be £{(all_ + other) / pay:.2f})")
        ok(abs(g.E('__t.saving()') - sv) < .011, f"1: and it isn't called a saving (£{sv} before, £{g.E('__t.saving()')} after)"); ok(any('back from' in str(x) for x in g.todos()), f"1: you're asked how much came back ({g.todos()[:4]})")
        x = g.E("__t.st.outLost[0]"); g.sheet('outBack', x['id']); g.tapS('[data-act="outBack"][data-arg="' + x['id'] + '|all"]'); ok(abs(g.share() - round((all_ + other - x['amt']) / pay, 2)) < .02, f"1: once it all comes back it's off everyone's share (£{g.share()})")
        shorter(g, b='2027-05-17'); ok({k for k, _, _ in g.items()} >= k0, "1: back to three nights, the booking is back"); g.close()
    if want('friend'):
        g, fr, tot = start(p, 1, by=('tapas', 'RK')); paid = g.E("__t.paidOf('RK')"); shorter(g); sh = g.share(); pg = opened(g, save(g.page), '2027-05-16'); n = nets(pg); ok(abs(paid + tot['tapas'] - n.get('RK', 0) - sh) < .02, f"1: a friend who paid for it gets it back once, not twice (paid £{paid} + £{tot['tapas']}, gets £{n.get('RK', 0):.2f}, share £{sh})"); ok(not pg.errs, f"1: no page errors ({pg.errs[:1]})"); g.close()
    if want('unpaid'):
        g, s = real(p, brief=BR); pg = opened(g, s, '2026-12-29'); g.page = pg; g.E = pg.evaluate; g.send('askdep'); g.dep(*g.fr()); g.x(); g.E("__t.ACT.bkMark('tapas')"); pg.wait_for_timeout(150); g.tapS('[data-act="bkPaidTog"][data-arg="tapas|0"]', 200); pg.fill('#bkTot', '150'); g.tapS('[data-act="bkSave"]', 400); g.x(); shorter(g)
        ok(not g.E("(__t.st.outLost || []).length") and not any('Pay for' in x[0] for x in g.todos()), f"1: booked but never paid, then gone with the dates: nothing in the share and nothing to pay ({g.todos()[:5]})"); g.close()
    if want('kitty'):
        for setup in (False, True):
            g, fr, tot = start(p, .7, credit=1); amt = 0
            if setup: g.sheet('kittyset'); g.tapS('[data-act="kittySave"]'); amt = g.E("__t.st.kitty.amt"); mem = g.E("__t.kMem()"); [g.E("i => __t.ACT.kFirstOk(i)", i) for i in mem if i != 'SB']
            paid = {i: g.E(f"__t.paidOf('{i}')") for i in fr}; g.sheet('person', fr[0]); g.tapS('[data-sheet="dropQ"]'); g.tapS('[data-act="dropKeep"][data-arg="back"]'); g.tapS('[data-act="dropDo"]'); sh = g.share(); pg = opened(g, save(g.page), '2027-05-18'); n = nets(pg)
            ok(all(abs(paid[i] + (amt if setup and i in mem else 0) - n.get(i, 0) - sh) < .02 for i in fr[1:]), f"2: a saving in the kitty, everyone paid, someone leaves{', with a kitty' if setup else ''}: the rest end having paid exactly their share (£{sh}: {({i: round(paid[i] + (amt if setup and i in mem else 0) - n.get(i, 0), 2) for i in fr[1:]})})"); ok('Trip money not paid yet' not in str(pg.evaluate("__t.PAYS().map(z => z.how)")), "2: and nobody who paid is told they haven't"); g.close()
    if want('extra'):
        g, fr, tot = start(p, 1); k = max(tot, key=tot.get); g.book(k, round(tot[k] * 1.25, 2)); i = fr[0]; x = g.E(f"__t.extraOf('{i}')"); ok(x > 1, f"3: costs went up after they paid (£{x} more)"); t = g.sheet('person', i); ok('Mark the extra as paid' in t, f"3: the extra can be marked as paid ({J(t)[-160:]})"); g.tapS('[data-act="markX"]'); ok(g.E(f"__t.extraOf('{i}')") < .01 and abs(g.E(f"__t.paidOf('{i}')") - g.share()) < .011, "3: and then they've paid their share"); t = g.sheet('person', i); ok('Mark the extra' not in t and 'Ask ' not in t, f"3: nothing more to ask them for ({J(t)[-160:]})")
        pg = opened(g, save(g.page), '2027-05-18'); n = nets(pg); ok(abs(n.get(i, 0)) < .011 and abs(n.get(fr[1], 0) + x) < .011, f"3: Settle up asks only the friends who still owe it ({n})"); t = pg.evaluate("i => { __t.sheet('person', i); return document.querySelector('div.sheet').innerText; }", 'SB'); ok('Mark the extra' not in t, "3: never on your own page"); g.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
