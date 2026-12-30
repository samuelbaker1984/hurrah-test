"""B328 (Samuel, 30 Dec, 13:33): the nine things left from the testing chat's test of v218 ("claude/Claude's test of v218 (30 Dec).md"). Numbered as there.
Made-up places and products (Testville, or made-up ones in real towns)."""
import json, os, re, sys
from urllib.parse import urlparse, parse_qs
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b323_30dec.py')).read().split("with sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
KART = [("8301P1", "Cardiff Go-Karting Grand Prix", 44, 90, list(range(7)))]
via0, page0 = via, new_page; NOM = {}; NAMES = {}; ASKED_N = []; GIDS = {}
def new_page(p, w=390, h=844):  # the same page, with our own open map and place-names answers when a part sets them
    b, page, errs = page0(p, w=w, h=h)
    if NOM:
        def nom(route):
            q = (parse_qs(urlparse(route.request.url).query).get("q") or [""])[0].lower(); hit = next((v for k, v in NOM.items() if k == q or q.startswith(k + ' ')), None) if 'viewbox' in route.request.url else None; NOM.setdefault('asked', []).append(q) if False else ASK.append(q)
            if hit is None: return route.fallback()
            route.fulfill(status=200, content_type="application/json", body=json.dumps([{"place_id": 900 + i, "lat": str(51.4816), "lon": str(-3.1791), "display_name": f"{n}, Cardiff, Wales, United Kingdom", "name": n, "type": t, "class": c, "importance": 0.4, "address": {"city": "Cardiff", "country": "United Kingdom", "country_code": "gb"}} for i, (n, c, t) in enumerate(hit)]))
        page.context.route(re.compile(r".*nominatim.*"), nom)
    def names(route):
        ids = json.loads(route.request.post_data or "{}").get("ids", []); ASKED_N.extend(ids); route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": {i: {"n": "x", "lat": NAMES[i][0], "lon": NAMES[i][1]} for i in ids if i in NAMES}}))
    page.context.route(re.compile(r".*functions/v1/place-names.*"), names); return b, page, errs
def via(PR, asked):  # Viator's answers, with a Google meeting point and no position for the products in GIDS
    h = via0(PR, asked)
    class R:
        def __init__(s, r): s.r, s.request = r, r.request
        def fulfill(s, **k):
            j = json.loads(k["body"])
            for c, g in GIDS.items():
                if c in j.get("info", {}): j["info"][c]["start"] = {"gid": g}
            if "meet" in j and LATE: j["meet"] = {c: {"gid": g} for c, g in GIDS.items()}; NAMES.update({g: [51.9816, -3.1791] for g in GIDS.values()})
            k["body"] = json.dumps(j); s.r.fulfill(**k)
    return lambda route: h(R(route))
