"""B168, second part (Samuel, 17 Dec 20:30): the plan showed, then changed within a second as partner picks and
the budget trim landed. Partner answers here arrive 1.5 s late; the plan must not change once it shows."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
VT = lambda c, t, f, r, n, m=120: {'code': c, 'title': t, 'from': f, 'currency': 'GBP', 'rating': r, 'reviews': n, 'minutes': m, 'url': f'https://www.viator.com/en-GB/tours/x/{c}'}
def viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    q = (json.loads(route.request.post_data or '{}').get('q') or '').lower()
    prods = []
    if 'kart' in q: prods = [VT('K1', 'Indoor Go Karting Race in Krakow', 95.0, 4.8, 300, 90)]
    elif 'cocktail' in q: prods = [VT('C1', 'Lisbon Cocktail Making Class', 70.0, 4.9, 210, 120)]
    elif 'boat' in q: prods = [VT('B1', 'Lisbon Boat Party on the Tagus', 60.0, 4.7, 400, 180)]
    elif 'night' in q or 'pub' in q or 'bar' in q: prods = [VT('N1', 'Krakow Pub Crawl with Free Shots', 25.0, 4.6, 900, 240)]
    else: prods = [VT('G1', 'Old Town Walking Tour', 20.0, 4.8, 500, 120), VT('G2', 'Shooting Range Experience', 85.0, 4.7, 250, 120)]
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'x', 'url': ''}, 'total': len(prods), 'products': prods, 'tried': []}))
SNAP = "JSON.stringify([__t.allItems().map(([k, it]) => [k, it.n, it.p]), Math.round(__t.share()), JSON.stringify(__t.st.affPick || {})])"
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    page.add_init_script("""(() => { const f = window.fetch; window.fetch = (u, o) => String(u).includes('functions/v1/viator') ? new Promise(r => setTimeout(r, 1500)).then(() => f(u, o)) : f(u, o); })();""")
    page.reload(); page.wait_for_timeout(800)
    E = page.evaluate
    for brief in ["Stag do for Tom in Krakow, 10 of us, May, 2 nights, £300 each. Go karting and a big night out.",
                  "Hen do for Amy in Lisbon, 10 of us, June, 3 nights, £400 each. A boat party and a cocktail class."]:
        E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
        E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
        for _ in range(250):
            if E("__t.st.screen") == 'plan': break
            page.wait_for_timeout(100)
        a = E(SNAP); page.wait_for_timeout(5000); E("__t.render()"); page.wait_for_timeout(300); c = E(SNAP)
        ok(E("__t.st.screen") == 'plan', f"{brief[:30]}: the plan shows")
        ok(E('JSON.stringify(__t.st.partnerAdded||[])') != '[]', f"{brief[:30]}: partner activities are already in the plan when it first shows")
        ok(a == c, f"{brief[:30]}: nothing changes in the 5 seconds after the plan shows ({'same' if a == c else 'changed'})")
        if a != c: print('  first:', a[:400]); print('  later:', c[:400])
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
