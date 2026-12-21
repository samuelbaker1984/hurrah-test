"""B238 (Samuel, 20 Dec: "Why are we recommending an afternoon in the pub… on a completely free day??"): an afternoon still on the pub
fallback after the partner fill becomes a free afternoon that the free list or the live search near the stay names.
B239: free and known-for extras only within about 8 km of the stay (Playa d'en Bossa got the San Antonio promenade, about 20 km away).
B240 (Samuel, 21 Dec: "Always use Google to estimate this"): each dinner picked is priced from Google's price level (very expensive £90,
expensive £55, moderate £35, inexpensive £20, none £35), asked only for the restaurants picked. Google's answers are faked; place IDs made up."""
import sys, re, json
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

LV = {'idVeryExp': 'PRICE_LEVEL_VERY_EXPENSIVE', 'idCheap': 'PRICE_LEVEL_INEXPENSIVE', 'idMod': 'PRICE_LEVEL_MODERATE', 'idNone': None}
asked = []
with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    def pl(route):
        bd = route.request.post_data_json or {}
        if bd.get('details'):
            asked.append(bd['details'])
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({"id": bd['details'], "priceLevel": LV.get(bd['details']), "source": "google"}), headers={"Access-Control-Allow-Origin": "*"})
        if bd.get('q'):
            asked.append('search:' + bd['q'])
            return route.fulfill(status=200, content_type='application/json', body=json.dumps({"places": [{"id": "idVeryExp", "name": "Made-up Dining Show", "lat": 38.8834, "lon": 1.403, "types": ["restaurant"], "type": "restaurant"}]}), headers={"Access-Control-Allow-Origin": "*"})
        return route.continue_()
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), pl)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)

    # B238
    E("""(() => { const st = __t.st; st.d = __t.parse("Hen do in Playa d'en Bossa, in May, 2 nights"); st.added = {}; st.removed = {};
      st.swaps = {aft: {n: 'Afternoon in the pub', s: 'Made-up Beach Bar · 2 min walk from your stay', p: 15, i: 'sun', kitty: true, found: true}, stay: {n: 'Made-up Hotel', p: 150, i: 'bed', ll: [38.8807, 1.4027], found: true}}; })()""")
    E("__t.noPubAft()")
    a = E("__t.st.swaps.aft")
    ok(a['n'] == 'Free afternoon' and a['p'] == 0 and a['free'], f"the pub afternoon becomes a free afternoon ({a['n']}, £{a['p']})")
    ok("Playa d'en Bossa" in a['s'], f"it says where: {a['s']}")
    E("__t.st.swaps.aft = {n: 'Afternoon in the pub', p: 15, i: 'sun', must: true, mm: 'Pub afternoon', found: true}; __t.noPubAft()")
    ok(E("__t.st.swaps.aft.n") == 'Afternoon in the pub', "a pub afternoon asked for as a must-do stays")

    # B239
    picks = E("__t.localPicks('f', 40).map(e => e.n)")
    ok(not any('San Antonio' in x or 'Sant Antoni' in x for x in picks), f"nothing in Sant Antoni, about 20 km away ({picks})")
    ok(any('Dalt Vila' in x for x in picks) or not picks, f"Dalt Vila (about 4 km) can still be picked ({picks})")
    E("__t.st.swaps.stay.ll = [38.98, 1.30]")  # a stay in Sant Antoni
    picks2 = E("__t.localPicks('f', 40).map(e => e.n)")
    ok(not any('Dalt Vila' in x for x in picks2), f"from a Sant Antoni stay, Dalt Vila (about 14 km) isn't picked ({picks2})")

    # B240
    E("""(() => { const st = __t.st; st.d = __t.parse('Stag do in Madrid, in May, 2 nights'); st.added = {1: [{n: 'Group dinner', must: true, mm: 'Group dinner', i: 'fork', meal: true, p: 35, g: 'idCheap', sup: 'Made-up Tavern', found: true}]}; st.removed = {};
      st.swaps = {tapas: {n: 'First night dinner', i: 'fork', p: 35, g: 'idMod', sup: 'Made-up Bistro', found: true}, dinner: {n: 'Dinner out', i: 'fork', p: 35, sup: 'Made-up Dining Show', ll: [38.8834, 1.4029], found: true},
        brunch: {n: 'Brunch, then home', i: 'fork', p: 12, g: 'idVeryExp', found: true}, stay: {n: 'Made-up Hotel', p: 150, i: 'bed', ll: [40.42, -3.70], found: true}}; })()""")
    asked.clear()
    E("__t.mealPx()"); page.wait_for_timeout(1500)
    ok(E("__t.st.swaps.dinner.p") == 90, f"a very expensive restaurant (found by name first) is £90 a head ({E('__t.st.swaps.dinner.p')})")
    ok(E("__t.st.swaps.tapas.p") == 35, "a moderate one stays £35")
    ok(E("__t.st.added[1][0].p") == 20, "an inexpensive one (the group dinner must-do) is £20")
    ok(E("__t.st.swaps.brunch.p") == 12 and 'idVeryExp' not in [x for x in asked if x == 'idVeryExp' and False], "brunch isn't repriced")
    ok(sorted(x for x in asked if not x.startswith('search:')) == sorted(['idMod', 'idCheap', 'idVeryExp']), f"price levels asked only for the dinners picked ({asked})")
    E("__t.st.swaps.tapas = {n: 'First night dinner', i: 'fork', p: 35, g: 'idNone', found: true}; __t.mealPx()"); page.wait_for_timeout(800)
    ok(E("__t.st.swaps.tapas.p") == 35, "no level from Google: £35")
    E("__t.st.swaps.tapas = {n: 'First night dinner', i: 'fork', p: 48, g: 'idCheap', mine: true, found: true}; __t.mealPx()"); page.wait_for_timeout(800)
    ok(E("__t.st.swaps.tapas.p") == 48, "the organiser's own pick keeps its price")
    ok(not errs, f"no page errors: {errs[:2]}")
    b.close()
print('ALL PASS' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
