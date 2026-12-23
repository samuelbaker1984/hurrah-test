"""Permanent check (Samuel, 23 Dec: "Afternoon in the pub keeps coming back"): in a plan just built, no morning or afternoon
slot is a pub or a bar, or an unnamed filler ("Afternoon in the pub", "Afternoon out", "Free afternoon", "Free morning"),
unless the brief asked for it. A daytime slot is a partner activity, then a found activity, then a named free thing near the
stay, or nothing. Run in the full suite before every build.

Briefs: Prague (test 55), Playa d'en Bossa (B237/B238) and two places where partner searches find little. Partners answer
with nothing (the hard case); map searches answer with made-up places: plenty of pubs and bars, one activity, restaurants,
cafes, a nightclub, a stay and one park. Nothing here is a real listing."""
import sys, re, json
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

BAD = re.compile(r"\b(pub|pubs|bar|bars|tavern|inn|taproom|beer hall)\b|^afternoon in the pub$|^afternoon out$|^free (morning|afternoon)$", re.I)

def places_for(q, lat, lon):
    t = q.lower()
    P = lambda i, n, ty, d: {"id": f"mk{i}", "name": n, "lat": lat + d, "lon": lon + d, "types": [ty], "type": ty}
    if re.search(r"\b(pub|bar|bars|drinks?|beer)\b", t):
        return [P(1, "Made-up Corner Pub", "pub", .001), P(2, "Made-up Cocktail Bar", "bar", .002), P(3, "Made-up Taproom", "bar", .003)]
    if re.search(r"club|night", t):
        return [P(4, "Made-up Nightclub", "night_club", .002)]
    if re.search(r"restaurant|dinner|food|curry|steak|tapas|meal|grill", t):
        return [P(5, "Made-up Bistro", "restaurant", .001), P(6, "Made-up Grill House", "restaurant", .002), P(7, "Made-up Kitchen", "restaurant", .003)]
    if re.search(r"cafe|caf\u00e9|brunch|breakfast|coffee", t):
        return [P(8, "Made-up Cafe", "cafe", .001)]
    if re.search(r"hotel|hostel|apartment|stay|lodging|accommodation", t):
        return [P(9, "Made-up Hotel", "lodging", 0)]
    if re.search(r"park|garden|viewpoint|landmark|beach|walk|free", t):
        return [P(10, "Made-up Riverside Park", "park", .004)]
    return [P(11, "Made-up Activity Centre", "tourist_attraction", .005)]  # every activity search finds the same single place

BRIEFS = [
    ("Prague (test 55)", "Stag do for Tom in Prague, 8 of us, May, 2 nights, £400 each. An escape room."),
    ("Playa d'en Bossa", "Hen do in Playa d'en Bossa, in May, 2 nights, 10 of us, £750 each including flights from London. We want a proper party weekend: a drag brunch and superclub night, plus a good dinner and a night out."),
    ("Kilkenny, few partners", "Stag do for Dan in Kilkenny, 10 of us, March, 3 nights, £300 each. Go-karting and a night out."),
    ("Tenby, few partners", "Hen do for Amy in Tenby, 8 of us, September, 2 nights, £250 each. A cocktail class."),
]

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    def pl(route):
        bd = route.request.post_data_json or {}
        if bd.get('details'):
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({"id": bd['details'], "priceLevel": None}), headers={"Access-Control-Allow-Origin": "*"})
        body = {"places": places_for(str(bd.get('q', '')), float(bd.get('lat') or 0), float(bd.get('lon') or 0)), "source": "google"}
        route.fulfill(status=200, content_type='application/json', body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    def none(route):
        route.fulfill(status=200, content_type='application/json', body=json.dumps({"source": "viator", "dest": None, "total": 0, "products": []}), headers={"Access-Control-Allow-Origin": "*"})
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), pl)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/(viator|tiqets).*"), none)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    for name, t in BRIEFS:
        for k in list(E("Object.keys(__t.ALTC)")): E(f"delete __t.ALTC[{json.dumps(k)}]")
        E(f"(() => {{ const t = {json.dumps(t)}; __t.st = Object.assign(__t.st, {{notes: t, fromIdea: false, swaps: {{}}, added: {{}}, removed: {{}}, found: null, spreadOnce: undefined, localDone: false, partnerAdded: [], screen: 'reading'}}); __t.st.d = __t.parse(t); __t.ACT.buildPlan(); }})()")
        for _ in range(200):
            if E("__t.st.screen") == 'plan': break
            page.wait_for_timeout(250)
        page.wait_for_timeout(2500)
        rows = E("""__t.DAYS().map((d, di) => __t.dayItemsT(di).map(([k, it]) => ({k, n: it.n || '', s: it.s || '', sup: it.sup || '', t: __t.itTime(k, it) || '', i: it.i || '', must: !!it.must, mine: !!it.mine, meal: !!it.meal, night: /^(night|club|bars)/i.test(__t.KB(k)) })))""")
        bad = []
        for di, day in enumerate(rows):
            for r in day:
                m = re.match(r"(\d{1,2}):(\d\d)", r['t']); h = int(m.group(1)) if m else None
                daytime = h is not None and 6 <= h < 18
                if not daytime or r['must'] or r['mine'] or r['meal'] or r['night'] or r['i'] in ('fork', 'bed') or r['k'] in ('stay', 'brunch', 'tapas', 'dinner'):
                    continue
                if BAD.search(r['n'].strip()) or BAD.search(r['sup']) or (r['i'] == 'sun' and re.search(r"\bpub\b|\bbar\b", r['s'], re.I)):
                    bad.append(f"day {di + 1} {r['t']} {r['n']} ({r['sup'] or r['s']})")
        ok(E("__t.st.screen") == 'plan', f"{name}: the plan was built")
        ok(not bad, f"{name}: no pub, bar or unnamed filler in a morning or afternoon slot {bad}")
        everywhere = E("JSON.stringify(__t.DAYS().flatMap((d, di) => __t.dayItems(di).map(([k, it]) => it.n)))")
        ok('Afternoon in the pub' not in everywhere and 'Afternoon out' not in everywhere, f"{name}: no 'Afternoon in the pub' or 'Afternoon out' anywhere")
        # the plan's other versions (Cheaper, Pricier, Find more) fill the slots again from the same search results: the path
        # that brought the pub afternoon back after B238, which only ran once after the first build
        E("(() => { try { __t.ACT.findMore(); } catch (e) {} })()"); page.wait_for_timeout(400)
        again = E("JSON.stringify(__t.allItems().map(([k, it]) => it && it.n))")
        ok('Afternoon in the pub' not in again and 'Afternoon out' not in again, f"{name}: another version of the plan has no pub afternoon either")
    # a pub afternoon the brief asks for stays
    t = "Stag do for Joe in Prague, 8 of us, May, 2 nights, £400 each. An afternoon in the pub and an escape room."
    E(f"(() => {{ const t = {json.dumps(t)}; __t.st = Object.assign(__t.st, {{notes: t, fromIdea: false, swaps: {{}}, added: {{}}, removed: {{}}, found: null, spreadOnce: undefined, localDone: false, partnerAdded: [], screen: 'reading'}}); __t.st.d = __t.parse(t); __t.ACT.buildPlan(); }})()")
    for _ in range(200):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2500)
    asked = E("__t.allItems().filter(([k, it]) => it && it.must && /pub/i.test((it.mm || '') + ' ' + (it.n || ''))).length")
    ok(asked >= 1, f"a pub afternoon asked for in the brief stays in the plan ({asked})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
