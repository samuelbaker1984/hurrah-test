"""Samuel, 20 Dec 15:54: on "Change something on [day]", a − by each thing takes it out and keeps the list open, so several can go in
one go; closing the pop-up (Cancel, back or after taking something out) leaves the plan where it was, not back at the top; a screen
left for another comes back where it was."""
import sys
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    t = "Stag do in Krakow, in May, 3 nights, 8 of us. Go-karting, paintball and a big night out."
    E(f"(() => {{ const t = {t!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.flights = 150; __t.ACT.buildPlan(); }})()")
    for _ in range(160):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2500)
    E("__t.go('plan')") if E("__t.st.screen") != 'plan' else None
    page.wait_for_timeout(300)
    di = 1
    n0 = E(f"__t.dayItems({di}).filter(([k]) => k !== 'stay').length")
    E("document.getElementById('view').scrollTop = 900"); page.wait_for_timeout(100)
    top0 = E("document.getElementById('view').scrollTop")
    E(f"__t.sheet('dayChange', '{di}')"); page.wait_for_timeout(300)
    rm = page.locator('.sheet button.dayrm')
    ok(rm.count() == n0, f"a − by each of the day's {n0} things ({rm.count()})")
    box = rm.first.bounding_box()
    ok(box and box['width'] >= 44 and box['height'] >= 44, f"each − is at least 44 px ({box})")
    ok('rgb(217, 45, 32)' in E("getComputedStyle(document.querySelector('.sheet button.dayrm')).backgroundColor"), "B252: the − is red")
    rm.nth(0).click(); page.wait_for_timeout(300)
    ok(E("__t.st.sheet") == 'dayChange', "after marking one, the list stays open")
    page.locator('.sheet button.dayrm').nth(1).click(); page.wait_for_timeout(300)
    ok(E(f"__t.dayItems({di}).filter(([k]) => k !== 'stay').length") == n0, "B252: nothing taken out until Done")
    # B252: Cancel takes nothing out
    page.locator('.sheet [data-act="dayRmCancel"]').click(); page.wait_for_timeout(300)
    ok(E("__t.st.sheet") is None and E(f"__t.dayItems({di}).filter(([k]) => k !== 'stay').length") == n0, "B252: Cancel leaves the day as it was")
    E(f"__t.sheet('dayChange', '{di}')"); page.wait_for_timeout(300)
    ok(page.locator('.sheet button.dayrm', has_text='+').count() == 0, "B252: reopening starts with nothing marked")
    page.locator('.sheet button.dayrm').nth(0).click(); page.wait_for_timeout(200)
    page.locator('.sheet button.dayrm').nth(1).click(); page.wait_for_timeout(200)
    page.locator('.sheet [data-act="dayRmDone"]').click(); page.wait_for_timeout(300)
    ok(E(f"__t.dayItems({di}).filter(([k]) => k !== 'stay').length") == n0 - 2, "two taken out in one go with Done")
    top1 = E("document.getElementById('view').scrollTop")
    ok(top0 > 100 and abs(top1 - top0) < 150, f"closing it leaves the plan where it was ({top0} → {top1})")
    E("__t.go('money')"); page.wait_for_timeout(300); E("__t.back()"); page.wait_for_timeout(300)
    top2 = E("document.getElementById('view').scrollTop")
    ok(E("__t.st.screen") == 'plan' and abs(top2 - top1) < 150, f"going back to the plan, it's where it was ({top1} → {top2})")
    E("__t.go('money')"); page.wait_for_timeout(300); E("__t.go('plan')"); page.wait_for_timeout(300)
    ok(E("document.getElementById('view').scrollTop") == 0, "opening the plan afresh (not back) starts at the top, as agreed 9 Dec")
    ok(not errs, f"no page errors: {errs[:2]}")
    b.close()
print('ALL PASS' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
