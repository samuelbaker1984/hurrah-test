"""8–9 Dec, Samuel's point of difference from STEN: a private budget check.
Friends answering the invite can privately pick what's comfortable, all in (optional); the organiser's
"Dates and invites" screen shows how many picked each band, never who, and how many find the plan too dear,
with a way to make it cheaper.
Run from the repo root with the local server on 8765: python3 tests/check_budget_9dec.py [--shots]"""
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
    # the friend's side
    browser, page, errs = new_page(p)
    page.evaluate("__t.ACT.viewAs('friend')")
    page.wait_for_timeout(500)
    page.evaluate("__t.st.screen = 'guest'; __t.st.gStep = 1; __t.st.gName = 'Alex'; __t.render()")
    page.wait_for_timeout(300)
    v = page.inner_text("#view")
    ok("What’s comfortable for you, all in?" in v and "never who" in v, "the friend's answer step has the private budget check")
    ok("optional" in v.lower(), "it says it's optional")
    nxt_before = page.is_enabled('[data-act="gNext"]')
    tap(page, '[data-act="gBud"][data-arg="1"]', wait=200)
    ok(page.evaluate("__t.st.gBud") == 1, "picking a band saves it")
    ok(page.locator('[data-act="gBud"][data-arg="1"][aria-pressed="true"]').count() == 1, "the picked band shows as chosen")
    tap(page, '[data-act="gBud"][data-arg="1"]', wait=200)
    ok(page.evaluate("__t.st.gBud") is None, "tapping it again clears it")
    ok(page.is_enabled('[data-act="gNext"]') == nxt_before, "it never blocks Next")
    if SHOTS:
        page.screenshot(path="/tmp/bud_friend.png", full_page=True)
    browser.close()

    # the organiser's side
    browser, page, errs2 = new_page(p)
    page.evaluate("__t.ACT.timeTo(2)")
    page.wait_for_timeout(400)
    page.evaluate("__t.go('results')")
    page.wait_for_timeout(300)
    v = page.inner_text("#view")
    ok("budget check" in v.lower() and "never who" in v, "the organiser sees the budget check on Dates and invites")
    low = v.lower()
    part = v[low.index("budget check"):] if "budget check" in low else ""
    names = [n.split(" ")[0] for n in re.findall(r"\['[A-Z]{2}','([A-Z][a-z]+)','#", open("index.html", encoding="utf-8").read()) if n not in ("You",)]
    ok(part and not any(nm and nm in part for nm in names), "no names in it")
    ok(re.search(r"Your plan(,| is) about £\d+", v) is not None, "it compares the answers with the plan's cost each")
    if "more than they’re comfortable with" in v:
        ok(page.locator('[data-sheet="versions"][data-arg="less"]').count() == 1, "when it's too dear for some, it offers ways to make it cheaper")
    if SHOTS:
        page.screenshot(path="/tmp/bud_org.png", full_page=True)
    t = page.inner_text("body")
    ok(not re.search(r"\bundefined\b|\bNaN\b|\[object", t), "no broken text")
    ok(not errs and not errs2, f"no page errors {(errs + errs2)[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
