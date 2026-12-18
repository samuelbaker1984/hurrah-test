"""B204 and B206 (testing chat's journeys test, 18 Dec; Samuel: build). B204: a friend's paid figures are what they paid, never the
final cost; when costs come in under the plan after they paid, the difference shows as coming back to them, then where it went
(settling up or the kitty), with the workings; settling up pays it back. B206: a friend's Money tab opens with what's due now
(amount, due date, the pay buttons), then the breakdown, then Bills and Kitty."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
def money(v): return '£{:,.2f}'.format(v)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # B204: on the trip, a friend who paid the earlier, higher balance (costs came in £17.50 lower afterwards)
    E("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(300)
    me = E("__t.me()")
    E("(() => { const i = __t.me(); __t.st.balAmt[i] = Math.round((__t.balOf() + 17.5) * 100) / 100; __t.st.creditSeen = false; __t.st.credit = null; __t.render(); })()"); page.wait_for_timeout(200)
    paid = E("__t.paidOf(__t.me())"); share = E("__t.share()"); back = E("__t.backOf(__t.me())")
    ok(abs(back - 17.5) < 0.01 and abs(paid - share - 17.5) < 0.01, f"what was paid stays as paid ({money(paid)}), {money(back)} more than the final share {money(share)}")
    E("__t.tabTo('home')"); page.wait_for_timeout(250)
    t = page.inner_text('#view').replace('\n', ' ')
    ok(f"{money(paid)} paid · £17.50 coming back to you" in t, f"Home: '{money(paid)} paid · £17.50 coming back to you' ({re.findall(r'£[0-9,.]+ paid[^.]*', t)[:1]})")
    ok(f"{money(share)} paid" not in t, "Home never shows the final cost as what was paid")
    E("__t.go('pcost')"); page.wait_for_timeout(250)
    t = page.inner_text('#view').replace('\n', ' ')
    ok(f"You’ve paid {money(paid)}, so £17.50 coming back to you" in t, "Your costs explains it")
    E("__t.st.creditSeen = true; __t.st.credit = 'bal'; __t.tabTo('home')"); page.wait_for_timeout(250)
    t = page.inner_text('#view').replace('\n', ' ')
    ok("£17.50 back to you in settling up" in t, "once Sam chooses: '£17.50 back to you in settling up'")
    rows = E(f"__t.PAYS().filter(r => (r.from === 'SB' && r.to === {me!r}) || (r.from === {me!r} && r.to === 'SB')).map(r => [r.from, r.how])")
    flat = [(fr, x) for fr, r in rows for x in r]
    ok(any('money back' in x[0] and abs(abs(x[1]) - 17.5) < 0.01 and (x[1] > 0) == (fr == 'SB') for fr, x in flat), f"settling up pays it back, netted into the one payment between them ({flat[:3]})")
    E("__t.st.credit = 'kitty'"); ok(E("__t.backOf(__t.me())") == 0, "into the kitty instead: nothing comes back in settling up")
    E("__t.st.credit = 'bal'")
    # only someone who paid more gets money back
    E("(() => { const i = __t.me(); __t.st.balAmt[i] = __t.balOf(); })()"); ok(E("__t.backOf(__t.me())") == 0, "a friend who paid the final figure gets nothing back")
    # B206: the Money tab opens with what's due
    E("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(300); E("__t.tabTo('money')"); page.wait_for_timeout(250)
    t = page.inner_text('#view')
    i_due, i_costs = t.find('DUE NOW') if 'DUE NOW' in t else t.find('Due now'), t.find('Your costs')
    ok(i_due >= 0 and i_costs > i_due, "Money: what's due comes first, then Your costs")
    ok('Pay £' in t and 'PayPal' in t and 'Monzo' in t and 'Revolut' in t and re.search(r'Due \w{3} \d+ \w{3}', t), "Money: the amount, the due date and the pay buttons")
    ok(t.find('Bills') > i_costs and t.find('Kitty') > i_costs, "then Bills and Kitty, as before")
    if page.locator('[data-act="pPaidTab"]').count():
        tap(page, '[data-act="pPaidTab"]', wait=300)
        t = page.inner_text('#view')
        ok(E("__t.st.screen") == 'pmoney' and 'waiting for sam to confirm' in t.lower(), "I've paid keeps you on Money and says Sam will confirm")
        ok(E(f"__t.st.balAmt[__t.me()]") is not None, "the amount said to be paid is kept")
    else:
        ok(True, "no I've paid button for this way to pay")
    E("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(300); E("__t.tabTo('money')"); page.wait_for_timeout(250)
    ok('Due now' not in page.inner_text('#view') and 'DUE NOW' not in page.inner_text('#view'), "after the trip, nothing is due on Money")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
