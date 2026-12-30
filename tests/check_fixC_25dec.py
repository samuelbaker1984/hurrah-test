"""Fix build C, 25 Dec: Samuel's 07:20 list (24 Dec).
1 times are two scroll wheels (hour, minutes), not the phone's clock face (pop-up 25 Dec);
2 October to April, no outdoor things that are mostly sitting still (a picnic in March);
3 after locking: "Upgrade to Premium" and "Continue with free";
4 help finding a Monzo, Revolut or PayPal link;
5 Deposit and Remaining balance centred in their tabs;
6 "Remind everyone who hasn't paid";
7 The plan so far easier to read (one line per thing): checked in the app's e2e_join."""
import sys, re
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # 1: the dates question's arrival time
    E("(() => { __t.ACT.timeTo(1); __t.st.datesAgreed = null; __t.go('datesQ'); })()"); page.wait_for_timeout(300)
    E("__t.ACT.datesYes()"); page.wait_for_timeout(300)
    ok(page.locator('#fixArrT').count() == 1 and E("document.getElementById('fixArrT').type") == 'text' and E("getComputedStyle(document.getElementById('fixArrT')).opacity") == '0', "1: the time box is hidden behind the wheels")
    ok(page.locator('.twheel').count() >= 2 and page.locator('.twheel').first.locator('.twcol').count() == 2, "1: an hour wheel and a minute wheel for each time")
    ok(page.locator('input[type="time"]').count() == 0, "1: no clock-face time box left")
    E("document.querySelector('#fixArrT + .twheel').setWheel('19:30')"); page.wait_for_timeout(200)
    ok(E("document.getElementById('fixArrT').value") == '19:30', f"1: the wheels set the time ({E('document.getElementById(\"fixArrT\").value')})")
    E("(() => { const c = document.querySelectorAll('#fixArrT + .twheel .twcol')[0]; c.scrollTop = 9 * 44; c.dispatchEvent(new Event('scroll')); })()"); page.wait_for_timeout(400)
    ok(E("document.getElementById('fixArrT').value") == '08:30', f"1: flicking the hour wheel changes the hour ({E('document.getElementById(\"fixArrT\").value')})")
    bb = page.locator('#fixArrT + .twheel').bounding_box()
    ok(bb and bb['width'] <= 390 and bb['height'] >= 120, f"1: the wheels fit the screen ({bb})")
    # 2: cold months
    ok(E("__t.coldOut('Preston Park picnic', 3)") and not E("__t.coldOut('Preston Park picnic', 6)"), "2: a picnic is out in March, in in June")
    ok(not E("__t.coldOut('Seven Sisters cliff walk', 2)") and not E("__t.coldOut('Brighton Palace Pier', 12)"), "2: walks and sights stay in winter")
    b.close()
    b, page, errs = new_page(p)
    E = page.evaluate
    t = 'Stag do for Tom in Brighton, 8 of us, March, 2 nights, £300 each. Go-karting.'
    E(f"(() => {{ const t = {t!r}; __t.st.notes = t; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(800)
    names = E("__t.allItems().map(([, it]) => it && it.n).filter(Boolean)")
    ok(not any(re.search(r'picnic|sunbath|lido|wild swim', n, re.I) for n in names), f"2: a Brighton plan in March has no picnic ({[n for n in names if 'icnic' in n]})")
    b.close()
    # 3, 5, 6: the organiser
    b, page, errs = new_page(p)
    E = page.evaluate
    E("(() => { __t.ACT.timeTo(4); __t.st.pass = false; __t.go('premium'); })()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('Get Premium for £9.99' in v and 'Stay on free' in v and 'Not now' not in v, "3: Premium after locking: Get Premium for £9.99, Stay on free (B326.18)")
    E("(() => { __t.ACT.timeTo(5); __t.st.mSeg = 'dep'; __t.go('money'); })()"); page.wait_for_timeout(300)
    seg = page.locator('#view button.seg').first
    ok(seg.count() and E("getComputedStyle(document.querySelector('#view button.seg')).justifyContent") == 'center', "5: Deposit and Remaining balance are centred")
    E("(() => { const s = __t.st; s.depAsked = true; const ids = __t.payIds().filter(i => i !== 'SB'); s.dep = {SB: 'paid', [ids[0]]: 'paid'}; __t.render(); })()"); page.wait_for_timeout(200)
    E("(() => { __t.st.balReq = false; __t.go('group'); })()"); page.wait_for_timeout(200); r = page.locator('#view [data-act="remindUnpaid"]')
    ok(r.count() == 1 and 'Remind all' in r.inner_text(), "6: 'Remind everyone who hasn't paid' on the deposit")
    if r.count():
        r.click(); page.wait_for_timeout(300)
        ok(E("__t.st.sheet") == 'remindFree' and E("__t.st.arg") == 'deposit', "6: it opens the reminder message")
    E("(() => { __t.st.sheet = 'payDet'; __t.st.arg = null; __t.render(); })()"); page.wait_for_timeout(200)
    sh = page.locator('.sheet details.lhelp')
    ok(sh.count() == 1, "4: 'Where do I find my link?' in the payment details")
    if sh.count():
        sh.locator('summary').click(); page.wait_for_timeout(200)
        tx = sh.inner_text()
        ok('Monzo' in tx and 'Payments, then Request, then Share a link' in tx and 'Revtag' in tx and 'paypal.me' in tx, "4: …with where each app shows it")
    ok(not errs, f"no page errors {errs}")
    b.close()
    # 7 (The plan so far) is on the real friends' page: the app's e2e_join checks it
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
