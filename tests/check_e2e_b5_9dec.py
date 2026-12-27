"""v62 end-to-end test, batch 5 (Samuel, 9 Dec): 14 activities spread across the days (arrival and departure lighter),
moving things made obvious, a warning when two things end up at about the same time; 13 no repeated names; 2 versions
priced the same way as the plan (with flights once added), as Cheaper / Sweet spot / Pricier."""
import re

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    per = page.evaluate("__t.DAYS().map((d, di) => __t.dayItems(di).filter(([k]) => k !== 'stay').map(([k, it]) => it.n))")
    print('   days:', per)
    if len(per) == 4:
        ok(len(per[1]) <= 3 and len(per[2]) >= 1, f"3 nights: Saturday no longer has everything; Sunday has an activity ({[len(x) for x in per]})")
        ok(len(per[0]) <= 2 and len(per[3]) <= 2, "Arrival and departure days stay light")
        ok(not any(n in ('Free morning', 'Free afternoon') for d in per for n in d), "No vague 'Free morning' rows (Samuel, 22 Dec: a named free thing or nothing)")
    b.close()

    b, page, errs = new_page(p)
    tap(page, '[data-go="brief"]')
    page.fill('#notes', "Tom's stag in Majorca, 10 of us, June, 3 nights, about £400 each. Must do go-karting, bowling, paintball and a cooking class.")
    page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)
    if page.locator('[data-act="whereOk"]').count():
        tap(page, '[data-act="whereOk"]')
    page.evaluate("__t.ACT.toPlan()"); page.wait_for_timeout(800)
    for _ in range(40):
        if page.evaluate("__t.st.screen") == 'plan':
            break
        if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
            tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
        if page.locator('[data-act="flLater"]').count():
            tap(page, '[data-act="flLater"]', wait=600)
        page.wait_for_timeout(500)
    musts = page.evaluate("__t.DAYS().map((d, di) => __t.dayItems(di).filter(([k, it]) => it.must).length)")
    print('   must-dos per day:', musts)
    # (15 Dec) B13.1 and B30: four daytime must-dos on two full days would make them packed, so the arrival afternoon can take one
    ok(len(musts) < 4 or (musts[0] <= 1 and musts[-1] == 0 and sum(musts[1:-1]) >= len(musts) - 2), f"Must-dos go on the full days, at most one on the arrival afternoon, none on the way home ({musts})")
    ok(len(musts) < 4 or max(musts[1:-1]) - min(musts[1:-1]) <= 2, f"...and spread between them ({musts})")
    v = page.inner_text('#view')
    ok(page.locator('#view #sec-itin').count() == 1 and 'Day by day' in v.replace('DAY BY DAY', 'Day by day'), "The plan has a row for each day, tap to open (27 Dec: the 'Tap a day' paragraph went)")
    # moving something onto a clash
    page.evaluate("__t.ACT.moveDay('dinner|0')"); page.wait_for_timeout(300)
    t = page.inner_text('.toast') if page.locator('.toast').count() else ''
    ok('about the same time' in t, f"Moving dinner onto Friday's tapas warns about the time ({t!r})")
    page.evaluate("__t.st.open = {0: true}; __t.render()"); page.wait_for_timeout(200)
    ok('are at about the same time' in page.inner_text('#view'), "...and the day says so until it's moved")
    page.evaluate("__t.ACT.moveDay('dinner|1')"); page.wait_for_timeout(300)
    page.evaluate("__t.st.open = {0: true, 1: true}; __t.render()"); page.wait_for_timeout(200)
    ok('are at about the same time' not in page.inner_text('#view'), "Moved back: no warning")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

    # 13 + 2
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.swaps.quad = {n:'Bowling: Bowling', s:'Bowling · Old town', p:20, i:'bolt', sup:'Bowling'}; __t.render()")
    it = page.evaluate("(() => { const it = __t.item('quad'); return [it.n, it.s, it.sup || null]; })()")
    ok(it[0] == 'Bowling' and it[1] == 'Old town', f"No repeated names ({it})")
    # Samuel, 9 Dec (Ryan's example plan): plans without live search results use the same layout as a real plan,
    # things to take out or other versions as cards, never the four price-level boxes
    page.evaluate("__t.st.flights = null; __t.st.noFl = true; __t.st.found = null; __t.render(); __t.sheet('versions', 'more')"); page.wait_for_timeout(300)
    sh0 = page.inner_text('.sheet')
    lv0 = re.findall(r'(Cheaper|Pricier) · £[\d,]+ (?:less|more)\s+About £([\d,]+)', sh0)
    page.evaluate("__t.st.sheet = null; __t.st.flights = 120; __t.st.noFl = false; __t.render(); __t.sheet('versions', 'more')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    lv = re.findall(r'(Cheaper|Pricier) · £[\d,]+ (?:less|more)\s+About £([\d,]+)', sh)
    ok(len(lv) >= 1 and all(x[0] == 'Pricier' for x in lv), f"Pricier versions as cards, not boxes ({lv})")
    ok('Sweet spot' not in sh and 'Priciest' not in sh, "No four price-level boxes")
    if lv and lv0:
        d = [int(a[1].replace(',', '')) - int(b0[1].replace(',', '')) for a, b0 in zip(lv, lv0)]
        ok(all(abs(x - 120) <= 1 for x in d), f"Every version's price includes the £120 flights once they're added ({d})")
    ok('with flights' in sh and 'without flights' not in sh, "Every price on the same basis as the plan: with flights")
    page.evaluate("__t.st.sheet = null; __t.render(); __t.sheet('versions', 'less')"); page.wait_for_timeout(300)
    shl = page.inner_text('.sheet')
    ok('You could take out' in shl and 'Take it out' in shl, "Making it cheaper lists things to take out")
    ok(re.search(r'Cheaper · £[\d,]+ less', shl) is not None, "...then cheaper versions as cards")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
