"""22 Dec. B269 (Samuel, 10:31; stars from 20 reviews, pop-up 10:50): every item page's Book it list is one list across partners:
rows that name the thing first (only when the title leads with it, not one stop of several); within budget before over; highest
rating (counted from 20 reviews); dearer first on a tie; Viator first when all else is equal. Every row names its partner, the
commission line shows once under BOOK IT, "See more" rows at the bottom, and the plan prices the top row.
B270 (10:58): the map keeps its own stacking context, so sheets stay on top. B271 (10:58): with no stop placed, the map centres on
the place (looked up once), never the UK by default; on the trip it opens on today.
Made-up products only. Run from the repo root with the server on 8765."""
import sys, re, json
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
TQ = [{'code': 'T1', 'title': 'Made-up Quad Biking Safari Ticket', 'from': 48.5, 'rating': 4.6, 'reviews': 120, 'minutes': 120,
       'url': 'https://www.tiqets.com/en/testville-attractions-c1/tickets-for-made-up-quad-safari-p990901/?partner=hurrah.-192456', 'll': None, 'tags': []}]
VT = [{'code': '8801P1', 'title': 'Made-up Quad Safari Tour', 'from': 45, 'rating': 4.9, 'reviews': 14, 'minutes': 180, 'url': 'https://www.viator.com/en-GB/tours/x/d955-8801P1'},
      {'code': '8802P1', 'title': 'Made-up Quad Biking Sunset Ride', 'from': 40, 'rating': 4.5, 'reviews': 300, 'minutes': 180, 'url': 'https://www.viator.com/en-GB/tours/x/d955-8802P1'}]
def fake(src, prods):
    def f(route):
        if route.request.method == 'OPTIONS': return route.fulfill(status=200, headers=H, body="ok")
        q = json.loads(route.request.post_data or '{}').get('q', '').lower()
        L = prods if 'quad' in q or 'atv' in q else []
        route.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({'source': src, 'env': 'live', 'dest': {'id': '955', 'name': 'Mallorca', 'url': ''}, 'total': len(L), 'products': L, 'tried': []}))
    return f
