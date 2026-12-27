"""12 Dec (Samuel's prototype test, 07:05; items 464-467): on the Money tab, "How people pay you" sits below Bills, Kitty and
Settle up, and is a to-do from locking until it's added; Add a bill takes a typed amount straight away (no "Add the
amount" step); a typed bill keeps the name typed (it was saved as "Bar Abaco"); tapping a bill with money still owed
opens what's paid and owed, never "This bill is settled"."""
import sys, re
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    # locked, no payment details yet: the to-do
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.payDet = {SB: null}; __t.go(__t.homeScreen()); __t.render()"); page.wait_for_timeout(300)
    todos = page.evaluate("JSON.stringify(__t.st)") and page.inner_text("#view")
    ok("Add how people pay you" in todos, "locked with no payment details: 'Add how people pay you' is on Home's to-do")
    page.evaluate("__t.st.payDet = {SB: {name:'Sam Baker', sort:'04-00-04', acc:'12345678'}}; __t.render()"); page.wait_for_timeout(200)
    ok("Add how people pay you" not in page.inner_text("#view"), "once added, the to-do goes")
    # the trip: Money tab order
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    page.evaluate("__t.tabTo ? __t.tabTo('money') : null; __t.st.screen = 'moneyTab'; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text("#view")
    order = [v.find(s) for s in ("What everyone pays", "Bills", "Kitty", "How people pay you", "Settle up")]  # night run 26 Dec (L8): parts not open yet are one line each, at the end
    print("   order:", order)
    ok(all(x >= 0 for x in order) and order == sorted(order), "Money tab: what everyone pays, Bills, Kitty, How people pay you, then what opens later (Settle up)")
    # add a typed bill without the extra step
    page.evaluate("__t.st.screen = 'bills'; __t.render()"); page.wait_for_timeout(300)
    tap(page, '[data-act="openAdd"]', wait=400)
    tap(page, '[data-act="abType"]', wait=400)
    ok(page.locator('[data-act="abTypeOk"]').count() == 0, "no 'Add the amount' button")
    add = page.locator('#abAdd')
    ok(add.is_disabled(), "Add bill is off before an amount is typed")
    page.fill('#abAmt', '157.21'); page.fill('#abWhat', 'Drinks'); page.wait_for_timeout(200)
    ok(not add.is_disabled() and '157.21' in add.inner_text(), f"typing the amount turns Add bill on ({add.inner_text()!r})")
    add.click(); page.wait_for_timeout(600)
    v = page.inner_text("#view")
    ok("Drinks" in v and "Bar Abaco" not in v, "the bill keeps the name typed: Drinks")
    # tapping a bill with money owed
    row = page.locator('#view button', has_text="Drinks").last  # screens review (27 Dec): bills are rows in one card
    row.click(); page.wait_for_timeout(500)
    sh = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
    toast = page.locator('.toast').inner_text() if page.locator('.toast').count() else ''
    ok("still owed" in sh and "settled" not in (sh + toast).lower(), f"the new bill opens what's paid and owed, not 'settled' ({sh[:120]!r} {toast!r})")
    tap(page, '[data-act="closeSh"]', wait=300)
    ok(not page.evaluate("__t.st.sheet"), "Close shuts it")
    taxi = page.locator('#view button', has_text="Airport taxis").last
    taxi.click(); page.wait_for_timeout(500)
    sh = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
    ok("still owed" in sh, "Airport taxis (money still owed) opens the same, not 'settled'")
    page.evaluate("__t.st.sheet = null; __t.render()")
    ok(not errs, f"no page errors {errs[:3]}")
    b.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
