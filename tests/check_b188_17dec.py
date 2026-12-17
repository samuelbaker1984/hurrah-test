"""B188 (Samuel, 17 Dec 20:38): Dublin changed to Benidorm on page 2 (the app's suggestion) and the plan kept a Dublin museum
from Viator. A page-2 change gets a fresh AI read before the plan is built, and nothing from the old place is used."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
BRIEFS = []
def understand(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    b = json.loads(route.request.post_data or '{}'); BRIEFS.append(b.get('brief', ''))
    benidorm = 'now Benidorm' in b.get('brief', '')
    place = 'Benidorm' if benidorm else 'Dublin'
    u = {'theme': 'stag', 'details': {'type': 'stag', 'names': ['Joe'], 'people': 10, 'place': 'Dublin', 'country': 'Ireland', 'month': 'August', 'nights': 2, 'budget': {'amount': 750, 'per': 'person', 'flights': 'included'}},
         'where': {'asked': 'Dublin', 'level': 'city', 'fits': False, 'note': 'Dublin has no boat parties.', 'suggestions': [{'place': 'Benidorm', 'country': 'Spain', 'why': 'Boat parties all summer', 'getting_there': ''}]} if not benidorm else {'asked': 'Benidorm', 'level': 'city', 'fits': True},
         'musts': [{'asked': 'a boat party', 'name': 'Boat party', 'what': f'A party boat from {place}', 'parts': [], 'search': [f'{place} boat party'], 'allowed': True},
                   {'asked': 'live music', 'name': 'Live music', 'what': 'A rock bar', 'parts': [], 'search': ['Irish rock n roll museum Dublin' if not benidorm else 'Benidorm live music bar'], 'allowed': True}],
         'ideas': [{'name': 'Temple Bar crawl' if not benidorm else 'Levante beach', 'search': [f'{place} pub crawl']}], 'stay': 'hotel', 'questions': []}
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({'understanding': u}))
VT = lambda c, t, f, r, n, m=120: {'code': c, 'title': t, 'from': f, 'currency': 'GBP', 'rating': r, 'reviews': n, 'minutes': m, 'url': f'https://www.viator.com/en-GB/tours/x/{c}'}
def viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    b = json.loads(route.request.post_data or '{}'); q = (b.get('q') or '').lower()
    prods = [VT('D1', "Irish Rock 'N' Roll Museum Experience Dublin", 19.0, 4.8, 900, 90)] if ('dublin' in q or 'irish' in q or 'rock' in q) else [VT('B1', 'Benidorm Boat Party with Open Bar', 45.0, 4.6, 500, 180), VT('B2', 'Benidorm Go Karting', 55.0, 4.7, 300, 90)]
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Benidorm', 'url': ''}, 'total': len(prods), 'products': prods, 'tried': []}))
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E("(() => { const t = 'Stag do for Joe in Dublin, 10 of us, August, 2 nights, £750 each including flights. A boat party, live music and a big night out.'; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.st.screen = 'reading'; return __t.aiRead(); })()")
    page.wait_for_timeout(500)
    ok(len(BRIEFS) == 1 and E("!!__t.st.aiKey") and E("__t.st.aiKey.where") == 'Dublin', f"the first read is of the Dublin brief ({E('__t.st.aiKey && __t.st.aiKey.where')})")
    ok(not E("__t.p2Changed()"), "nothing changed yet")
    E("__t.ACT.aiWherePick('Benidorm')")
    ok(E("__t.p2Changed()"), "picking Benidorm on page 2 is a change")
    E("__t.ACT.buildPlan()")
    for _ in range(300):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(100)
    page.wait_for_timeout(500)
    ok(len(BRIEFS) == 2 and 'The place is now Benidorm, Spain, not Dublin' in BRIEFS[-1], f"the AI reads the brief again with the change ({len(BRIEFS)} reads)")
    ok(E("__t.st.d.where") == 'Benidorm', "Benidorm stays the place (the organiser's pick wins)")
    items = E("JSON.stringify(__t.allItems().map(([k, it]) => [it.n, it.s || '', it.aff ? it.aff.title : '']))")
    picks = E("JSON.stringify(__t.st.affPick || {})")
    ok('Dublin' not in items and 'Dublin' not in picks, f"nothing in the plan names Dublin")
    ok('Dublin' not in E("JSON.stringify([__t.st.d.mustAI, __t.st.d.aiIdeas])"), "the AI's old Dublin search phrases and ideas are gone")
    ok(E("__t.otherPlace(\"Irish Rock 'N' Roll Museum Experience Dublin\", {name: 'Benidorm'})"), "a product named for the old place is never used, even if the partner says it searched Benidorm")
    ok(not E("__t.otherPlace('Benidorm Boat Party with Open Bar', {name: 'Benidorm'})"), "a Benidorm product is used")
    E("__t.st.d.where = 'Manchester'; __t.st.d.oldPlaces = []; __t.st.found = null; __t.st.d.whereFound = null")
    ok(E("__t.otherPlace('London Eye skip-the-line ticket', null)") and not E("__t.otherPlace('Manchester United stadium tour', null)"), "Manchester: a London product is far away and left out; a Manchester one stays")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