geo = []
def fake_nom(route):
    geo.append(route.request.url)
    route.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps([{'lat': '39.6', 'lon': '2.9'}]))

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*functions/v1/viator.*"), fake('viator', VT))
    page.context.route(re.compile(r".*functions/v1/tiqets.*"), fake('tiqets', TQ))
    page.context.route(re.compile(r".*nominatim.openstreetmap.org/search.*"), fake_nom)
    page.context.route(re.compile(r".*cdnjs.cloudflare.com/ajax/libs/leaflet/.*"), lambda r: r.fulfill(status=404, body=''))
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("__t.st.pass = false; __t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()")
    # B269: names the thing
    pw = ['castle']
    ok(E("__t.ptLead('Testville Castle: Entry Ticket', ['castle'])") is True, "'Testville Castle: Entry Ticket' names the thing")
    ok(E("__t.ptLead('Testville Old Town, Old Bridge & Testville Castle: Walking Tour', ['castle'])") is False, "one stop of several doesn't")
    ok(E("__t.ptLead('Testville: City Bus Tour + Testville Castle Visit', ['castle'])") is False, "a bus tour 'plus the castle' doesn't")
    ok(E("__t.ptLead('Benidorm: Aqualandia Water Park Entry Ticket', ['aqualandia'])") is True, "'Town: Place Entry Ticket' does")
    ok(E("__t.ptLead('Testville Castle Tour with Entry Ticket', ['castle'])") is True, "'with …' after the name still does")
    # ranking (made-up rows)
    r = E("""__t.ptRank('quad', {p: 50}, [
      {title:'A', g:1, from:40, rating:4.9, reviews:5, pid:'viator'}, {title:'B', g:1, from:45, rating:4.5, reviews:300, pid:'tiqets'},
      {title:'C', g:2, from:30, rating:4.0, reviews:50, pid:'tiqets'}, {title:'D', g:1, from:90, rating:5, reviews:900, pid:'viator'},
      {title:'E', g:1, from:45, rating:4.5, reviews:200, pid:'viator'}, {title:'F', g:1, from:44, rating:4.5, reviews:40, pid:'viator'}]).map(x => x.title).join('')""")
    ok(r == 'CEBFAD', f"names the thing first, within budget before over, stars from 20 reviews, dearer first on a tie, Viator first when equal ({r})")
    for _ in range(60):
        if E("(() => { const it = __t.item('quad'); const c = __t.VTC[__t.vtKey('quad', it)]; return !!(c && c.done); })()"): break
        page.wait_for_timeout(250)
    page.wait_for_timeout(300)
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=800)
    t = page.inner_text('.sheet')
    heads = E("[...document.querySelectorAll('.sheet [data-com1] .t, .sheet [data-com1] b')].map(x => x.textContent.trim()).filter(x => /^(Book on|See it on|See more on)/.test(x))")
    ok(heads[:3] == ['See it on Tiqets', 'See it on Viator', 'See it on Viator'], f"one list across partners, each row naming its partner, Tiqets (4.6, 120 reviews) above Viator (4.5; 4.9 from 14 reviews ranks like none) ({heads})")
    ok(heads[-2:] == ['See more on Viator', 'See more on Tiqets'], f"See more on Viator and on Tiqets at the bottom ({heads})")
    sub = E("[...document.querySelectorAll('.sheet [data-com1] .s')].map(x => x.textContent)")
    ok(any('Made-up Quad Biking Safari Ticket' in x for x in sub[:1]), f"the top row is the Tiqets ticket ({sub[:2]})")
    nc = E("document.querySelectorAll('.sheet .comline').length")
    ok(nc == 1 and E("(() => { const c = document.querySelector('.sheet .comline'); const k = [...document.querySelectorAll('.sheet p.k')].find(x => /look for more/i.test(x.textContent)); return !!(c && k && c.closest('.card') === k.nextElementSibling); })()"), f"the commission line once, directly under the heading (no dates yet, so all of it is under Look for more: B353) ({nc} lines)")
    more = E("[...document.querySelectorAll('.sheet [data-com1] a')].filter(a => /See more on Tiqets/.test(a.textContent)).map(a => a.getAttribute('href'))")
    ok(more and more[0] == 'https://www.tiqets.com/en/testville-attractions-c1/?partner=hurrah.-192456', f"See more on Tiqets opens the town's Tiqets page with only our partner ID ({more})")
    A = E("(() => { const it = __t.item('quad'); const L = __t.ptAll(__t.VTC[__t.vtKey('quad', it)], 'quad', it); const P = __t.ptPick('quad', it, L); return JSON.stringify([P && P.title, P && P.pn]); })()")
    ok(A == '["Made-up Quad Biking Safari Ticket","Tiqets"]', f"the plan's pick (which prices it) is the top row, from the one list ({A})")
    ok('£49' in E("document.querySelector('.sheet').innerText") or '£48' in E("document.querySelector('.sheet').innerText"), "and the page shows its price")
    ok(not errs, f"no page errors {errs[:2]}")
    # B270: the map's stacking context
    E("__t.st.sheet = null; __t.ACT.timeTo(6)"); page.wait_for_timeout(400); E("__t.ACT.wmOpen()"); page.wait_for_timeout(600)
    iso = E("getComputedStyle(document.getElementById('wmap')).isolation")
    ok(iso == 'isolate', f"B270: the map box keeps its own stacking context ({iso})")
    # B271: today, and the centre
    ok(E("__t.st.wmDay") == E("__t.todayDi()") and E("__t.todayDi()") == 1, f"B271: on the trip the map opens on today (day {E('__t.st.wmDay')})")
    E("__t.st.d.where = 'Testville'; __t.st.found = {}; __t.st.mapC = null; __t.st.d.country = 'Spain'; __t.st.d.whereFound = null; __t.WMAP = null; __t.render()"); page.wait_for_timeout(800)
    ok(any('Testville' in u for u in geo) and E("JSON.stringify(__t.mapTownLL())") == '[39.6,2.9]', f"B271: a place with no stored centre is looked up once and kept ({geo[-1:]})")
    ok(E("JSON.stringify(__t.wmapData().town)") == '[39.6,2.9]', "and the map centres on it")
    n0 = len(geo); E("__t.render()"); page.wait_for_timeout(300)
    ok(len(geo) == n0, "not looked up again")
    b.close()

