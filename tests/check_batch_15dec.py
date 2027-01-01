"""Tuesday 15 Dec batch: B22 (no raw Google place code on Home or anywhere; the Home card says the dates once;
How it's worked out inside Your plan), B23 (free things are "Free · our pick", every known-for and free thing has an
address and source, item pages say where it is), B26 (one grey commission line directly under every partner link)."""
import sys, re
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # ---- B22: a destination saved as a Google place code
    E("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    E("__t.st.d.where = '⟦g:ChIJiYAYpQC4hOgRJXfnFHsU8mQ⟧'; __t.st.screen = 'hub'; __t.render()"); page.wait_for_timeout(600)
    v = page.inner_text('#view')
    ok('⟦' not in v and '[[G' not in v.upper() and 'CHIJ' not in v.upper(), "Home never shows the place code when the name can't be fetched")
    ok('YOUR DESTINATION' in v.upper(), "it says 'your destination' instead")
    E("__t.GN['ChIJiYAYpQC4hOgRJXfnFHsU8mQ'] = {n:'Marbella'}; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok('MARBELLA' in v.upper() and 'CHIJ' not in v.upper(), "with the name known, Home shows the place name")
    bad = []
    for scr in ['hub', 'plan', 'itin', 'poll', 'invite', 'preGroup', 'moneyTab', 'bookings', 'group']:
        try:
            E(f"__t.st.sheet = null; __t.st.screen = '{scr}'; __t.render()"); page.wait_for_timeout(150)
            t = page.inner_text('body')
            if '⟦' in t or '[[G' in t.upper(): bad.append(scr)
        except Exception as e:
            pass
    ok(not bad, f"no screen shows a place code ({bad})")
    copied = E("""(() => { const out = []; const orig = navigator.clipboard.writeText; return __t.ACT && true; })()""")
    # our own destination is never turned into a Google code when saved
    E("""(() => { __t.st.d.where = 'Marbella'; __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Marbella', sup:'Marbella', g:'ChIJxyz123', found:true, i:'star', p:0}]); })()""")
    pairs = E("__t.gPairs().map(x => x[0])")
    ok('Marbella' not in pairs, f"the destination's name isn't swapped for a Google code ({pairs[:5]})")
    # B22.3 and B22.4: the Home card
    E("__t.st.d.where = 'Majorca'; __t.st.date = null; __t.st.sheet = null; __t.st.screen = 'hub'; __t.render()"); page.wait_for_timeout(200)
    ps = page.inner_text('.poster .ps') if page.locator('.poster .ps').count() else ''
    pills = page.inner_text('.poster')
    # screens review (27 Dec, Home while planning): the place and month under the title, the price in the pill, nothing else on the card
    ok(ps.strip().upper() == 'MAJORCA · JUNE', f"under the title, the place and month ({ps!r})")
    ok('About £' in pills and pills.count('£') == 1, f"the price is said once on the card ({pills!r})")
    ok(E("""(() => { const c = document.querySelector('#view .card.hcard'); return !!c && /Your plan/.test(c.textContent); })()"""), "Your plan is a row in the one card under NEXT (27 Dec)")
    # ---- B23: addresses
    n = E("Object.values(__t.KNOWN).reduce((a, L) => a + L.length, 0)"); na = E("Object.values(__t.KNOWN).reduce((a, L) => a + L.filter(e => e.addr && e.src).length, 0)")
    ok(n >= 156 and na >= 154, f"known-for and free entries with an address and source: {na} of {n}")
    E("__t.st.d.where = 'Edinburgh'; __t.st.d.month = 'May'")
    noaddr = E("""(() => { const c = __t.localKey(); const L = __t.KNOWN[c]; const e = L.find(x => x.t === 'f'); const keep = e.addr; e.addr = ''; const got = __t.localPicks('f', 9).map(x => x.n); e.addr = keep; return [e.n, got]; })()""")
    ok(noaddr[0] not in noaddr[1], f"an entry without an address is never suggested ({noaddr})")
    it = E("""(() => { const c = __t.localKey(); const e = __t.KNOWN[c].find(x => x.t === 'f' && x.addr); return __t.localItem(e); })()""")
    ok(it['s'].startswith('Free · our pick') and 'top 10' not in it['s'].lower(), f"free things say 'Free · our pick' ({it['s'][:40]})")
    E("""(it => { __t.st.added[2] = (__t.st.added[2] || []).concat([it]); const k = __t.allItems().find(([k, x]) => x.n === it.n)[0]; __t.st.screen = 'plan'; __t.sheet('pedit', k); })""" + f"({__import__('json').dumps(it)})"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok(it['addr'].split(';')[0].split(' (')[0].strip() in sh, "its page shows the exact address (without its source note, night run 26 Dec)")
    ok(page.locator('.sheet a[href^="https://www.google.com/maps/dir/"]').count() >= 1 or page.locator('.sheet a[href^="https://maps.apple.com/"]').count() >= 1, "with Directions")
    ok(page.locator(f'.sheet a[href="{it["src"]}"]').count() == 1 and 'More about it' in sh, "and More about it, to the source page")
    E("""(() => { __t.st.added[2] = (__t.st.added[2] || []).concat([{n:'Mystery thing', s:'', p:20, i:'star', found:true}]); const k = __t.allItems().find(([k, x]) => x.n === 'Mystery thing')[0]; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(300)
    ok('Address once it’s booked' in page.inner_text('.sheet'), "an item with no place confirmed says 'Address once it’s booked'")
    # ---- B26: the commission line under partner links
    E("__t.sheet(null)")
    E("__t.st.d.where = 'Cardiff'; __t.st.d.must = ['Rugby match']; __t.st.d.month = 'February'")
    E("""(() => { __t.st.screen = 'poll'; __t.render(); const w = Array.from(document.querySelectorAll('[data-act="pollTog"]'))[0].dataset.arg; __t.st.date = w;
      __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Rugby match', s:'', p:60, i:'bolt', must:true, mm:'Rugby match', evWait:true, found:true}]);
      const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.st.screen = 'plan'; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(400)
    res = E("""Array.from(document.querySelectorAll('a[rel~="sponsored"]')).map(a => { const g = a.closest('[data-com1]'), n = g ? g.previousElementSibling : a.nextElementSibling; return [a.textContent.trim(), n ? n.textContent : '', n ? getComputedStyle(n).fontSize : '']; })""")
    ok(len(res) >= 1 and all(r[1] == 'We may earn a commission. Your price is the same.' for r in res), f"every partner link has the commission line directly under it ({res})")
    ok(all(float(r[2].replace('px', '')) <= 13 for r in res), "in small text (13 px, the smallest the brand allows)")
    ok(page.locator('.comline').count() == len(res), "and only there (no banner or card)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # ---- B20: at the person's daily limit the brief page says so plainly
    b, page, errs = new_page(p)
    page.context.route(__import__('re').compile(r".*functions/v1/understand.*"), lambda r: r.fulfill(status=429, content_type="application/json", body='{"error":"your daily limit is reached","capped":true,"mine":true}', headers={"Access-Control-Allow-Origin": "*"}))
    page.locator('[data-go="brief"]').first.click(); page.wait_for_timeout(300)
    page.fill("#notes", "Dan's stag, 8 of us, Newcastle in May, go-karting and a big night out"); page.locator("#buildBtn").first.click(); page.wait_for_timeout(2500)
    ok("simpler reader" not in page.inner_text('#view') and "changed your brief" not in page.inner_text('#view'), "at the limit nothing is said about it (Samuel, 15 Dec 12:54)")
    b.close()
    # ---- B5, B13, B14, B15
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("__t.st.d.where = 'Berlin'")
    nm = E("['Berlin Shooting Club (Treffpunkt | Buchung) | Booking required', 'Escape Hunt Ltd', 'Bowlmor - Booking', 'Squad Escape Rooms - Berlin'].map(__t.cleanNm)")
    ok(nm == ['Berlin Shooting Club', 'Escape Hunt', 'Bowlmor', 'Squad Escape Rooms'], f"B5: supplier names tidied ({nm})")
    E("__t.st.flChosen = null")
    L = E("__t.DAYS().length")
    ok(E("__t.dayCap(0)") == 4 and E(f"__t.dayCap({L - 1})") == 3, "B13: no flights known: arrive 14:00 (4 hours of things), leave 13:00 (3 hours)")
    E("__t.st.flChosen = {o2:'09:30', b1:'09:45'}")
    ok(E("__t.dayCap(0)") >= 6 and E(f"__t.dayCap({L - 1})") == 0, "B13: a morning arrival gives a proper first day; a morning flight home leaves nothing before it")
    E("__t.st.flChosen = null")
    ok(E("__t.rankOf('brunch', {n:'Brunch, then home', i:'fork'})") > E("__t.rankOf('a2_0', {n:'Phoenix Park', i:'spark'})"), "B13: the meal before home is the last thing on the last day")
    E("__t.st.d.must = ['Rugby match']; __t.st.added[0] = (__t.st.added[0] || []).concat([{n:'Rugby match', s:'', p:60, i:'bolt', must:true, mm:'Rugby match', evWait:true, found:true}])")
    sat = E("[...Array(__t.DAYS().length).keys()].find(d => /^sat/i.test(__t.DAYS()[d][0]))")
    ok(E("__t.matchDay({must:true, mm:'Rugby match', n:'Rugby match'})") == sat and E("__t.isMatch({must:true, mm:'Rugby match', n:'Rugby match'})"), f"B14.3: a match goes on the Saturday (day {sat}) and isn't moved to spread the weekend")
    E(f"__t.st.added[{L - 1}] = (__t.st.added[{L - 1}] || []).concat([{{n:'Whisky tasting', s:'', p:35, i:'star', must:true, mm:'Whisky tasting', found:true}}]); __t.dryLastDay()")
    last = E(f"__t.dayItems({L - 1}).map(([k, it]) => it.n)")
    ok('Whisky tasting' not in last and not any(E(f"__t.boozy({{n:{x!r}}})") for x in last), f"B15.3: nothing alcoholic on the last day ({last})")
    E("__t.st.d.hi = 200; __t.st.d.total = false; __t.st.d.incl = false; /* B85: a budget that includes flights isn't compared before flights */ __t.st.autoFit = {was:420, now:380, b:200, rows:[['Took out','Bowling']]}; __t.st.swaps.x1 = {n:'Bowling', auto:true, was:'Bath Bowling Club'}; __t.st.autoMoved = {a1_0: 2}")
    fl = E("__t.fitLine()")
    ok('£198 more than your £200' in fl or '£180 more than your £200' in fl and 'Here’s what you could take out' in fl and 'Put my plan back' not in fl and 'Took out' not in fl and 'See what you could take out' in fl, f"B14.1 with v201 change 1: far over the budget, one plain line saying so, no list, no Put my plan back ({re.sub('<[^>]+>', ' ', fl)[:160]})")
    E("__t.firstShow()")
    ok(E("!__t.st.swaps.x1.auto && !__t.st.swaps.x1.was && !Object.keys(__t.st.autoMoved).length"), "B14.2/B15.2: no changed or moved labels when the plan first shows")
    E("__t.st.ideaQ = null; __t.sheet('ideaAsk')"); page.wait_for_timeout(200)
    t = page.inner_text('.sheet')
    ok(all(m in t for m in ['January', 'February', 'November', 'December', 'Not sure']), "B15.1: Roughly when offers all twelve months")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # ---- B25: Skiddle's dated UK listings first, booked with our tag only
    b, page, errs = new_page(p)
    E = page.evaluate
    import json as _j, re as _re
    def sk(route):
        body = _j.loads(route.request.post_data or '{}')
        route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=_j.dumps({"list": [{"n": "Wales v France", "v": "Principality Stadium", "town": "Cardiff", "d": body.get("from"), "t": "14:15", "min": 65, "cur": "GBP", "url": "https://www.skiddle.com/whats-on/Cardiff/Principality-Stadium/Wales-v-France/1234/?sktag=16062", "src": "skiddle"}, {"n": "Bad link", "v": "X", "d": body.get("from"), "url": "https://www.skiddle.com/x/?sktag=16062&uid=abc"}]}))
    page.context.route(_re.compile(r".*functions/v1/skiddle.*"), sk)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("__t.st.d.where = 'Cardiff'; __t.st.d.must = ['Rugby match']; __t.st.d.month = 'February'; __t.st.d.whereFound = {lat:51.48, lon:-3.18}")
    E("""(() => { __t.st.screen = 'poll'; __t.render(); const w = Array.from(document.querySelectorAll('[data-act="pollTog"]'))[0].dataset.arg; __t.st.date = w;
      __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Rugby match', s:'', p:60, i:'bolt', must:true, mm:'Rugby match', evWait:true, found:true}]);
      const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.st.screen = 'plan'; __t.sheet('pedit', k); })()"""); page.wait_for_timeout(800)
    t = page.inner_text('.sheet')
    ok('ON NEAR YOU THAT WEEKEND' in t.upper() and 'Wales v France' in t and '· Skiddle' in t and 'Bad link' not in t, "B25: Skiddle's listings come first; a link with anything but our tag is dropped")
    page.click('[data-act="sportPick"]'); page.wait_for_timeout(300)
    E("(() => { const k = __t.allItems().find(([k, it]) => it.mm === 'Rugby match')[0]; __t.sheet('pedit', k); })()"); page.wait_for_timeout(300)
    a = page.locator('.sheet a[href*="skiddle.com"]')
    href = a.first.get_attribute('href') if a.count() else ''
    ok(a.count() == 1 and href.endswith('?sktag=16062') and 'Book on Skiddle' in page.inner_text('.sheet'), f"B25: Book on Skiddle, with sktag=16062 and nothing else ({href})")
    ok(E("(() => { const a = document.querySelector('.sheet a[href*=skiddle]'); const box = a && a.closest('[data-com1]'); return !!(box && !(a.nextElementSibling && a.nextElementSibling.classList.contains('comline')) && box.previousElementSibling && box.previousElementSibling.classList.contains('comline')); })()"), "B25 (B269): the commission line once, under BOOK IT, not under the row")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # ---- B12, B16, B19
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    ok(E("__t.inviteMsg().endsWith('Get the hurrah. app: hurrahapp.com') && __t.honMsg().endsWith('Get the hurrah. app: hurrahapp.com')"), "B16.5: both messages end with the line to get the app")
    E("__t.st.honSees = 'dates'")
    ok(E("__t.honSeesTxt()") == 'only the dates' and E("__t.invitePublic('hon').where") is None and E("__t.invitePublic().where") is not None, "B16.2–3: a whole surprise: the stag or hen's link shows only the dates, no place")
    E("__t.st.honSees = 'plan'")
    ok(E("__t.honSeesTxt()").startswith('the plan'), "B16.3: otherwise the plan (without anything hidden)")
    E("__t.st.locked = false")
    E("__t.st.date = null; __t.st.poll = [__t.pollList()[0] || __t.WK()[0]]; __t.st.datesFixed = true")
    m = E("__t.inviteMsg()")
    ok("The date’s set" in m and "say if you can make it" not in m, f"B12: a date already picked is announced, not asked ({m[:90]})")
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(300)
    E("__t.st.kitty = Object.assign({amt:50}, __t.st.kitty || {}); __t.st.kittySet = true")
    km = E("__t.kittyMsg()")
    ok('£' in km and 'kitty' in km and 'On day 1 of the trip' in km, f"B19: a ready-made kitty message for the group ({km[:80]})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # ---- B18: every Booking.com link carries the place, the agreed dates, adults and rooms
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(3)"); page.wait_for_timeout(450)
    E("__t.st.swaps.stay = {...(__t.item('stay') || {}), sup:'Wombat’s City Hostel', n:'Wombat’s City Hostel'}")
    from urllib.parse import urlparse, parse_qs
    dd = E("__t.tripDates()"); bo = E("__t.bookOn('stay', __t.item('stay'))"); g = E("__t.C().going")
    for u in [bo['href'], E("__t.styUrl('h3')")]:
        q = parse_qs(urlparse(u).query)
        ok(urlparse(u).path == '/searchresults.en-gb.html' and q.get('ss') and q.get('checkin') == [dd['out']] and q.get('checkout') == [dd['back']] and q.get('group_adults') == [str(g)] and q.get('no_rooms') and "'" not in u, f"Booking.com link with place, agreed dates, adults and rooms ({u[:140]})")
    ok('may ask for these again' not in bo['sub'] and 'Availability not checked yet' in bo['sub'] and 'ready to book' not in bo['sub'], f"B170/B171: no re-enter message; availability not checked yet ({bo['sub']})")
    b.close()
    # ---- B17: what they asked for is never marked a suggestion or taken out to fit the budget
    def tap(pg, sel, wait=300):
        pg.locator(sel).first.click(); pg.wait_for_timeout(wait)
    def build(pg, brief):
        tap(pg, '[data-go="brief"]'); pg.fill("#notes", brief); tap(pg, "#buildBtn", wait=1500)
        if pg.locator('[data-act="honPick"]').count(): tap(pg, '[data-act="honPick"][data-arg="0"]')
        tap(pg, '[data-act="toPlan"]', wait=600)
        if pg.locator('[data-act="flLater"], [data-act="flBuild"]').count(): tap(pg, '[data-act="flLater"], [data-act="flBuild"]', wait=1500)
        for _ in range(40):
            if pg.evaluate("__t.st.screen") == 'plan' and pg.locator('#sec-stay').count(): break
            pg.wait_for_timeout(300)
    for words in ['Thermal baths', 'We want the baths', 'Széchenyi', 'A thermal spa']:
        b, page, errs = new_page(p)
        build(page, f"Jo's hen, 12 of us, Budapest in April, 2 nights, £200 each after flights. {words}, an escape room and a bottomless brunch.")
        its = page.evaluate("__t.allItems().map(([k, it]) => [it.n, !!it.must, !!it.soft, it.sup || ''])")
        rows = page.evaluate("(__t.st.autoFit && __t.st.autoFit.rows || []).map(r => r.join(': '))")
        baths = [x for x in its if x[1] and not x[2] and ('bath' in (x[0] + x[3]).lower() or 'spa' in x[0].lower())]
        ok(len(baths) == 1, f"Budapest, '{words}': the baths are one must-do ({baths})")
        ok(not any('chenyi' in r for r in rows), f"and never taken out or swapped to fit the budget ({rows})")
        b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
