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
        ok(len(per[1]) <= 3 and len(per[2]) >= 2, f"3 nights: Saturday no longer has everything; Sunday has an activity ({[len(x) for x in per]})")
        ok(len(per[0]) <= 2 and len(per[3]) <= 2, "Arrival and departure days stay light")
        ok(any('Free morning' in n for n in per[2]), "Sunday starts with a free morning")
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
        if page.locator('[data-act="flLater"]').count():
            tap(page, '[data-act="flLater"]', wait=600)
        page.wait_for_timeout(500)
    musts = page.evaluate("__t.DAYS().map((d, di) => __t.dayItems(di).filter(([k, it]) => it.must).length)")
    print('   must-dos per day:', musts)
    ok(len(musts) < 4 or (musts[0] == 0 and musts[-1] == 0), f"Must-dos go on the full days, not arrival or departure ({musts})")
    ok(len(musts) < 4 or max(musts[1:-1]) - min(musts[1:-1]) <= 2, f"...and spread between them ({musts})")
    v = page.inner_text('#view')
    ok('move it to another day' in v, "The plan says you can move things to another day")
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
    page.evaluate("__t.st.flights = null; __t.st.noFl = true; __t.st.found = null; __t.render(); __t.sheet('versions')"); page.wait_for_timeout(300)
    lv0 = re.findall(r'(Cheaper|Sweet spot|Pricier|Priciest)\n£([\d,]+)', page.inner_text('.sheet'))
    page.evaluate("__t.st.sheet = null; __t.st.flights = 120; __t.st.noFl = false; __t.render(); __t.sheet('versions')"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    lv = re.findall(r'(Cheaper|Sweet spot|Pricier|Priciest)\n£([\d,]+)', sh)
    ok([x[0] for x in lv] == ['Cheaper', 'Sweet spot', 'Pricier', 'Priciest'], f"Levels: Cheaper, Sweet spot, Pricier, Priciest ({lv})")
    if lv and lv0:
        d = [int(a[1].replace(',', '')) - int(b0[1].replace(',', '')) for a, b0 in zip(lv, lv0)]
        ok(all(abs(x - 120) <= 1 for x in d), f"Every level's price includes the £120 flights once they're added ({d})")
    ok('with flights' in sh and 'without flights' not in sh, "Every price on the same basis as the plan: with flights")
    ok(not errs, f"No page errors ({errs[:3]})")
    b.close()

print(f"\n{len(fails)} failed" if fails else "\nALL PASS")
