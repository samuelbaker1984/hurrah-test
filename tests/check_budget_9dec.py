"""The private budget check (8 Dec) is gone (Samuel, 9 Dec, after the v62 test): friends see the plan, the cost,
what they pay and when, and answer in or out. No opinion on price, so no budget question for friends and no
budget check card for the organiser.
Run from the repo root with the local server on 8765: python3 tests/check_budget_9dec.py"""
import re
import sys

from common import new_page, sync_playwright

fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    page.evaluate("__t.ACT.viewAs('friend')")
    page.wait_for_timeout(500)
    page.evaluate("__t.st.screen = 'guest'; __t.st.gStep = 1; __t.st.gName = 'Alex'; __t.render()")
    page.wait_for_timeout(300)
    v = page.inner_text("#view")
    ok("comfortable" not in v and "budget check" not in v.lower(), "the friend's answer step has no budget question")
    browser.close()

    browser, page, errs2 = new_page(p)
    page.evaluate("__t.ACT.timeTo(2)")
    page.wait_for_timeout(400)
    page.evaluate("__t.go('results')")
    page.wait_for_timeout(300)
    v = page.inner_text("#view")
    ok("budget check" not in v.lower() and "never who" not in v, "the organiser's Dates and invites has no budget check")
    t = page.inner_text("body")
    ok(not re.search(r"\bundefined\b|\bNaN\b|\[object", t), "no broken text")
    ok(not errs and not errs2, f"no page errors {(errs + errs2)[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
