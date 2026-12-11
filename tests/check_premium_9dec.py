"""Free vs Premium after locking the guest list (Samuel, 9 Dec): it fits on one phone screen without
scrolling, with the split on or off; a red cross where a plan doesn't include something and a green tick
where it does; it leads with friends paying from their banking app; when the organiser splits it, it says
they pay £14.99 now and everyone pays them back (with their deposit unless they change it), and each friend's app fee is the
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
    ok('£14.99' not in page.inner_text('#view'), "Lock screen: no Premium price yet")
    tap(page, '#view [data-act="lock"]', wait=400)
    ok(page.evaluate("__t.st.screen") == 'premium', "Locking opens Free vs Premium")
    v = page.inner_text('#view')
    ok('Guest list locked' in v and 'Want everyone to pay you in the app?' in v, "Heading leads with paying in the app")
    ok(v.find('Friends pay you from their banking app') < v.find('Reminders to late payers') < v.find('Shared photo album'), "Premium-only rows, paying from the banking app first")
    ok('Both include your costed plan, dates, guest list, split bills, a shared pot for drinks, and settling up.' in v, "What both include: one line, in plain words (no 'kitty')")
    crosses = page.locator('#view [aria-label="Not included"]').count()
    ticks = page.locator('#view [aria-label="Included"]').count()
    ok(crosses == 4 and ticks == 5, f"Red crosses where Free doesn't include it (4), green ticks where included (5): {crosses}, {ticks}")
    colours = page.evaluate("[...document.querySelectorAll('#view [aria-label=\"Not included\"]')].map(e => getComputedStyle(e).color).concat([...document.querySelectorAll('#view [aria-label=\"Included\"]')].map(e => getComputedStyle(e).color))")
    ok(set(colours[:4]) == {'rgb(229, 72, 77)'} and set(colours[4:]) == {'rgb(14, 159, 85)'}, f"Crosses red, ticks green ({set(colours)})")
    ok(fits(page), "Fits on one screen, split off")
    m = re.search(r'Each person’s share goes up by £(\d+\.\d\d)', v)
    each = m.group(1) if m else ''
    s0 = page.evaluate("__t.share()")
    tap(page, '#view [data-act="split"]', wait=250)
    s1 = page.evaluate("__t.share()")
    ok(each and abs((s1 - s0) - float(each)) < 0.005, f"Each friend's app fee is the £14.99 split (£{each}), not the old £9.99 one: {s1 - s0:.2f}")
    v = page.inner_text('#view')
    ok(f'You pay £14.99 now. Everyone pays you back £{each} with their deposit.' in v and 'Change' in v, f"Split on: you pay £14.99 now, and everyone pays £{each} back with their deposit (or Change)")
    ok(fits(page), "Fits on one screen, split on")
    page.screenshot(path='/tmp/premium_9dec.png')
    tap(page, '#view [data-sheet="gpay"]', wait=300)  # Samuel, 9 Dec: Add Premium asks for payment straight away
    ok('Google Play' in page.inner_text('.sheet') and 'nothing is charged' in page.inner_text('.sheet'), "Add Premium opens the store's payment step")
    tap(page, '.sheet [data-act="premYes"]', wait=400)
    ok(page.evaluate("__t.st.pass") is True and 'Premium added' in page.inner_text('.toast') and 'banking app' not in page.inner_text('.toast'), "Add Premium: on, with a plain message (no pay by bank for now)")
    ok(page.evaluate("__t.st.split") is True, "The split is kept after adding Premium")
    # account menu: Premium row once locked
    page.evaluate("__t.st.pass = false; __t.st.screen = 'home'; __t.sheet('acct')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Premium' in sh and 'Upgrade · £14.99' in sh, "Account menu on Free: Premium · Upgrade · £14.99")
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
