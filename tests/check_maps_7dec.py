"""7 Dec evening: Google Maps links and on-screen place search (Samuel's request), and no
"real places" wording. Krakow stag do: tap the stay, see it on Google Maps, find somewhere else
(search results on screen, tap one to use it), put in your own; the same for an activity;
the Add something sheet has map pins.
Run from the repo root with the local server on 8765: python3 tests/check_maps_7dec.py [--shots]"""
import sys

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def shot(page, name):
    if SHOTS:
        page.screenshot(path=f"/tmp/m7_{name}.png")


def sheet_text(page):
    return page.inner_text(".sheet") if page.locator(".sheet").count() else page.inner_text("body")


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Stag do for Tom, 10 of us, Krakow in June, 2 nights, about £300 each not including flights. Must do go-karting.")
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=900)
    for _ in range(4):
        if not page.locator('[data-act="mustSel"]').count():
            break
        tap(page, '[data-act="mustSel"]')
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"]').count():
        tap(page, '[data-act="flLater"]', wait=600)
    for _ in range(40):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(300)
    body = page.inner_text("#view")
    ok("real place" not in body.lower(), "plan page never says 'real place'")

    # the stay, from the Costs section
    if page.locator('[data-act="secTog"][data-arg="costs"][aria-expanded="false"]').count():
        tap(page, '[data-act="secTog"][data-arg="costs"]')
    stay0 = page.evaluate("__t.st.swaps.stay && __t.st.swaps.stay.sup")
    ok(bool(stay0), f"stay has a place name ({stay0})")
    tap(page, '[data-sheet="pedit"][data-arg="stay"]', wait=400)
    t = sheet_text(page)
    shot(page, "menu")
    ok("Estimated price" in t and "real place" not in t.lower(), "header says Estimated price")
    a = page.locator('a:has-text("See it on Google Maps")')
    href = a.get_attribute("href") if a.count() else ""
    ok(a.count() == 1 and href.startswith("https://www.google.com/maps/search/?api=1&query=") and "Krak" in href and a.get_attribute("target") == "_blank",
       f"See it on Google Maps links to the stay in Krakow ({href[:110]})")
    ok("Find somewhere else to stay" in t and "Put in your own" in t and "Remove" in t, "three options plus Remove")
    ok(not page.locator("#ownN").count(), "the own-entry form is folded away until chosen")

    tap(page, '[data-act="peView"][data-arg="find"]', wait=300)
    t = sheet_text(page)
    shot(page, "find")
    q = page.input_value("#psQ")
    ok(q == "Places to stay in Krakow for 10 people", f"search is filled in from the brief ({q})")
    pins = page.locator('.sheet a[href^="https://www.google.com/maps/search/"]').count()
    ok(pins >= 1, f"nearby places each have a Google Maps pin ({pins})")
    tap(page, '[data-act="psGo"]', wait=200)
    ok("Searching" in sheet_text(page), "shows Searching while it looks")
    for _ in range(40):
        if page.locator('[data-act="pickPs"]').count():
            break
        page.wait_for_timeout(200)
    n = page.locator('[data-act="pickPs"]').count()
    ok(n >= 1, f"search results on screen ({n})")
    ok("The Old Bell" not in sheet_text(page), "a search for places to stay leaves out pubs")
    shot(page, "results")
    first = page.locator('[data-act="pickPs"]').first.inner_text().split("\n")[0]
    tap(page, '[data-act="pickPs"]', wait=400)
    stay = page.evaluate("__t.st.swaps.stay")
    ok(stay and stay.get("sup") == first and stay.get("mine") and stay.get("i") == "bed", f"tapping a result puts it in the plan ({first})")
    ok(not page.locator(".sheet").count() or not page.locator('[data-act="pickPs"]').count(), "sheet closes after picking")

    # fallback when the saved plan has no town centre stored (plans saved before today)
    page.evaluate("delete __t.st.found.ll")
    tap(page, '[data-sheet="pedit"][data-arg="stay"]', wait=300)
    ok(page.locator('a:has-text("See it on Google Maps")').get_attribute("href").find("Grand") > 0 or first.split()[0] in page.locator('a:has-text("See it on Google Maps")').get_attribute("href"),
       "maps link follows the newly picked stay")
    tap(page, '[data-act="peView"][data-arg="find"]')
    page.fill("#psQ", "boutique places near the old town")
    tap(page, '[data-act="psGo"]', wait=200)
    for _ in range(30):
        if page.locator('[data-act="pickPs"]').count() or "couldn’t search" in sheet_text(page):
            break
        page.wait_for_timeout(200)
    ok(page.locator('[data-act="pickPs"]').count() >= 1, "search still works for an older saved plan (town from the library)")
    tap(page, '[data-act="peView"][data-arg=""]')
    ok("Find somewhere else to stay" in sheet_text(page), "All options goes back to the menu")
    tap(page, '[data-act="peView"][data-arg="own"]')
    ok(page.locator("#ownN").count() == 1 and page.locator('[data-act="ownSave"]').count() == 1, "Put in your own shows the form")
    page.fill("#ownN", "Our mate's flat")
    page.fill("#ownW", "Kazimierz")
    page.fill("#ownP", "40")
    tap(page, '[data-act="ownSave"]', wait=300)
    stay = page.evaluate("__t.st.swaps.stay")
    ok(stay.get("own") and stay.get("p") == 40, "own stay saved")
    tap(page, '[data-sheet="pedit"][data-arg="stay"]', wait=300)
    href = page.locator('a:has-text("See it on Google Maps")').get_attribute("href") or ""
    ok("Kazimierz" in href, "own place with a 'where' gets a Google Maps link too")
    tap(page, ".sheet button[data-close]")

    # an activity in the itinerary
    if page.locator('[data-act="secTog"][data-arg="itin"][aria-expanded="false"]').count():
        tap(page, '[data-act="secTog"][data-arg="itin"]')
    days = page.locator('[data-act="day"]')
    for i in range(days.count()):
        tap(page, f'[data-act="day"][data-arg="{i}"]')
    rows = page.locator('#view [data-sheet="pedit"]')
    picked = None
    for i in range(rows.count()):
        k = rows.nth(i).get_attribute("data-arg")
        it = page.evaluate(f"(() => {{ const s = __t.st.swaps['{k}']; return s ? {{i: s.i, sup: s.sup || '', must: !!s.must}} : null; }})()")
        if it and it["i"] == "bolt" and it["sup"]:
            picked = (k, it)
            break
    ok(picked is not None, f"found an activity in the itinerary ({picked})")
    if picked:
        rows.nth(i).scroll_into_view_if_needed()
        rows.nth(i).click()
        page.wait_for_timeout(300)
        t = sheet_text(page)
        shot(page, "activity")
        ok("Find another place" in t and page.locator('a:has-text("See it on Google Maps")').count() == 1, "activity: Google Maps link and Find another place")
        tap(page, '[data-act="peView"][data-arg="find"]')
        q = page.input_value("#psQ")
        ok(q.endswith("in Krakow") and len(q) > 10, f"activity search filled in ({q})")
        tap(page, ".sheet button[data-close]")

    # Add something: pins on the suggestions
    add = page.locator('[data-sheet="change"][data-arg^="add:"]')
    if add.count():
        tap(page, '[data-sheet="change"][data-arg^="add:"]', wait=300)
        pins = page.locator('.sheet a[href^="https://www.google.com/maps/search/"]').count()
        ok(pins >= 1, f"Add something: suggestions have Google Maps pins ({pins})")
        tap(page, ".sheet button[data-close]")
    else:
        ok(False, "Add something button not found")

    html = page.inner_text("body")
    ok("real place" not in html.lower() and "test data" not in html and "website listed" not in html, "no 'real place', 'test data' or 'website listed' anywhere on the page")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