ASK = []; LATE = []; CLOSE = "(() => { __t.st.sheet = null; __t.render() })()"
with sync_playwright() as p:
    if part('football'):
        G = lambda i, n, t: {"id": f"ChIJfake{i}xxxxxxxx", "name": n, "addr": "1 Test Street, Cardiff", "lat": 51.49, "lon": -3.18, "type": t, "types": [t, "point_of_interest"]}
        NOM.update({"bubble": [("Bubble Tea Cardiff", "amenity", "cafe")], "football": [("Football Cafe Cardiff", "amenity", "cafe")]})
        for lab, P in (("two real firms", {"bubble": [G(1, "Testville Zorbing", "sports_activity_location"), G(2, "Bubble Soccer Testville", "sports_activity_location")]}), ("a bubble tea shop from Google too", {"bubble": [G(3, "Bubble Tea Party", "tea_house")]}), ("nothing from Google", {"zzz": []})):
            ASK.clear(); b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 2 nights, £300 each. Bubble football.", PR=[], places=P); m = page.evaluate("__t.allItems().filter(([, x]) => x && x.must).map(([, x]) => [x.n0 || x.n, x.sup || '', !!x.nf || !!x.loose])")
            ok(not any('Tea' in x[0] + x[1] or 'Cafe' in x[1] for x in m), f"1: bubble football, {lab}: never a bubble tea shop ({m})")
            if 'real' in lab: ok(any('Zorbing' in x[1] or 'Soccer' in x[1] for x in m), "1: the real firm is used"); ok(not any('bubble' in q or 'football' in q for q in ASK), f"1: with a match on Google, the open map isn't asked ({[q for q in ASK if 'bubble' in q]})")
            else: ok('bubble' not in ASK and 'football' not in ASK, "1: one word of it is never searched for alone"); ok(not errs, f"no page errors ({errs[:2]})")
            b.close()
        NOM.clear()
    if part('far'):
        W = [("8391P1", "Hello Testchester: Private City Walk with a Guide", 40, 120, list(range(7))), ("8392P1", "Cardiff Brewery Tour with Tastings", 28, 120, list(range(7)))]; GIDS.update({"8391P1": "ChIJfakeTestchester1"})
        for lab, N0, want in (("56 km away", {"ChIJfakeTestchester1": [51.4816 + 0.5, -3.1791]}, False), ("nobody can say where", {}, False), ("2 km away", {"ChIJfakeTestchester1": [51.49, -3.19]}, True), ("2 km away at first, then 56 km when the map asks", {"ChIJfakeTestchester1": [51.49, -3.19]}, False)):
            LATE[:] = [1] if "then" in lab else []; NAMES.clear(); NAMES.update(N0); ASKED_N.clear(); b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 3 nights, £600 each.", PR=W); L = page.evaluate(ITEMS); has = any('Testchester' in x['t'] for x in L)
            ok(has == want, f"2: a walk that starts {lab}: {'in' if want else 'never in'} the plan ({[x['t'] for x in L if x['t']]})"); ok('ChIJfakeTestchester1' in ASKED_N, "2: its position is looked up before it's picked"); ok(any('Brewery' in x['t'] for x in L), "2: the one in town is still there")
            ok(not errs, f"no page errors ({errs[:2]})"); b.close()
        GIDS.clear(); NAMES.clear(); LATE.clear()
    if part('budget'):
        b, page, errs = page0(p, w=360, h=800); E = page.evaluate; E("(() => { __t.ACT.timeTo(1); const s = __t.st; s.signed = false; __t.go('plan'); })()"); page.wait_for_timeout(300)
        def types(js): E("(() => { const s = __t.st; s.sheet = null; " + js + "; __t.render(); __t.sheet('stayType'); })()"); page.wait_for_timeout(150); return page.inner_text('.sheet')
        t = types("s.d.hi = 350; s.d.incl = true; s.noFl = false; s.flights = null; s.travel = null; s.flLaterUK = false"); ok(E("__t.flightsIn()") and 'over your budget' not in t and 'Fits your budget' not in t, f"3: a budget that includes flights, none added: nothing about the budget ({J(t)[:140]})")
        t = types("s.flights = 100; s.flLater = false; s.flChosen = {typed: true, p: 100}"); ok(re.search('over your|to spare|Right on budget', t), "3: once flights are in, it compares again")
        t = types("s.flights = null; s.flChosen = null; s.d.incl = false"); ok(re.search('over your|to spare|Right on budget', t), "3: a budget that leaves flights out compares straight away")
        # 5
        E(CLOSE); page.wait_for_timeout(150); v = page.inner_text('[data-pricecard]'); ok(re.search(r'Flights, not included\s+Add', v) is not None, f"5: a budget that leaves flights out: the card says so, with Add ({J(v)[-90:]})"); page.locator('[data-pricecard] .pline', has_text='Flights, not included').click(); page.wait_for_timeout(300); ok(screen(page) == 'flights', f"5: Add opens the flights ({screen(page)})"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('reason'):
        b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 2 nights, £300 each.", PR=[("8393P1", "Cardiff Scavenger Hunt App", 2.54, 60, list(range(7))), ("8394P1", "Cardiff Brewery Visit", 60, 90, list(range(7)))]); E = page.evaluate
        STRIP = "Object.keys(s.swaps).forEach(k => { if (s.swaps[k] && (s.swaps[k].partner || s.swaps[k].aff)) s.swaps[k] = {n: 'Free afternoon', p: 0, free: true, found: true, i: 'sun'}; }); s.affPick = {}; Object.keys(s.added || {}).forEach(d => { s.added[d] = (s.added[d] || []).filter(x => !x.partner && !x.aff); });"
        for d, want in ((-13, 'up the budget'), (-1, 'up the budget'), (60, 'We found nothing else here to book'), (None, 'We found nothing else here to book')):
            r = E("d => { const s = __t.st; " + STRIP + " s.d.hi = d == null ? null : Math.round(__t.share()) + d; s.d.lo = null; s.seeded = true; s.spreadOnce = true; return __t.noBookTxt(); }", d); ok(want in r, f"4: nothing to book, {'no budget' if d is None else f'£{abs(d)} ' + ('over' if d < 0 else 'to spare')}: it says why ({r!r})")
        ok(E("(() => { const s = __t.st; s.swaps.aft = {n: 'x', p: 5, partner: true, i: 'sun', found: true, aff: {url: 'https://www.viator.com/x/d1-8394P1', title: 'x'}}; return __t.noBookTxt(); })()") == '', "4: nothing said when there is something to book"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('dates'):
        for w in (320, 360, 390):
            b, page, errs = page0(p, w=w, h=800); E = page.evaluate; E("(() => { __t.ACT.timeTo(1); const s = __t.st; s.signed = false; s.preDates = true; s.date = __t.pollList()[0]; s.times = {arr: '14:30', dep: '11:00'}; s.timesGrp = {arr: true, dep: true}; __t.sheet('agreed'); })()"); page.wait_for_timeout(300)
            r = E("[...document.querySelectorAll('.sheet .tfield')].map(e => [e.textContent, e.scrollWidth <= e.clientWidth])"); ok(len(r) == 2 and all(x[1] for x in r) and all(('About' in x[0]) == (w >= 375) for x in r), f"6: at {w} wide the times fit ({r})"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('note'):
        b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 2 nights, £400 each. Go-karting.", PR=KART, w=320); E = page.evaluate; E("(() => { const s = __t.st; s.d.hi = Math.round(__t.share() * 1.7); s.d.lo = null; __t.render(); })()"); page.wait_for_timeout(150)
        v = page.inner_text('[data-pricecard]'); ok('Nothing dearer' in E("__t.budgetLine()") and 'Nothing dearer' not in v, f"7: the note isn't on the price card ({J(v)[-80:]})"); page.locator('[data-budbar="spare"]').click(); page.wait_for_timeout(250)
        for _ in range(40):
            if 'Finding more' not in page.inner_text('.sheet'): break
            page.wait_for_timeout(300)
        t = page.inner_text('.sheet'); ok('add a night' in t and 'nicer' in t.lower(), f"7: it's in the 'to spare' pop-up ({J(t)[:200]})")
        E(CLOSE); E("(() => { const s = __t.st; s.swaps.stay = {...s.swaps.stay, stype: 'h5'}; __t.sheet('spare'); })()"); page.wait_for_timeout(150); t = page.inner_text('.sheet'); ok('nicer stay' not in t, "7: a 5-star hotel isn't told to choose a nicer stay"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('somewhere'):
        b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 2 nights, £400 each. Go-karting.", PR=KART); E = page.evaluate
        for fx in (0, 1, 2):
            for ph in (True, False):
                E("([fx, ph]) => { const s = __t.st; s.flex = fx; s.found.stays = []; s.swaps.stay = {n: 'Somewhere to stay', s: 'x', p: 90, i: 'bed', shared: true, found: true, ph}; __t.render(); }", [fx, ph]); snap = E("JSON.stringify(__t.st)"); bad = []
                for k in E("__t.STYPES.map(x => x[0])"):
                    said = E("k => __t.stayDiff(k)", k); s0 = E("Math.round(__t.share())"); E("k => __t.ACT.stayType(k)", k); page.wait_for_timeout(60); s1 = E("Math.round(__t.share())"); E("s => { __t.st = JSON.parse(s); __t.render(); }", snap)
                    if s1 - s0 != said: bad.append((k, said, s1 - s0))
                ok(not bad, f"8: only 'Somewhere to stay' (price level {fx}, {'not found' if ph else 'a guess'}): every type changes the price by what it says ({bad})")
        ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('words'):
        b, page, errs = page0(p, w=360, h=800); E = page.evaluate; E("__t.ACT.timeTo(1)")
        for t, y in (("Testville Brewery Dinner with Beer Pairing", False), ("Testville Brewery Tour with Tastings", True)):
            r = E("t => __t.ptGrade('zz', {n: 'Brewery tour', mm: 'Brewery tour', must: true, i: 'star', p: 28, h: 2}, t, {title: t, from: 30})", t); ok((r > 0) == y, f"9: a brewery tour: {t}: {'yes' if y else 'no'} ({r})")
        b.close(); b, page, errs, asked = build(p, "Hen do for Amy in Cardiff, 8 of us, May 2027, 2 nights, £400 each. A spa day.", PR=[]); E = page.evaluate; k = E("(__t.allItems().find(([, x]) => x && x.must && /spa/i.test(x.mm || x.n)) || [])[0]"); E("k => __t.sheet('pedit', k)", k); page.wait_for_timeout(2500); t = page.inner_text('.sheet'); ok('Spabreaks' in t and 'None of our partners' not in t, f"9: a spa with a Spabreaks link never says none of our partners sell it ({J(t)[:220]})"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
