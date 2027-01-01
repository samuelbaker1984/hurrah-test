"""B246 (21 Dec): Tiqets as a booking partner. Things Viator doesn't have are searched on Tiqets too; a Tiqets match shows
"Book on Tiqets" with the ticket's name and price, the commission line under it, and a link that carries only our partner ID.
What we send Tiqets is the search words and the place, never anything about the person or the stag or hen do.
Made-up products only (never Tiqets' or Google's real listings in this public repo). Run from the repo root with the server on 8765."""
import sys, re, json
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
tasked, vasked = [], []
TQ = [{'code': 'T1', 'title': 'Made-up Quad Safari Ticket', 'from': 48.5, 'rating': 4.6, 'reviews': 120, 'minutes': 120, 'city': 'Testville',
       'url': 'https://www.tiqets.com/en/testville-attractions-c1/tickets-for-made-up-quad-safari-p1/?partner=hurrah.-192456', 'll': None, 'tags': []},
      {'code': 'T2', 'title': 'Made-up Quad Bike Tour to the Coast', 'from': 55.0, 'rating': 4.2, 'reviews': 30, 'minutes': 180, 'city': 'Testville',
       'url': 'https://www.tiqets.com/en/testville-attractions-c1/tickets-for-made-up-quad-coast-p2/?partner=hurrah.-192456', 'll': None, 'tags': []},
      {'code': 'T3', 'title': 'Made-up Concentration Camp Memorial Quad Tour', 'from': 20.0, 'rating': 4.9, 'reviews': 10, 'minutes': 60, 'city': 'Testville',
       'url': 'https://www.tiqets.com/en/x/p3/?partner=hurrah.-192456', 'll': None, 'tags': []}]
mode = {'tq': 'on'}
def fake_tiqets(route):
    if route.request.method == 'OPTIONS': return route.fulfill(status=200, headers=H, body="ok")
    try: tasked.append(json.loads(route.request.post_data or '{}'))
    except Exception: tasked.append({})
    if mode['tq'] == 'off': return route.fulfill(status=503, content_type="application/json", headers=H, body='{"error":"not set up","setup":true}')
    q = tasked[-1].get('q', '').lower()
    prods = TQ if 'quad' in q or 'atv' in q else []
    route.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({'source': 'tiqets', 'dest': {'name': 'Testville'}, 'total': len(prods), 'products': prods}))
def fake_viator(route):
    if route.request.method == 'OPTIONS': return route.fulfill(status=200, headers=H, body="ok")
    try: vasked.append(json.loads(route.request.post_data or '{}'))
    except Exception: vasked.append({})
    prods = [{'code': 'V1', 'title': 'Made-up Pub Crawl with Free Shots', 'from': 21, 'rating': 5, 'reviews': 3, 'minutes': 180, 'url': 'https://www.viator.com/en-GB/tours/x/d955-V1'}]
    route.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '955', 'name': 'Mallorca', 'url': ''}, 'total': 1, 'products': prods, 'tried': []}))

def open_plan(p):
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), fake_viator)
    page.context.route(re.compile(r".*functions/v1/tiqets.*"), fake_tiqets)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.pass = false; __t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()")
    return b, page, errs

with sync_playwright() as p:
    b, page, errs = open_plan(p)
    ids = page.evaluate("__t.PARTNERS.map(P => P.id)")
    ok(ids == ['viator', 'tiqets'], f"Tiqets is the second booking partner after Viator ({ids})")
    t = page.evaluate("__t.tqTag('https://www.tiqets.com/en/a-p1/?partner=someone-else&utm_source=x&campaign=y')")
    ok(t == 'https://www.tiqets.com/en/a-p1/?partner=hurrah.-192456', f"every Tiqets link carries only our partner ID ({t})")
    ok(page.evaluate("__t.tqTag('https://www.tiqets.com/en/a-p1/')") == 'https://www.tiqets.com/en/a-p1/?partner=hurrah.-192456', "a link without one gets ours")
    for _ in range(60):
        c = page.evaluate("(() => { const it = __t.item('quad'); const c = __t.VTC[__t.vtKey('quad', it)]; return !!(c && c.done); })()")
        if c: break
        page.wait_for_timeout(250)
    ok(len(tasked) >= 1, f"quad biking was searched on Tiqets ({len(tasked)} searches)")
    keys = set(k for a in tasked for k in a)
    ok(keys <= {'q', 'where', 'country', 'cc', 'lat', 'lng', 'n'}, f"we send Tiqets only the search words, the place and its position ({sorted(keys)})")
    sent = json.dumps(tasked).lower()
    ok(not any(w in sent for w in ['@', 'organiser', '"name"', 'trip', 'user']), "nothing about the person or the trip goes to Tiqets")
    ord_ = page.evaluate("(() => { const it = __t.item('quad'); const c = __t.VTC[__t.vtKey('quad', it)]; return __t.ptMOrd(c, 'quad', it).map(P => P.id); })()")
    ok(ord_ == ['tiqets'], f"Tiqets has the quad tour, Viator doesn't (pub crawls aren't quad biking) ({ord_})")
    lst = page.evaluate("(() => { const it = __t.item('quad'); const c = __t.VTC[__t.vtKey('quad', it)]; return c.res.tiqets.list.map(x => x.title); })()")
    ok(not any('Concentration' in x for x in lst), f"places of atrocity are never offered, whichever partner lists them ({lst})")
    ok(page.evaluate("__t.ptNone('quad', __t.item('quad'))") is False, "so we don't send them to the supplier")
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=800)
    t = page.inner_text('.sheet')
    ok('See it on Tiqets' in t and 'Book on' not in t and 'Made-up Quad Safari Ticket' in t and ('£49' in t or '£48' in t), f"the item page shows Book on Tiqets with the ticket and its price ({t[:400]!r})")
    ok('We may earn a commission. Your price is the same.' in t, "with the commission line")
    hrefs = page.evaluate("[...document.querySelectorAll('.sheet a[href*=\"tiqets.com\"]')].map(a => [a.getAttribute('href'), a.getAttribute('rel'), a.dataset.bkaway])")
    ok(hrefs and all(h[0].endswith('?partner=hurrah.-192456') and 'sponsored' in (h[1] or '') and (h[2] or '').endswith('|Tiqets') for h in hrefs), f"the link is sponsored, carries only our partner ID and asks 'Did you book it?' on return ({hrefs})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()

    # Tiqets not set up (503): skipped, not a failure; quad biking goes to the supplier as before
    tasked.clear(); vasked.clear(); mode['tq'] = 'off'
    b, page, errs2 = open_plan(p)
    for _ in range(60):
        if page.evaluate("__t.ptNone('quad', __t.item('quad'))"): break
        page.wait_for_timeout(250)
    ok(page.evaluate("__t.ptNone('quad', __t.item('quad'))") is True, "with Tiqets not set up, nothing found means contact the supplier, as before")
    page.evaluate("__t.sheet('pedit', 'quad'); __t.ACT.ctOpen('quad')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('We looked on Viator for' in t and 'Tiqets' not in t, f"and the message names only the partners searched ({t[:300]!r})")
    ok(not errs2, f"no page errors {errs2[:2]}")
    b.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
