"""B136–B149 (Samuel, 16 Dec 12:14–13:48; "build", 13:52): his Albufeira test on v132 and Lisbon test on the GitHub test app (v138).
B136 page 2 never asks "Did you mean something else?"; other readings sit under Change. B137 the budget buys a dearer stay, never a fake upgrade;
Google's top price level is 5-star. B138 spare budget goes on bigger Viator options first. B139 never two versions of the same activity.
B141 Find another doesn't offer what's in the plan or a copy of the thing being changed. B142 a plain "Night out" is covered by named night
things; the night runs dinner, bars, club. B143 a plain night out is two steps, bars then a club. B144 the arrival day takes one partner activity.
B145 meal must-dos only at restaurants. B148, B149 Change opens tabs, starting on the kind being changed; empty tabs say so.
Plans are built offline from the place library (map search blocked), with Viator answers faked."""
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
P = [VT('L1', 'Lisbon Highlights: Private Tuk Tuk Tour Adventure Sightseeing', 38, 5.0, 400, 60), VT('L2', 'True Private Tuk Tuk Tour: Discover Lisbon with a Local!', 38, 5.0, 300, 120),
     VT('L3', 'Private Lisbon Sightseeing Tuk-Tuk Tour: Alfama, Belém & More', 38, 4.9, 500, 120), VT('L4', 'Lisbon: LUXURY Catamaran Sunset and Wine cruise', 55, 5.0, 900, 120),
     VT('L5', 'Lisbon Food and Wine Walking Tour', 75, 4.9, 2000, 180), VT('L7', 'Lisbon Surf Lesson', 60, 4.9, 700, 180), VT('L8', 'Lisbon Pub Crawl', 25, 4.8, 900, 180), VT('K9', 'Krakow Pub Crawl with Free Shots', 20, 4.7, 3000, 240)]
def viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Lisbon', 'url': '', 'country': 'portugal', 'km': 1}, 'total': len(P), 'products': P, 'tried': []}))
def settle(page, E):
    for _ in range(40):
        if E("Object.values(__t.ALTC).some(c => !c.busy)"): break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1200)
