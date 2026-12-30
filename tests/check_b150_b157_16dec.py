"""B150–B157 (random live tests, 16 Dec; Samuel ~18:00 "Build now, for tomorrow"):
B150 with budget to spare the plan keeps adding and upgrading Viator options until nothing else fits (30 options weighed, not 5);
B151 gay bars, karaoke, rooftop bars and the like are night things, on the main night, never the day they leave;
B152 the club step is a real nightclub; B153 a sunset trip goes on the first evening; B154 Change tabs: no snack bars, the place as typed;
B155 lawn bowls is never bowling; B156 word reader: no "Up show", "Accessible" or "Chloe in Kotor"; a drag show isn't a drag brunch;
"Who: 9" is the headcount; "Sten do for Connor and Chloe" names both. Plans are built offline from the place library, Viator faked."""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'check_b108_b114_16dec.py', 'exec'))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
def VT(code, title, frm, rating, reviews, minutes=120):
    return {'code': code, 'title': title, 'from': frm, 'currency': 'GBP', 'rating': rating, 'reviews': reviews, 'minutes': minutes, 'url': f'https://www.viator.com/tours/{code}', 'image': None}
T = ['Tuk Tuk Tour of Alfama', 'Sintra and Cascais Private Day Tour', 'Lisbon Food and Wine Walking Tour', 'Surf Lesson at Carcavelos', 'Fado Show with Dinner', 'Private Yacht Charter Lisbon',
     'Arrabida Jeep Safari', 'Lisbon Street Art Tour', 'Cooking Class with Market Visit', 'Kayak Tour on the Tagus', 'Helicopter Flight over Lisbon', 'Sidecar Tour of Lisbon', 'Wine Tasting in Setubal',
     'Electric Bike Tour', 'Segway Belem Tour', 'Paddleboard Session', 'Coasteering Adventure', 'Pottery Workshop Lisbon', 'Photography Walk', 'Fishing Trip from Cascais', 'Escape Game Lisbon',
     'VIP Sailing Experience', 'Port Wine Masterclass', 'Dolphin Watching in Setubal', 'Horse Riding on the Beach', 'Graffiti Workshop', 'Puppet Museum Visit', 'Quad Biking Sintra Hills', 'Golf Lesson Estoril', 'Chocolate Workshop']
P = [VT(f'X{i}', t, 30 + (i * 37) % 260, 4.6 + (i % 4) / 10, 100 + i, [90, 120, 180, 240][i % 4]) for i, t in enumerate(T)]
def viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Lisbon', 'url': '', 'country': 'portugal', 'km': 1}, 'total': len(P), 'products': P, 'tried': []}))
def settle(page, E):
    for _ in range(40):
        if E("Object.values(__t.ALTC).some(c => !c.busy)"): break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1500)
