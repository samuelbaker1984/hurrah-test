"""8 Dec release batch (Samuel): "How it works" looks like a button; the Premium price is shown split per person
wherever Premium is mentioned (or the total, easy to share, when the group size isn't known); and fixes for the taps
that went nowhere in the feedback sheet (7 Dec rows 44-48): the Costs row "Activities and meals" opens the itinerary,
items in the locked itinerary open their details, and the flights screen opened from the plan shows what the plan
comes to with each flight.
Run from the repo root with the local server on 8765: python3 tests/check_batch_8dec.py [--shots]"""
import re
import sys

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


BRIEF = "Hen do for Amy, 10 of us, Lisbon in May, 3 nights, about £400 each including flights from London. Amy goes free. Boat party."

with sync_playwright() as p:
    browser, page, errs = new_page(p)
    # 1. How it works on the welcome screen
    btn = page.locator('.howbtn')
    ok(btn.count() == 1 and btn.first.is_visible(), "Welcome: 'How it works' is a visible button")
    cs = page.evaluate("(() => { const c = getComputedStyle(document.querySelector('.howbtn')); return [c.minHeight, c.borderTopStyle, c.borderRadius, c.paddingLeft]; })()")
    ok(cs[0] == '44px' and cs[1] == 'solid' and cs[3] == '14px', f"Welcome: it's a pill with an outline and a 44px tap height (B88) ({cs}; the test phone frame is shown scaled down)")
    if SHOTS:
        page.screenshot(path="/tmp/batch_welcome.png")
    tap(page, '.howbtn', wait=400)
    ok(page.evaluate("__t.st.screen") == 'how', "Tapping it opens How it works")
    page.evaluate("__t.back()")
    page.wait_for_timeout(300)

    # 2. the Premium price before the group size is known
    page.evaluate("__t.st.d = Object.assign({}, __t.st.d || {}, {n: null}); __t.st.screen = 'premium'; __t.render()")
    page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok("easy to share between your group" in v and "£9.99 for the whole" in v, "Premium page, group size unknown: the total, easy to share")

    # 3. a real brief: 10 people, Amy goes free, so 9 pay
    page.evaluate("__t.st.screen = 'start'; __t.render()")
    tap(page, '[data-go="brief"]')
    page.fill("#notes", BRIEF)
    tap(page, "#buildBtn", wait=2500)
    page.evaluate("__t.render()")
    for _ in range(3):
        if page.locator('[data-act="honPick"]').count():
            tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=800)
    # the flights step during setup: no 'your plan comes to' line yet
    ok(page.evaluate("__t.st.screen") == 'flights' and "your plan comes to" not in page.inner_text('#view'), "Travel step during setup: no plan total under the button")
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"]').count():
        tap(page, '[data-act="flLater"]', wait=600)
    for _ in range(150):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(400)
    ok(page.evaluate("__t.st.screen") == 'plan', "The plan is built")

    # Costs: 'Activities and meals' opens the itinerary
    page.evaluate("__t.st.secOpen = {costs: true, itin: false}; __t.render()")
    page.wait_for_timeout(200)
    row = page.locator('[data-act="toItin"]')
    ok(row.count() == 1 and "Activities and meals" in row.first.inner_text() and "See it" in row.first.inner_text(), "Costs: 'Activities and meals' is a tappable row that says 'See it'")
    tap(page, '[data-act="toItin"]', wait=700)
    ok(page.evaluate("(__t.st.secOpen || {}).itin === true"), "Tapping it opens the itinerary")
    top = page.evaluate("(() => { const el = document.getElementById('sec-itin'); return el ? Math.round(el.getBoundingClientRect().top) : null; })()")
    ok(top is not None and 0 <= top < 600, f"...and scrolls it into view (top at {top}px)")

    # the flights screen opened from the plan shows the plan total with each flight
    page.evaluate("__t.go('flights')")
    page.wait_for_timeout(300)
    v = page.inner_text('#view')
    m = re.search(r"With this flight, your plan comes to about £([\d,]+) each", v)
    ok(bool(m), "Flights from the plan: shows what the plan comes to with this flight")
    if m and page.locator('[data-act="fsel"]').count() > 1:
        first = m.group(1)
        page.locator('[data-act="fsel"]').nth(0).click()
        page.wait_for_timeout(200)
        a = re.search(r"comes to about £([\d,]+)", page.inner_text('#view')).group(1)
        page.locator('[data-act="fsel"]').nth(1).click()
        page.wait_for_timeout(200)
        b = re.search(r"comes to about £([\d,]+)", page.inner_text('#view')).group(1)
        ok(a != b, f"...and it changes with the flight picked (£{a} and £{b})")
    page.evaluate("__t.back()")
    page.wait_for_timeout(200)

    # Premium with the group size known: 10 people, Amy goes free, so 9 pay
    page.evaluate("__t.st.screen = 'premium'; __t.render()")
    page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok("£9.99 for the whole hen do (£1.11 each across 9)" in v,  # B57 (15 Dec): shorter line so the screen fits 360x800
       f"Premium page: the split for the 9 paying ({re.search(r'£9.99[^.]*', v).group(0) if '£9.99' in v else 'none'})")
    page.evaluate("__t.sheet('upgrade')")
    page.wait_for_timeout(200)
    ok("£1.11 each split across the 9 of you paying" in page.inner_text('body'), "Upgrade sheet: the same split")
    page.evaluate("__t.st.sheet = null; __t.render()")

    # save, then the locked itinerary: tapping an item opens its details
    page.evaluate("__t.st.screen = 'plan'; __t.render()")
    page.locator('[data-act="save"]').first.click()
    page.wait_for_timeout(300)
    page.locator('[data-act="signin"]').first.click()
    page.wait_for_timeout(400)
    page.evaluate("__t.ACT.timeTo(4)")
    page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('itin')")
    page.wait_for_timeout(300)
    cards = page.locator('[data-sheet="itItem"]')
    ok(cards.count() >= 2, f"Locked itinerary: items are tappable ({cards.count()})")
    if cards.count():
        name = cards.first.inner_text().split('\n')
        cards.first.click()
        page.wait_for_timeout(300)
        sh = page.inner_text('body')
        ok(page.evaluate("__t.st.sheet") == 'itItem' and (any(w in sh for w in ["Booked", "Not booked yet", "Nothing to book", "They’ve replied", "Asked, waiting for a reply", "Agreed, deposit to pay", "No reply yet"]) or "kitty" in sh.lower()), "Tapping one opens its details with the booking status")
        ok("Change it in your plan" in sh, "The organiser can go to the plan to change it")
        if SHOTS:
            page.screenshot(path="/tmp/batch_ititem.png")
        if page.locator('[data-act="itChange"]').count():
            tap(page, '[data-act="itChange"]', wait=400)
            ok(page.evaluate("__t.st.screen") == 'plan' and page.evaluate("__t.st.sheet") is None, "'Change it in your plan' opens the plan")
    # the reminder sheet: the app writes it, the organiser sends it (10 Dec)
    page.evaluate("__t.st.pass = false; __t.sheet('remindFree', 'balance')")
    page.wait_for_timeout(200)
    sh = page.inner_text('.sheet')
    ok("Share to WhatsApp" in sh and "Copy message" in sh and "Premium" not in sh, "Reminder sheet: written for you, sent by you, no Premium upsell (10 Dec)")
    t = page.inner_text('body')
    ok(not re.search(r'\bundefined\b|\bNaN\b|\[object', t), "No broken text")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
