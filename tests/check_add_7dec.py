"""7 Dec evening (Samuel): Add something works like the brief: say what you want, we say what we
understood, search, show places to pick; putting it in yourself (name and cost) is always there,
before and after a search.
Run from the repo root with the local server on 8765: python3 tests/check_add_7dec.py [--shots]"""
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
    tap(page, '[data-go="brief"]')
    page.fill("#notes", "Hen do for Lucy, 10 of us, London in June, 2 nights, about £400 each. The group pays Lucy's share.")
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=900)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count():
        tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(60):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(300)
    if page.locator('[data-act="day"][aria-expanded="false"]').count():
        tap(page, '[data-act="day"][aria-expanded="false"]')
    tap(page, '#view [data-sheet="change"][data-arg^="add:"]', wait=300)
    t = page.inner_text(".sheet")
    ok("what do you want to add?" in t.lower() and page.locator("#addQ").count() == 1, "asks what you want to add, with a search box")
    ok(page.locator('.sheet [data-act="addOwnOpen"]').count() == 1, "Put it in yourself is there before searching")
    page.fill("#addQ", "sushi class")
    tap(page, '.sheet [data-act="addGo"]', wait=200)
    for _ in range(40):
        if page.locator('.sheet [data-act="addPick"]').count() or "couldn’t" in page.inner_text(".sheet"):
            break
        page.wait_for_timeout(200)
    t = page.inner_text(".sheet")
    if SHOTS:
        page.screenshot(path="/tmp/ad7_results.png")
    ok("We think you mean: Sushi-making class" in t, "says what we understood")
    n = page.locator('.sheet [data-act="addPick"]').count()
    ok(n >= 1, f"shows places to pick ({n})")
    ok("Can’t find it? Put it in yourself" in t, "after a search you can still put it in yourself")
    tap(page, '.sheet [data-act="addOwnOpen"]')
    ok(page.input_value("#ownN") == "Sushi-making class" and page.input_value("#ownP") == "50", "the form is filled in from what we understood")
    tap(page, '.sheet [data-act="addPick"]', wait=400)
    added = page.evaluate("Object.values(__t.st.added || {}).flat().filter(x => x && x.mine)")
    ok(len(added) == 1 and added[0]["n"].startswith("Sushi-making class"), f"picking a place adds it to the day ({added[0]['n'] if added else None})")
    # something we don't recognise: kept in their words, searched, and can be added by hand
    tap(page, '#view [data-sheet="change"][data-arg^="add:"]', wait=300)
    ok(not page.locator("#ownN").count() and page.input_value("#addQ") == "", "the sheet starts fresh")
    page.fill("#addQ", "gondola ride")
    tap(page, '.sheet [data-act="addGo"]', wait=200)
    for _ in range(40):
        if page.locator('.sheet [data-act="addPick"]').count() or "couldn’t" in page.inner_text(".sheet"):
            break
        page.wait_for_timeout(200)
    ok("Looking for “gondola ride”" in page.inner_text(".sheet"), "unknown ideas are searched in their words")
    tap(page, '.sheet [data-act="addOwnOpen"]')
    page.fill("#ownP", "25")
    tap(page, '.sheet [data-act="addOwn"]', wait=300)
    added = page.evaluate("Object.values(__t.st.added || {}).flat().map(x => x.n)")
    ok(any("Gondola ride" in a for a in added), f"put in by hand with a price ({added})")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