AUDIT = """(() => { const b = __t.planBudget(), sh = __t.share(); const inP = __t.allItems().map(([k, it]) => [it.n0 || it.n, it.aff && it.aff.title].filter(Boolean).join(' ')); const L = []; Object.values(__t.ALTC || {}).forEach(c => (c.list || []).forEach(x => L.push(x)));
  const last = __t.DAYS().length - 1; const room = __t.DAYS().map((d, di) => __t.dayCap(di) - __t.dayLoad(di)); const pN = di => __t.dayItems(di).filter(([k, it]) => it.partner).length;
  const fit = L.filter(x => !inP.some(t => __t.sameAct(t, x.title) || t === x.title) && sh + (+x.from || 0) <= b + 1 && room.some((r, di) => di !== last && (di !== 0 || (!pN(0) && (x.minutes || 120) <= 120)) && pN(di) < 3 && __t.dayItems(di).filter(([k, it]) => __t.bigIt(k, it)).length < 2 && r >= (x.minutes || 120) / 60 + 0.5)); /* Samuel, 22 Dec: at most two big activities a day */
  return {b, sh: Math.round(sh), pct: Math.round(sh / b * 100), fit: fit.map(x => x.title), seen: L.length}; })()"""
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    E = page.evaluate
    # B156 word reader
    rd = lambda t: E("t => { const o = __t.parse(t); return {must: o.must, n: o.n, name: o.name}; }", t)
    r = rd("Hen do for Hannah in Krakow, 13 people, April, 2 nights. A yoga session, a stand-up show and a catamaran trip.")
    ok('Up show' not in r['must'] and any('Stand-up' in m or 'Comedy' in m for m in r['must']), f"B156: a stand-up show is one must-do ({r['must']})")
    r = rd("We're planning Tyler and Fran's sten do in Belgrade. We'd like a drag show and paintball. We have one wheelchair user, so it needs to be accessible.")
    ok('Drag show' in r['must'] and not any('ccessib' in m for m in r['must']), f"B156: a drag show, and no 'Accessible' must-do ({r['must']})")
    r = rd("Sten do for Connor and Chloe in Kotor, 30 people, July, 1 night. A silent disco and golf.")
    ok(not any(' in Kotor' in m for m in r['must']) and r['name'] == 'Connor and Chloe', f"B156: no 'Chloe in Kotor'; both names ({r})")
    r = rd("Hen do – Rosie\nWhere: Sheffield\nWhen: September, 2 nights\nWho: 9\nBudget: about £2000 a head")
    ok(r['n'] == 9, f"B156: 'Who: 9' is the headcount ({r['n']})")
    # B155, B152
    ok(E("__t.LAWNRE.test('Tarleton Bowling and Social Club') && __t.LAWNRE.test('Bowling Pavillion') && __t.LAWNRE.test('Knighton and Clarendon Park Conservative Club') && !__t.LAWNRE.test('Lane7 Bowling')"), "B155: lawn bowls and social clubs are never bowling or a nightclub; ten-pin is")
    # B151: night things
    ok(E("__t.isNightIt({n:'Gay bar', i:'star'}) && __t.isNightIt({n:'Karaoke', i:'star'}) && __t.isNightIt({n:'Rooftop bar', i:'star'}) && !__t.isNightIt({n:'Paintball', i:'bolt'})"), "B151: gay bar, karaoke and a rooftop bar are night things")
    build(page, "Stag do in Lisbon, 8 of us, June, 2 nights, £2000 each. Karaoke, a gay bar and a sunset cruise")
    settle(page, E)
    days = E("__t.DAYS().map((d, di) => __t.dayItems(di).map(([k, it]) => [k, __t.itTime(k, it), it.n, !!it.partner]))")
    last = len(days) - 1
    print('days', days, E("__t.st.d.must"))
    for nm in ['Karaoke', 'Gay bar']:
        where = [(di, x[1]) for di, d in enumerate(days) for x in d if x[2].lower().startswith(nm.lower())]
        ok(where and all(di != last and (t or '00') >= '19' for di, t in where), f"B151: {nm} in the evening, not the day they leave ({where})")
    # B150: budget used until nothing else fits
    a = E(AUDIT)
    ok(a['seen'] > 5, f"B150: more than 5 Viator options weighed ({a['seen']})")
    ok(a['pct'] >= 85 or not a['fit'], f"B150: {a['pct']}% of the budget used, and nothing else that fits is left out ({a['fit'][:4]})")
    # 2 nights → 3 nights
    two = a['pct']
    E("__t.st.sheet = null; __t.st.screen = 'playback'; __t.render()"); page.wait_for_timeout(500); E("__t.ACT.whenNights(3)"); page.wait_for_timeout(300)
    page.locator('[data-act="toPlan"]').first.click(); page.wait_for_timeout(600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count(): page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click()
    for _ in range(60):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(300)
    settle(page, E)
    a3 = E(AUDIT)
    ok(a3['pct'] >= 85 or not a3['fit'], f"B150: after changing to 3 nights, {a3['pct']}% used (was {two}%), nothing that fits left out ({a3['fit'][:4]})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