# Samuel, 22 Dec 11:25: (2) with the live AI's reading, a strip club covers the plain night out; (4)/(5) "See any stage" keeps the plan's
# search results, so the weekend map keeps its stops and the sample sharers show.
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    L = E("__t.nightMerge(['Guided walking tour', 'Go karting', 'Strip club', 'Night out'])")
    ok(L == ['Guided walking tour', 'Go karting', 'Strip club'], f"a strip club covers a plain night out, as the AI reads it ({L})")
    ok(E("__t.nightMerge(['Go karting', 'Night out'])") == ['Go karting', 'Night out'], "a night out on its own stays")
    E("__t.st.found = {x: [{n: 'Made-up Karting Arena', ll: [50.06, 19.94]}]}; __t.st.seeded = true; __t.st.notes = 'Stag do in Krakow, 8 of us'; __t.ACT.timeTo(6)"); page.wait_for_timeout(300)
    ok(E("JSON.stringify(__t.st.found)") == '{"x":[{"n":"Made-up Karting Arena","ll":[50.06,19.94]}]}', "See any stage keeps the plan's search results (positions)")
    b.close()

# Samuel, 22 Dec 12:03 (dates agreed test): Lock leads with the warning; one "How it's worked out" with the total, then the deposit; the name box fills its row
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    E("__t.st.shared = true; __t.st.joined = 3")  # someone else has said yes: with only you paying there's no deposit to explain (29 Dec re-test, 11)
    E("__t.st.signed = true; __t.st.started = true; __t.st.date = __t.WK()[1]; __t.st.datesAgreed = true; __t.st.datesFixed = true; __t.go('lock'); __t.render()"); page.wait_for_timeout(300)
    order = E("(() => { const v = document.getElementById('view'); const n = v.querySelector('.note'); const c = [...v.querySelectorAll('.card, .tile')].find(x => /going/.test(x.textContent)); return n && c ? !!(n.compareDocumentPosition(c) & Node.DOCUMENT_POSITION_FOLLOWING) : null; })()")
    ok(order is True, f"the 'most haven't answered' warning comes before the sums ({order})")
    ok(page.locator('#view [data-sheet="lockHow"]').count() == 1 and page.locator('#view [data-sheet="depWhy"]').count() == 0, "one How it's worked out on Lock")
    page.click('#view [data-sheet="lockHow"]'); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    tu = t.upper()  # running sums (22 Dec): what each pays, then each person's part of what each booking needs (the deposit)
    ok('SHARE' in tu and 'DEPOSIT' in tu and tu.find('SHARE') < tu.find('DEPOSIT') and page.locator('.sheet [data-close]').count() == 1, "it explains the total, then the deposit, with one Close")
    E("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    E("__t.tabTo('group')"); page.wait_for_timeout(200)  # night run 26 Dec (L3): the names are on the Group tab
    if page.locator('#view [data-act="whoOpen"]').count(): page.click('#view [data-act="whoOpen"]'); page.wait_for_timeout(200)  # 27 Dec: one row until tapped
    w = E("(() => { const i = document.getElementById('whoName'); return i ? i.getBoundingClientRect().width : 0; })()")
    ok(w > 120, f"the Who's coming name box fills its row ({w:.0f} px)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()

# B255 (22 Dec, Samuel 12:57: build tonight): with no surprises the group's invite carries the stag's own code, for the join page's "Are you Tom?"
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(2)"); page.wait_for_timeout(300)
    r = E("(() => { __t.st.honMode = 'none'; __t.st.honCode = 'hon987hon654'; const a = __t.invitePublic(); const h = __t.invitePublic('hon'); __t.st.honMode = 'some'; const c = __t.invitePublic(); return [a.oneLink, a.honCode, h.honCode || null, c.oneLink, c.honCode]; })()")
    ok(r == [True, 'hon987hon654', None, False, None], f"one link: the group's invite has the stag's code; never his own invite, and not with surprises ({r})")
    b.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
