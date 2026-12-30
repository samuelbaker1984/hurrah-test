"""B323 (Samuel, 30 Dec, 08:41): the 20 faults from the testing chat's run on v215, numbered as in "claude/Claude's tests of v215 (30 Dec).md". Made-up products (Testville, and
made-up ones in real towns)."""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import new_page, sync_playwright, tap, screen
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m, flush=True)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
J = lambda t: ' | '.join(l.strip() for l in t.split('\n') if l.strip())
def part(n): return len(sys.argv) < 2 or n in sys.argv[1:]
# code, title, £ each, minutes, weekdays it runs (0 = Monday)
A = [("8301P1", "Cardiff Go-Karting Grand Prix", 44, 90, [1]), ("8311P1", "Cardiff Indoor Karting Race Night", 30, 90, [5]), ("8302P1", "Cardiff Axe Throwing Session", 25, 90, [4, 5]), ("8303P1", "Cardiff Brewery Tour with Tastings", 28, 120, [5]), ("8304P1", "Cardiff Bay Boat Trip", 20, 60, [0, 1, 2, 3, 4, 5, 6]), ("8306P1", "Cardiff Escape Room Challenge", 24, 60, [6])]
def via(PR, asked):
    def h(route):
        b = json.loads(route.request.post_data or "{}"); asked.append(b)
        if "info" in b:
            inf = {}
            for c, t, f, m, wd in PR:
                if c not in b['info']: continue
                on = [d for d in b['days'] if datetime.date.fromisoformat(d).weekday() in wd] if b.get('days') else None
                inf[c] = {"type": "PER_PERSON", "max": 20, "cur": "GBP", "from": f, "sched": True, "opts": [{"t": "P", "d": [[1, None, f]], "open": 9, "last": None, **({"on": on} if on is not None else {})}]}
            r = {"source": "viator", "info": inf}
        elif "q" not in b: r = {"meet": {}}
        else: r = {"source": "viator", "dest": {"id": "1", "name": "Cardiff", "km": 1}, "products": [{"code": c, "title": t, "from": f, "rating": 4.8, "reviews": 200, "minutes": m, "km": 1, "url": f"https://www.viator.com/en-GB/tours/Cardiff/x/d1-{c}"} for c, t, f, m, _ in PR]}
        route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
    return h
def build(p, brief, agreed=None, PR=A, travel='Train', w=360, places=None):
    b, page, errs = new_page(p, w=w, h=800); asked = []; page.context.route(re.compile(r".*functions/v1/viator.*"), via(PR, asked)); page.context.route(re.compile(r".*functions/v1/tiqets.*"), lambda r: r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"source":"tiqets","products":[]}'))
    if places: page.context.route(re.compile(r".*functions/v1/places.*"), lambda r: r.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": next((v for k, v in places.items() if k in str(json.loads(r.request.post_data or "{}").get('q', '')).lower()), [])})))
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300); tap(page, '#buildBtn', wait=900)
    for _ in range(60):
        if screen(page) == 'playback': break
        page.wait_for_timeout(250)
    for sel in ('[data-act="whereOk"]', '[data-act="budNone"]'):
        if page.locator(sel).count(): page.locator(sel).first.click(); page.wait_for_timeout(250)
    if agreed:
        page.locator('[data-agreed] button', has_text='Add them').click(); page.wait_for_timeout(250)
        for k, v in agreed.items(): page.fill('#' + k, v)
        page.click('.sheet >> text=Use these dates'); page.wait_for_timeout(300)
    elif page.locator('[data-agreed] button', has_text='Not yet').count(): page.locator('[data-agreed] button', has_text='Not yet').first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(600)
    if page.locator('.sheet [data-act="travelPick"]').count(): page.locator('.sheet [data-act="travelPick"]', has_text=travel).first.click(); page.wait_for_timeout(600)
    if screen(page) == 'flights': page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click()
    for _ in range(100):
        if screen(page) == 'plan': break
        page.wait_for_timeout(400)
    page.wait_for_timeout(2500); return b, page, errs, asked
