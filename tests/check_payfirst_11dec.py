"""11 Dec (Samuel, 07:38): on the organiser's own stag or hen do, asking for money (the deposit, the balance, a reminder)
first asks how people should pay them, if they haven't said; the message then carries those details, PayPal, Revolut and
Monzo first, then bank transfer. Run from the repo root with the server on 8765."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.members = []; __t.st.honMember = null; __t.st.orgName = 'Brian'; __t.st.signed = true; __t.st.payDet = {}; __t.render()"); page.wait_for_timeout(200)
    ok(page.evaluate("__t.payDetOf('SB')") is None, "A real organiser has no details yet")
    page.evaluate("__t.ACT.askDep()"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('First, how should people pay you?' in t and 'asking for deposits' in t and 'Save and see the message' in t, f"Ask for the deposit: details first ({t[:160]!r})")
    ok('Hi all' not in t, "The message doesn't show until there are details")
    tap(page, '.sheet [data-act="pdSave"]', wait=250)
    ok('Add your bank details' in page.inner_text('.toast'), "It can't go on without bank details")
    page.fill('#pd_paypal', 'paypal.me/briansmith'); tap(page, '.sheet [data-act="pdSave"]', wait=250)
    ok('Add your bank details' in page.inner_text('.toast') and 'Hi all' not in page.inner_text('.sheet'), "A link alone isn't enough: bank details are required (11 Dec, 420)")
    page.fill('#pdName', 'Brian Smith'); page.fill('#pdSort', '040004'); page.fill('#pdAcct', '12345678')
    page.fill('#pd_revolut', 'revolut.me/briansmith'); page.fill('#pd_paypal', 'paypal.me/briansmith')
    tap(page, '.sheet [data-act="pdSave"]', wait=400)
    t = page.inner_text('.sheet')
    ok('Ask for the deposit' in t and 'Hi all' in t, "Saving goes straight on to the deposit message")
    i1, i2, i3 = t.find('PayPal: '), t.find('Revolut: '), t.find('No PayPal or Revolut? Bank transfer: Brian Smith, sort code')
    ok(-1 < i1 < i2 < i3, f"The message: one line each, PayPal, then Revolut, then bank transfer ({t[t.find('How to pay me'):][:300]!r})")
    lines = t[t.find('How to pay me'):].split('\n')
    ok(any(l.startswith('PayPal: ') for l in lines) and any(l.startswith('Revolut: ') for l in lines), "Each way to pay on its own line (11 Dec, 426)")
    ok('Monzo' not in t, "No Monzo in it, because none was added")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # details now saved: asking again goes straight to the message
    page.evaluate("__t.ACT.askDep()"); page.wait_for_timeout(300)
    ok('Hi all' in page.inner_text('.sheet') and 'First, how should' not in page.inner_text('.sheet'), "Next time: straight to the message")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # the example (sample details): no prompt
    page.evaluate("__t.st.members = undefined; delete __t.st.members; __t.st.payDet = {}; __t.render()")
    page.evaluate("__t.ACT.askDep()"); page.wait_for_timeout(300)
    ok('Hi all' in page.inner_text('.sheet'), "The example uses its sample details, no prompt")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
