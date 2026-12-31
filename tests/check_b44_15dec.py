"""B44–B57 (v122 end-to-end test, 15 Dec; Samuel 16:38: build now). Tonight's part: B44 stay type kept, B45 answer-by
dates to come, B46 What's new, B50 one "each", B51 kitty without "each", B52 pay on the day, B53 nice dinner,
B55 partner kept after Viator, B57 Premium fits 360x800."""
import sys, datetime
from common import new_page, sync_playwright, tap, P1CHIPS

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

def build(page, brief):
    tap(page, '[data-go="brief"]')
    page.fill("#notes", brief)
    tap(page, "#buildBtn", wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count(): tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=1500)
    for _ in range(40):
        if page.evaluate("__t.st.screen") == 'plan' and page.locator('#sec-stay').count(): break
        page.wait_for_timeout(300)

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # B45: "Ask for answers by" offers only Fridays to come, the first at least a week away, before the first weekend
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    E("__t.st.d.month = 'May'; __t.st.poll = null; __t.go('poll')"); page.wait_for_timeout(400)
    page.click('#view [data-sheet="byPick"]'); page.wait_for_timeout(250)  # 27 Dec: "Answers by" is one row; its choices open in a sheet
    opts = E("[...document.querySelectorAll('[data-act=\"by\"]')].map(b => b.dataset.arg)")
    first = E("(() => { const w = __t.WK()[0]; const d = __t.st.poll && __t.st.poll.length ? null : null; return w; })()")
    today = datetime.date.today()
    def to_date(s):
        d = datetime.datetime.strptime(s + ' ' + str(today.year), '%a %d %b %Y').date()
        return d if d >= today - datetime.timedelta(days=1) else d.replace(year=today.year + 1)
    ds = [to_date(x) for x in opts]
    ok(len(ds) == 3 and all(d.weekday() < 5 for d in ds), f"three weekdays offered: Fridays, or the weekday before Christmas and New Year (B60) ({opts})")
    # B60 (15 Dec) moves a Christmas or New Year Friday to the weekday before (Wed 23 Dec, Wed 30 Dec), which can be under a week away
    ok(ds and (ds[0] >= today + datetime.timedelta(days=7) or ((ds[0].month, ds[0].day) in ((12, 23), (12, 30)) and ds[0] >= today + datetime.timedelta(days=3))), f"the first is at least a week from today, or B60's weekday before Christmas or New Year ({opts}, today {today})")
    ok(all(d > today for d in ds), "none has passed")
    ok(page.locator('[data-act="by"].on').count() == 1, "one is picked by default")
    near = E("__t.byOpts([__t.WK()[0]])")
    ok(len(near) >= 1, f"a trip in May still gets dates ({near})")
    # B53: a nice (proper, posh…) dinner anywhere in a list is Dinner out, without asking
    for adj in ['nice', 'proper', 'posh', 'good', 'fancy']:
        br = f"Hen do in Edinburgh in March. Cocktail class, a ghost tour and a {adj} dinner."
        ms = E(f"__t.parse({br!r}).must")
        dn = [m for m in ms if 'dinner' in m.lower()]
        ok(len(dn) == 1 and E(f"__t.mustClear({dn[0]!r})"), f"'{adj} dinner' in a list is clear, no 'Which do you mean?' ({ms})")
    E("__t.st.d.mustSel = {}")
    o = E("JSON.stringify(__t.mustOpt('Nice dinner'))")
    ok('Dinner out' in o, f"'Nice dinner' picks Dinner out ({o[:120]})")
    ok(not E("__t.mustClear('Dinner')"), "a plain 'Dinner' still asks")
    # B50/B51/B52: one "each", no "each" after the kitty, pay on the day for known-for things
    st_it = E("__t.item('stay')")
    ok(E("__t.pEach(__t.item('stay'))").count('each') <= 1, f"the stay's price says 'each' once ({E('__t.pEach(__t.item(\"stay\"))')})")
    bad = []
    for n in range(1, 9):
        E(f"__t.ACT.timeTo({n})"); page.wait_for_timeout(250)
        for tab in ['itin', 'home', 'money']:
            try:
                E(f"__t.tabTo('{tab}')"); page.wait_for_timeout(120)
            except Exception: continue
            t = E("document.body.innerText")
            for w in ['(guide) each', 'kitty each', 'pay on the day each', 'each each']:
                if w in t: bad.append((n, tab, w))
    for n in range(0, 6):
        try:
            E(f"__t.ACT.pTimeTo({n})"); page.wait_for_timeout(250)
        except Exception: continue
        for tab in ['home', 'itin', 'money', 'photos']:
            try:
                E(f"__t.tabTo('{tab}')"); page.wait_for_timeout(120)
            except Exception: continue
            t = E("document.body.innerText")
            for w in ['(guide) each', 'kitty each', 'pay on the day each', 'each each']:
                if w in t: bad.append(('friend', n, tab, w))
    ok(not bad, f"no second 'each' and none after the kitty, organiser stages 1–8 and friend stages 0–5 ({bad[:4]})")
    E("__t.ACT.viewAs && __t.ACT.viewAs('back')")
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    E("__t.st.d.where = 'Brighton'; __t.st.d.month = 'July'; __t.st.d.uk = true; __t.st.fromIdea = false; __t.st.notes = 'Stag do in Brighton for 10 of us in July'; __t.st.screen = 'plan'; __t.render(); __t.st.localDone = false; __t.addLocal(); __t.render()")
    pier = E("__t.allItems().filter(([k, it]) => it && /Pier/.test(it.n)).map(([k, it]) => __t.priceTag(it))")
    rows = E("__t.allItems().filter(([k, it]) => it && /Pier/.test(it.n)).map(([k, it, d]) => { const x = document.createElement('div'); x.innerHTML = __t.prow(k, it, d); return x.innerText; })")
    # rec 26 (25 Dec) replaces the pier's price: free to walk on, rides extra
    ok(pier and pier[0].startswith('Free'), f"the pier is free to walk on ({pier})")
    ok(rows and 'Pay on the night' not in rows[0] and 'rides and arcades are extra' in rows[0], f"the plan row doesn't say 'Pay on the night' for the pier, and says rides are extra ({rows})")
    nights = E("__t.allItems().filter(([k, it]) => it && it.kitty && !it.local).map(([k, it]) => [it.i, __t.priceTag(it)])")
    ok(all((i == 'moon') == ('night' in t) for i, t in nights if not t.startswith('Paid')), f"'Pay on the night' only for nights out ({nights})")
    # B54, amended by B115 (Samuel, R14, 16 Dec): on the last day only free things of 2 hours or less
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    E("__t.st.d.where = 'Bath'; __t.st.d.month = 'July'; __t.st.d.uk = true; __t.st.fromIdea = false; __t.st.notes = 'Stag do in Bath in July, 10 of us'; __t.st.screen = 'plan'; __t.render(); __t.st.localDone = false; __t.addLocal(); __t.render()")
    last = E("__t.DAYS().length - 1")
    lastLocal = E(f"__t.allItems().filter(([k, it, d]) => it && it.local && d === {last}).map(([k, it]) => [it.n, it.h])")
    ok(all(h <= 2 for n, h in lastLocal), f"B115 (amends B54): nothing over 2 hours on the last day ({lastLocal})")
    ok(not any('Skyline' in n for n, h in lastLocal), "the six-mile Bath Skyline walk isn't on the last morning")
    # B55: back from a partner's search link, the booking keeps the partner
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    k = E("(__t.allItems().find(([k, it]) => it && /Quad/i.test(it.n)) || [])[0]")
    ok(bool(k), f"the sample plan has quad biking ({k})")
    E(f"__t.st.screen = 'plan'; __t.render(); __t.st.bkVia = 'Viator'; __t.st.bkTour = ''; __t.ACT.bkYes({k!r})"); page.wait_for_timeout(400)
    sel = E("(() => { const s = document.getElementById('bkWhat'); return s ? s.options[s.selectedIndex].text : null; })()")
    first_opt = E("(() => { const s = document.getElementById('bkWhat'); return s ? s.options[0].text : null; })()")
    ok(sel and sel.endswith('on Viator') and sel == first_opt, f"the first choice is '[thing] on Viator', picked ({sel!r}, first {first_opt!r})")
    E(f"__t.ACT.bkSave({k!r})"); page.wait_for_timeout(400)
    via = E(f"((__t.st.bkInfo || {{}})[{k!r}] || Object.values(__t.st.bkInfo || {{}}).slice(-1)[0] || {{}}).via")
    ok(via == 'Viator', f"saving stores the partner, so it shows as booked on Viator ({via})")
    # B46: a new What's new card, without the replaced "come back here" line
    nw = E("[__t.NEWS.id, __t.NEWS.items, __t.NEWS.friend]")
    ok(nw[0] not in ('v86', '') and 3 <= len(nw[1]) <= 5, f"a new What's new card with a new id and 3–5 lines ({nw[0]}, {len(nw[1])})")
    ok(not any('come back here' in x for x in nw[1] + nw[2]), "the replaced 'come back here once you've booked' line is gone")
    E("localStorage.setItem('hurrah-news', JSON.stringify({first:'old', seen:null})); __t.st.newsSeen = 'v86'; __t.ACT.timeTo(1); __t.tabTo('home')"); page.wait_for_timeout(300)
    ok(nw[1][0][:30] in E("document.body.innerText"), "someone who used an earlier version sees the new card (B67)")
    b.close()
    # B57: Free vs Premium fits 360x800 and 390x844 without scrolling, Stay on Free above the tab bar
    for w, h in [(360, 800), (390, 844)]:
        b, page, errs2 = new_page(p, w, h)
        E = page.evaluate
        E("__t.ACT.timeTo(3)"); page.wait_for_timeout(300)
        E("__t.go('premium')"); page.wait_for_timeout(500)
        r = E("""(() => { const v = document.querySelector('.view'); const stay = [...document.querySelectorAll('button')].find(x => /Upgrade to Premium|Get Premium/.test(x.textContent)); const tb = document.querySelector('.tabbar, nav.tabs, .tabs');
          return {over: v ? v.scrollHeight - v.clientHeight : 0, stay: stay ? stay.getBoundingClientRect().bottom : 9999, tab: tb ? tb.getBoundingClientRect().top : 0}; })()""")
        ok(r['stay'] <= r['tab'], f"B263: the Premium screen's main button is on screen without scrolling at {w}x{h} ({r})")
        errs += errs2
        b.close()
    # B44: a stay type the brief named is kept, even with a big budget
    b, page, errs3 = new_page(p, 390, 844)
    build(page, "Dan's stag, 8 of us, Prague in May, 2 nights, about £600 each. We want to stay in a hostel, and paintball.")
    ok(page.evaluate("__t.item('stay').stype") == 'hostel', f"a hostel asked for stays a hostel with £600 each ({page.evaluate('__t.item(\"stay\").n')})")
    errs += errs3
    b.close()
    b, page, errs4 = new_page(p, 390, 844)
    build(page, "Dan's stag, 8 of us, Tallinn in May, 2 nights, about £600 each. A nice hotel please, and paintball.")
    ok(page.evaluate("__t.item('stay').stype") == 'h4', f"a nice hotel stays 4-star with £600 each ({page.evaluate('__t.item(\"stay\").n')})")
    errs += errs4
    b.close()
    b, page, errs5 = new_page(p, 390, 844)
    build(page, "Dan's stag, 8 of us, Tallinn in May, 2 nights, about £2000 each. Paintball.")
    ok(page.evaluate("__t.item('stay').stype") in ('h4', 'h5', 'apt'), f"with no type named, a big budget still gets a nicer stay ({page.evaluate('__t.item(\"stay\").stype')})")
    errs += errs5
    b.close()
    ok(not errs, f"no page errors {errs[:2]}")
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
