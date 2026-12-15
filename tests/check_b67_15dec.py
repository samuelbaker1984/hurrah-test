"""B67 (testing chat, v125 test; Samuel 19:28: build now, first): a What's new card for v125–v126 with 3 lines,
shown only to someone who used an earlier version, never to a brand-new user."""
import sys
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

URL = "http://127.0.0.1:8765/index.html"
with sync_playwright() as p:
    # a brand-new user: nothing on the start screen, nor on Home after building a plan
    b, page, errs = new_page(p, 360, 800)
    E = page.evaluate
    nw = E("[__t.NEWS.id, __t.NEWS.items, __t.NEWS.friend]")
    ok(nw[0] == 'v126' and len(nw[1]) == 3, f"a new card with 3 lines ({nw[0]}, {len(nw[1])})")
    ok(any('one payment' in x for x in nw[1]) and any('ugger' in x or 'Bigger' in x for x in nw[1]) and any('Christmas' in x for x in nw[1]), f"lines: one payment per pair, bigger buttons, no answer-by dates over Christmas ({nw[1]})")
    ok("New in this test version" not in E("document.body.innerText"), "a brand-new user sees no card on the start screen")
    E("__t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
    ok("New in this test version" not in E("document.body.innerText"), "nor on Home")
    E("__t.ACT.pTimeTo(3)"); page.wait_for_timeout(300)
    ok("New in this test version" not in E("document.body.innerText"), "nor as a friend")
    b.close()
    # someone who used an earlier version (saved data from before): sees it, and Got it keeps it hidden after a reload
    b, page, errs2 = new_page(p, 360, 800)
    E = page.evaluate
    E("localStorage.removeItem('hurrah-news'); localStorage.setItem('hurrah-tester', 'x')")
    page.goto(URL); page.wait_for_timeout(800)
    E = page.evaluate
    try:
        E("__t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
        ok("New in this test version" in E("document.body.innerText"), "a returning user sees the card on Home")
        tap(page, '#view [data-act="newsSeen"]', wait=300)
        ok("New in this test version" not in E("document.body.innerText"), "Got it hides it")
        page.goto(URL); page.wait_for_timeout(800)
        E("__t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
        ok("New in this test version" not in E("document.body.innerText"), "and it stays hidden after reopening")
    except Exception as e:
        ok(False, f"returning user flow ({e})")
    ok(not errs and not errs2, f"no console errors ({(errs + errs2)[:2]})")
    b.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
