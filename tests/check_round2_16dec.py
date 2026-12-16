"""Random live tests, round 2 (16 Dec, wip-b150): fixes for what the round found.
Repeats: four Colosseum tours (Rome) and three whisky tours (Inverness) are the same thing; a Christmas market tour isn't offered in August.
Night: a jazz bar at "Gregory's Jazz Club" is a bar; "cocktail bars then a club" is bars, then the club step; a plain night out is a bar,
never a strip club; the club step is never a pub or a Wetherspoon; a strip club or rooftop bar must-do needs a venue that is one.
Order: each day reads in time order, after midnight last. Budget: must-do prices that land after the fill never leave the plan over
budget because of our own extras. Nothing for children on a stag or hen do; a farm park isn't a stay."""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_b150_b157_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'check_b150_b157_16dec.py', 'exec'))
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    E = page.evaluate
    E("__t.st.d.where = 'Rome'")
    sa = lambda a, c: E("([a, c]) => __t.sameAct(a, c)", [a, c])
    ok(sa('Colosseum, Roman Forum and Palatine Hill Guided Tour', 'VIP Colosseum Underground and Arena Floor') and sa('Colosseum Guided Tour with Private Tour Guide', 'Colosseum Roman Forum and Palatine Hill Small Group'), "repeats: two Colosseum tours are the same thing")
    ok(not sa('Rome Pasta and Tiramisu Class', 'Hike Along the Ancient Appian Way') and not sa('Rome Twilight Trastevere Food Tour', 'Vatican Museums and Sistine Chapel Tour'), "repeats: different sights aren't")
    E("__t.st.d.where = 'Inverness'")
    ok(sa('Distillery and Brewery Tour in Inverness', 'Private Whisky Tasting in Inverness') and sa('Private Whisky Tasting in Inverness', 'Legendary Northern Distilleries Tour'), "repeats: whisky tastings and distillery tours are one kind of thing")
    ok(not sa('Inverness City Highlights Walking Tour', 'Loch Ness and Outlander Sites Tour'), "repeats: the place's own name doesn't make two things the same")
    E("__t.st.d.month = 'August'")
    ok(E("__t.offSeason('Private York Christmas Market Tour') && !__t.offSeason('York Ghost Walk')"), "a Christmas market tour isn't offered in August")
    E("__t.st.d.month = 'December'")
    ok(not E("__t.offSeason('Private York Christmas Market Tour')"), "…but is in December")
    ok(E("__t.KIDSRE.test('Kids Escape Room') && !__t.KIDSRE.test('Escape Room Split')"), "nothing for children on a stag or hen do")
    cl = lambda o: E("o => __t.isClubIt(o)", o)
    ok(not cl({'n': 'Jazz bar', 'mm': 'Jazz bar', 's': "Gregory’s Jazz Club · 1 km", 'i': 'moon'}), "a jazz bar at a jazz club is a bar")
    ok(not cl({'n': 'Cocktail bars then a club', 'mm': 'Cocktail bars then a club', 's': 'Nocturno cocktail bar', 'i': 'moon'}), "'cocktail bars then a club' is bars, then the club step")
    ok(cl({'n': 'Club night', 'mm': 'Club night', 's': 'Epsylon · Nightclub', 'i': 'moon'}), "a club night is the club")
    bl = lambda e: E("e => __t.barLike(e)", e)
    cbl = lambda e: E("e => __t.clubLike(e)", e)
    ok(not bl({'n': 'Space Night Club - Stripclub Porto', 't': {'amenity': 'bar'}}) and bl({'n': 'Plano B', 't': {'amenity': 'bar'}}), "a plain night out is a bar, never a strip club")
    ok(not cbl({'n': 'The Peter Cushing', 't': {'amenity': 'nightclub', 'brand': 'Wetherspoon'}}) and not cbl({'n': "Courtney's Bar", 't': {'amenity': 'nightclub'}}) and cbl({'n': 'Epsylon', 't': {'amenity': 'nightclub'}}), "the club step is never a pub or a Wetherspoon")
    vn = lambda m, e: E("([m, e]) => { const v = __t.VNEED.find(([r]) => r.test(m)); return v ? v[1](e) : null; }", [m, e])
    ok(vn('Strip club', {'n': 'The Killarney Grand', 't': {'amenity': 'pub'}}) is False and vn('Strip club', {'n': 'Cica Cica Boom', 't': {'amenity': 'stripclub'}}), "a strip club must-do needs a strip club")
    ok(vn('Rooftop bar', {'n': "J.M. Reidy's", 't': {'amenity': 'pub'}}) is False and vn('Rooftop bar', {'n': 'Sky Bar Lisboa', 't': {'amenity': 'bar'}}) and vn('Rooftop bar', {'n': 'Hannigans Bar, Restaurant & Terrace', 't': {}}) is False, "a rooftop bar must-do needs a roof (round 4: a pub terrace isn't one)")
    # round 4: a named night must-do keeps no wrong venue, whatever gave it one
    E("(() => { __t.st.found = {place:'Killarney', town:'Killarney', night:[{n:'The Killarney Grand', t:{amenity:'pub'}}], pubs:[], acts:[], kind:{}}; __t.st.added[1] = (__t.st.added[1] || []).concat([{n:'Strip club', mm:'Strip club', must:true, i:'moon', sup:'The Killarney Grand', s:'The Killarney Grand · 1 km', p:15, found:true}]); __t.vneedCheck(); })()")
    r = E("__t.allItems().find(([k, x]) => x && x.mm === 'Strip club')[1]")
    ok(not r.get('sup') and r.get('ph'), f"round 4: Killarney's 'strip club' is never The Killarney Grand ({r.get('s')})")
    E("(() => { __t.st.added[1] = (__t.st.added[1] || []).filter(x => x.mm !== 'Strip club'); __t.st.found = null; })()")
    ok(E("__t.tKey('00:30') > __t.tKey('23:30') && __t.tKey('23:30') > __t.tKey('20:00')"), "after midnight counts as late")
    # round 3
    r = E("t => { const o = __t.parse(t); return {where: o.where, whereNew: o.whereNew}; }", "Hen do – Gemma\nWhere: Sorrento\nWhen: July, 3 nights\nWho: 7\nBudget: £300pp\nWants:\n- a pub crawl")
    ok(r['where'] == 'Sorrento' and r['whereNew'], f"round 3: 'Where: Sorrento' searches Sorrento, not the Majorca example ({r})")
    ok(E("__t.LAWNRE.test('WEST END AVE & BOWLING AVE WB') && __t.LAWNRE.test('Bowling Avenue') && !__t.LAWNRE.test('U7 Bowling')"), "round 3: a bus stop or street called Bowling is never bowling")
    ok(not cbl({'n': 'Flight Club Cheltenham', 't': {'amenity': 'nightclub'}}) and not cbl({'n': 'Broadway', 't': {'amenity': 'nightclub'}}), "round 3: a darts bar or a street is never the club")
    ok(vn('Rooftop bar', {'n': 'Rooftop Housing Group', 't': {}}) is False, "round 3: a housing association is never a rooftop bar")
    ok(vn('Strip club', {'n': 'The Killarney Grand', 't': {'amenity': 'pub', 'hurrah:kind': 'strip'}}) is False, "round 3: the kind we searched for doesn't make a pub a strip club")
    ok(vn('Strip club', {'n': 'Cica Cica Boom', 't': {'hurrah:gt': 'adult_entertainment_club night_club'}}), "round 3: Google's type says it's a strip club")
    E("__t.st.d.where = 'Split'")
    ok(sa('Private History Split Walking Tour', 'GROUP/ PRIVATE Walking History Tour of Split') and sa('The Best of Split Private Tour', 'Private History Split Walking Tour'), "round 3: two city tours are the same kind of thing")
    ok(not sa('Then a club', 'Brunch, then home') and not sa('Free morning', 'Free morning in the Old Town'), "round 3: 'then' and 'free' don't make two things the same")
    E("__t.st.d.month = 'August'")
    ok(E("__t.ptPick('aft', {n:'Festival', mm:'Festival', must:true, weak:true, p:60}, [{title:'Private York Christmas Market Festive Tour', g:2, rating:4.9, reviews:50, from:60, url:'https://www.viator.com/x'}]) == null"), "round 3: a Christmas tour is never the pick for an August festival")
    h = E("(() => { __t.st.found = {ll:[31.63, -8.0], cc:'ma', place:'Marrakech'}; __t.st.d.month = 'August'; return __t.sunsetH(); })()")
    ok(19.5 <= h <= 20.4, f"round 3: Marrakech's August sunset is about 20:00, not 21:15 ({h:.2f})")
    h = E("(() => { __t.st.found = {ll:[36.16, -86.78], cc:'us', place:'Nashville'}; __t.st.d.month = 'July'; return __t.sunsetH(); })()")
    ok(19.7 <= h <= 20.4, f"round 3: Nashville's July sunset is about 20:05 ({h:.2f})")
    E("__t.st.found = null; __t.st.d.month = 'June'")
    build(page, "Stag do in Lisbon, 8 of us, June, 3 nights, £700 each. Karaoke, a jazz bar and a night out")
    settle(page, E)
    for di in range(E("__t.DAYS().length")):
        ts = E("di => __t.dayItemsT(di).filter(([k]) => k !== 'stay').map(([k, it]) => __t.itTime(k, it))", di)
        keys = [E("t => __t.tKey(t)", t) for t in ts]
        ok(keys == sorted(keys), f"day {di + 1} reads in time order ({ts})")
    a = E(AUDIT)
    ok(a['pct'] <= 102, f"the plan isn't over budget because of our own extras ({a['pct']}%)")
    # a must-do's partner price lands after the fill: our extras make way
    E("""(() => { const L = __t.allItems().filter(([k, x]) => x && x.must && x.p >= 0); const [k, x] = L[0]; __t.st.swaps[k] ? __t.st.swaps[k] = {...x, p: x.p + 300} : null; })()""")
    E("__t.render()"); page.wait_for_timeout(400)
    a2 = E(AUDIT)
    fills = E("__t.allItems().filter(([k, x]) => x && (x.bFill || x.bUp)).length")
    ok(a2['pct'] <= 102 or fills == 0, f"after a dearer must-do price, our extras make way ({a2['pct']}%, {fills} extras left)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
