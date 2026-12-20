"""B237 (Samuel, 20 Dec): a Playa d'en Bossa hen plan had no partner activities. The town lookup timed out, so Viator was searched
by name with no position and knew no such destination. Now the stay's position is used, and with no position at all the wider place
(the island's guide, then the brief's earlier place) is searched once. Made-up product data only."""
import sys, re, json
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

PRODS = [{"code": "T1", "title": "Island boat party with DJ", "from": 80, "currency": "GBP", "rating": 4.7, "reviews": 900, "minutes": 180,
          "url": "https://www.viator.com/en-GB/tours/Ibiza/Island-boat-party/d4217-T1?pid=P00336572", "tags": []},
         {"code": "T2", "title": "Sunset catamaran for groups", "from": 60, "currency": "GBP", "rating": 4.6, "reviews": 300, "minutes": 180,
          "url": "https://www.viator.com/en-GB/tours/Ibiza/Catamaran/d4217-T2?pid=P00336572", "tags": []}]
DEST = {"id": "4217", "name": "Ibiza", "country": "spain", "km": 4}
fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    reqs = []
    def vt(route):
        bd = route.request.post_data_json or {}
        reqs.append(bd)
        hit = bd.get('lat') is not None or bd.get('where') == 'Ibiza'
        body = {"source": "viator", "dest": DEST, "total": 2, "products": PRODS} if hit else {"source": "viator", "dest": None, "total": 0, "products": [], "look": [{"via": "no match"}]}
        route.fulfill(status=200, content_type='application/json', body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"})
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), vt)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)

    # 1. no town position, but the stay has one: the search carries the stay's position
    E("""(() => { const st = __t.st; st.d = __t.parse("Hen do in Playa d'en Bossa in May, 2 nights, 10 of us"); st.d.oldPlaces = ['Ibiza Town']; st.found = {}; st.swaps = {stay: {n: 'Made-up Hotel', p: 150, ll: [38.8807, 1.4027], found: true}}; })()""")
    g = E("__t.vtGeo()")
    ok(g.get('lat') == 38.88 and g.get('lng') == 1.4, f"the stay's position is used when the town has none: {g}")
    for k in list(E("Object.keys(__t.ALTC)")): E(f"delete __t.ALTC[{json.dumps(k)}]")
    E("__t.altActs()")
    for _ in range(60):
        if not E("Object.values(__t.ALTC).some(c => c.busy)"): break
        page.wait_for_timeout(100)
    L = E("(Object.values(__t.ALTC).find(c => !c.busy) || {list: []}).list.map(x => x.title)")
    ok('Island boat party with DJ' in L, f"partner activities found with the stay's position: {L}")
    ok(all(r.get('lat') is not None for r in reqs), "every search carried a position")

    # 2. no position at all: Playa d'en Bossa finds nothing, so the island is searched once
    reqs.clear()
    E("(() => { const st = __t.st; st.swaps = {}; st.found = {}; })()")
    for k in list(E("Object.keys(__t.ALTC)")): E(f"delete __t.ALTC[{json.dumps(k)}]")
    g = E("__t.vtGeo()"); ok(g.get('lat') is None, f"no position in this case: {g}")
    E("__t.altActs()")
    for _ in range(60):
        if not E("Object.values(__t.ALTC).some(c => c.busy)"): break
        page.wait_for_timeout(100)
    L = E("(Object.values(__t.ALTC).find(c => !c.busy) || {list: []}).list.map(x => x.title)")
    ws = [r.get('where') for r in reqs]
    ok("Playa d'en Bossa" in ws and 'Ibiza' in ws, f"searched the resort, then the island: {sorted(set(ws))}")
    ok('Island boat party with DJ' in L, f"partner activities found from the island search: {L}")

    # 3. a known destination is not searched twice
    reqs.clear()
    E("(() => { const st = __t.st; st.d = __t.parse('Stag do in Krakow in May, 2 nights, 8 of us'); st.d.oldPlaces = []; st.found = {}; st.swaps = {}; })()")
    for k in list(E("Object.keys(__t.ALTC)")): E(f"delete __t.ALTC[{json.dumps(k)}]")
    E("__t.altActs()")
    for _ in range(60):
        if not E("Object.values(__t.ALTC).some(c => c.busy)"): break
        page.wait_for_timeout(100)
    ws = set(r.get('where') for r in reqs)
    ok(ws == {'Krakow'}, f"a town with its own position is searched once, by its name: {ws}")

    # 4. the whole plan: Saturday afternoon is the partner activity, not the pub
    reqs.clear()
    for k in list(E("Object.keys(__t.ALTC)")): E(f"delete __t.ALTC[{json.dumps(k)}]")
    t = "Hen do in Playa d'en Bossa, in May, 2 nights, 10 of us, £750 each including flights from London. We want a proper party weekend: a drag brunch and superclub night, plus a good dinner and a night out."
    E(f"(() => {{ const t = {t!r}; __t.st = Object.assign(__t.st, {{notes: t, fromIdea: false, swaps: {{}}, added: {{}}, removed: {{}}, found: null, spreadOnce: undefined, localDone: false, partnerAdded: []}}); __t.st.d = __t.parse(t); __t.st.d.oldPlaces = ['Ibiza Town']; __t.st.flights = 200; __t.ACT.buildPlan(); }})()")
    for _ in range(160):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2500)
    items = E("JSON.stringify(__t.allItems().map(([k, it]) => it && it.n))")
    ok('Island boat party with DJ' in items or 'Sunset catamaran for groups' in items, f"a partner activity is in the plan: {items}")
    ok('Afternoon in the pub' not in items, "no pub afternoon when a partner activity fits")
    ok(not errs, f"no page errors: {errs[:2]}")
    b.close()
print('ALL PASS' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
