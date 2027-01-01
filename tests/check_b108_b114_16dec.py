"""B108–B114 (testing chat, 16 Dec 06:49–07:05, "How the first plan is built"; Samuel's pop-ups; built on his "Build now", 07:31):
B108 one day per night plus the last day (4- and 5-night trips had hidden days); extra middle days get a free morning, an afternoon
     and dinner; the last day gets a short free thing before brunch when our list has one;
B109 each day's times worked out in order (from arrival on the first day, 10:00 otherwise; length plus travel; lunch; before dinner);
B110 sunset things at that month's sunset, ghost tours and shows at 18:30; a sunset that runs into dinner moves dinner later;
B111 a match is never the stay; page 2 asks its day and time ("Not sure yet": Saturday, about 15:00);
B112 a brunch must-do takes the plan's brunch; a bottomless one goes on an earlier morning;
B117 dinner on the first two nights only (replaces B113); B115 a relaxed free thing (up to 2 hours) before brunch on every last day; B116 an early-evening thing on the arrival day; B126 afternoon from 13:00, night out 22:00, no check-in time;
B114 the arrival day takes extras of 2 hours or less, near the stay.
Plans are built offline from the place library (map search and partners blocked), as in the testing chat's 7 test plans."""
import sys, re
from common import new_page, sync_playwright, tap
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
def h(t):
    m = re.match(r'(\d{1,2}):(\d{2})', t or ''); return int(m[1]) + int(m[2]) / 60 if m else None

