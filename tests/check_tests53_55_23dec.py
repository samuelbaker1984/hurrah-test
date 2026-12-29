"""Samuel's tests 53-55 (23 Dec, 14:04) and his two decisions.
53 London musical: the plan row names where you'd book (Lovetovisit, or Viator/Tiqets), never "On Ticketmaster"; Viator and
   Tiqets are searched for shows.
54 Manchester: every bookable partner row comes before any search link ("See more on…", "Find it on…"); a stadium tour
   lists stadium tours, not match tickets; a stadium tour is never at a concert arena; page 2 asks what kind of stadium
   tour (sport or music), then which sport, unless the brief names the team or venue (decision 2).
55 Prague: an escape room lists escape rooms, not outdoor city games; "See more on Tiqets" only when Tiqets has a row;
   a named brewery tour lists that brewery, nothing out of season or far dearer.
Partners answer with made-up products and the map with made-up places. Nothing here is a real listing."""
import sys, re, json
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

def V(n, title, price):
    return {"title": title, "url": f"https://www.viator.com/tours/Made-up/d1-{n}", "from": price, "rating": 4.7, "reviews": 120, "minutes": 120}

def viator_for(q):
    t = q.lower()
    if re.search(r"musical|west end|theatre|show", t):
        return [V(1, "Made-up Musical: West End Theatre Tickets", 65)]
    if 'stadium' in t:
        return [V(2, "Made-up Stadium Tour and Museum", 30), V(3, "Made-up United v Made-up City Match Ticket", 219), V(4, "Made-up Rovers vs Made-up Town Premier Match Tickets", 219)]
    if 'escape' in t:
        return [V(5, "Made-up Escape Room: The Locked Lab", 25), V(6, "Prague Outdoor Escape Game: Old Town Secrets", 20), V(7, "City Escape Game: Self-Guided Exploration", 18), V(8, "Escape Game Treasure Hunt on Your Phone", 15)]
    if re.search(r"brew|beer|staropramen", t):
        return [V(9, "Pilsen Day Trip with Brewery Visit", 217), V(10, "Christmas in Bohemia Beer Tour", 40), V(11, "Staropramen Brewery Tour with Tasting", 25), V(12, "Bohemian Beer Tasting Hike", 60)]
    return []

def places_for(q, lat, lon):
    t = q.lower()
    P = lambda i, n, ty, d: {"id": f"mk{i}", "name": n, "lat": lat + d, "lon": lon + d, "types": [ty], "type": ty}
    if 'escape' in t:
        return [P(22, "Made-up Escape Rooms", "tourist_attraction", .003)]
    if re.search(r"brew|staropramen", t):
        return [P(23, "Staropramen Brewery", "brewery", .003)]
    if 'stadium' in t:
        return [P(20, "Made-up Arena", "event_venue", .002), P(21, "Made-up Stadium", "stadium", .004)]
    if re.search(r"club|night", t):
        return [P(4, "Made-up Nightclub", "night_club", .002)]
    if re.search(r"\b(pub|bar|bars|drinks?|beer)\b", t):
        return [P(1, "Made-up Corner Pub", "pub", .001), P(2, "Made-up Cocktail Bar", "bar", .002)]
    if re.search(r"restaurant|dinner|food|curry|steak|meal|grill", t):
        return [P(5, "Made-up Bistro", "restaurant", .001), P(6, "Made-up Grill House", "restaurant", .002)]
    if re.search(r"cafe|brunch|breakfast|coffee", t):
        return [P(8, "Made-up Cafe", "cafe", .001)]
    if re.search(r"hotel|hostel|apartment|stay|lodging", t):
        return [P(9, "Made-up Hotel", "lodging", 0)]
    return [P(11, "Made-up Activity Centre", "tourist_attraction", .005)]

ROWS = """((k) => { const it = __t.item(k); const row = (ic, t, sub, attr) => JSON.stringify({t, sub, attr: attr || ''});
 return __t.bookRows(k, it, row).map(x => { try { return JSON.parse(x); } catch (e) { return {t: String(x), sub: '', attr: ''}; } }); })"""