ITEMS = "__t.DAYS().map((d, i) => __t.dayItems(i).map(([k, x]) => ({k, d: i, n: x.n0 || x.n, t: x.aff ? x.aff.title : '', p: x.p, s: x.s || '', must: !!x.must, partner: !!x.partner, runs: x.runs || ''}))).flat()"
with sync_playwright() as p:
    if part('unit'):
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate; E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
        # 1
        r = E("[__t.gpEach({o: [['P', [[1, 4, 255], [5, 8, 510]]]], m: 15}, 14), __t.gpEach({o: [['P', [[1, 4, 60], [5, 8, 50]]]], m: 8}, 14), __t.gpEach({o: [['U', [[1, 4, 139]]]], m: null}, 14)]"); ok(r[0] is None and r[1] and r[1]['each'] == 50 and r[2] and round(r[2]['each'], 2) == 39.71, f"1: a price for up to 8 isn't a price for 14; two bookings of 7 and four vehicles still are ({r})")
        r = E("(() => { const s = __t.st; const n0 = s.d.n; s.d.n = 14; const o = [__t.vtNo({title: 'x', url: 'https://www.viator.com/x', gp: {o: [['P', [[1, 4, 255], [5, 8, 510]]]], m: 15}}), __t.vtDear({from: 510, from0: 38.28}), __t.vtDear({from: 59, from0: 18.51}), __t.vtDear({from: 12, from0: 3})]; s.d.n = n0; return o; })()"); ok(r == ['size', True, False, False], f"1: left out, and nothing at more than about three times the partner's own from price ({r})")
        # 2
        for a, c, same in (("Testville Pub Crawl with Shots", "Testville Ghost Tour", False), ("Testville Pub Crawl", "Testville Whisky Tasting", False), ("Testville Pub Crawl", "Gin Tasting in Testville", False), ("Tapas Walking Tour", "Paella Cooking Class", False), ("Cocktail Masterclass", "Paella Cooking Class", False), ("Cocktail Making Class", "Mountain Pub Tour with Craft Beer", False), ("Testville Old Town Walking Tour", "Historic Testville Walking Tour", True), ("Testville Pub Crawl", "Testville Bar Crawl Night", True), ("Sunset Boat Trip", "Dolphin Cruise", True), ("Whisky Tasting", "Testville Distillery Tour", True)):
            r = E("([a, c]) => __t.sameAct(a, c)", [a.replace('Testville ', '').replace(' in Testville', ''), c.replace('Testville ', '').replace(' in Testville', '')]); ok(bool(r) == same, f"2: {a} / {c}: {'the same' if same else 'not the same'}")
        r = E("""() => { const s = __t.st; const sw = s.swaps, ad = s.added; const g = {n: 'Ghost tour', mm: 'Ghost tour', must: true, i: 'star', p: 20, h: 2}; const P = {title: 'Testville Ghost Walking Tour', url: 'https://www.viator.com/a/d1-71P1', from: 18, rating: 4.8, reviews: 400, g: 1, tags: []};
          s.swaps = {...sw, quad: {n: 'Historic Testville Walking Tour', partner: true, i: 'bolt', p: 15, aff: {url: 'https://www.viator.com/b/d1-72P1', title: 'Historic Testville Walking Tour'}}, aft: g}; const o = [__t.ptPick('aft', g, [P])]; s.swaps.quad = {...s.swaps.quad, aff: {url: P.url, title: P.title}}; o.push(__t.ptPick('aft', g, [P])); s.swaps = sw; s.added = ad; return o.map(x => x && x.title); }"""); ok(r == ['Testville Ghost Walking Tour'] * 2, f"2: a must-do picks first, whatever our own picks are ({r})")
        # 4, 9
        L = [dict(title='Testville Castle: Private Guided Tour', from_=83, rating=5, reviews=2), dict(title='Testville Castle: Guided Introduction', from_=8, rating=0, reviews=0), dict(title='Testville Castle: Guided Tour', from_=33, rating=4.7, reviews=96), dict(title='Testville Castle: Entry Ticket', from_=25, rating=4.2, reviews=1699), dict(title='Testville Castle and Old Town Tour', from_=22, rating=4.8, reviews=515)]
        L = [{**{k.rstrip('_'): v for k, v in x.items()}, 'g': 2 if ':' in x['title'] else 1, 'url': f'https://www.viator.com/x/d1-{90 + i}P1'} for i, x in enumerate(L)]
        r = E("""L => { const it = w => ({n: 'Testville Castle', mm: 'Testville Castle', must: true, weak: w, i: 'star', p: 15, h: 2}); const pk = (w, X) => { const v = __t.ptPick('zz', it(w), __t.ptRank('zz', it(w), X)); return v && v.title; }; return [pk(true, L), pk(false, L), pk(true, L.filter(p => !/Entry/.test(p.title))), __t.ptRank('zz', it(false), L)[0].title]; }""", L); ok(r[0] == r[1] == 'Testville Castle: Entry Ticket' and 'Private' not in r[2] and 'Introduction' not in r[2] and r[3] == 'Testville Castle: Entry Ticket', f"4: a castle must-do gets its own ticket, or something well reviewed near the estimate, never the £83 private tour ({r})")
        for w, t, y in (("Sagrada Família", "Luggage Storage near Sagrada Família", False), ("Sagrada Família", "Sagrada Familia: Fast Track Ticket", True), ("Testville Beach", "Train & Tram Transfer to Testville Beach", False)):
            r = E("([w, t]) => __t.ptGrade('zz', {n: 'Sightseeing: ' + w, sup: w, found: true, i: 'star', p: 20, h: 2}, t, {title: t})", [w, t]); ok((r > 0) == y, f"9: {t}: {'listed' if y else 'never listed'} ({r})")
        # 5
        r = E("['https://www.viator.com/en-GB/tours/Dublin/Guinness/d503-2776GUINNESS?pid=1', 'https://www.viator.com/tours/x/y/d50-5048DUBLIT1', 'https://www.viator.com/x/d1-123P4?a=1', 'https://www.tiqets.com/en/p1092133/'].map(url => __t.vCodeOf({url})).concat(__t.vCodeOf({code: '1092133', url: 'https://www.tiqets.com/en/p1092133/'}))"); ok(r == ['2776GUINNESS', '5048DUBLIT1', '123P4', '', ''], f"5: every Viator code is checked ({r})")
        # 6, 7
        r = E("""() => { const s = __t.st, n0 = s.d.n; s.d.n = 14; const u = (title, desc) => !!__t.ptUnsure({title, desc: desc || '', url: 'https://www.tiqets.com/en/p1/'}); const o = [u('Testville Castle: Private Guided Tour'), u('Testville Wake Up Escape Room Ticket'), u('Testville Boat Tour', 'For groups of up to 10 people'), u('Testville Boat Tour', 'For groups of up to 30 people'), u('Testville Castle: Entry Ticket')]; s.d.n = n0; return o; }"""); ok(r == [True, True, True, False, False], f"6: Tiqets' private tours, escape rooms and small groups are left out ({r})")
        r = E("""() => { const s = __t.st, w = s.d.where, f = s.found; const at = (x, t) => { s.d.where = x; s.found = null; return !!__t.elsewhere(t, null); }; const o = [at('Bath', 'Bangkok Thai Cooking Academy: Private Thai Cooking Class'), at('York', 'New York City 90-Minute Cruise: Lady Liberty'), at('York', 'York River Cruise'), at('Prague', 'Prague to Vienna Day Trip'), at('Rome', 'Rome: Colosseum Ticket')]; s.d.where = w; s.found = f; return o; }"""); ok(r == [True, True, False, False, False], f"6 and 7: Bangkok isn't in Bath and New York isn't in York ({r})")
        # 8
        for own, t, y in (("Testville Jet Ski Safari", "Testville Winery Tour with Tastings", False), ("Testville Jet Ski Safari", "Jet Ski Hire in Testville", True), ("Testville Afternoon Tea Bus", "Hop-on Hop-off Bus Tour", False), ("Cocktail Masterclass Testville", "Paella Cooking Class", False), ("Testville Cooking Class", "Sunset Sail in Testville", False), ("Testville Coast Cruise", "Private Transfer to Testville Harbour", False), ("Testville Pub Crawl", "Wizard Walking Tour of Testville", False), ("Testville Coast Cruise", "Sunset Boat Trip Testville", True)):
            r = E("([o, t]) => __t.ptGrade('zz', {n: o, partner: true, i: 'bolt', p: 40, h: 2, aff: {url: 'https://www.viator.com/x/d1-1P1', title: o}}, t, {title: t, url: 'https://www.viator.com/x/d1-2P1'})", [own, t]); ok((r > 0) == y, f"8: under {own}: {t} {'listed' if y else 'not listed'} ({r})")
        ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('own'):
        # 3: our own list
        b, page, errs, _ = build(p, "Stag do for Luke in Prague, 14 of us, June, 3 nights, £900 each. Beer bike.", PR=[("8401P1", "Prague Beer Bike Tour", 32, 90, list(range(7))), ("8402P1", "Beer Bath SPA Experience", 162, 90, list(range(7)))], travel='Fly'); m = [x for x in page.evaluate(ITEMS) if x['must']]; ok(m and all('ath' not in x['t'] and 'spa' not in x['n'].lower() for x in m) and any('Beer Bike' in x['t'] for x in m), f"3: a beer bike is a beer bike ({[(x['n'], x['t'], x['p']) for x in m]})"); b.close()
    if part('dates'):
        BR = "Stag do for Tom in Cardiff, 8 of us, May 2027, 3 nights, £600 each. Go-karting and a brewery tour."
        b, page, errs, asked = build(p, BR); E = page.evaluate; E("__t.ACT.save()"); page.wait_for_timeout(300); E("__t.ACT.signin()"); page.wait_for_timeout(500)
        for x in ('7–10 May', '14–17 May'): tap(page, f'[data-act="pollTog"][data-arg="{x}"]', wait=200)
        tap(page, '[data-act="sendPoll"]', wait=600); E("__t.ACT.share()"); page.wait_for_timeout(300); E("(() => { __t.st.sheet = null; __t.render() })()"); E("__t.ACT.ff('answers')"); page.wait_for_timeout(200); E("__t.ACT.ffGo()"); page.wait_for_timeout(500); E("__t.go('results')"); page.wait_for_timeout(300)
        page.locator('#view [data-act="tryDate"][data-arg="14–17 May"], #view [data-act="tryDate"]').first.click(); page.wait_for_timeout(500); s = J(page.inner_text('.sheet')) if page.locator('.sheet').count() else ''
        page.click('.sheet [data-act="confirmDate"]'); page.wait_for_timeout(800)
        page.wait_for_timeout(3500); v = J(page.inner_text('#view')); ok(screen(page) == 'dchk' and 'Make the change' in v and 'Indoor Karting Race Night' in v, f"15: the alternatives are asked about, and Swap it appears ({v[:420]})")
        pm = re.search(r'Each person pays \| About (£\d+)', s); nx = re.search(r'Each, with (\d+) going \|(?: plus flights[^|]*\|)?(?: £\d+ \|)* ?(£\d+)', v); gm = re.search(r'Going \| (\d+) people', s); share = E("Math.round(__t.share())"); ok(bool(pm and gm and nx and nx.group(1) == gm.group(1) and pm.group(1) == f'£{share}' and f'£{share}' in v[nx.start():]), f"18, B330.15: the confirm pop-up and the next screen give the same price for those going ({pm and pm.group(0)}; {v[nx.start():nx.end() + 20] if nx else v[-200:]}; {share})")
        snap = E("JSON.stringify(__t.st)"); bad = E("__t.dIssues().bad.map(b => [b.it.n0 || b.it.n, b.to, !!b.sw])"); print('   ', bad)
        q = page.locator('[data-dbad] button', has_text='Keep it')
        for z in range(q.count()): q.nth(z).click(); page.wait_for_timeout(300)
        ok(E("JSON.stringify(__t.dIssues().bad.length)") == str(len(bad)), "B326.15: nothing changes until Save")
        page.click('[data-act="dSave"]'); page.wait_for_timeout(500); E("(() => { __t.st.sheet = null; __t.st.dThen = 'plan'; __t.st.screen = 'dchk'; __t.render(); })()"); page.wait_for_timeout(300)
        v = J(page.inner_text('#view')); ok('They all run' not in v and 'You’re keeping' in v, f"17: what you keep isn't counted as running ({v[:200]})"); E("__t.go('plan')"); page.wait_for_timeout(500); v = page.inner_text('#view'); ok('not running on' in v.lower(), "17: and the plan says so"); E("s => { __t.st = JSON.parse(s); __t.render(); }", snap); page.wait_for_timeout(400)
        q = page.locator('[data-dbad] button', has_text='Make the change'); q.first.click(); page.wait_for_timeout(300); page.click('[data-act="dSave"]'); page.wait_for_timeout(800); r = [x for x in E(ITEMS) if 'Karting' in x['t']]; ok(len(r) == 1 and r[0]['t'] == 'Cardiff Indoor Karting Race Night' and r[0]['runs'] == 'Runs on Saturday 15 May', f"15: Swap it puts it in, on a day it runs ({r})"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
        # 16: it runs, but only on the arrival day, which is full
        r_ = None; b, page, errs, asked = build(p, BR, agreed={'fixDate': '2027-05-14', 'fixDep': '2027-05-17'}); E = page.evaluate
        L = E(ITEMS); mu = [x for x in L if x['must'] and x['t']]; ok(mu and all(x['runs'] for x in mu) and all('Runs on' in E("k => { const [, it] = __t.allItems().find(z => z[0] === k); return __t.rowSub(k, it); }", x['k']) for x in mu), f"12: a must-do's row says the day it runs ({[(x['n'], x['runs']) for x in mu]})")
        E("k => __t.sheet('pedit', k)", mu[0]['k']); page.wait_for_timeout(400); ok('Runs on' in page.inner_text('.sheet'), "12: and its page"); E("(() => { __t.st.sheet = null; __t.render() })()"); page.wait_for_timeout(200)
        v = page.inner_text('#view'); ok('pick dates' not in v and 'Save and invite the group' in v and 'answered yet' not in v.lower(), "13: with the dates agreed, the button is Save and invite the group, and nobody is \"not answered yet\""); 
        for t in ('home', 'group'): E("t => __t.tabTo(t)", t); page.wait_for_timeout(200); v = page.inner_text('#view'); ok('pick' not in v.lower() or 'dates' not in v.lower(), f"13: {t} before saving doesn't ask for dates ({J(v)[:120]})")
        E("(() => { __t.st.codeSent = true; __t.st.email = 'a@b.co'; __t.sheet('signin'); })()"); page.wait_for_timeout(200); v = page.inner_text('.sheet'); ok('pick the dates' not in v and 'invite your group' in v, "13: nor does signing in"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
        b, page, errs, asked = build(p, BR, agreed={'fixDate': '2027-05-14', 'fixDep': '2027-05-17', 'fixArrT': '18:30', 'fixDepT': '09:00'}); L = page.evaluate(ITEMS); ok(not any('runch' in x['n'] for x in L), f"14: leaving at 09:00, no brunch that morning ({[x['n'] for x in L if x['d'] == 3]})"); b.close()
        b, page, errs, asked = build(p, BR, agreed={'fixDate': '2027-05-14', 'fixDep': '2027-05-17', 'fixDepT': '16:00'}); L = page.evaluate(ITEMS); ok(any('runch' in x['n'] or 'reakfast' in x['n'] for x in L), "14: leaving at 16:00, brunch stays"); b.close()
    if part('other'):
        # 11
        b, page, errs, asked = build(p, "Hen do for Amy in Cardiff, 10 of us, June, 2 nights, £330 each. Go-karting and an escape room.", PR=[("8301P1", "Cardiff Go-Karting Grand Prix", 79, 90, list(range(7))), ("8306P1", "Cardiff Escape Room Challenge", 36, 60, list(range(7))), ("8307P1", "Cardiff Macaron Class", 45, 90, list(range(7))), ("8308P1", "Cardiff Countryside Tour", 60, 120, list(range(7)))]); E = page.evaluate
        r = E("[Math.round(__t.share()), __t.planBudget()]"); own = [x for x in E(ITEMS) if x['partner'] and not x['must']]; ok(r[0] <= r[1] + 1 or not own, f"11: our own picks never take a plan over its budget ({r}, {[(x['t'], x['p']) for x in own]})")
        # 19
        E("(() => { const s = __t.st; s.d.incl = false; s.d.hi = Math.round(__t.share()) + 3; s.d.lo = null; })()"); E("__t.ACT.flUse(123)"); page.wait_for_timeout(400); v = page.inner_text('.sheet') if page.locator('.sheet').count() else ''; r = E("[__t.st.sheet, __t.planBudget() - __t.st.d.hi]"); ok('over' not in v and r[0] != 'flChoice', f"19: flights aren't counted against a budget that leaves them out ({r}, {v[:80]!r})"); b.close()
        # 20
        b, page, errs, asked = build(p, "Stag do for Tom in Birmingham, 8 of us, June 2027, 2 nights, £500 each. The parkrun.", agreed={'fixDate': '2027-06-13', 'fixDep': '2027-06-15'}); v = page.inner_text('#view'); ok(page.locator('[data-limout]').count() == 1 and 'Saturday' in page.inner_text('[data-limout]'), f"20: a must-do that isn't on says so ({J(page.inner_text('[data-limout]')) if page.locator('[data-limout]').count() else page.evaluate(ITEMS + '.filter(x => x.must)')})")
        if page.locator('[data-limout] button').count(): page.locator('[data-limout] button').first.click(); page.wait_for_timeout(300); ok(page.locator('[data-limout]').count() == 0, "20: OK takes the note away")
        ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('places'):
        # 10: the map's wrong places; the right kind of place is still taken
        g = lambda i, n, t, tt: {"id": i, "name": n, "lat": 51.4816, "lon": -3.1791, "type": t, "types": tt, "addr": "1 Test Street, Cardiff"}
        BR = "Stag do for Tom in Cardiff, 8 of us, June, 3 nights, £900 each. Gorge walking, a food tour, a cocktail class and Cardiff Castle."
        for lab, P, want in (("wrong places", {"gorge": [g("w1", "Old Gorge Walk Path", "tourist_attraction", ["tourist_attraction", "point_of_interest"])], "food": [g("w2", "Corner Bread Cafe", "cafe", ["cafe", "food"])], "cocktail": [g("w3", "The Bold Heron", "cocktail_bar", ["cocktail_bar", "bar", "pub"])], "castle": [g("w4", "Wimmer Palac", "castle", ["castle", "tourist_attraction"])]}, False),
                             ("right places", {"gorge": [g("r1", "Gorge Walking Adventures", "sports_activity_location", ["sports_activity_location"])], "food": [g("r2", "Cardiff Food Tours", "tour_agency", ["tour_agency"])], "cocktail": [g("r3", "The Cocktail Making School", "bar", ["bar"])], "castle": [g("r4", "Cardiff Castle", "castle", ["castle"])]}, True)):
            b, page, errs, asked = build(p, BR, PR=[], places=P); m = page.evaluate("__t.allItems().filter(([, x]) => x && x.must).map(([, x]) => [x.n0 || x.n, x.sup || ''])"); names = [x[0]["name"] for x in P.values()]; hit = [x for x in m if any(n in x[1] or n in x[0] for n in names)]
            ok(len(hit) >= 3 if want else not [h for h in hit if h[1] in names], f"10: {lab}: {'taken' if want else 'never the must-do'}s place ({m})"); b.close()
        # 16: it runs, but only on a day with no room
        b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 2 nights, £600 each. Go-karting.", PR=[("8301P1", "Cardiff Go-Karting Grand Prix", 44, 180, [6])]); E = page.evaluate
        r = E("""async () => { const s = __t.st; const k = __t.allItems().find(([, x]) => x && x.must)[0]; s.date = null; __t.ACT; return k; }"""); E("(() => { const s = __t.st; s.datesAgreed = true; })()"); E("__t.go('datesQ')"); page.wait_for_timeout(200)
        if page.locator('[data-act="datesYes"]').count(): tap(page, '[data-act="datesYes"]', wait=300)
        page.fill('#fixDate', '2027-05-14'); page.fill('#fixDep', '2027-05-16'); tap(page, '[data-act="datesSet"]', wait=2500); v = J(page.inner_text('#view')); ok('Nothing like it runs' not in v and ('is full' in v or 'Make the change' in v), f"16: it runs that day but there's no room: said so ({screen(page)}: {v[:330]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
