"""9 Dec, from STEN's itinerary (Samuel: build it): "Mark as booked" on a locked itinerary item.
The organiser adds the time, booking reference, address, what was paid and who paid; everyone sees the time and
reference on the itinerary. 10 Dec (Samuel): it is not split as a bill, because it is already in what everyone pays;
if a friend paid, the organiser pays them back from the group's money (Settle up).
Run from the repo root with the local server on 8765: python3 tests/check_booked_9dec.py [--shots]"""
import re
import sys

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)")
    page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('itin')")
    page.wait_for_timeout(300)
    # pick a paid activity on the itinerary
    keys = page.evaluate("__t.allItems().filter(([k, it]) => it.p > 0 && !it.kitty && k !== 'stay').map(([k, it, di]) => [k, it.n, di])")
    ok(len(keys) > 0, f"the itinerary has paid items ({len(keys)})")
    k, name, di = keys[0]
    page.evaluate(f"__t.st.itDay = {di}; __t.render()")
    page.wait_for_timeout(200)
    tap(page, f'[data-sheet="itItem"][data-arg="{k}"]', wait=300)
    t = page.inner_text(".sheet")
    ok("Mark as booked" in t, f"the item's sheet offers Mark as booked ({name})")
    tap(page, '[data-act="bkOpen"]', wait=300)
    ok(page.locator("#bkTime").count() and page.locator("#bkRef").count() and page.locator("#bkTot").count() and page.locator("#bkBy").count(), "the form asks for time, reference, address, what was paid and who paid")
    default_tot = float(page.input_value("#bkTot") or 0)
    ok(default_tot > 0, f"what was paid starts at the plan's estimate for the group ({default_tot})")
    page.fill("#bkTime", "10:30")
    page.fill("#bkRef", "SGF-VIP")
    page.fill("#bkAddr", "Carrer de Mallorca 401")
    page.fill("#bkTot", "540")
    if SHOTS:
        page.screenshot(path="/tmp/booked_form.png")
    tap(page, '[data-act="bkSave"]', wait=400)
    t = page.inner_text(".sheet")
    ok("Booked" in t and "SGF-VIP" in t and "Carrer de Mallorca 401" in t and "10:30" in t, "the sheet shows the booking details")
    ok("as a bill" not in t and page.locator('[data-act="bkSplit"]').count() == 0, "no Split as a bill: it's already in what everyone pays")
    if SHOTS:
        page.screenshot(path="/tmp/booked_sheet.png")
    page.evaluate("__t.st.sheet = null; __t.render()")
    page.wait_for_timeout(200)
    card = page.locator(f'[data-sheet="itItem"][data-arg="{k}"]')
    ct = card.inner_text() if card.count() else ""
    ok("10:30" in ct and "Booked" in ct, f"the itinerary shows the time and Booked, one line (L2) ({ct[:120]!r})")
    page.click(f'[data-sheet="itItem"][data-arg="{k}"]'); page.wait_for_timeout(200)
    ok("SGF-VIP" in page.inner_text(".sheet"), "the reference is on the item's page"); page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
    # someone else paid: the bill is theirs
    page.evaluate("__t.st.sheet = null; __t.render()")
    keys2 = [x for x in keys if x[0] != k]
    if keys2:
        k2, name2, di2 = keys2[0]
        page.evaluate(f"__t.st.itDay = {di2}; __t.render()")
        page.wait_for_timeout(200)
        tap(page, f'[data-sheet="itItem"][data-arg="{k2}"]', wait=300)
        tap(page, '[data-act="bkOpen"]', wait=300)
        other = page.evaluate("Array.from(document.querySelectorAll('#bkBy option')).map(o => o.value).find(v => v !== 'SB')")
        page.select_option("#bkBy", other)
        page.fill("#bkTot", "300")
        tap(page, '[data-act="bkSave"]', wait=300)
        t = page.inner_text(".sheet")
        nm = page.evaluate(f"__t.PN('{other}')")
        ok(f"You pay {nm} back £300 from the group’s money. It’s in Settle up." in t and page.locator('[data-act="bkSplit"]').count() == 0, f"a friend paid: you pay them back, nothing to split ({t[-160:]!r})")
        pays = page.evaluate(f"__t.PAYS().filter(z => z.how.some(h => h[0] === '{name2}: they paid it'))")
        ok(len(pays) == 1 and any(h[0] == f"{name2}: they paid it" and abs(abs(h[1]) - 300) < 0.01 for h in pays[0]['how']) and {pays[0]['from'], pays[0]['to']} == {'SB', other}, f"Settle up: you and {nm} square the £300 ({pays})")
    # booked, not paid yet: no split, a to-do, then mark it as paid
    keys3 = [x for x in keys if x[0] not in (k,) + ((k2,) if keys2 else ())]
    if keys3:
        k3, name3, di3 = keys3[0]
        page.evaluate(f"__t.tabTo('itin'); __t.st.itDay = {di3}; __t.render()")
        page.wait_for_timeout(200)
        tap(page, f'[data-sheet="itItem"][data-arg="{k3}"]', wait=300)
        tap(page, '[data-act="bkOpen"]', wait=300)
        page.fill("#bkRef", "VILLA-77")
        tap(page, '[data-act="bkPaidTog"][data-arg="' + k3 + '|0"]', wait=300)
        ok(page.input_value("#bkRef") == "VILLA-77", "switching to 'Not paid yet' keeps what was typed")
        ok(page.locator("#bkBy").count() == 0 and page.locator("#bkDue").count() == 1 and "cost in total" in page.inner_text(".sheet").lower(), "not paid: asks for the cost and a due date, not who paid")
        page.fill("#bkTot", "2279")
        page.fill("#bkDue", "2027-01-15")
        tap(page, '[data-act="bkSave"]', wait=300)
        t = page.inner_text(".sheet")
        ok("Booked, not paid yet" in t and "To pay" in t and "15 Jan" in t, "the sheet says booked, not paid yet, with what's due and when")
        ok(page.locator('[data-act="bkSplit"]').count() == 0 and page.locator('[data-act="bkPay"]').count() == 1, "nothing to split yet; 'Mark it as paid' instead")
        page.evaluate("__t.st.sheet = null; __t.render()")
        card = page.locator(f'[data-sheet="itItem"][data-arg="{k3}"]').inner_text()
        ok("To pay" in card, "the itinerary says To pay (one line, L2)")
        todo = page.evaluate("__t.todos ? __t.todos().map(t => t[1]).join(' | ') : ''")
        if todo:
            ok(f"Pay for {name3}" in todo, f"it's on the organiser's to-do list ({todo[:120]})")
        tap(page, f'[data-sheet="itItem"][data-arg="{k3}"]', wait=300)
        tap(page, '[data-act="bkPay"]', wait=300)
        ok(page.locator("#bkBy").count() == 1, "'Mark it as paid' opens the form on Paid, asking who paid")
        tap(page, '[data-act="bkSave"]', wait=300)
        ok(page.locator('[data-act="bkSplit"]').count() == 0 and 'Paid' in page.inner_text('.sheet'), "once paid: it says paid, nothing to split")
        page.evaluate("__t.st.sheet = null; __t.render()")
    # the friend's itinerary (example data) still works, with nothing to edit
    t = page.inner_text("body")
    ok(not re.search(r"\bundefined\b|\bNaN\b|\[object", t), "no broken text")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