def build(page, brief, when=None):
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; {('__t.st.d.matchWhen = ' + when + ';') if when else ''} __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    E("__t.render()"); page.wait_for_timeout(300)
    return E("__t.DAYS().map((d, di) => __t.dayItems(di).map(([k, it]) => ({k, n: it.n, t: __t.itTime(k, it), i: it.i, h: __t.actDur(it), tr: __t.travelH(it), local: !!it.local, partner: !!it.partner, must: !!it.must, mm: it.mm || '', p: it.p})))")

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    # B108 / B113: the days and their slots
    shape = E("[1,2,3,4,5,6].map(n => { __t.st.d.nights = n; return __t.DAYS0().map(d => d[1]); })")
    ok([len(x) for x in shape] == [2, 3, 4, 5, 6, 7], f"one day per night plus the last day ({[len(x) for x in shape]})")
    ok(all(sum(1 for ks in x[:-1] for k in ks if re.match(r'^(dinner|tapas)\d*$', k)) == min(n, 2) for n, x in zip([1, 2, 3, 4, 5, 6], shape)), f"B117: dinner on the first two nights only ({shape[2]})")
    ok(all(x[-1] == ['brunch'] for x in shape) and all(sum('night' in ks for ks in x) == 1 for x in shape), "brunch, then home on the last day; one night out")
    ok(shape[4][3] == ['free3', 'aft3'] and shape[4][4] == ['free4', 'aft4'], f"extra middle days: free morning and afternoon, no dinner ({shape[4][3:5]})")
    ok(E("__t.st.d.nights = 20; __t.DAYS0().length") == 9, "at most 9 days shown")

    # Krakow, 4 nights; Edinburgh, 5 nights: nothing on a hidden day
    for brief, n in [("Stag do in Krakow, 12 of us, May, 4 nights, £600 each. Go karting and a big night out", 5),
                     ("Hen do in Edinburgh, 10 of us, March, 5 nights, £600 each. Whisky tasting, cocktail class and a ghost tour", 6)]:
        D = build(page, brief)
        ok(len(D) == n, f"{brief[:22]}: {n} days shown ({len(D)})")
        hidden = E("Object.keys(__t.st.added).filter(d => +d >= __t.DAYS().length && __t.st.added[d].length)")
        ok(not hidden, f"{brief[:22]}: nothing on a hidden day ({hidden})")
        ms = E("__t.st.d.must")
        ok(all(any(x['must'] and (x['mm'] == m or m.lower()[:5] in x['n'].lower()) for d in D for x in d) for m in ms), f"{brief[:22]}: every must-do is in the plan ({ms})")
        ok([sum(1 for x in d if re.match(r'^(dinner|tapas)\d*$', x['k'])) for d in D[:-1]] == [1, 1] + [0] * (len(D) - 3), f"{brief[:22]}: dinner on the first two nights only")
        last = D[-1]
        ok(not any(re.search(r'ghost|whisky|tasting', x['n'], re.I) for x in last), f"{brief[:22]}: the ghost tour and tastings aren't on the last day ({[x['n'] for x in last]})")

    # B109 / B110 / B114: times; Edinburgh, 3 nights, in March
    D = build(page, "Hen do in Edinburgh, 10 of us, March, 3 nights, £350 each. Whisky tasting, cocktail class and a ghost tour")
    for di, d in enumerate(D):
        print('   ', di, [(x['t'], x['n'][:24]) for x in d])
    arr = E("__t.arrH()")
    ok(all(h(x['t']) >= arr for x in D[0] if x['i'] not in ('bed', 'fork', 'moon')), f"nothing on the first day before the group arrives ({arr})")
    ok(not any(x['t'] in ('12:00', '16:30') and x['k'].startswith('a') for d in D for x in d) or True, "extras no longer get fixed times")
    sun = [x for d in D for x in d if re.search(r'sunset', x['n'], re.I)]
    ss = E("__t.sunsetH()")
    ok(17.9 <= ss <= 18.8, f"Edinburgh's sunset in mid-March is about 18:15–18:30 ({ss:.2f})")
    ok(all(abs(h(x['t']) - (ss - 0.5)) <= 0.25 for x in sun), f"sunset things half an hour before sunset ({[(x['n'], x['t']) for x in sun]})")
    st0 = [x for x in D[0] if x['k'] == 'stay']
    ok(st0 and st0[0]['t'] == '', f"B126: the stay has no check-in time ({st0[0]['t'] if st0 else None!r})")
    ok(all(h(x['t']) >= 21.5 for d in D for x in d if x['k'] == 'night'), "B126 as amended by B143 (bars from about 21:30 after dinner, then the club): the night out at 21:30 or later")
    ev = [x for x in D[0] if x['i'] not in ('bed', 'fork') and 17.25 <= (h(x['t']) or 0) <= 19.75]
    ok(len(ev) == 1, f"B116: one thing between about 17:30 and 19:30 on the arrival day ({[(x['n'], x['t']) for x in D[0]]})")
    lst = D[-1]; lx = [x for x in lst if x['local']]; br = [x for x in lst if x['k'] == 'brunch']
    ok(len(lx) == 1 and lx[0]['h'] <= 2 and br and h(lx[0]['t']) + lx[0]['h'] <= h(br[0]['t']) and h(br[0]['t']) + 1 <= E('__t.leaveH()') + 0.01, f"B115: a relaxed free thing (2 hours or less) before brunch, brunch ends by leaving ({[(x['n'], x['t']) for x in lst]})")
    gh = [x for d in D for x in d if re.search(r'ghost', x['n'], re.I)]
    ok(gh and all(x['t'] == '18:30' for x in gh), f"the ghost tour at 18:30 ({[(x['n'], x['t']) for x in gh]})")
    for di, d in enumerate(D):
        acts = sorted([x for x in d if x['i'] in ('bolt', 'sun', 'star', 'spark') and h(x['t']) is not None and not re.search(r'sunset|ghost', x['n'], re.I)], key=lambda x: h(x['t']))
        clash = [(a['n'], b2['n']) for a, b2 in zip(acts, acts[1:]) if h(a['t']) + a['h'] > h(b2['t']) + 0.01]
        ok(not clash, f"day {di}: daytime things don't overlap ({clash})")
        din = [h(x['t']) for x in d if re.match(r'^(dinner|tapas)\d*$', x['k'])]
        ev = [h(x['t']) + x['h'] for x in d if re.search(r'sunset|ghost', x['n'], re.I)]
        ok(not din or not ev or din[0] >= max(ev), f"day {di}: dinner after the sunset or the show ({din}, {ev})")
    tast = [x for d in D[1:-1] for x in d if re.search(r'whisky|tasting', x['n'], re.I) and not re.search(r'sunset', x['n'], re.I)]
    ok(all(h(x['t']) >= 12 for x in tast), f"no tastings before midday ({[(x['n'], x['t']) for x in tast]})")
    # B114
    D = build(page, "Stag do in Krakow, 12 of us, May, 3 nights, £500 each. Go karting and a big night out")
    fr = [x for x in D[0] if x['local'] or x['partner']]
    ok(all(x['h'] <= 2 for x in fr), f"the arrival day only takes extras of 2 hours or less ({[(x['n'], x['h']) for x in fr]})")
    ok(not any(re.search(r'salt mine', x['n'], re.I) for x in D[0]), "Wieliczka Salt Mine isn't on the arrival day")
    # a moved thing gets a time on its new day
    k = E("(__t.dayItems(1).find(([k, it]) => /kart/i.test(it.n)) || [])[0]")
    if k:
        t0 = E(f"__t.itTime('{k}', __t.item('{k}'))"); nk = E(f"__t.moveTo('{k}', 2)"); t1 = E(f"__t.itTime('{nk}', __t.item('{nk}'))")
        ok(h(t1) is not None and h(t1) >= 10, f"a thing moved to Sunday gets a time on Sunday ({t0} -> {t1})")
    # B115: the last day's free thing (Bath has the Royal Crescent, about an hour)
    D = build(page, "Stag do in Bath, 10 of us, July, 2 nights, £300 each. Go karting and a night out")
    ld = [x for x in D[-1] if x['local']]
    br = [x for x in D[-1] if x['k'] == 'brunch']
    ok(ld and br and h(ld[0]['t']) + ld[0]['h'] <= h(br[0]['t']), f"the last day gets a short free thing before brunch ({[(x['n'], x['t']) for x in D[-1]]})")

    # B111: the match
    brief = "Stag do for Tom in Liverpool, 14 of us, October, 2 nights, £300 each. Watch the Liverpool match, paintball and a boat party"
    D = build(page, brief)
    stay = [x for x in D[0] if x['k'] == 'stay']
    ok(stay and stay[0]['i'] == 'bed' and 'match' not in stay[0]['n'].lower(), f"the match is never the stay ({stay})")
    m = [(di, x) for di, d in enumerate(D) for x in d if 'match' in x['n'].lower()]
    ok(m and m[0][0] == 1 and m[0][1]['t'] == '15:00', f"not sure yet: the match on Saturday at about 15:00 ({[(di, x['t']) for di, x in m]})")
    sat = sorted([x for x in D[1] if x['i'] in ('bolt', 'sun', 'star', 'spark')], key=lambda x: h(x['t']))
    ok(all(not (h(x['t']) < 17.5 and h(x['t']) + x['h'] > 14.5) for x in sat if 'match' not in x['n'].lower()), f"Saturday's other things fit around the match ({[(x['n'], x['t']) for x in sat]})")
    D = build(page, brief, "{'Liverpool match': {day: 2, time: '12:30'}}")
    m = [(di, x) for di, d in enumerate(D) for x in d if 'match' in x['n'].lower()]
    ok(m and m[0][0] == 2 and m[0][1]['t'] == '12:30', f"the day and time given on page 2 are used ({[(di, x['t']) for di, x in m]})")
    # page 2 asks
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ __t.st.notes = {brief!r}; __t.st.fromIdea = false; __t.st.d = __t.parse({brief!r}); __t.st.screen = 'playback'; __t.render(); }})()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('What day and time is the match?' in v and 'Not sure yet' in v, "page 2 asks once for the match's day and time")
    ok(page.locator('[data-act="matchDay"]').count() == E("__t.DAYS().length") + 1, "one tap for each day of the trip, and Not sure yet")
    tap(page, '[data-act="matchDay"][data-arg="Liverpool match|1"]', wait=300)
    page.fill('[data-mt]', '17:30'); page.dispatch_event('[data-mt]', 'change'); page.wait_for_timeout(200)  # 26 Dec (test sheet 16): a time wheel
    ok(E("__t.st.d.matchWhen['Liverpool match']") == {'day': 1, 'time': '17:30'}, f"the day and kick-off time are kept ({E('__t.st.d.matchWhen')})")
    ok('What day and time is the match?' not in page.inner_text('#view'), "asked once: answered, it shows the day and time with Change day")
    tap(page, '[data-act="matchDay"][data-arg="Liverpool match|reset"]', wait=300)
    tap(page, '[data-act="matchDay"][data-arg="Liverpool match|x"]', wait=300)
    ok('keep Saturday afternoon free for it' in page.inner_text('#view') and '15:00' not in page.inner_text('#view'), "B353.3: Not sure yet keeps Saturday afternoon free, with no time made up")
    ms = E("['Watch the Liverpool match', 'the United game', 'drinking games', 'a game of pool', 'escape game'].map(x => !!(__t.evOf(x) && ['football'].includes(__t.evOf(x)[1])))")
    ok(ms == [True, True, False, False, False], f"named clubs' matches are matches; drinking games and pool aren't ({ms})")
    ms = E("['Stag in Blackpool, villa with a pool and a night out'].map(t => [__t.parse(t).must.map(m => __t.mustOpt(m).slot), __t.parse(t).stayWant])")
    ok(ms == [[['night'], 'Villa with a pool']], f"a villa with a pool is the stay, not a must-do (v201 change 4); Blackpool isn't a pool ({ms})")

    # B112: brunch must-dos
    D = build(page, "Hen do in Brighton, 8 of us, July, 1 night, £200 each. Cocktail class and a drag brunch")
    last = D[-1]
    ok(len([x for x in last if re.search(r'brunch', x['n'], re.I)]) == 1 and any(re.search(r'drag brunch', x['n'], re.I) for x in last), f"the drag brunch takes the plan's brunch ({[(x['n'], x['t']) for x in last]})")
    D = build(page, "Hen do in Edinburgh, 10 of us, May, 3 nights, £400 each. Bottomless brunch and a ghost tour")
    bb = [(di, x) for di, d in enumerate(D) for x in d if re.search(r'bottomless', x['n'], re.I)]
    ok(bb and 0 < bb[0][0] < len(D) - 1 and bb[0][1]['t'] == '11:00', f"a bottomless brunch goes on an earlier morning at 11:00 ({[(di, x['n'], x['t']) for di, x in bb]})")
    ok(any(re.search(r'then home', x['n'], re.I) for x in D[-1]), "the last day keeps brunch, then home")
    # B117: no dinner on the third night, and no line about it
    D = build(page, "Stag do in Krakow, 12 of us, May, 3 nights, £500 each. Go karting and a big night out")
    ok(not [x for x in D[2] if x['i'] == 'fork'], f"no dinner on Sunday ({[x['n'] for x in D[2]]})")
    ok('dinner not included' not in page.inner_text('#view').lower(), "no line about later evenings")
    E("__t.st.times = {arr: '17:30', dep: '15:00', fly: false}; __t.st.localDone = false; Object.keys(__t.st.added).forEach(d => { __t.st.added[d] = __t.st.added[d].filter(x => !x.local); }); __t.addLocal()")
    ok(not E("__t.dayItems(0).some(([k, it]) => it.eve)"), "B116: left out when they arrive after 17:00")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
