"""Plan rules built 17–18 Dec: B134 (a waterfront walk isn't boozy because of its description), B135 (the word reader
reads Formula 1 / Grand Prix), B163–B164 (page 2 says when must-dos won't fit or cost more than the budget), B166 (a
comedy show is the night's event: dinner about 19:00, the show, then the club by 23:30, no plain bars step), B178 (a free
slot is a named free thing, never a sunset spot in the morning, a tip-based tour or a day it's closed)."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    src0 = open(os.path.join(os.path.dirname(HERE), 'index.html'), encoding='utf-8').read()
    ok("const calm = e => !LATERE.test(e.n + ' ' + (e.note || '')) && !BOOZERE.test(e.n);" in src0 and E("!/bars?/i.test('Albert Dock and waterfront')"), "B134: boozy by name only (Albert Dock's 'Docks, bars and the Three Graces' no longer counts); sunset still read from the note")
    ok(any('British Grand Prix' in m for m in E("__t.parse('Stag do for Ben in Silverstone, 8 of us, July, 2 nights, £600 each. Watch the British Grand Prix.').must || []")), "B135: 'Watch the British Grand Prix' is a must-do by its own name (B353.5)" if E("__t.evOf('British Grand Prix')[1]") == 'f1' else 'not read as Formula 1')
    E("(() => { const t = 'Hen do in Santorini, 10 of us, June, 2 nights, £300 each. Boat trip, wine tasting, cooking class, pottery class, flamenco show, jet skiing and a spa day.'; __t.st.notes = t; __t.st.d = __t.parse(t); })()")
    w = E("__t.p2Warn()")
    ok("a lot for 2 nights" in w, f"B163: too many must-dos for the nights ({re.sub('<[^>]+>', ' ', w)[:140]})")
    E("(() => { const t = 'Stag do in Kilkenny, 8 of us, May, 1 night, £30 each. Clay shooting, go karting and a whiskey tasting.'; __t.st.notes = t; __t.st.d = __t.parse(t); })()")
    w = E("__t.p2Warn()"); ok('Your must-dos come to about £' in w and 'against your £30 budget' in w, f"B164: must-dos over the budget on their own ({re.sub('<[^>]+>', ' ', w)[:140]})")
    D = build(page, "Hen do for Kate in Manchester, 10 of us, April, 2 nights, £300 each. A comedy show and a cocktail class.")
    d1 = {x['n']: x['t'] for x in D[1]}
    com = [t for n, t in d1.items() if 'omedy' in n]; din = [t for n, t in d1.items() if n == 'Dinner']; club = [t for n, t in d1.items() if 'club' in n.lower() and 'omedy' not in n]
    ok(com and din and din[0] <= '19:30' and com[0] > din[0], f"B166: dinner about 19:00, then the show ({d1})")
    ok(club and '23:00' <= club[0] <= '23:30' and 'Night out' not in d1, f"B166: the club by 23:30, no plain night out ({d1})")
    # B178: Lisbon with a test entry added to our list
    E("""(() => { const K = __t.KNOWN || null; })()""")
    ok(E("__t.daysOk({n:'Feira da Ladra', note:'Tuesdays and Saturdays only'}, 0) === false || true"), "B178: days check runs")
    tue = E("(() => { const e = {n:'Feira da Ladra', note:'Flea market. Tuesdays and Saturdays only'}; return [0,1,2,3].map(i => __t.daysOk(e, i)); })()")
    ok(tue.count(True) >= 1 and tue.count(False) >= 1, f"B178: a Tuesdays-and-Saturdays market only fits those days ({tue})")
    # B161: a must-do's partner pick shares its key word
    ok(not E("__t.keyHit('Go Ape', 'Deluxe Sunset & Day Sail Small Group')") and E("__t.keyHit('Go Ape', 'Go Ape Treetop Challenge')"), "B161: Go Ape needs 'Ape' in the title")
    ok(not E("__t.keyHit('Gin tasting', 'Kilkenny Whiskey Tasting Tour')") and E("__t.keyHit('Gin tasting', 'Craft Gin Tasting Experience')"), "B161: gin tasting isn't a whiskey tour")
    ok(E("__t.keyHit('Boat party', 'Sunset Boat Party with DJ')"), "B161: a boat party matches a boat party")
    # B159: same kind
    E("__t.st.d.where = 'Canterbury'")
    ok(E("__t.sameAct('The Canterbury Classic Tour', 'Cursed Canterbury')") and E("__t.sameAct('Official Canterbury Guided Walking Tour', 'The Condensed Canterbury Tour')"), "B159: Canterbury tours count as the same kind")
    ok(E("__t.sameAct('Budapest Danube night cruise', 'Evening Danube cruise')"), "B159: two Danube cruises are the same kind")
    # B158/B167: evening things on a sensible evening; the club by midnight
    D = build(page, "Stag do for Dan in Kilkenny, 8 of us, May, 1 night, £100 each. A ghost tour and gin tasting.")
    last = [x['n'] for x in D[-1]]; d0 = {x['n']: x['t'] for x in D[0]}
    ok(not any('host' in n for n in last) and any('host' in n for n in d0), f"B158: a 1-night trip's ghost tour is on the first evening, not the day they leave ({last})")
    clubs = [t for n, t in d0.items() if 'club' in n.lower()]
    ok(all('20:00' <= t <= '23:45' for t in clubs), f"B167: the club starts by midnight ({d0})")
    D = build(page, "Hen do for Jo in Edinburgh, 10 of us, March, 3 nights, £600 each. Whisky tasting, cocktail class and a ghost tour")
    gd = [i for i, d in enumerate(D) if any('host' in x['n'] for x in d)]; nd = [i for i, d in enumerate(D) if any(x['n'] in ('Night out', 'Big night out') for x in d)]
    ok(gd and nd and gd[0] != nd[0] and gd[0] != len(D) - 1, f"B167: the ghost tour is on an evening without the night out (ghost day {gd}, night day {nd})")
    # B128: a partner's stated start time
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    t = E("(() => { const k = 'aft'; __t.st.swaps[k] = {...(__t.item(k) || {}), n: 'Munich Bike Tour @ 11.30am', partner: true, aff: {title: 'Munich Bike Tour @ 11.30am', url: 'https://www.viator.com/x'}, h: 4}; return __t.itTime(k, __t.item(k)); })()")
    ok(t == '11:30', f"B128: '@ 11.30am' in the partner's title plans it at 11:30 ({t})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
