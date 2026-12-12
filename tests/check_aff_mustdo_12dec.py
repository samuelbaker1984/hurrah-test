"""12 Dec, Samuel 05:59 (items 461, 462): must-dos get affiliate picks when a partner sells the same kind of thing; where no
partner has it, "Find it on GetYourGuide" (a search link with our partner ID) comes before contacting the place, and in
the must-do's "Help us find it" / "Not what you meant?" sheet. Built on the tank-driving set-up (item 459):

11 Dec, Samuel's phone test at 21:19 (item 459): "tank driving" was matched to Kandel Driving School and shown as found,
because any shared key word counted. Generic action words (driving, riding, shooting, ...) no longer confirm a match on
their own: the driving school is flagged "Not what you meant?", while go karting at a karting track and bottomless
brunch at a restaurant still count as found. Built on the Belfast set-up (8 Dec):

8 Dec, Samuel's Belfast test ("Sophie's last fling", 14 people, £250 each including flights):
1. Sunday's "Brunch, then home" said "Not found yet": Belfast isn't in our place list and OpenStreetMap only matches
   names, so no cafés came back. Now: short of cafés, restaurants or bars, we ask Google (never kept in the saved search).
2. "Potato museum visit" came back from Google as a food tour and was shown as found. Now a Google result that shares
   no key word or type with the must-do is shown with "Not what you meant?". A real match (bottomless brunch at a
   restaurant) is not.
3. The Make it cheaper / Spend more sheets only talk about ready-made versions when there are some.
The AI and Google server functions and OpenStreetMap are faked here.
Run from the repo root with the local server on 8765: python3 tests/check_belfast_8dec.py [--shots]"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []
BELFAST = (54.5973, -5.9301)
calls = {"places": []}
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}

U = {
    "theme": "hen do",
    "where": {"asked": "Belfast", "level": "city", "fits": True, "note": "", "suggestions": []},
    "musts": [
        {"asked": "bottomless brunch", "name": "Bottomless brunch", "what": "A long brunch with unlimited prosecco.",
         "parts": [{"name": "Bottomless brunch", "per": "person", "gbp": 35, "optional": False}],
         "search": ["bottomless brunch"], "every_day": False, "when": "day", "plain_night_out": False, "allowed": True},
        {"asked": "tank driving", "name": "Tank driving", "what": "Drive a real tank on an off-road course.",
         "parts": [{"name": "Tank drive", "per": "person", "gbp": 120, "optional": False}],
         "search": ["tank driving"], "every_day": False, "when": "day", "plain_night_out": False, "allowed": True},
        {"asked": "go karting", "name": "Go karting", "what": "Racing karts on a track.",
         "parts": [{"name": "Karting", "per": "person", "gbp": 40, "optional": False}],
         "search": ["go karting"], "every_day": False, "when": "day", "plain_night_out": False, "allowed": True},
        {"asked": "a potato museum visit", "name": "Potato museum visit", "what": "A visit to a museum about potatoes.",
         "parts": [{"name": "Entry", "per": "person", "gbp": 8, "optional": False}],
         "search": ["potato museum Belfast"], "every_day": False, "when": "day", "plain_night_out": False, "allowed": True}],
    "ideas": [], "questions": [],
}


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def understand(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"understanding": U, "model": "fake"}))


def places(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    b = json.loads(route.request.post_data or "{}")
    q = b.get("q", "").lower()
    calls["places"].append(q)
    lat, lon = b.get("lat"), b.get("lon")
    if "bottomless brunch" in q:
        out = [{"id": "g-river", "name": "The River Rooms", "lat": lat + 0.002, "lon": lon + 0.001, "types": ["restaurant", "bar"], "type": "restaurant"}]
    elif "tank" in q:
        out = [{"id": "g-kandel", "name": "Kandel Driving School", "lat": lat + 0.01, "lon": lon, "types": ["driving_school"], "type": "driving_school"}]
    elif "kart" in q:
        out = [{"id": "g-kart", "name": "Belfast Karting Arena", "lat": lat + 0.01, "lon": lon, "types": ["tourist_attraction"], "type": "tourist_attraction"}]
    elif "potato museum" in q:
        out = [{"id": "g-taste", "name": "Taste & Tour: Belfast Food Tour, Drinks Tours & Private Tours", "lat": lat + 0.001, "lon": lon, "types": ["tour_agency", "travel_agency"], "type": "tour_agency"}]
    elif q.startswith("brunch"):
        out = [{"id": f"g-brunch-{i}", "name": n, "lat": lat + 0.001 * (i + 1), "lon": lon + 0.001, "types": ["cafe", "restaurant"], "type": t}
               for i, (n, t) in enumerate([("Established Coffee", "cafe"), ("Babel Rooftop Brunch", "restaurant"), ("Maggie May's", "cafe")])]
    else:
        out = [{"id": f"g-{abs(hash(q)) % 999}-{i}", "name": f"{q.split(' in ')[0].title()} Google {i + 1}", "lat": lat + 0.002 * (i + 1), "lon": lon, "types": [], "type": ""} for i in range(3)]
    for x in out:
        x.update({"address": "Belfast", "maps": ""})
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out, "source": "google"}))


def osm(route):
    q = parse_qs(urlparse(route.request.url).query)
    text = (q.get("q") or [""])[0].lower()
    out = []
    if q.get("viewbox"):
        # OpenStreetMap name search: hotels, restaurants and bars, but no café with "cafe" in its name
        names = {"hotel": ["Grand Central Hotel", "Hotel Europa"], "guest house": [], "restaurant": ["Made In Belfast", "OX Belfast", "Muddlers Club"],
                 "pub": ["The Crown Liquor Saloon"], "bar": ["The Harp Bar", "The Dirty Onion"], "nightclub": ["Thompsons Garage"], "cafe": []}.get(text, [])
        typ = {"hotel": ("tourism", "hotel"), "restaurant": ("amenity", "restaurant"), "pub": ("amenity", "pub"), "bar": ("amenity", "bar"), "nightclub": ("amenity", "nightclub")}.get(text, ("amenity", "yes"))
        for i, n in enumerate(names):
            out.append({"place_id": 5000 + abs(hash(n)) % 900, "osm_id": 5000 + abs(hash(n)) % 900, "lat": str(BELFAST[0] + 0.002 * (i + 1)), "lon": str(BELFAST[1] - 0.001 * i),
                        "name": n, "type": typ[1], "category": typ[0], "importance": 0.4})
    else:
        out.append({"place_id": 1, "lat": str(BELFAST[0]), "lon": str(BELFAST[1]), "name": "Belfast", "display_name": "Belfast, Northern Ireland, United Kingdom",
                    "type": "city", "category": "place", "addresstype": "city", "importance": 0.7, "address": {"country_code": "gb", "city": "Belfast"}})
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out))


BRIEF = "Hen do for Sophie, 14 of us, Belfast in October, 2 nights, about £250 each including flights. We want a bottomless brunch, tank driving, go karting and a potato museum visit."


VT = lambda c, t, f, r, n: {'code': c, 'title': t, 'from': f, 'currency': 'GBP', 'rating': r, 'reviews': n, 'minutes': 120, 'url': f'https://www.viator.com/en-GB/tours/x/{c}'}
def viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    q = (json.loads(route.request.post_data or '{}').get('q') or '').lower()
    prods = [VT('T1', 'Tank Driving Experience near Belfast', 135.0, 4.8, 120)] if 'tank' in q else []
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Belfast', 'url': ''}, 'total': len(prods), 'products': prods, 'tried': []}))

def build(p):
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), osm)
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    page.context.route(re.compile(r".*functions/v1/places.*"), places)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", BRIEF)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    for _ in range(20):
        if page.evaluate("!!(__t.st.ai && __t.st.ai.u)"):
            break
        page.wait_for_timeout(300)
    page.evaluate("__t.render()")
    page.wait_for_timeout(300)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"]').count():
        tap(page, '[data-act="flLater"]', wait=600)
    for _ in range(120):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(400)
    return browser, page, errs


def items(page):
    return page.evaluate("__t.DAYS().flatMap((d, di) => __t.dayItems(di).map(([k, it]) => ({day: d[0], k, n: it.n, sup: it.sup || '', ph: !!it.ph, loose: !!it.loose, must: !!it.must})))")




def wait_partners(page):
    for _ in range(60):
        if page.evaluate("__t.allItems().filter(([k, it]) => it.must).every(([k, it]) => (__t.VTC[__t.vtKey(k, it)] || {}).done)"): break
        page.evaluate("__t.render()"); page.wait_for_timeout(250)
    page.evaluate("__t.render()"); page.wait_for_timeout(300)

with sync_playwright() as p:
    browser, page, errs = build(p)
    if "json" not in globals(): pass
    wait_partners(page)
    its = page.evaluate("__t.allItems().map(([k, it]) => ({k, n: it.n, n0: it.n0 || '', aff: it.aff ? it.aff.title : '', loose: !!it.loose, nf: !!it.nf, p: it.p}))")
    for x in its: print("  ", x)
    tank = [x for x in its if 'tank' in (x['n0'] or x['n']).lower()]
    ok(tank and tank[0]['aff'] == 'Tank Driving Experience near Belfast', f"tank driving (a must-do) becomes the Viator listing ({tank[:1]})")
    ok(tank and not tank[0]['loose'] and not tank[0]['nf'], "the affiliate pick clears 'Not what you meant?'")
    ok(tank and tank[0]['p'] == 135, f"its price is Viator's (£135, within 1.5 times the must-do's £120): {tank[0]['p'] if tank else '?'}")
    pot = [x for x in its if 'potato' in (x['n0'] or x['n']).lower()]
    ok(pot and not pot[0]['aff'], "the potato museum (nothing on Viator) keeps no affiliate pick")
    pk = pot[0]['k']
    # the item's sheet: GetYourGuide before contacting the place
    page.evaluate(f"__t.sheet('itItem', '{pk}')"); page.wait_for_timeout(500)
    html = page.inner_html('.sheet') if page.locator('.sheet').count() else ''
    txt = page.inner_text('.sheet') if page.locator('.sheet').count() else ''
    a = page.locator('.sheet a[data-bkaway$="|GetYourGuide"]')
    href = a.first.get_attribute('href') if a.count() else ''
    print("   href:", href)
    ok(a.count() >= 1, "the item sheet offers 'Find it on GetYourGuide'")
    ok('partner_id=JID6NBT' in href and 'cmp=mustdo' in href and 'q=' in href and 'Belfast' in href and ' ' not in href, "the link carries our partner ID, the placement and the search, encoded")
    if 'Contact' in txt and 'Find it on GetYourGuide' in txt:
        ok(txt.find('Find it on GetYourGuide') < txt.find('Contact'), "GetYourGuide comes before contacting the place (affiliates first)")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # the must-do's own sheet
    page.evaluate(f"__t.sheet('pedit', '{pk}')"); page.wait_for_timeout(500)
    b = page.locator('.sheet a[data-bkaway$="|GetYourGuide"]')
    ok(b.count() == 1, "the must-do's 'Not what you meant?' sheet has 'Find it on GetYourGuide'")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # a must-do Viator sells has no GetYourGuide link
    tk = tank[0]['k']
    page.evaluate(f"__t.sheet('itItem', '{tk}')"); page.wait_for_timeout(500)
    ok(page.locator('.sheet a[data-bkaway$="|GetYourGuide"]').count() == 0, "no GetYourGuide link next to a Viator listing that matches")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()


print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
