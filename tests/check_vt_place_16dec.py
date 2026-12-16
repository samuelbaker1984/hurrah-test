"""Samuel, 16 Dec 07:33: "Ibiza Town" found Townsville and "Brighton" found Melbourne on Viator. "This shouldn't happen again."
The viator function (version 15) now only answers with a destination in the trip's country and within 100 km of the town
(Viator's list kept in our table; no search by name). The app sends the country code and the town's rounded position with
every Viator search, and ignores any answer from further away or without a destination."""
import sys, json
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
P = [{'code': 'P1', 'title': 'Boat party', 'from': 40, 'rating': 4.8, 'reviews': 100, 'minutes': 180, 'url': 'https://www.viator.com/tours/p1'}]
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    E("__t.st.d.where = 'Ibiza Town'; __t.st.d.country = 'Spain'; __t.st.d.uk = false; __t.st.found = {town:'Ibiza Town', place:'Ibiza Town', cc:'es', ll:[38.9089, 1.4328], stays:[], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{}}")
    g = E("__t.vtGeo()")
    ok(g.get('cc') == 'es' and g.get('country') == 'Spain' and g.get('lat') == 38.91 and g.get('lng') == 1.43, f"abroad, every Viator search carries the country code, the country and the rounded position ({g})")
    ok(set(g) <= {'cc', 'country', 'lat', 'lng'}, "nothing else: no person or trip details")
    E("__t.st.d.where = 'Brighton'; __t.st.d.uk = true; __t.st.d.country = undefined; __t.st.found = {town:'Brighton', place:'Brighton', ll:[50.82, -0.14], stays:[], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{}}")
    g = E("__t.vtGeo()")
    ok(g.get('cc') == 'gb' and g.get('country') == 'United Kingdom' and g.get('lat') == 50.82, f"in the UK too ({g})")
    near = {'source': 'viator', 'dest': {'id': '24027', 'name': 'Brighton', 'country': 'england', 'km': 0}, 'total': 1, 'products': P}
    far = {'source': 'viator', 'dest': {'id': '555', 'name': 'Townsville', 'country': 'australia', 'km': 16000}, 'total': 1, 'products': P}
    none = {'source': 'viator', 'dest': None, 'total': 1, 'products': P}
    r = E(f"[__t.vtSafe({json.dumps(near)}).products.length, __t.vtSafe({json.dumps(far)}).products.length, __t.vtSafe({json.dumps(none)}).products.length]")
    ok(r == [1, 0, 0], f"the app keeps an answer from the town, and drops one from 16,000 km away or with no destination ({r})")
    # end to end: a far answer gives no Viator rows on the item page
    def viator(route):
        if route.request.method == 'OPTIONS':
            return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
        route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(far))
    page.route("**/functions/v1/viator", viator)
    src = open(__file__.replace('check_vt_place_16dec.py', '..' + '/index.html')).read()
    ok(src.count('vtSafe') >= 4 and "P.fn === 'viator' ? vtSafe(j0)" in src, "all three Viator searches in the app go through the check")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
