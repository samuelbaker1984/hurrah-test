"""B192–B195 (Samuel, 18 Dec 08:21–08:22, Cardiff stag screenshots: "it gave me three or four different walking tours… One of
the rules we've embedded in this is to not offer the same thing twice unless someone has asked for it, why is that not working?").
B193: one sweep over the whole plan, run last, keeps the must-do walking tour and takes out every other walking tour, partner picks
included, refilling the room with a different kind of activity."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
WALKS = ["Cardiff Private Walking Tour with a Local", "Cardiff Castle to Cybermen: A Self-Guided Walk with Doctor Who",
         "2.5 hour Walking and Tasting Tour in Cardiff", "Cardiff Highlights Guided Walking Tour", "Cardiff Ghost and History Walk"]
OTHER = ["Cardiff Axe Throwing Experience", "Cardiff Bay Rib Ride", "Welsh Whisky Tasting in Cardiff", "Cardiff Escape Room Challenge"]
def prods(q):
    ql = (q or '').lower(); L = []
    for i, t in enumerate(WALKS + OTHER):
        L.append({"title": t, "url": f"https://www.viator.com/tours/Cardiff/x/d{100+i}-{5000+i}P{i}?pid=P00000&mcid=42383", "from": 20 + i * 5, "rating": 4.7, "reviews": 120, "minutes": 120, "code": f"{5000+i}P{i}"})
    if 'walk' in ql or 'guided' in ql or 'tour' in ql: L = L[:5] + L[5:]
    return L
def viator(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if isinstance(body.get('meet'), list):
        meet = {c: ({"gid": "ChIJmeet" + c} if i % 2 == 0 else {"n": "Start point", "addr": "1 Test Street, Cardiff", "ll": [51.481, -3.179]}) for i, c in enumerate(body['meet'])}
        route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({"meet": meet})); return
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({"products": prods(body.get('q')), "total": 9, "dest": {"id": 1234, "name": "Cardiff", "km": 2}}))
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), viator)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/place-names.*"), lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({"places": {i: {"n": "x", "lat": 51.482, "lon": -3.181} for i in json.loads(r.request.post_data or '{}').get('ids', [])}})))
    page.context.route(re.compile(r".*cdnjs.cloudflare.com/ajax/libs/leaflet/.*"), lambda r: r.fulfill(status=404, body=''))
    D = build(page, "Stag do for Tom in Cardiff, 10 of us, May, 3 nights, £400 each. A guided walking tour, go karting, a strip club and a night out.")
    page.wait_for_timeout(1500)
    names = [x['n'] for d in D for x in d]
    walks = [n for n in names if re.search(r'walk(?:ing)? tour|guided walk|self-guided|walking and tasting|history walk', n, re.I)]
    ok(len(walks) <= 1, f"B193: one walking tour in the plan, the must-do ({walks})")
    ok(E("__t.allItems().some(([k, it]) => it && it.must && /walk|tour|guided/i.test((it.mm || '') + ' ' + it.n))"), "B193: the must-do walking tour is kept")
    print('   plan:', names)
    # B192: the strip club is the night's event; the plain night out is covered by it; club after; no clash warning
    di = next(i for i, d in enumerate(D) if any(re.search(r'strip', x['n'], re.I) for x in d))
    day = D[di]; dn = [x['n'] for x in day]
    ok(not any(re.match(r'(?:big |good )?night out$', n, re.I) for n in dn), f"B192: no plain 'Night out' row beside the strip club ({dn})")
    sc = next(x for x in day if re.search(r'strip', x['n'], re.I)); cl = [x for x in day if x['n'] == 'Then a club']
    key = lambda t: (int(t[:2]) + (24 if int(t[:2]) < 6 else 0)) * 60 + int(t[3:5]) if t and re.match(r'\d\d:\d\d', t) else -1
    ok(cl and key(sc['t']) < key(cl[0]['t']) and key(cl[0]['t']) <= key('23:45'), f"B192: dinner, the strip club, then the club ({[(x['n'], x['t']) for x in day]})")
    ok(not E(f"__t.clashesOn({di}).length"), f"B192: no 'at about the same time' warning that night ({E(f"__t.clashesOn({di}).map(c => c[0].n + ' / ' + c[1].n)")})")
    # B193: the sweep catches a repeat put in by any step
    E("(() => { const d = 1; __t.st.added[d] = (__t.st.added[d] || []).concat([{n: 'Cardiff Ghost and History Walk', i: 'bolt', partner: true, p: 15, h: 1.5, found: true}]); })()")
    ok(E("__t.noRepeats()") >= 1 and not E("__t.allItems().some(([k, it]) => it && /Ghost and History Walk/.test(it.n))"), "B193: a walking tour added later by any step is taken out by the sweep")
    # B194: a market found for an activity slot is free to walk round, not a priced sight
    m = E("JSON.stringify(__t.fItem('act', {n: 'Cardiff Indoor Market', t: {tourism: 'attraction', name: 'Cardiff Indoor Market'}, ll: [51.48, -3.18]}))")
    m = json.loads(m) if m and m != 'null' else {}
    ok(m.get('n') == 'Cardiff Indoor Market' and m.get('p') == 0 and m.get('free') and 'Free to walk round' in m.get('s', ''), f"B194: 'Cardiff Indoor Market · Free to walk round', no 'Sightseeing:' or £7 ({m.get('n')}, {m.get('p')})")
    # B195: Viator activities get their meeting point on the map; Google ones keep only the ID and the position
    E("__t.ACT.wmOpen()"); page.wait_for_timeout(2500)
    P = json.loads(E("JSON.stringify(__t.wmapPins(null))"))
    vt = [x for x in P['pins'] if x.get('mp')]
    ok(len(vt) >= 1 and 'Meeting point' in page.inner_text('#view'), f"B195: Viator activities pinned at their meeting point ({[x['n'] for x in vt]})")
    ok(E("__t.allItems().filter(([k, it]) => it && it.mg).every(([k, it]) => it.mgAt && !it.meetName)"), "B195: a Google meeting point keeps its place ID and position only, with the date for the 30-day rule")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
