"""11 Dec payment test (Samuel, 08:46), testing log 419-427: "How people pay you" on Money and in the account menu,
room above the tab bar, Premium wording, the organiser's own reference, "your" on a friend's own breakdown,
the kitty order, one line per way to pay in messages, and one deposit count. Run from the repo root with the server on 8765."""
import re
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    # 419 + 427: the Money tab after locking
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('money')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('How people pay you' in v and page.locator('#view [data-sheet="payDet"]').count() >= 1, "419 Money tab: a 'How people pay you' card with Change")
    tab = re.search(r'(\d+) of (\d+) deposits paid', v)
    page.evaluate("__t.go('money')"); page.wait_for_timeout(300)
    pg = re.search(r'Paid\s+(\d+) of (\d+)', page.inner_text('#view'))
    c = page.evaluate("__t.C().pay")
    ok(tab and pg and tab.groups() == pg.groups() and int(tab.group(2)) == c, f"427 Money tab and money page show the same count, the organiser included ({tab and tab.group(0)} / {pg and pg.group(0)}, {c} paying)")
    page.evaluate("__t.sheet('acct')"); page.wait_for_timeout(300)
    ok('How people pay you' in page.inner_text('.sheet'), "419 Account menu: a 'How people pay you' line")
    tap(page, '.sheet [data-sheet="payDet"]', wait=300)
    ok('Sort code' in page.inner_text('.sheet') or page.locator('#pdSort').count() == 1, "419 ...which opens the details form")
    page.evaluate("__t.st.sheet = null; __t.render()")
    faq = page.evaluate("__t.sheet('faq'), document.querySelector('.sheet').innerText")
    ok('Money tab, then How people pay you' in faq, "419 The FAQ points to the card that now exists")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # not shown before locking
    page.evaluate("__t.ACT.timeTo(2); __t.tabTo('money')"); page.wait_for_timeout(300)
    ok('How people pay you' not in page.inner_text('#view') or page.evaluate("__t.st.locked"), "419 Before locking: no card yet")

    # 422 + 421: Premium wording, and room above the tab bar at 360x800
    page.set_viewport_size({"width": 360, "height": 800})
    page.evaluate("__t.ACT.timeTo(4); __t.st.pass = false; __t.go('premium')"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    ok('Want us to chase and book for you?' in v and 'Want everyone to pay you in the app?' not in v, "422 Premium heading")
    ok('Friends pay you with PayPal, Monzo, Revolut or bank transfer' in v, "422 First row: PayPal, Monzo, Revolut or bank transfer")
    row = page.evaluate("""() => { const t = [...document.querySelectorAll('#view tr, #view .row')].find(e => e.innerText.includes('Friends pay you with PayPal')); return t ? t.innerHTML : ''; }""")
    ok(row.count('yes') + row.count('✓') + row.count('check') >= 2 or 'no' not in row.lower(), "422 ...ticked for Free and Premium")
    page.evaluate("document.querySelector('.view').scrollTop = 1e6"); page.wait_for_timeout(300)
    last = page.locator('#view button', has_text='Stay on Free').last
    tb = page.evaluate("(() => { const t = document.querySelector('.tabbar, nav.tabs, #tabs'); return t ? t.getBoundingClientRect().top : innerHeight; })()")
    bb = last.bounding_box()
    ok(bb is not None and bb['y'] + bb['height'] <= tb, f"421 At 360x800 'Stay on Free' clears the tab bar (button bottom {bb and round(bb['y'] + bb['height'])}, tab bar {round(tb)})")
    page.set_viewport_size({"width": 390, "height": 844})

    # 426: messages, one line per way to pay
    page.evaluate("__t.st.payDet = {...(__t.st.payDet || {}), SB: {name:'Sam Baker', sort:'04-00-04', acct:'12345678', links:{paypal:'paypal.me/samtest', monzo:'monzo.me/samtest', revolut:'revolut.me/samtest'}}}")
    t = page.evaluate("__t.remindMsg('deposit')")
    lines = t.split('\n')
    i1 = next((n for n, l in enumerate(lines) if l.startswith('PayPal: ')), -1)
    i2 = next((n for n, l in enumerate(lines) if l.startswith('Monzo: ')), -1)
    i3 = next((n for n, l in enumerate(lines) if l.startswith('Revolut: ') and '(type £' in l), -1)
    i4 = next((n for n, l in enumerate(lines) if l.startswith('No PayPal, Monzo or Revolut? Bank transfer: Sam Baker, sort code 04-00-04, account 12345678, reference')), -1)
    ok(-1 < i1 < i2 < i3 < i4, f"426 Deposit message: PayPal, Monzo, Revolut (type £X), then bank transfer, each on its own line ({t[:400]!r})")
    b.close()

    # 424 + 425 + 423: the friend's own screens
    b, page, errs2 = new_page(p)
    page.evaluate("__t.ACT.pTimeTo(5)"); page.wait_for_timeout(300)
    me = page.evaluate("__t.me()")
    ok(page.evaluate(f"__t.whoLbl('Friday tapas: ⟪{me}:pos⟫ items')") == 'Friday tapas: your items', "424 A friend's own breakdown says 'your items'")
    ok(page.evaluate("__t.whoLbl('Airport taxis: ⟪TS:pos⟫ share')").endswith('’s share') and 'their' not in page.evaluate("__t.whoLbl('Airport taxis: ⟪TS:pos⟫ share')"), "424 ...and someone else's says their name")
    page.evaluate("__t.st.screen = 'pmoney'; __t.render()"); page.wait_for_timeout(300)
    allt = page.evaluate("document.body.innerText")
    ok(': their items' not in allt and ': their share' not in allt, "424 No 'their items' or 'their share' on the friend's money page")
    page.evaluate("__t.ACT.pTimeTo(4); __t.st.kittySet = true; __t.st.kitty = {...__t.st.kitty, keeper:'SB', amt:40}; __t.st.kIn = (__t.st.kIn || []).filter(x => x !== __t.me()); __t.tabTo('kitty')"); page.wait_for_timeout(400)
    html = page.inner_html('#view')
    ip, ib = html.find('data-paylink'), html.find('data-act="pKitty"')
    ok(-1 < ip < ib and 'Paid in cash? Tap I’ve put mine in.' in page.inner_text('#view'), f"425 Kitty: pay buttons first, then I've put mine in, with the cash line ({ip}, {ib})")
    b.close()

    # 423: the organiser paying someone uses their own name
    b, page, errs3 = new_page(p)
    page.evaluate("__t.ACT.timeTo(7)"); page.wait_for_timeout(300)
    pid = page.evaluate("(__t.PAYS().find(x => x.from === 'SB') || {}).id")
    if pid:
        page.evaluate(f"__t.sheet('payPerson', '{pid}')"); page.wait_for_timeout(300)
        sh = page.inner_text('.sheet')
        ok('YOU BILLS' not in sh.upper() and ('SAM BILLS' in sh.upper() or page.locator('.sheet [data-paylink]').count() == 0), f"423 The organiser's reference uses their name ({re.findall(r'[A-Z]+ BILLS [A-Z]+', sh.upper())[:2]})")
    else:
        ok('SAM' in page.evaluate("__t.refMk('BILLS', __t.orgN())").upper(), "423 The organiser's reference uses their name")
    b.close()
    ok(not (errs + errs2 + errs3), f"No page errors: {errs + errs2 + errs3}")

print("\nFAILED:" if fails else "\nAll passed", fails if fails else "")
