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
    # B301 (27 Dec): on the trip the friend's Home has no "Your trip" card; costs stay on Money and Your costs
    ok('Your costs' not in t and f"{money(share)} paid" not in t, "Home on the trip: no costs card, so never the final cost as what was paid")
    E("__t.go('pcost')"); page.wait_for_timeout(250)
    t = page.inner_text('#view').replace('\n', ' ')
    ok(re.search(re.escape(f"You’ve paid {money(paid)}, so £17.50 ") + "(?:coming back|back) to you", t), "Your costs explains it")
    E("__t.st.creditSeen = true; __t.st.credit = 'bal'; __t.go('pcost')"); page.wait_for_timeout(250)
    t = page.inner_text('#view').replace('\n', ' ')
    ok("£17.50 back to you in settling up" in t, "once Sam chooses: '£17.50 back to you in settling up' (Your costs)")
    rows = E(f"__t.PAYS().filter(r => (r.from === 'SB' && r.to === {me!r}) || (r.from === {me!r} && r.to === 'SB')).map(r => [r.from, r.how])")
    flat = [(fr, x) for fr, r in rows for x in r]
    ok(any('money back' in x[0] and abs(abs(x[1]) - 17.5) < 0.01 and (x[1] > 0) == (fr == 'SB') for fr, x in flat), f"settling up pays it back, netted into the one payment between them ({flat[:3]})")
    E("__t.st.credit = 'kitty'"); ok(abs(E("__t.backOf(__t.me()) + __t.kCredit(__t.me())") - 17.5) < 0.011 and E("__t.kCredit(__t.me())") > 0, "into the kitty instead: what costs came in lower by goes in, anything else paid over the share comes back (29 Dec, N5)")
    E("__t.st.credit = 'bal'")
    # only someone who paid more gets money back
    E("(() => { const i = __t.me(); __t.st.balAmt[i] = __t.balOf(); })()"); ok(E("__t.backOf(__t.me())") == 0, "a friend who paid the final figure gets nothing back")
    # B206: the Money tab opens with what's due
    E("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(300); E("__t.tabTo('money')"); page.wait_for_timeout(250)
    t = page.inner_text('#view')
    # Money tab v4 (22 Dec): the To pay now card first, then Your share; Bills and the kitty open on the trip
    i_due, i_costs = t.find('To pay now'), t.find('YOUR SHARE') if 'YOUR SHARE' in t else t.find('Your share')
    ok(i_due >= 0 and i_costs > i_due, "Money: what's due comes first, then Your share")
    ok(re.search(r'To pay now\s+£[\d,.]+\s+to Sam by \w{3} \d+ \w{3}', t) and 'Pay with Monzo' in t and 'Pay with Revolut' in t and 'bank transfer' in t and 'PayPal' in t, "Money: the amount, the due date and the pay buttons")
    ok('Bills and the kitty show here once the trip starts' in t, "Bills and Kitty: said where they'll be, before the trip (wording from the screens review, 27 Dec)")
    # I've paid now asks the day paid first (B279/B280), checked in check_money_v4_22dec
    tap(page, '#view .tickrow', wait=300)
    tap(page, '.sheet [data-act="paidDay"][data-arg="today"]', wait=150); tap(page, '.sheet [data-act="paidYes"]', wait=300)
    t = page.inner_text('#view')
    ok(E("__t.st.screen") == 'pmoney' and 'told sam' in t.lower(), "I've paid keeps you on Money and says Sam will confirm")
    ok(E(f"__t.st.balAmt[__t.me()]") is not None, "the amount said to be paid is kept")
    E("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(300); E("__t.tabTo('money')"); page.wait_for_timeout(250)
    ok('To pay now' not in page.inner_text('#view'), "after the trip, no To pay now card on Money (Settle up handles it)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
