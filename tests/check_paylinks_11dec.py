"""11 Dec (Samuel, 07:10): pay by bank off for now; wherever someone pays the organiser or each other, it's PayPal, Revolut,
Monzo (in that order), then bank transfer. The FAQ says how to test it. Run from the repo root with the server on 8765."""
import sys, re
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

def order(page, sel):
    return page.evaluate(f"[...document.querySelectorAll('{sel} [data-paylink]')].map(e => e.dataset.paylink)")

with sync_playwright() as p:
    b, page, errs = new_page(p)
    ok(page.evaluate("__t.st.pass") is True, "Premium is on in the example (pay by bank would have led)")
    # the friend's deposit
    page.evaluate("__t.ACT.pTimeTo(2)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.arg = 'dep'; __t.st.screen = 'ppay'; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('banking app' not in v and page.locator('#view [data-act="pbbOpen"]').count() == 0, "Deposit: no pay by bank")
    ok(order(page, '#view') == ['PayPal', 'Monzo', 'Revolut'], f"Deposit: PayPal, Monzo, Revolut, in that order ({order(page, '#view')})")
    ok('No PayPal, Monzo or Revolut? Pay by bank transfer' in v and 'Other ways to pay' not in v and 'pay by card' not in v and page.locator('#view [data-act="pPaid"]').count() == 1, "Then one bank transfer line (no card line), and 'I've paid'")
    page.evaluate("document.querySelector('#view [data-act=bankOpen]').click()"); page.wait_for_timeout(250)
    v = page.inner_text('#view')
    ok(all(x in v for x in ['Sort code', 'Account', 'Reference', 'Copy']) and 'Pay by bank transfer' not in v, "The bank transfer line opens the details in place")
    ok('In Revolut, type £' in v and 'PayPal and Monzo open with £' in v, "It says what fills in and what to type")
    # the friend's kitty top-up
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(300)
    page.evaluate("__t.st.kTopT = 20; __t.ACT.kTopAsk(); __t.tabTo('kitty')"); page.wait_for_timeout(300)
    ok(order(page, '#view') == ['PayPal', 'Monzo', 'Revolut'], f"Kitty top-up: the same order ({order(page, '#view')})")
    # settle up, from the friend to Sam
    page.evaluate("__t.st.screen = 'pmoney'; __t.render()"); page.wait_for_timeout(200)
    page.evaluate("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(300)
    pid = page.evaluate("(__t.PAYS().find(x => x.from === __t.me() && x.to === 'SB') || {}).id")
    if pid:
        page.evaluate(f"__t.sheet('payPerson', '{pid}')"); page.wait_for_timeout(300)
        ok(order(page, '.sheet') == ['PayPal', 'Monzo', 'Revolut'] and 'banking app' not in page.inner_text('.sheet'), f"Settle up: the same order, no pay by bank ({order(page, '.sheet')})")
        page.evaluate("__t.st.sheet = null; __t.render()")
    else:
        print("SKIP settle up (no payment to Sam in this example)")
    # the organiser's form: three boxes in that order
    page.evaluate("__t.ACT.timeTo(5); __t.sheet('payDet')"); page.wait_for_timeout(300)
    ids = page.evaluate("[...document.querySelectorAll('.sheet input[id^=pd_]')].map(e => e.id)")
    ok(ids == ['pd_paypal', 'pd_monzo', 'pd_revolut'], f"How people pay you: PayPal, Monzo, Revolut boxes ({ids})")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # FAQ
    page.evaluate("__t.sheet('faq')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('How do I test paying?' in t, "The FAQ says how to test paying")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
