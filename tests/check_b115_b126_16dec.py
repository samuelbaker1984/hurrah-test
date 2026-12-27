"""B115–B126 (testing chat, 16 Dec 07:28–08:05; Samuel's "build", 08:06), the parts not covered by check_b108_b114_16dec.py:
B118 Viator first for empty slots, then extras where there's room and budget; never the same place twice; picks put back after the fit;
B119 Viator searched by activity and vibe first, "stag do"/"hen party" once, last; nothing for a couple when the group is bigger;
     no places of atrocity (live: Auschwitz and Third Reich tours were offered);
B120 a partner's own length; B121.1 must-dos never dropped; B121.2 events on their logical day (F1 race day, comedy Saturday 18:30;
     a match is never swapped for a Viator listing); B122 a named stay before the unnamed line; B123 meals only at restaurants;
B124 affiliate picks kept up to 10% over budget; B125 an over-full day that can't be fixed loses its newest extra.
Plans are built offline from the place library (map search blocked), Viator answers faked where needed."""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'check_b108_b114_16dec.py', 'exec'))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

QS = []
def VT(code, title, frm, rating, reviews, minutes=120):
    return {'code': code, 'title': title, 'from': frm, 'currency': 'GBP', 'rating': rating, 'reviews': reviews, 'minutes': minutes, 'url': f'https://www.viator.com/tours/{code}', 'image': None}
def viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    q = (json.loads(route.request.post_data or '{}').get('q') or '').lower(); QS.append(q)
    prods = [VT('K1', 'Krakow Old Town Walking Tour', 19, 4.8, 900, 150), VT('K2', 'Krakow Extreme Shooting Range', 23, 4.9, 600, 150),
             VT('K3', 'Auschwitz-Birkenau Guided Tour from Krakow', 16, 4.8, 5000, 420), VT('K4', 'Romantic Vistula Cruise for Two', 30, 4.9, 80, 60),
             VT('K5', 'Wieliczka Salt Mine Guided Tour', 16, 4.7, 3000, 270), VT('K6', 'Low rated thing', 10, 3.1, 30, 60)]
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '529', 'name': 'Krakow', 'url': '', 'country': 'poland', 'km': 1}, 'total': len(prods), 'products': prods, 'tried': []}))

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    E = page.evaluate
    # B119 search order, B118 slots and extras, B120 length
    D = build(page, "Stag do in Krakow, 12 of us, May, 3 nights, £500 each. Go karting and a big night out")
    for _ in range(40):
        if E("Object.values(__t.ALTC).some(c => !c.busy)"): break
        page.wait_for_timeout(250)
    page.wait_for_timeout(500)
    base = [q for q in QS if q in ('stag do', 'hen party')]
    other = [q for q in QS if q not in ('stag do', 'hen party') and 'kart' not in q and 'night' not in q]
    ok(base and other and QS.index(other[0]) < QS.index(base[0]), f"B119: activity and vibe searches come before \"stag do\" ({QS[:8]})")
    L = E("(Object.values(__t.ALTC).find(c => !c.busy) || {list: []}).list.map(x => x.title)")
    ok(not any(re.search(r'auschwitz|birkenau', t, re.I) for t in L), f"no places of atrocity ({L})")
    ok('Romantic Vistula Cruise for Two' not in L and 'Low rated thing' not in L, f"nothing for two people with a group of 12; nothing under 4 stars ({L})")
    E("__t.st.d.hi = 2000; __t.partnerFill((Object.values(__t.ALTC).find(c => !c.busy) || {list: []}).list)")
    sl = E("['quad', 'aft', 'free'].map(k => { const it = __t.item(k); return it ? [k, it.n, !!it.partner, !!it.must] : [k, null]; })")
    ok(any(x[2] for x in sl if not x[3]) or all(x[3] or x[1] is None for x in sl), f"B118: an empty activity slot takes a Viator activity before a map place ({sl})")
    ok(all(not x[2] for x in sl if x[3]), "B118: must-dos are never swapped for an extra")
    salt = E("__t.allItems().filter(([k, it]) => /salt mine/i.test(it.n) && it.partner).map(([k, it]) => __t.actDur(it))")
    ok(not salt or abs(salt[0] - 4.5) < 0.01, f"B120: Viator's 4½ hours for the salt mine tour ({salt})")
    ok(not E("__t.dayItems(__t.DAYS().length - 1).some(([k, it]) => it.partner)"), "B118/B115: no Viator extra on the last morning (its free thing comes first)")
    names = E("__t.allItems().map(([k, it]) => it.sup || it.n)")
    dup = [n for n in set(names) if names.count(n) > 1]
    ok(not dup, f"B118.5: never the same place twice ({dup})")
    # B118: extras only within the budget
    E("__t.st.d.hi = Math.round(__t.share() + __t.kittyPlan()) + 5; const L = (Object.values(__t.ALTC).find(c => !c.busy) || {list: []}).list; Object.keys(__t.st.added).forEach(d => { __t.st.added[d] = __t.st.added[d].filter(x => !x.partner); }); __t.partnerFill(L)")
    ok(E("__t.share() <= __t.planBudget() + 1 || __t.st.partnerAdded.length === 0"), f"B118: extras only where the budget has room ({E('Math.round(__t.share())')} of {E('__t.planBudget()')})")

    # B124: picks kept up to 10% over; beyond, the newest goes first and comes back if it fits after the fit
    E("""(() => { const pk = {n:'Test pick', sup:'Test pick', p:30, i:'bolt', h:2, found:true, partner:true, pAt: 1}; Object.keys(__t.st.added).forEach(d => { __t.st.added[d] = __t.st.added[d].filter(x => !x.partner); }); __t.st.added[2] = (__t.st.added[2] || []).concat([pk]); __t.st.partnerDropped = []; })()""")
    s0 = E("__t.share()"); E(f"__t.st.d.hi = {s0} / 1.05 + __t.kittyPlan(); __t.st.d.total = false; __t.st.autoFit = null; __t.autoFit()")
    ok(E("__t.allItems().some(([k, it]) => it.n === 'Test pick')"), "B124: a plan 5% over keeps its Viator pick")
    s1 = E("__t.share()"); E(f"__t.st.d.hi = {s1} / 1.3 + __t.kittyPlan(); __t.st.autoFit = null; __t.autoFit()")
    ok('Test pick' in (E("__t.st.partnerDropped") or []) or E("__t.share() <= __t.planBudget() * 1.1 + 1"), f"B124: 30% over, the Viator pick comes out first ({E('__t.st.partnerDropped')})")

    # B125: an over-full day that can't be fixed loses its newest extra
    E("""(() => { const x = (n, h) => ({n, s:'about 15 min by taxi from your stay', i:'bolt', p:20, h, found:true, partner:true}); const m = (n, h) => ({n, s:'about 15 min by taxi from your stay', i:'bolt', p:20, h, must:true, found:true});
      Object.keys(__t.st.added).forEach(d => { __t.st.added[d] = []; }); __t.st.added[2] = [m('Must A', 3), m('Must B', 3), x('Extra newest', 3)]; __t.st.added[1] = [m('Must C', 4), m('Must D', 3)]; __t.st.spreadDropped = []; __t.spreadPlan(); })()""")
    ok('Extra newest' in (E("__t.st.spreadDropped") or []) or not E("__t.busyDays().length"), f"B125: the newest extra comes out when nothing can move ({E('__t.st.spreadDropped')})")
    ok(all(E(f"__t.allItems().some(([k, it]) => it.n === '{n}')") for n in ['Must A', 'Must B', 'Must C', 'Must D']), "B121.1: must-dos are never taken out")

    # B121.2: events on their logical day
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    r = E("""(() => { __t.st.d = __t.parse('Stag do in Barcelona, 10 of us, June, 3 nights, £600 each'); __t.st.d.nights = 3;
      const f1 = {n:'Formula 1 Grand Prix', mm:'Formula 1', must:true, i:'star', found:true}; const cm = {n:'Comedy show', mm:'Comedy show', must:true, i:'star', found:true}; const fb = {n:'Football match', mm:'Football match', must:true, i:'star', found:true};
      return [__t.matchDay(f1), __t.matchDay(cm), __t.matchDay(fb), __t.DAYS().map(d => d[0])]; })()""")
    ok(r[3][r[0]] == 'Sunday' and r[3][r[1]] == 'Saturday' and r[3][r[2]] == 'Saturday', f"B121.2: F1 on race day (Sunday), comedy and football on Saturday ({r})")
    ok(not E("__t.affOk('a1_0', {n:'Liverpool match', mm:'Liverpool match', must:true, i:'star', p:70, found:true})"), "B121.2: a match is never swapped for a Viator listing (a stadium tour isn't the match)")

    # B122: a named stay before "we'll help you pick one"; hostel chains count as hostels
    ok(E("__t.styOfE({n:'Kick Ass Grassmarket', t:{name:'Kick Ass Grassmarket', 'hurrah:price':1}})") == 'hostel', "B122: Kick Ass Grassmarket is a hostel")
    E("""(() => { __t.st.found = {town:'Leeds', place:'Leeds', ll:[53.8, -1.55], stays:[{n:'Budget Inn Leeds', ll:[53.8, -1.55], km:0.5, t:{name:'Budget Inn Leeds', tourism:'hotel', stars:'2'}}], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{}}; __t.fitStay('hostel'); })()""")
    # 27 Dec (B130): Leeds hostels now use hostelz.com's city average (£28.50 a bed), so a 2-star hotel is about 50% dearer and stays out
    # (stayNear's price rule); B122 is checked in a town with no hostelz.com average
    ok(E("__t.item('stay').n") != 'Budget Inn Leeds', f"B130: in Leeds a 2-star hotel isn't swapped in for a hostel at half as much again ({E('__t.item(\"stay\").n')})")
    E("""(() => { __t.st.found = {town:'Wakefield', place:'Wakefield', ll:[53.68, -1.5], stays:[{n:'Budget Inn Wakefield', ll:[53.68, -1.5], km:0.5, t:{name:'Budget Inn Wakefield', tourism:'hotel', stars:'2'}}], food:[], cafes:[], night:[], pubs:[], acts:[], kind:{}}; __t.st.d = {...__t.st.d, where:'Wakefield'}; __t.fitStay('hostel'); })()""")
    ok(E("__t.item('stay').n") == 'Budget Inn Wakefield', f"B122: with no hostel found, the nearest named stay rather than the unnamed line ({E('__t.item(\"stay\").n')})")

    # B123: meals only at restaurants
    E("""(() => { const R = (n, t) => ({n, t: Object.assign({name:n}, t), ll:[50.06, 19.94], km:0.5}); __t.st.found = {town:'Krakow', place:'Krakow', ll:[50.06, 19.94], stays:[], night:[], pubs:[], acts:[], kind:{}, cafes:[R('WRT Karting cafe', {amenity:'cafe', sport:'karting'})],
      food:[R('WRT Karting', {amenity:'restaurant', leisure:'sports_centre'}), R('Pod Wawelem', {amenity:'restaurant'}), R('Morskie Oko', {amenity:'restaurant'})]}; __t.applyFound(); })()""")
    meals = E("['tapas', 'dinner', 'brunch'].map(k => (__t.item(k) || {}).sup || (__t.item(k) || {}).n)")
    ok(not any(m and 'Karting' in m for m in meals), f"B123: no dinner or brunch at a karting track ({meals})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
