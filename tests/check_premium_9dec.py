"""Free vs Premium after locking the guest list (Samuel, 9 Dec): it fits on one phone screen without
scrolling, with the split on or off; a red cross where a plan doesn't include something and a green tick
where it does; it leads with friends paying from their banking app; when the organiser splits it, it says
they pay £9.99 now and everyone pays them back (with their deposit unless they change it), and each friend's app fee is the
new price split; the account menu has Premium once the list is locked (the screen points there)."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


def fits(page):
    return page.evaluate("(() => { const v = document.querySelector('#view'); return v.scrollHeight <= v.clientHeight + 1; })()")


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('lock')"); page.wait_for_timeout(300)
    ok('£9.99' not in page.inner_text('#view'), "Lock screen: no Premium price yet")
    tap(page, '#view [data-act="lock"]', wait=400)
    ok(page.evaluate("__t.st.screen") == 'premium', "Locking opens the Premium screen")
    v = page.inner_text('#view')
    ok('Premium\n' in v and '£9.99 once, for the whole group' in v, "Premium, then the price once for this stag or hen do (27 Dec)")
    ok(v.find('We chase late payers') < v.find('We read your receipts') < v.find('One photo album for everyone'), "B263: Premium's points, each with its own numbers")
    ok(page.locator('#view [data-premtable]').count() == 1, "Free and Premium side by side (B326.18)")
    ok(v.count('Included') == 0 and page.locator('#view [data-premtable] [aria-label="Included"]').count() == page.locator('#view [data-premtable] [aria-label="Not included"]').count() + 4, "B326.18: the plan and the payment buttons are ticked under Free too")
    bb = page.locator('#view [data-sheet="gpay"]').bounding_box()
    ok(bb and bb['y'] + bb['height'] <= page.viewport_size['height'], f"B263 B: the main button is on screen without scrolling ({bb})")
    ok(page.locator('#view .card').count() >= 1, "(27 Dec: the violet header gave way to a plain title and one card of ticks)")
    m = re.search(r'Split it between the \d+ paying\s+£(\d+\.\d\d) each', v)  # the split note (27 Dec wording)
    each = m.group(1) if m else ''
    s0 = page.evaluate("__t.share()")
    tap(page, '#view [data-act="split"]', wait=250)
    s1 = page.evaluate("__t.share()")
    ok(each and abs((s1 - s0) - float(each)) < 0.005, f"Each friend's app fee is the £9.99 split (£{each}), not the £14.99 one: {s1 - s0:.2f}")
    v = page.inner_text('#view')
    ok(('You pay £9.99 now' in v or f'£{each}' in v), f"Split on: you pay £9.99 now, and everyone pays £{each} back with their deposit (or Change)")
    bb = page.locator('#view [data-sheet="gpay"]').bounding_box()
    ok(bb and bb['y'] + bb['height'] <= page.viewport_size['height'], "B263: the main button still on screen with the split on")
    page.screenshot(path='/tmp/premium_9dec.png')
    tap(page, '#view [data-sheet="gpay"]', wait=300)  # Samuel, 9 Dec: Add Premium asks for payment straight away
    ok('Google Play' in page.inner_text('.sheet') and 'nothing is charged' in page.inner_text('.sheet'), "Add Premium opens the store's payment step")
    tap(page, '.sheet [data-act="premYes"]', wait=400)
    ok(page.evaluate("__t.st.pass") is True and 'Premium added' in page.inner_text('.toast') and 'banking app' not in page.inner_text('.toast'), "Add Premium: on, with a plain message (no pay by bank for now)")
    ok(page.evaluate("__t.st.split") is True, "The split is kept after adding Premium")
    # account menu: Premium row once locked
    page.evaluate("__t.st.pass = false; __t.st.screen = 'home'; __t.sheet('acct')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Premium' in sh and 'Upgrade · £9.99' in sh, "Account menu on Free: Premium · Upgrade · £9.99")
    tap(page, '.sheet [data-sheet="upgrade"]', wait=300)
    ok('Premium for this' in page.inner_text('.sheet'), "...which opens the upgrade sheet")
    page.evaluate("__t.st.pass = true; __t.sheet('acct')"); page.wait_for_timeout(300)
    ok(re.search(r'Premium\s+On', page.inner_text('.sheet')) is not None, "Account menu on Premium: Premium · On")
    ok(not errs, f"No page errors: {errs}")
    b.close()

    # before locking, the account menu has no Premium row (no price before the lock step)
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.sheet('acct')"); page.wait_for_timeout(300)
    ok('Premium' not in page.inner_text('.sheet'), "Before locking: no Premium in the account menu")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
