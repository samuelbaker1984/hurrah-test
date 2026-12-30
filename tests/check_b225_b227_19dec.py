"""B225–B227, B228–B231 and B234 (Samuel, 19 Dec): the surprise question on Invite, not before the plan (B225); surprise wording in the brief picks
"Just the dates" in advance (B230); "the best man at Baker's wedding" makes Baker the stag, never a place (B226); with no live flight
prices, Skyscanner is the step and the app asks the price on return (B227). Also: "See any stage" keeps the days things were moved to."""
import sys, re, json
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # B226
    for t, want in [("I'm Sam and I'm the best man at Baker's wedding.", [None, 'stag', 'Baker']),
                    ("I'm the maid of honour for Jess's wedding, 10 of us in Bath in June", ['Bath', 'hen', 'Jess']),
                    ("Baker's wedding is in June. Stag do in Newcastle, 10 of us", ['Newcastle', 'stag', 'Baker']),
                    ("Stag do for Tom in Krakow, 12 of us, May", ['Krakow', 'stag', 'Tom'])]:
        got = E(f"(() => {{ const d = __t.parse({t!r}); return [d.where || null, d.type, d.name]; }})()")
        ok(got == want, f"B226: {t[:44]!r} -> {got}")
    # B230 and B225
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    t = "Surprise stag for Jonno, he doesn't know where we're going. Edinburgh, 6 of us, 2 nights in November, £400 each. Whisky tasting and axe throwing."
    E(f"(() => {{ const t = {t!r}; __t.st.honSees = undefined; __t.st.honSeesBrief = ''; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(80):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    ok(E("__t.st.honSees") == 'dates' and bool(E("__t.st.honSeesBrief")), f"B230: the brief's surprise picks Just the dates ({E('__t.st.honSeesBrief')!r})")
    ok(E("__t.st.sheet") is None, "B225: no surprise pop-up over the new plan")
    E("__t.go('invite')"); page.wait_for_timeout(300)
    while page.locator('#view [data-act="nfDrop"]').count(): page.locator('#view [data-act="nfDrop"]').first.click(); page.wait_for_timeout(200)  # B330.4: what we couldn't find is settled first
    v = page.inner_text('#view')
    ok('Just the dates, from your brief' in v and E("__t.st.honSees") == 'dates', "B230: Invite shows Just the dates, picked from the brief (the choice is one line with Change, 27 Dec)")
    E("__t.st.honSees = undefined; __t.render()"); page.wait_for_timeout(200)
    ok('Choose what to show' in page.inner_text('#view') and page.locator('#view [data-act="shareHon"]').count() == 0 and E("__t.invitePublic('hon').planHidden") is True, "B225: unanswered: asked on Invite, his link shows only the dates, no send button yet")
    page.click('#view [data-sheet="honAsk"] >> nth=0'); page.wait_for_timeout(200); page.click('.sheet [data-arg="some"]'); page.wait_for_timeout(200); page.locator('.sheet [data-act="surpTog"]').first.click(); page.wait_for_timeout(150); page.locator('.sheet .sfoot .btn').click(); page.wait_for_timeout(200)
    ok(E("__t.st.honSees") == 'plan' and page.locator('#view [data-act="shareHon"]').count() == 1 and not E("__t.honDatesOnly()"), "B225: once answered, the send button shows")
    ok(E("__t.surpriseSaid()") and not E("(() => { const o = __t.st.notes; __t.st.notes = 'Stag do in Bath, a few surprises on the night'; const r = __t.surpriseSaid(); __t.st.notes = o; return r; })()"), "B230: 'a few surprises on the night' isn't a surprise stag")
    b.close()
    # B227: no live flight prices
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/flights.*"), lambda r: r.fulfill(status=503, content_type="application/json", body='{"error":"not set up","setup":true}', headers={"Access-Control-Allow-Origin": "*"}))
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    t = "Hen do for Priya in Seville, 9 of us, late September, 3 nights, £600 each including flights from Bristol. Flamenco show."
    E(f"(() => {{ const t = {t!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.st.flights = null; __t.st.flStep = true; __t.go('flights'); }})()")
    page.wait_for_timeout(1500); E("__t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    main = page.locator('#view a[data-skyaway]')
    ok(main.count() == 1 and 'switched on yet' not in v, f"B227, B330.9: Skyscanner is a link beside the price, no 'switched on yet' ({v[v.find('BRISTOL') if 'BRISTOL' in v else 0:][:200]!r})")
    href = main.get_attribute('href') if main.count() else ''
    ok(bool(re.search(r'skyscanner\.net/transport/flights/\w+/\w+/\d{6}/\d{6}/\?adultsv2=1', href or '')) and not re.search(r'name|email|trip|user', href or '', re.I), f"B227: the link carries only the airports, dates and travellers ({href})")
    with page.context.expect_page() as np:
        main.click()
    np.value.close()
    ok(E("!!__t.st.skyAway"), "B227: leaving for Skyscanner is noted")
    E("__t.st.skyAway.at = Date.now() - 5000; window.dispatchEvent(new Event('focus'))"); page.wait_for_timeout(700)
    ok(E("__t.st.sheet") == 'skyBack' and 'What did you find on Skyscanner?' in page.inner_text('.sheet'), "B227: back in the app, it asks the price straight away")
    page.fill('#skyPrice', '142'); page.click('.sheet [data-act="skyUse"]'); page.wait_for_timeout(1500)
    ok(E("__t.st.flights") == 142, f"B227: the price goes into the plan ({E('__t.st.flights')})")
    E("window.dispatchEvent(new Event('focus'))"); page.wait_for_timeout(500)
    ok(E("__t.st.sheet") != 'skyBack', "B227: asked once")
    ok(not [e for e in errs if 'accounts.google' not in e], f"no page errors {errs[:3]}")
    b.close()
    # testing tool: a stage jump keeps the days things were moved to
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E("(() => { const t = 'Stag do for Dan in Newcastle, 14 of us, May, 2 nights, £350 each. Paintball and a curry.'; __t.st.notes = t; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); })()")
    for _ in range(80):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    E("__t.st.moved = Object.assign({}, __t.st.moved, {quad: 0}); __t.render()"); page.wait_for_timeout(200)
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(600)
    ok(E("(__t.st.moved || {}).quad") == 0, "testing tool: a stage jump keeps a moved thing on its day")
    b.close()

def build(page, brief):
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    return E("__t.DAYS().map((d, di) => __t.dayItems(di).map(([k, it]) => k + '=' + it.n))")
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # B229: a stag or hen who doesn't drink: no night out unless asked
    D = build(page, "Hen do for Priya in Bath, 9 of us, June, 2 nights, £300 each. Spa day and afternoon tea. Priya doesn't drink.")
    ok(not any(re.search(r'^(night|a\d_\d)=(Night out|Then a club)', x) for d in D for x in d), f"B229: Priya doesn't drink: no night out or club ({D})")
    D = build(page, "Hen do for Priya in Bath, 9 of us, June, 2 nights. Spa day and a night out. Priya doesn't drink.")
    ok(any('night out' in x.lower() for d in D for x in d), "B229: a night out she asked for stays")
    D = build(page, "Stag do for Dan in Newcastle, 14 of us, May, 2 nights, £350 each. Paintball and a curry. A few of the lads don't drink.")
    ok(any(x.startswith('night=') for d in D for x in d) and not E("__t.dryHon()"), "B229: 'a few of the lads don't drink' keeps the night out")
    # B228: a meal must-do takes a restaurant of its kind (Edinburgh's library has Hawksmoor and Dishoom)
    build(page, "Stag do for Jonno in Edinburgh, 6 of us, November, 2 nights, £400 each. Whisky tasting, axe throwing and a proper steak dinner.")
    ms = E("__t.allItems().filter(([k, it]) => it.meal).map(([k, it]) => it.s)")
    ok(ms and all('Hawksmoor' in x for x in ms), f"B228: the steak dinner is at the steakhouse ({ms})")
    # B231: late September picks a late weekend
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E("(() => { const t = 'Hen do in Seville, 9 of us, late September, 3 nights'; __t.st.d = __t.parse(t); })()")
    w = E("__t.WK()")
    ok(E("__t.st.d.part") == 'late' and w and int(re.match(r'(\d+)', w[0])[1]) >= 18, f"B231: late September: the first weekend offered is a late one ({w})")
    E("(() => { const t = 'Stag do in Bath, May, 2 nights'; __t.st.d = __t.parse(t); })()")
    w = E("__t.WK()")
    ok(E("__t.st.d.part") is None and int(re.match(r'(\d+)', w[0])[1]) <= 7, f"B231: no part named: the first weekend first ({w})")
    ok(not errs, f"no page errors {errs[:3]}")
    b.close()
print('ALL PASS' if not fails else f'{len(fails)} FAIL')
sys.exit(1 if fails else 0)
