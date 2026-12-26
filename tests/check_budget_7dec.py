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
    for _ in range(30):  # (15 Dec) the plan's first show waits for partner activities, then fits the budget
        t = page.inner_text("#view")
        if "built this plan" in t: break
        page.wait_for_timeout(300)
    # current position (B34, item 535, 15 Dec): a big budget is used on first show, and one line says how the plan was built
    # 16 Dec (B122): the first plan can already use the budget (a named 4-star stay), in which case nothing is changed and the line says it's within budget
    ok("built this plan to fit your £700 budget" in t.replace("’", "'") or ("Within your £700 budget" in t and page.evaluate("__t.share()") >= 490), "the plan says it was built to fit the £700 budget, or is already within it")
    kp = page.evaluate("Math.round(__t.kittyPlan())")
    ok(page.evaluate("__t.share()") <= 701 and (kp == 0 or ('optional kitty' in t and 'With the kitty' in t)), "v201 change 2 (25 Dec, replacing rec 29): the plan fits the budget without the kitty, which is its own optional line")
    sh = page.evaluate("__t.share()")
    ok(sh >= 700 * 0.5, f"spare budget goes on a nicer plan (about £{sh:.0f} each of £700)")
    # 16 Dec (B118, B124): spare budget goes on partner activities first; with partners offline (as here), the one-line question
    # offering ready-made extras may show, but only while the plan really is under budget
    ok("Want to spend some of it on something better?" not in t or "under your" in t, "the spend question only shows while the plan is under budget")
    page.evaluate("__t.sheet('versions', 'more')"); page.wait_for_timeout(400)
    st_ = page.inner_text(".sheet")
    if SHOTS:
        page.screenshot(path="/tmp/b7_under.png")
    ok("Or keep my plan" in st_, "Spend a bit more still opens, with Or keep my plan")
    page.evaluate("__t.st.sheet = null; __t.render()")
    page.evaluate("__t.ACT.restart()")
    page.goto(page.url)
    page.wait_for_timeout(400)
    build(page, "Stag do for Tom, 10 of us, London in June, 3 nights, about £150 each. The group pays Tom's share.")
    for _ in range(30):  # (15 Dec) wait for the plan's budget line
        t = page.inner_text("#view")
        if "built this plan" in t: break
        page.wait_for_timeout(300)
    ok("more than your £150. Here’s what you could take out." in t and "See what you could take out" in t, "over-budget plan says so plainly in one line, with what could come out (B14.1; v201 change 1: far over)")
    link = page.locator('#view [data-sheet="versions"]').first
    page.evaluate("__t.sheet('versions', 'less')"); page.wait_for_timeout(400)  # (15 Dec) open by state: the plan re-renders while partner activities arrive
    if SHOTS:
        page.screenshot(path="/tmp/b7_over.png")
    st_ = page.inner_text(".sheet")
    # current position (B1, 12 Dec): your own changes first, then the ready-made versions, "Or keep my plan" set apart at the bottom
    a, b2, c = st_.find("You could take out"), st_.find("ready-made"), st_.rfind("Or keep my plan")
    ok(st_.strip() != "" and c > max(a, b2), f"Make it cheaper: changes first, then versions, Or keep my plan last ({a}, {b2}, {c})")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
