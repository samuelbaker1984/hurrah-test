"""B81 (Samuel, 15 Dec 20:27): when the map match has nothing in common with the must-do (the potato museum at a food-tour agency,
like the cocktail class at an ice bar), the best Viator option of that kind becomes the pick from the start, even above our estimate,
and the plan no longer points at the unrelated place. Reuses the Belfast set-up of check_aff_mustdo_12dec."""
import os, re, json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_aff_mustdo_12dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'check_aff_mustdo_12dec.py', 'exec'))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

def viator(route):  # noqa: F811 (replaces the set-up's: the potato museum is on Viator, at more than our estimate)
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    q = (json.loads(route.request.post_data or '{}').get('q') or '').lower()
    prods = [VT('T1', 'Tank Driving Experience near Belfast', 135.0, 4.8, 120)] if 'tank' in q else [VT('P1', 'Potato Museum Visit and Tasting, Belfast', 95.0, 4.6, 3)] if 'potato' in q or 'museum' in q else []
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Belfast', 'url': ''}, 'total': len(prods), 'products': prods, 'tried': []}))

with sync_playwright() as p:
    browser, page, errs = build(p)
    wait_partners(page)
    its = page.evaluate("__t.allItems().map(([k, it]) => ({k, n: it.n, n0: it.n0 || '', aff: it.aff ? it.aff.title : '', sup: it.sup || '', ll: it.ll || null, s: it.s || ''}))")
    pot = [x for x in its if 'potato' in (x['n0'] or x['n']).lower()]
    ok(pot and pot[0]['aff'] == 'Potato Museum Visit and Tasting, Belfast', f"the weakly matched must-do becomes the Viator option ({pot[:1]})")
    ok(pot and 'Taste & Tour' not in pot[0]['sup'] + pot[0]['s'] and not pot[0]['ll'], "and the unrelated food-tour place is gone from it")
    tank = [x for x in its if 'tank' in (x['n0'] or x['n']).lower()]
    ok(tank and tank[0]['aff'] == 'Tank Driving Experience near Belfast', "tank driving still picks its Viator listing")
    if pot:
        page.evaluate(f"__t.sheet('pedit', '{pot[0]['k']}')"); page.wait_for_timeout(500)
        t = page.inner_text('.sheet')
        ok('Book on Viator' in t or 'Potato Museum Visit' in t, "its page opens on booking it on Viator")
        ok('Yes, that' not in t and 'Not what you meant' not in t, "no confirm step (B80)")
    ok(not errs, f"no page errors ({errs[:2]})")
    browser.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