SEARCH = re.compile(r"Find it on GetYourGuide|See more on |Search (Viator|GetYourGuide|Tiqets) for ")

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    J = lambda body: dict(status=200, content_type='application/json', body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    def pl(route):
        bd = route.request.post_data_json or {}
        if bd.get('details'):
            return route.fulfill(**J({"id": bd['details'], "priceLevel": None}))
        route.fulfill(**J({"places": places_for(str(bd.get('q', '')), float(bd.get('lat') or 0), float(bd.get('lon') or 0)), "source": "google"}))
    def vt(route):
        bd = route.request.post_data_json or {}
        pr = viator_for(str(bd.get('q', '')))
        route.fulfill(**J({"source": "viator", "dest": {"id": 1, "name": "Made-up", "km": 2} if pr else None, "total": len(pr), "products": pr}))
    def tq(route):
        route.fulfill(**J({"source": "tiqets", "products": []}))
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), pl)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), vt)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/tiqets.*"), tq)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)

    def build(t):
        for k in list(E("Object.keys(__t.ALTC)")): E(f"delete __t.ALTC[{json.dumps(k)}]")
        E(f"(() => {{ const t = {json.dumps(t)}; __t.st = Object.assign(__t.st, {{notes: t, fromIdea: false, swaps: {{}}, added: {{}}, removed: {{}}, found: null, spreadOnce: undefined, localDone: false, partnerAdded: [], affPick: {{}}, screen: 'reading'}}); __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
        for _ in range(200):
            if E("__t.st.screen") == 'plan': break
            page.wait_for_timeout(250)
        page.wait_for_timeout(2500)

    def must(word):
        return E(f"(() => {{ const r = __t.allItems().find(([k, it]) => it && it.must && /{word}/i.test([it.mm, it.n0, it.n].join(' '))); return r ? r[0] : null; }})()")

    def rows(k):
        r = E(f"{ROWS}({k!r})"); page.wait_for_timeout(1200); return E(f"{ROWS}({k!r})")

    def order_ok(rs):
        idx = [i for i, r in enumerate(rs) if SEARCH.search(r['t'])]
        part = [i for i, r in enumerate(rs) if not SEARCH.search(r['t']) and 'ctOpen' not in r['attr']]
        return not idx or not part or max(part) < min(idx)

    # 53: London, a West End musical
    build("Hen do for Priya in London, 10 of us, June, 2 nights, £400 each. A West End musical.")
    k = must('musical|west end')
    it = E(f"__t.item({k!r})") if k else {}
    ok(k and 'Ticketmaster' not in (it.get('s') or ''), f"53a: the show's plan row doesn't say Ticketmaster ({it.get('s')})")
    ok(k and re.search(r'Lovetovisit|On Viator|On Tiqets', it.get('s') or ''), f"53a: it names where you'd book it: Lovetovisit, or the partner once one has it (23 Dec rule; since rec 28 a show is searched with Viator and Tiqets) ({it.get('s')})")
    rs = rows(k) if k else []
    ok(any('viator.com' in r['attr'] for r in rs), f"53b: Book it has a Viator row for the show ({[r['t'] for r in rs]})")
    ok(any('Lovetovisit' in r['t'] for r in rs), "53: and the Lovetovisit row")
    ok(order_ok(rs), f"decision 1: partner rows before any search link ({[r['t'] for r in rs]})")
    ok(E(f"__t.evSec({k!r}, __t.item({k!r}))") == '' if k else False, "53a: no Ticketmaster events section for a show")

    # 54: Manchester, paintball and a stadium tour
    build("Stag do for Dan in Manchester, 12 of us, May, 2 nights, £350 each. Paintball and a stadium tour.")
    for w in ('paintball', 'stadium'):
        k = must(w); rs = rows(k) if k else []
        ok(k and order_ok(rs), f"54a/b: {w}: every partner row before any search link ({[r['t'] for r in rs]})")
        ok(k and not any('Lovetovisit' in r['t'] for r in rs), f"54: {w} has no Lovetovisit row outside London (B321)")
        if w == 'stadium':
            vr = [r for r in rs if 'viator.com' in r['attr']]
            ok(vr and not any(re.search(r'match|\bv\b|\bvs\b', r['t'] + r['sub'], re.I) for r in vr), f"54c: Viator rows are stadium tours, not match tickets ({[r['t'] + ' / ' + r['sub'] for r in vr]})")
        sm = [r['t'] for r in rs if r['t'].startswith('See more on ')]
        ok(all(any(n in r['attr'] for r in rs if not SEARCH.search(r['t'])) for n in [s.replace('See more on ', '').lower() for s in sm]), f"decision 1: a 'See more on' link only for a partner with a row ({sm})")
    ok(E("__t.ptBad('x', {n: 'Stadium tour', must: true, mm: 'a stadium tour', p: 30}, 'Made-up United v Made-up City Match Ticket', {from: 219})"), "54c: a match ticket is not a stadium tour")
    ok(not E("__t.ptBad('x', {n: 'Stadium tour', must: true, mm: 'a stadium tour', p: 30}, 'Made-up Stadium Tour and Museum', {from: 30})"), "54c: a stadium tour is")
    vn = "__t.VNEED.find(([r]) => r.test('a football stadium tour'))"
    ok(E(f"!!{vn}"), "54d: a stadium tour needs a stadium")
    ok(E(f"!{vn}[1]({{n: 'Made-up Arena', t: {{'hurrah:gt': 'event_venue'}}}})"), "54d: a concert arena is not a stadium")
    ok(E(f"{vn}[1]({{n: 'Made-up Stadium', t: {{'hurrah:gt': 'stadium'}}}})"), "54d: a stadium is")
    ok(E(f"{vn}[1]({{n: 'Made-up Allianz-style Arena', t: {{'hurrah:gt': 'stadium'}}}})"), "54d: a football ground called an arena still counts")
    # decision 2: what kind of stadium tour
    ok(E("__t.kqNeeds('a stadium tour')") == 'kind', "decision 2: 'a stadium tour' asks what kind")
    ok(E("__t.kqNeeds('a sports stadium tour')") == 'sport', "decision 2: 'a sports stadium tour' asks which sport")
    for m in ('an Old Trafford stadium tour', 'a man united stadium tour', 'a football stadium tour', 'a cricket ground tour', 'paintball', 'a tour of the Etihad Stadium'):
        ok(not E(f"__t.kqNeeds({m!r})"), f"decision 2: '{m}' names it, no questions")
    E("__t.st.d.must = ['a stadium tour']; __t.st.d.kindAsk = {}; __t.st.d.mustSel = {}; __t.st.mustOpen = {}")
    q1 = E("__t.kindQ('a stadium tour')")
    ok('What kind of stadium tour?' in q1 and 'Sport' in q1 and 'Music' in q1, "decision 2: first question, sport or music")
    E("__t.ACT.kindPick('a stadium tour|sport')")
    q2 = E("__t.kindQ('a stadium tour')")
    ok('Which sport?' in q2 and all(x in q2 for x in ('Football', 'Rugby', 'Cricket')), "decision 2: then which sport")
    E("__t.ACT.kindSub('a stadium tour|sport|0')")
    ok(E("__t.st.d.must") == ['a football stadium tour'] and E("__t.kindQ('a football stadium tour')") == '', f"decision 2: football picked, the must-do is now a football stadium tour ({E('__t.st.d.must')})")
    E("__t.st.d.must = ['a stadium tour']; __t.st.d.kindAsk = {}"); E("__t.ACT.kindPick('a stadium tour|music')")
    ok('music venue' in E("__t.kindQ('a stadium tour')"), "decision 2: music asks what kind of music venue")
    E("__t.ACT.kindPick('a stadium tour|x')")
    ok(E("__t.kindQ('a stadium tour')") == '', "decision 2: 'Not sure' leaves it as written")

    # 55: Prague, an escape room and a named brewery tour, in May
    build("Stag do for Tom in Prague, 8 of us, May, 2 nights, £400 each. An escape room and the Staropramen brewery tour.")
    k = must('escape'); rs = rows(k) if k else []
    vr = [r for r in rs if 'viator.com' in r['attr']]
    ok(vr and not any(re.search(r'outdoor|city escape|exploration|treasure hunt|phone', r['t'] + r['sub'], re.I) for r in vr), f"55a: escape room rows are rooms, not outdoor city games ({[r['t'] + ' / ' + r['sub'] for r in vr]})")
    ok(not any(r['t'] == 'See more on Tiqets' for r in rs), "55b: no 'See more on Tiqets' when Tiqets has nothing")
    ok(order_ok(rs), f"decision 1: Prague escape room order ({[r['t'] for r in rs]})")
    k = must('staropramen|brew'); rs = rows(k) if k else []
    vr = [r for r in rs if 'viator.com' in r['attr']]
    txt = ' '.join(r['t'] + ' ' + r['sub'] for r in vr)
    ok(vr and 'Staropramen' in txt and not re.search(r'Pilsen|Christmas|Hike|217', txt), f"55e: only the named brewery, in season and near the price ({[r['t'] + ' / ' + r['sub'] for r in vr]})")
    plan = E("JSON.stringify(__t.DAYS().flatMap((d, di) => __t.dayItems(di).map(([k, it]) => [k, it.n, it.s])))")
    ok('Afternoon in the pub' not in plan, "55c: no 'Afternoon in the pub'")
    nights = E("__t.allItems().filter(([k, it]) => /^night/.test(__t.KB(k)) && it).map(([k, it]) => [it.n, it.s || ''])")
    ok(nights and not any(re.search(r'not found', (n or '') + ' ' + (s or ''), re.I) for n, s in nights), f"55d: the night out is found ({nights})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
