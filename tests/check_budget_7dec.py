"""7 Dec evening (Samuel): a plan well under budget offers ways to spend it (pricier versions or
things to add), not only cheaper versions; the versions sheet is short so the versions are easy to find.
Run from the repo root with the local server on 8765: python3 tests/check_budget_7dec.py [--shots]"""
import sys

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def build(page, notes):
    tap(page, '[data-go="brief"]')
    page.fill("#notes", notes)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=900)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"]').count():
        tap(page, '[data-act="flLater"]', wait=600)
    for _ in range(60):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(300)


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    build(page, "Stag do for Tom, 10 of us, London in June, 2 nights, about £700 each. The group pays Tom's share.")
    t = page.inner_text("#view")
    ok("under your £700 budget" in t, "price card says how far under budget it is")
    ok("Want to spend some of it on something better?" in t, "asks if they'd like to spend some of it")
    ok("See cheaper versions" not in t or "pricier" in t.lower() or "See ideas" in t, "doesn't only offer cheaper versions")
    link = page.locator('#view .card [data-sheet="versions"]').first
    link.scroll_into_view_if_needed(); link.click(); page.wait_for_timeout(400)
    st_ = page.inner_text(".sheet")
    if SHOTS:
        page.screenshot(path="/tmp/b7_under.png")
    ok("Spend some of your budget" in st_ or "pricier" in st_.lower(), "sheet is about spending the spare money")
    adds = page.locator('.sheet [data-act="addExtra"]').count()
    if adds:
        before = page.evaluate("Object.values(__t.st.added || {}).flat().length")
        tap(page, '.sheet [data-act="addExtra"]', wait=400)
        after = page.evaluate("Object.values(__t.st.added || {}).flat().length")
        ok(after == before + 1, "Add it puts the activity in the plan")
    else:
        print("  (no extra activities to add for this plan)")
    page.evaluate("__t.ACT.restart()")
    page.goto(page.url)
    page.wait_for_timeout(400)
    build(page, "Stag do for Tom, 10 of us, London in June, 3 nights, about £150 each. The group pays Tom's share.")
    t = page.inner_text("#view")
    ok("over your £150 budget" in t, "over-budget plan says so")
    link = page.locator('#view [data-sheet="versions"]').first
    link.scroll_into_view_if_needed(); link.click(); page.wait_for_timeout(400)
    if SHOTS:
        page.screenshot(path="/tmp/b7_over.png")
    first_version = page.evaluate("(() => { const c = [...document.querySelectorAll('.sheet .card')].find(x => /Your plan now|Cheaper ·|Pricier ·|cheaper|more|About the same/.test(x.innerText)); return c ? c.getBoundingClientRect().top - document.querySelector('.sheet').getBoundingClientRect().top : 9999; })()")
    ok(first_version < 420, f"the first version shows without scrolling ({first_version:.0f}px from the top of the sheet)")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