html = open(os.path.join(HERE, '..', 'index.html'), encoding='utf-8').read()
ok('Did you mean something else?`' not in html, "B136: page 2 no longer asks \"Did you mean something else?\"")

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    E = page.evaluate
    # B142: merging on page 2 and in the plan
    for L, want in [(['Night out', 'Club night'], ['Club night']), (['Night out'], ['Night out']), (['The Strip night out', 'Night out'], ['The Strip night out']),
                    (['Sunset bars', 'Night out'], ['Sunset bars', 'Night out']), (['Big night out', 'Bairro Alto street bars', 'Superclub night'], ['Bairro Alto street bars', 'Superclub night'])]:
        got = E(f"__t.dedupeMusts({json.dumps(L)})")
        ok(got == want, f"B142: {L} → {got}")
    # B136: other readings under Change
    ok('could also mean' in E("(__t.st.d = Object.assign(__t.st.d || {}, {unclear:[{m:'The Strip night out', asked:'the Strip night out', alts:['Strip club']}]}), __t.unclearAlt('The Strip night out'))"), "B136: Change shows \"It could also mean\" with the other readings")
    # Lisbon (Samuel's test)
    build(page, "Stag do in Lisbon, 10 of us, June, 2 nights, £600 each. Bairro Alto street bars, a club night, a group dinner and a night out")
    settle(page, E)
    days = E("__t.DAYS().map((d, di) => __t.dayItems(di).map(([k, it]) => [k, __t.itTime(k, it), it.n, it.sup || '', !!it.partner, !!it.must]))")
    allit = [x for d in days for x in d]
    ok(not any(re.fullmatch(r'(big |good )?night out', x[2], re.I) for x in allit), f"B142: no plain Night out row when the brief names night things ({[x[2] for x in allit if 'night' in x[2].lower()]})")
    sat = days[1]; tm = lambda pat: next((x[1] for x in sat if re.search(pat, x[2], re.I)), None)
    din, bars, club = tm(r'^dinner|group dinner'), tm(r'street bars'), tm(r'club')
    ok(din and bars and club and din < bars < club, f"B142: dinner, then bars, then the club ({din}, {bars}, {club})")
    tuk = [x for x in allit if re.search(r'tuk', x[2], re.I)]
    ok(len(tuk) <= 1, f"B139: at most one tuk-tuk tour ({[x[2] for x in tuk]})")
    ok(sum(1 for x in days[0] if x[4]) <= 1, f"B144: one partner activity at most on the arrival day ({[x[2] for x in days[0] if x[4]]})")
    pa = E("__t.st.partnerAdded || []")
    ok('Lisbon Food and Wine Walking Tour' in pa, f"B138: with budget to spare the bigger Viator option is picked ({pa})")
    ok(E("__t.sameAct('Benagil Caves Visit with Dolphins Watching from Albufeira', 'Dolphins Search and Benagil Caves from Albufeira')") and E("__t.sameAct('Albufeira Dreamer Boat Trip', 'Benagil Caves Visit with Dolphins Watching')") and not E("__t.sameAct('Albufeira Jet Ski Safari', 'Benagil Caves boat trip')"),
       "B139 as extended by B184 (Samuel, 17 Dec 18:21): Benagil trips are the same activity, and any boat trip is one kind; jet skiing isn't a boat trip")
    # B145, B137
    ok(not E("__t.mealOk({n:'Gallery Club - Night Club Lisbon', t:{amenity:'restaurant'}})") and E("__t.mealOk({n:'Taberna da Rua das Flores', t:{amenity:'restaurant'}})"), "B145: a nightclub is never a meal; a restaurant is")
    ok(E("__t.styOfE({n:'Grand Hotel', t:{tourism:'hotel', 'hurrah:price':4}})") == 'h5', "B137: Google's top price level reads as 5-star")
    E("(() => { const sc = __t.item('stay'); __t.st.found.stays = __t.st.found.stays.filter(e => e.n === sc.sup); __t.st.autoFit = null; __t.st.d.hi = 2000; })()")
    p0 = E("Math.round(__t.item('stay').p)"); E("__t.autoUp()")
    rows = E("(__t.st.autoFit || {rows: []}).rows")
    ok(['Stay', 'nicer'] not in rows or E("Math.round(__t.item('stay').p)") > p0, f"B137: no 'nicer stay' unless the stay really costs more ({rows})")
    # B148, B149: tabs
    def tabs(k):
        E(f"__t.sheet('pedit', '{k}'); __t.ACT.peView('alt')"); page.wait_for_timeout(500)
        return page.locator('[data-act=tabTo]').all_inner_texts(), page.locator('[data-act=tabTo][aria-selected=true]').all_inner_texts()
    keys = {x[2]: x[0] for x in allit}
    t, on = tabs(keys.get('Superclub night') or [x[0] for x in allit if re.search('club', x[2], re.I)][0])
    ok(t[1:] == ['Bars and pubs', 'Clubs'] and t[0].startswith('Events') and on == ['Clubs'], f"B148: night tabs, opening on Clubs for a club ({t}, {on})")
    t, on = tabs(keys['Bairro Alto street bars'] if 'Bairro Alto street bars' in keys else keys.get('Bairro alto street bars'))
    ok(on == ['Bars and pubs'], f"B148: street bars open on Bars and pubs ({on})")
    t, on = tabs('stay'); ok(t == ['Hotels', 'Apartments', 'Hostels'] and on == ['Hotels'], f"B149: stay tabs ({t}, {on})")
    t, on = tabs('dinner'); ok(t == ['Restaurants', 'Food experiences', 'Casual'] and on == ['Restaurants'], f"B149: dinner tabs ({t}, {on})")
    t, on = tabs('brunch'); ok(t == ['Brunch cafés', 'Bottomless brunch', 'Something else first'], f"B149: brunch tabs ({t})")
    vk = next(x[0] for x in allit if x[4])
    t, on = tabs(vk); ok(t == ['Same kind', 'Other activities', 'Free and local'] and on == ['Same kind'], f"B149: activity tabs ({t}, {on})")
    E(f"__t.ACT.tabTo('{vk}|other')"); page.wait_for_timeout(300)
    other = page.locator('[data-act=tabPick]').evaluate_all("bs => bs.map(b => b.closest('.row').querySelector('.t').textContent)")
    plan_t = [x[2] for x in E("__t.DAYS().map((d, di) => __t.dayItems(di).map(([k, it]) => [k, '', it.n]))") for x in x]
    ok(not any(o in plan_t for o in other) and sum(1 for o in other if re.search('tuk', o, re.I)) <= 1, f"B141: Other activities has nothing already in the plan and one of each kind ({other})")
    E(f"__t.ACT.tabTo('{vk}|ev')"); E("__t.ACT.tabTo('stay|apt')"); E("__t.sheet('pedit', 'stay'); __t.ACT.peView('alt'); __t.ACT.tabTo('stay|apt')"); page.wait_for_timeout(300)
    ok('near Lisbon' in page.locator('[data-act=tabTo]').first.locator('xpath=../following-sibling::div[1]').inner_text() or page.locator('[data-act=tabPick]').count() > 0, "B148: an empty tab says so")
    n0 = E("__t.item('dinner').sup")
    E("__t.sheet('pedit', 'dinner'); __t.ACT.peView('alt')"); page.wait_for_timeout(300)
    if page.locator('[data-act=tabPick]').count():
        page.locator('[data-act=tabPick]').first.click(); page.wait_for_timeout(300)
        ok(E("__t.item('dinner').sup") != n0, f"B149: Use this replaces the dinner ({n0} → {E('__t.item(\"dinner\").sup')})")
    # B143: a plain night out is two steps
    build(page, "Stag do in Krakow, 12 of us, May, 3 nights, £500 each. Go karting and a big night out")
    settle(page, E)
    nd = E("__t.DAYS().map((d, di) => __t.dayItems(di).filter(([k, it]) => k === 'night' || it.clubStep).map(([k, it]) => [k, __t.itTime(k, it), it.n, it.sup]))")
    two = [d for d in nd if len(d) == 2]
    ok(two and two[0][0][1] < two[0][1][1] and two[0][1][2] == 'Then a club', f"B143: bars, then a club the same night ({nd})")
    ok(two and 'Pub Crawl' in str(two[0][0][3]), f"B142: a found night event (Viator pub crawl) takes the bars step ({nd})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
