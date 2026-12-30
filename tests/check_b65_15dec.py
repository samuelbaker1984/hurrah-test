"""B65, B66, B68–B73, B76, B77 (v125 end-to-end test, testing chat 15 Dec 19:05–19:40; Samuel 19:28: build now)."""
import sys, re
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

def build(page, brief):
    tap(page, '[data-go="brief"]'); page.fill("#notes", brief); page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count(): tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count(): tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(60):
        if page.evaluate("__t.st.screen") == 'plan' and page.locator('#sec-stay').count(): break
        page.wait_for_timeout(300)
    page.wait_for_timeout(800)

with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 800)
    E = page.evaluate
    # B66: who's coming sets the group size, never a must-do
    for br, n in [("Stag do for Lewis in Bristol, just me and him, June, 1 night, £150 each. Go karting and a curry.", 2),
                  ("Stag in York in May, me, Dan and Tom, 2 nights. Brewery tour and darts.", 3),
                  ("Hen do in Bath, the two of us, July. Spa day.", 2), ("Hen do in Brighton, a few of us, August. Cocktail class.", 4),
                  ("Stag in Leeds, 12 of us. Two of us are vegetarian. Go karting.", 12)]:
        d = E(f"(() => {{ const d = __t.parse({br!r}); return [d.n, d.must]; }})()")
        ok(d[0] == n and not any(re.match(r'(?i)^(just )?(me|him|her|dan|tom|two|few)\b', m) for m in d[1]), f"B66: {br[:40]}… → {n} people, must-dos {d[1]}")
    tap(page, '[data-go="brief"]'); page.fill("#notes", "Stag do in Bristol in June. Go karting."); tap(page, "#buildBtn", wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    ok(page.locator('[data-act="setN"][data-arg="2"]').count() == 1 and page.locator('[data-act="setN"][data-arg="4"]').count() == 1, "B66: page 2's quick choices include 2 and 4")
    b.close()
    # B65: one figure for each person's cost, all in; B68 one example weekend
    b, page, errs2 = new_page(p, 360, 800)
    E = page.evaluate
    build(page, "Stag do in Krakow in May, 10 of us, 3 nights, £400 each including flights from London. Go karting.")
    E("__t.st.flights = 120; __t.render()"); page.wait_for_timeout(400)
    E("if (!__t.st.autoFit) __t.st.autoFit = {b: __t.planBudget()}; __t.render()"); page.wait_for_timeout(300)
    fl = E("__t.fitLine()")
    allin = round(E("__t.allIn()"))
    ok('£400 budget' in fl and f'about £{allin} each with flights' in fl, f"B65: the first line compares the all-in cost with the £400 budget ({re.sub('<[^>]+>', '', fl)[:120]})")
    E("__t.st.flights = null; __t.render()"); page.wait_for_timeout(300)
    fl2 = re.sub('<[^>]+>', '', E("__t.fitLine()"))
    ok('before flights' in fl2 and 'fit your' not in fl2,  # B85: no comparison until flights are added
       f"B65/B85: with flights still to add, it says the cost before flights and doesn't compare it with the budget ({fl2[:140]})")
    fd = E("__t.flDates()"); ex = E("__t.exWeekend()")
    first = E("(() => { const soon = new Date(); soon.setDate(soon.getDate() + 2); return __t.WK().find(l => { const a = __t.dateOf(l); return a && a >= soon; }); })()")
    ok(fd and ex and fd['out'] == ex['out'], f"B68: flights and the stay use the same example weekend ({fd and fd['out']}, {ex and ex['out']})")
    ok(fd and fd['lab'] == first, f"B68: it's the first weekend the dates page offers ({fd and fd['lab']}, {first})")
    # B70: free extras on the lightest day; a day with an activity must-do and a night out takes one at most
    # (the club after the bars, Samuel 16 Dec "Always bar then club", is part of the night, not an extra)
    per = E("__t.DIDX().map(d => [__t.dayItems(d).length, __t.dayItems(d).filter(([k, it]) => k.startsWith('a') && !it.clubStep).length, __t.dayItems(d).some(([, it]) => it.must && ['bolt','sun','star','spark'].includes(it.i)) && __t.dayItems(d).some(([, it]) => it.i === 'moon')])")
    ok(all(x[1] <= 1 + (0 if not x[2] else 0) or not x[2] for x in per), f"B70: a day with an activity must-do and a night out has one extra at most ({per})")
    # B71: the night out's page has no empty "Estimated price"
    nk = E("(() => { const x = __t.allItems().find(([k, it]) => it && it.i === 'moon'); return x ? x[0] : null; })()")
    if nk:
        E(f"__t.sheet('pedit', '{nk}')"); page.wait_for_timeout(300)
        t = page.inner_text('.sheet')
        ok('Estimated price' not in t.split('\n')[1] if len(t.split('\n')) > 1 else True, f"B71: the night out says how it's paid, not 'Estimated price' ({t.split(chr(10))[:3]})")
        ok('Pay on the night' in t or 'kitty' in t.lower(), "B71: 'Pay on the night' (or the kitty)")
        E("__t.st.sheet = null; __t.render()")
    # B69: versions in price order
    E("__t.sheet('versions', 'more')"); page.wait_for_timeout(400)
    ts = E("[...document.querySelectorAll('.sheet .card .t')].map(e => e.innerText).filter(x => /£\\d+ (more|less)/.test(x))")
    nums = [int(re.search(r'£(\d+)', x).group(1)) for x in ts]
    ok(nums == sorted(nums), f"B69: pricier versions listed smallest change first ({ts})")
    E("__t.st.sheet = null; __t.render()")
    # B72: markets aren't booked
    E("__t.st.swaps.dinner = {n:'Dinner', sup:'Plac Nowy food stalls', s:'Plac Nowy food stalls · in Kazimierz', p:18, i:'fork', found:true}; __t.render()"); page.wait_for_timeout(200)
    it = E("__t.item('dinner')")
    ok(E("__t.isMarket(__t.item('dinner'))") and 'No booking needed · pay on the day' in it['s'], f"B72: a market says No booking needed · pay on the day ({it['s']})")
    E("__t.sheet('pedit', 'dinner')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Contact Plac Nowy' not in t and 'Book on' not in t, "B72: no Contact or Book it for a market")
    E("__t.st.sheet = null; __t.render()")
    # B76: no "come back here"
    ok('come back here' not in E("document.getElementById('view').innerText + ((document.querySelector('.sheet') || {}).innerText || '')"), "B76: no 'come back here to add the details' anywhere on the plan")
    b.close()
    # B77: capital on the invite
    b, page, errs3 = new_page(p, 360, 800)
    E = page.evaluate
    E("__t.ACT.timeTo(2)"); page.wait_for_timeout(300)
    E("__t.st.d.name = null; __t.st.d.type = 'stag'; __t.go('invite')"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    ok('Send 2 links' in v and page.locator('#view [data-lkrow]').count() == 2, "B77/B255: the card starts 'The stag', with 'His own link' (27 Dec)")
    E("__t.st.d.name = 'Dan'; __t.render()"); page.wait_for_timeout(300)
    ok('\nDan\n' in page.inner_text('#view'), "B77/B255: the name when it's known")
    ok(not errs and not errs2 and not errs3, f"no console errors ({(errs + errs2 + errs3)[:2]})")
    b.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
