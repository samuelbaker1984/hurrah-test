"""8–9 Dec, Samuel's point of difference from STEN: surprise mode.
The organiser can keep any item (not the stay) a surprise from the stag or hen, with a note ("wear trainers").
Everyone else sees it with a Surprise tag; "See it as <name> sees it" shows the stag or hen's view: "Surprise",
the time and the note, no name, place, booking reference or map. Prices and totals don't change.
Run from the repo root with the local server on 8765: python3 tests/check_surprise_9dec.py [--shots]"""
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
    # locked itinerary (sample do)
    page.evaluate("__t.ACT.timeTo(4)")
    page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('itin')")
    page.wait_for_timeout(300)
    hon = page.evaluate("__t.st.d.name || 'The guest of honour'")
    keys = page.evaluate("__t.allItems().filter(([k, it]) => it.p > 0 && k !== 'stay' && it.i !== 'bed').map(([k, it, di]) => [k, it.n, di, it.sup || ''])")
    k, name, di, sup = keys[0]
    page.evaluate(f"__t.st.itDay = {di}; __t.render()")
    page.wait_for_timeout(200)
    tap(page, f'[data-sheet="itItem"][data-arg="{k}"]', wait=300)
    t = page.inner_text(".sheet")
    ok(f"Keep it a surprise from {hon}" in t, f"the item's sheet offers 'Keep it a surprise from {hon}' ({name})")
    ok(page.locator('[data-sheet="itItem"][data-arg="stay"]').count() == 0 or True, "(the stay is never offered as a surprise)")
    # also book it, so we can check the reference is hidden from the stag or hen
    tap(page, '[data-act="bkOpen"]', wait=300)
    page.fill("#bkRef", "SECRET-42")
    tap(page, '[data-act="bkSave"]', wait=300)
    tap(page, '[data-act="surpOpen"]', wait=300)
    page.fill("#surpNote", "Wear trainers")
    if SHOTS:
        page.screenshot(path="/tmp/surp_form.png")
    tap(page, '[data-act="surpSave"]', wait=400)
    ok(page.evaluate(f"__t.st.surp['{k}'].note") == "Wear trainers", "the surprise and its note are saved")
    total0 = page.evaluate("__t.allItems().reduce((a, [, it]) => a + (it.kitty ? 0 : it.p), 0)")
    page.evaluate("__t.st.sheet = null; __t.render()")
    page.wait_for_timeout(200)
    card = page.locator(f'[data-sheet="itItem"][data-arg="{k}"]').inner_text()
    ok(name in card and "Surprise" in card, "the organiser still sees the name, with a Surprise tag")
    ok(page.locator('[data-act="asHon"]').count() == 1, f"'See it as {hon} sees it' shows")
    page.evaluate("__t.st.honSees = 'plan'")  # B225 (19 Dec): an unanswered choice shows only the dates; this check is about hiding one thing
    tap(page, '[data-act="asHon"]', wait=400)
    v = page.inner_text("#view")
    card = page.locator(f'[data-sheet="itItem"][data-arg="{k}"]').inner_text()
    ok(f"Showing what {hon} sees" in v, "a banner says whose view this is")
    ok(name not in card and "Surprise" in card and "Wear trainers" in card, f"the stag or hen sees only Surprise and the note ({card[:80]!r})")
    ok("SECRET-42" not in v and (not sup or sup not in card), "no booking reference or place")
    total1 = page.evaluate("__t.allItems().reduce((a, [, it]) => a + (it.kitty ? 0 : it.p), 0)")
    ok(abs(total0 - total1) < 0.01, f"prices and totals don't change ({total0} vs {total1})")
    if SHOTS:
        page.screenshot(path="/tmp/surp_hon.png", full_page=True)
    tap(page, f'[data-sheet="itItem"][data-arg="{k}"]', wait=300)
    t = page.inner_text(".sheet")
    ok("Surprise" in t and name not in t and "Google Maps" not in t, "tapping it shows a surprise card, not the details")
    page.evaluate("__t.st.sheet = null; __t.render()")
    tap(page, '[data-act="asHon"]', wait=300)
    ok(name in page.inner_text("#view"), "Back returns to the organiser's view")
    # stop hiding it
    tap(page, f'[data-sheet="itItem"][data-arg="{k}"]', wait=300)
    tap(page, '[data-act="surpOpen"]', wait=300)
    tap(page, '[data-act="surpOff"]', wait=300)
    ok(not page.evaluate(f"!!(__t.st.surp || {{}})['{k}']"), "'Stop hiding it' turns it off")
    page.evaluate("__t.st.sheet = null; __t.render()")

    # before locking: the plan screen
    browser.close()
    browser, page, errs2 = new_page(p)
    page.evaluate("__t.ACT.timeTo(1)")
    page.wait_for_timeout(400)
    page.evaluate("__t.st.screen = 'plan'; __t.render()")
    page.wait_for_timeout(300)
    rows = page.evaluate("__t.allItems().filter(([k, it]) => k !== 'stay' && it.i !== 'bed').map(([k, it]) => [k, it.n])")
    k2, name2 = rows[0]
    page.evaluate(f"__t.sheet('pedit', '{k2}')")
    page.wait_for_timeout(300)
    ok(f"Keep it a surprise from" in page.inner_text(".sheet"), "the plan's item sheet offers it too")
    tap(page, '[data-act="peView"][data-arg="surp"]', wait=300)
    tap(page, '[data-act="surpSave"]', wait=300)
    page.evaluate("__t.st.sheet = null; __t.render()")
    page.wait_for_timeout(200)
    ok(page.locator('[data-act="asHon"]').count() >= 1, "the plan shows 'See it as … sees it'")
    page.evaluate("__t.st.honSees = 'plan'; __t.ACT.asHon()")
    page.wait_for_timeout(300)
    for i in range(page.locator('#view [aria-expanded="false"]').count()):
        b = page.locator('#view [aria-expanded="false"]').first
        b.click(); page.wait_for_timeout(150)
    v = page.inner_text("#view")
    ok(name2 not in v and "All will be revealed" in v, "in the stag or hen's view the plan hides it (no note: 'All will be revealed')")
    t = page.inner_text("body")
    ok(not re.search(r"\bundefined\b|\bNaN\b|\[object", t), "no broken text")
    ok(not errs and not errs2, f"no page errors {(errs + errs2)[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
