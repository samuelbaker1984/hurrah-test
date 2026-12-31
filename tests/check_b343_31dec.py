"""B343 (Samuel, 31 Dec 2026, 16:59; "claude/Affiliate scores - round by round.md"): each partner right at least nine times out of ten. One part for each of the points.
Shows, fixtures, products and prices are made up (Testville); only towns and clubs are real."""
import json, os, re, sys, datetime
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b338_31dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
SHEET = "k => { __t.st.arg = k; __t.sheet('pedit', k); }"
def ext(t): return next((x for x in t), None)
def overl(E): return E("__t.DIDX().flatMap(d => __t.evOver(d).map(([a, b]) => [d, a.it.n, a.h, b.it.n, b.h]))")
def tqsrv(PRODS, INFO):  # our tiqets function: products by search, and what it knows about each for the days asked
    def h(route):
        q = json.loads(route.request.post_data or '{}')
        if 'info' in q: r = {"source": "tiqets", "info": {i: (INFO[i](q['days']) if callable(INFO.get(i)) else INFO[i]) for i in q['info'] if INFO.get(i)}}
        else: r = {"source": "tiqets", "products": [{"title": t, "from": f, "rating": 4.6, "reviews": n, "minutes": 90, "url": f"https://www.tiqets.com/en/testville-c1/tickets-for-x-p{c}/?partner=x"} for c, t, f, n in PRODS]}
        route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
    return h
def vtsrv(PRODS, INFO):
    def h(route):
        q = json.loads(route.request.post_data or '{}')
        if 'info' in q: r = {"source": "viator", "info": {i: INFO[i](q.get('days') or []) for i in q['info'] if i in INFO}}
        else: r = {"source": "viator", "dest": {"id": "1", "name": q.get('where'), "km": 1}, "products": [{"code": c, "title": t, "from": f, "rating": 4.7, "reviews": n, "minutes": m, "km": 1, "url": f"https://www.viator.com/en-GB/tours/X/x/d1-{c}"} for c, t, f, n, m in PRODS]}
        route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
    return h
def vday(px, cur='GBP', frm=None, at=None, on=range(7)):  # a Viator product: its price on each weekday, and its start times
    P = (lambda d: px[DAY(d)]) if isinstance(px, dict) else (lambda d: px)
    return lambda ds: {"type": "PER_PERSON", "max": 20, "cur": cur, "from": frm or (min(px.values()) if isinstance(px, dict) else px), "sched": True, "opts": [{"t": "P", "d": [[1, None, P(ds[0]) if ds else 1]], "open": 20, "last": None, "on": [d for d in ds if DAY(d) in on], "pd": {d: [[1, None, P(d)]] for d in ds if DAY(d) in on}, "at": {d: at or [] for d in ds if DAY(d) in on}}]}
MUSTS = "__t.DAYS().map((d, i) => { const S = __t.daySched(i); return __t.dayItems(i).filter(([k, x]) => x.must).map(([k, x]) => ({k, d: i, iso: __t.dIso(i), n: x.n, n0: x.n0 || x.n, at: S[k] || '', p: x.p, s: x.s || '', i: x.i, ev: x.ev || null, url: x.aff ? x.aff.url : '', t: x.aff ? x.aff.title : '', free: !!x.free})); }).flat()"
def opn(page, E, k): E(SHEET, k); page.wait_for_timeout(1300); return J(page.inner_text('.sheet'))
def rows(page): return page.eval_on_selector_all('.sheet a[data-bkaway]', "L => L.map(a => [a.href, a.innerText.replace(/\\s+/g, ' ')])")
_via = via
def goV(brief, V=None, T=None, **k):
    global via
    if V: via = lambda PR, asked: V
    def rt(b, page): pass
    try:
        if T:
            global new_page; np = new_page
            def new_page(p, **kk):
                b, page, errs = np(p, **kk); c = page.context; o = c.route; c.route = lambda pat, h, **z: o(pat, T if 'tiqets' in str(getattr(pat, 'pattern', pat)) else h, **z); return b, page, errs
        r = go(brief, **({'PR': None} if V else {}), **k)
    finally:
        via = _via
        if T: new_page = np
    return r
with sync_playwright() as p:
    if part('1'):  # Skiddle: one event, one partner
        SK['comedy'] = [{"n": "Testville Laughs", "d": "2027-03-13", "t": "20:00", "min": 17, "max": 17}, {"n": "Testville Friday Laughs", "d": "2027-03-12", "t": "20:00", "min": 11, "max": 11}]
        for town in ('London', 'Edinburgh', 'York'):
            V = vtsrv([("84301P1", f"{town} Stand-up Comedy Night Show", 22, 900, 120), ("84302P1", f"{town} Comedy Club Tickets", 24, 300, 120)], {"84301P1": vday(22), "84302P1": vday(24)})
            b, page, errs, E = goV(f"Stag do for Tom in {town}, 10 of us, 12 to 15 March 2027, £600 each. A comedy night and a brewery tour.", V); page.wait_for_timeout(800); E("__t.render()"); m = next(x for x in E(MUSTS) if re.search('comedy|laugh', x['n0'] + x['n'], re.I))
            ok(m['ev'] and m['n'] == 'Testville Laughs' and (m['iso'], m['at'], round(m['p'])) == ('2027-03-13', '20:00', 17) and not m['url'], f"1 {town}: the plan's comedy is Skiddle's own ({m['n']} {m['iso']} {m['at']} £{m['p']} {m['url']})")
            opn(page, E, m['k']); R = rows(page); ok(R and all('skiddle.com' in h for h, _ in R[:1]) and '£17' in R[0][1] and not any('Book on Viator' in t for _, t in R), f"1 {town}: and its button is that show, at that price ({R[:2]})"); ok(not errs, f"1 {town}: no page errors ({errs[:2]})"); b.close()
        SK['comedy'] = []
        V = vtsrv([("84301P1", "Testville Stand-up Comedy Night Show", 22, 900, 120)], {"84301P1": vday(22)}); b, page, errs, E = goV("Stag do for Tom in Amsterdam, 10 of us, 12 to 15 March 2027, £600 each. A comedy night and a brewery tour.", V); m = next(x for x in E(MUSTS) if re.search('comedy', x['n0'], re.I)); opn(page, E, m['k']); R = rows(page); ok(m['url'] and R and '84301P1' in R[0][0], f"1: abroad, Viator's show with Viator's button ({m['n']}, {R[:1]})"); b.close()
    if part('2'):  # Skiddle club nights go in by themselves, Saturday first
        for town in ('Glasgow', 'Bristol', 'Leeds'):
            SK['club'] = [{"n": "Testville Friday Rave", "d": "2027-03-12", "t": "23:00", "end": "03:00", "min": 9, "max": 9}, {"n": "Testville Daytime Clubbing", "d": "2027-03-13", "t": "15:00", "end": "21:00", "min": 12, "max": 12}, {"n": "Testville Warehouse Party", "d": "2027-03-13", "t": "22:00", "end": "03:00", "min": 13, "max": 13}, {"n": "Testville Under 18s Night", "d": "2027-03-13", "t": "22:00", "min": 5, "max": 5}, {"n": "Sunday Leftovers", "d": "2027-03-15", "t": "22:00", "min": 5, "max": 5}]
            b, page, errs, E = go(f"Stag do for Tom in {town}, 8 of us, 12 to 15 March 2027, £600 each. A club night and go-karting."); L = E(MUSTS); m = next((x for x in L if x['ev']), None); ok(m and (m['n'], m['iso'], m['at'], round(m['p'])) == ('Testville Warehouse Party', '2027-03-13', '22:00', 13), f"2 {town}: a real club night by itself, on the Saturday ({m and (m['n'], m['iso'], m['at'], m['p'])}, {[x['n'] for x in L]})")
            A = E(EV); ok(not any('Superclub' in x['n'] or x['n'] == 'Then a club' for x in A if x['iso'] == '2027-03-13'), f"2 {town}: no “Superclub night” or second club left"); ok(not overl(E), f"2 {town}: nothing overlaps it ({overl(E)})")
            if m: opn(page, E, m['k']); R = rows(page); ok(R and 'skiddle.com' in R[0][0] and '£13' in R[0][1], f"2 {town}: its own button ({R[:1]})"); page.locator('.sheet [data-act="evSkPick"]').first.click(); page.wait_for_timeout(500); x = next(x for x in E(MUSTS) if x['ev']); ok((x['n'], x['iso']) == ('Testville Friday Rave', '2027-03-12'), f"2 {town}: and it can be swapped ({x['n']} {x['iso']})")
            ok(not errs, f"2 {town}: no page errors ({errs[:2]})"); b.close()
        b, page, errs, E = go("Hen do for Amy in Leeds, 8 of us, 12 to 15 March 2027, £600 each. A cocktail class and a pub crawl."); ok(not any(x['ev'] for x in E(MUSTS)), "2: a cocktail class or a pub crawl never becomes a club night"); r = E("['club night', 'Superclub night', 'a big night clubbing', 'cocktail class', 'strip club', 'comedy club', 'golf club', 'night out'].map(mm => __t.evK({must: true, mm, n: mm, s: 'Testville Social Club'}))"); ok(r == ['club', 'club', 'club', None, None, 'comedy', None, None], f"2: only what they asked for makes it one ({r})"); b.close()
        SK['club'] = []
    if part('3'):  # Skiddle prices and start times
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
        for e, px, w in (({"min": 22, "max": 22}, 22, '£22'), ({"min": 18, "max": 26}, 22, '£18 to £26, depending on the ticket'), ({"min": 10, "max": 135}, 10, 'from £10, and some tickets cost more'), ({"min": 18, "max": 135, "adult": True}, 18, '£18'), ({"min": None, "max": None}, 0, '')): r = E("e => __t.skPx(e)", e); ok(r['p'] == px and r['t'] == w, f"3: {e} is {w or 'no price'} ({r})")
        for n, t, w in (('TESTVILLE COMEDY - 7:30pm Show', '18:30', '19:30'), ('Late Show 10pm', '21:30', '22:00'), ('Testville Laughs', '19:00', '19:00'), ('Doors 7pm', '19:00', '19:00'), ('The 9am Club', '20:00', '20:00')): r = E("([n, t]) => __t.skTime({n, t})", [n, t]); ok(r['t'] == w and (r.get('doors') == t) == (t != w), f"3: “{n}”, doors {t}: starts at {w} ({r})")
        b.close(); SK['comedy'] = [{"n": "TESTVILLE COMEDY - 7:30pm Show", "d": "2027-02-12", "t": "18:30", "end": "21:00", "min": 10, "max": 135}]
        b, page, errs, E = go("Stag do for Tom in Leeds, 8 of us, 12 to 14 February 2027, £600 each. A comedy night and a cocktail class."); m = next(x for x in E(MUSTS) if x['ev']); ok(m['at'] == '19:30' and 'doors 18:30' in m['s'] and 'some tickets cost more' in m['s'], f"3: the plan has the show's time, its doors, and says the price can be more ({m['at']} {m['s']})"); ok(not overl(E), f"3: nothing of ours runs into it ({overl(E)})"); b.close(); SK['comedy'] = []
    if part('4'):  # only a time it sells that day
        ALL = lambda at, px=35: (lambda ds: {"on": ds, "px": {d: px for d in ds}, "at": {d: at for d in ds}, "max": 20, "next": ds[0]})
        for lab, brief, prods, at in (('early entrance', "Hen do for Amy in Barcelona, 10 of us, 16 to 19 April 2027, £900 each. Casa Batllo visit and cocktails.", [("990101", "Casa Batlló: Early Entrance Ticket", 38, 900)], ['08:30', '08:45']),
                                      ('chocolate', "Hen do for Amy in Vienna, 8 of us, 5 to 7 March 2027, £900 each. A chocolate workshop and cocktails.", [("990102", "Vienna: Chocolate Making Workshop", 40, 900)], ['10:30', '12:00', '13:30', '15:00', '16:30']),
                                      ('evening', "Hen do for Amy in Prague, 8 of us, 5 to 8 March 2027, £900 each. A classical concert and cocktails.", [("990103", "Prague: Classical Concert Ticket", 30, 900)], ['17:00', '19:00'])):
            b, page, errs, E = goV(brief, vtsrv([], {}), tqsrv(prods, {prods[0][0]: ALL(at)})); page.wait_for_timeout(700); E("__t.render()"); m = next((x for x in E(MUSTS) if x['url']), None); ok(m and m['at'] in at, f"4 {lab}: planned at a time it sells ({m and (m['n'], m['at'])}, {at})"); ok(not overl(E), f"4 {lab}: nothing runs into it ({overl(E)})"); ok(not errs, f"4 {lab}: no page errors ({errs[:2]})"); b.close()
        V = vtsrv([("84401P1", "Lisbon Sailing Trip", 40, 900, 120)], {"84401P1": vday(40, at=['14:30', '17:00'])}); b, page, errs, E = goV("Hen do for Amy in Lisbon, 8 of us, 5 to 8 March 2027, £900 each. A sailing trip and cocktails.", V); page.wait_for_timeout(500); m = next(x for x in E(MUSTS) if x['url']); ok(m['at'] in ('14:30', '17:00'), f"4: Viator's start times too ({m['n']} {m['at']})"); b.close()
    if part('5'):  # the sight itself first
        for lab, brief, T, V, want in (
            ('palace', "Hen do for Amy in Vienna, 8 of us, 5 to 8 March 2027, £900 each. Schonbrunn Palace and cocktails.", [("990201", "Schönbrunn Palace & Gardens: Entry Ticket + Guided Tour", 46, 1000), ("990202", "Schönbrunn Palace: Concert Ticket", 30, 3000)], [("84501P1", "Vienna: Schönbrunn Palace Gardens Private Guided Tour", 34, 900, 120), ("84502P1", "1 Hour Schonbrunn Palace Gardens Walking Tour", 11, 4000, 60)], 'p990201'),
            ('named', "Hen do for Amy in Athens, 8 of us, 5 to 8 March 2027, £900 each. Acropolis visit and cocktails.", [("990203", "Acropolis of Athens: Entry Ticket + Digital Guide", 31, 4500), ("990204", "Acropolis Museum: Skip The Line Ticket + Audio Guide", 21, 2300), ("990205", "Acropolis of Athens & Acropolis Museum: Guided Tour", 68, 60)], [], 'p990203'),
            ('museum', "Hen do for Amy in Paris, 8 of us, 5 to 8 March 2027, £900 each. Louvre visit and cocktails.", [("990206", "Louvre Museum: Dedicated Entry + Guided Tour", 59, 1200), ("990207", "Paris: Louvre Through the Centuries Guided VR Experience", 24, 300), ("990208", "Les Caves du Louvre: Guided Tour + Wine Tasting", 30, 200)], [], 'p990206')):
            b, page, errs, E = goV(brief, vtsrv(V, {c: vday(f) for c, _, f, _, _ in V}), tqsrv(T, {})); page.wait_for_timeout(700); E("__t.render()"); m = next((x for x in E(MUSTS) if x['url']), None); ok(m and want in m['url'], f"5 {lab}: the sight itself ({m and m['n']})")
            if m: opn(page, E, m['k']); t = ' '.join(x[1] for x in rows(page)); ok(not re.search(r'VR Exp|Concert|Gardens Private|Acropolis Museum: Skip|Caves', t), f"5 {lab}: nor under it ({t[:200]})")
            ok(not errs, f"5 {lab}: no page errors ({errs[:2]})"); b.close()
        b, page, errs = new_page(p, w=360, h=800); r = page.evaluate("""() => { const L = [{title:'Testy Tower: Entry'},{title:'Testy Tower Museum Ticket'},{title:'Testy Tower and Testy Tower Museum: Guided Tour'}]; const o = m => L.map(p => __t.sightOff({must:true, mm:m, n:m}, p, L)); return [o('Acropolis'), __t.sightW({must:true, mm:'a wine tasting'}), __t.sightW({must:true, mm:'Acropolis Museum'})]; }"""); ok(r[1] == [], f"5: an activity isn't a sight ({r})"); b.close()
    if part('6'):  # Tiqets couldn't say
        b, page, errs, E = goV("Hen do for Amy in Florence, 8 of us, 14 to 17 May 2027, £900 each. Uffizi Gallery and cocktails.", vtsrv([], {}), tqsrv([("990301", "Uffizi Gallery: Reserved Entry", 21, 900)], {})); page.wait_for_timeout(600); E("__t.render()"); m = next(x for x in E(MUSTS) if x['url']); ok('couldn’t check your dates' in m['s'], f"6: no answer: the plan says so ({m['s']})"); t = opn(page, E, m['k']); ok('couldn’t check your dates' in t and not re.search(r'pick \w+day', t), "6: and on its page, with no day to pick"); b.close()
        b, page, errs, E = goV("Hen do for Amy in Florence, 8 of us, 14 to 17 May 2027, £900 each. Uffizi Gallery and cocktails.", vtsrv([], {}), tqsrv([("990301", "Uffizi Gallery: Reserved Entry", 21, 900)], {"990301": lambda ds: {"on": ds, "px": {d: 24 for d in ds}, "at": {}, "max": 9, "next": ds[0], "group": True}})); page.wait_for_timeout(600); E("__t.render()"); m = next(x for x in E(MUSTS) if x['url']); ok('couldn’t check' not in m['s'] and round(m['p']) == 24, f"6: answered: its price that day ({m['s']} £{m['p']})"); b.close()
    if part('7'):  # a named club in a town nearby
        F0 = list(FIX); FIX += [fx('Sunderland', 'Testville Town', '2027-02-20', '15:00', 'Sunderland', 100), fx('Everton', 'Testville Rovers', '2027-02-20', '12:30', 'Liverpool', 60), fx('AC Monza', 'Testville Calcio', '2027-02-21', '15:00', 'Monza', 30), fx('Bayer 04 Leverkusen', 'Testville SV', '2027-02-20', '15:30', 'Leverkusen', 70), fx('Southampton', 'Testville Town', '2027-02-20', '15:00', 'Southampton', 45)]
        for town, club, n, px in (('Newcastle', 'Sunderland', 'Sunderland v Testville Town', 100), ('Manchester', 'Everton', 'Everton v Testville Rovers', 60), ('Milan', 'AC Monza', 'AC Monza v Testville Calcio', 30), ('Cologne', 'Leverkusen', 'Bayer 04 Leverkusen v Testville SV', 70), ('Bournemouth', 'Southampton', 'Southampton v Testville Town', 45)):
            b, page, errs, E = go(f"Stag do for Tom in {town}, 9 of us, 19 to 22 February 2027, £900 each. A {club} match and a pub crawl."); m = next((x for x in E(MUSTS) if x['ev']), None); ok(m and m['n'] == n and round(m['p']) == px, f"7: {club} from {town} ({m and (m['n'], m['p'])})"); b.close()
        b, page, errs, E = go("Stag do for Tom in Newcastle, 9 of us, 19 to 22 February 2027, £900 each. A Southampton match and a pub crawl."); m = next((x for x in E(MUSTS) if x['ev']), None); ok(not m, f"7: but never one hundreds of miles away ({m and m['n']})"); b.close(); FIX[:] = F0
        b, page, errs = new_page(p, w=360, h=800); r = page.evaluate("(() => { const C = __t.CLUBS || []; return C.filter(c => !__t.clubLL(c.city)).map(c => c.n + ' ' + c.city); })()"); ok(r == [], f"7: every club P1 sells has its town's position ({r})"); b.close()
    if part('8'):  # a match is never a place to stay
        F0 = list(FIX); FIX += [fx('Aston Villa FC', 'Testville Town', '2027-05-30', '16:00', 'Birmingham', 183)]
        for w in ('An Aston Villa match', 'The Villa match', 'Aston Villa v Testville'):
            b, page, errs, E = go(f"Stag do for Tom in Birmingham, 12 of us, 28 to 31 May 2027, £900 each. {w}, and a pub crawl."); m = next((x for x in E(MUSTS) if x['ev']), None); ok(m and m['i'] != 'bed' and (m['iso'], m['at']) == ('2027-05-30', '16:00'), f"8: {w}: at its own time ({m and (m['n'], m['i'], m['at'])})"); ok(not overl(E), f"8: {w}: nothing runs into it ({overl(E)})"); s = E("(() => { const x = __t.item('stay'); return x ? x.n : ''; })()"); ok(s and 'illa' not in s, f"8: {w}: and there's still somewhere to stay ({s})"); b.close()
        b, page, errs, E = go("Stag do for Tom in Marbella, 12 of us, 28 to 31 May 2027, £900 each. A villa with a pool and a pub crawl."); ok(re.search('villa', E("(() => { const x = __t.item('stay'); return x ? [x.n, x.s, x.mm].join(' ') : ''; })()"), re.I), "8: a villa to stay in still is"); b.close(); FIX[:] = F0
    if part('9'):  # Spabreaks: inside the deal's sessions, at today's prices
        for town, did, starts, px in (('Bristol', 24636, ('09:00', '14:00', '16:00'), 85), ('Liverpool', 23637, ('17:00',), 80), ('London', 29862, ('22:00',), 115), ('Birmingham', 30632, ('16:00',), 79)):
            b, page, errs, E = go(f"Hen do for Amy in {town}, 9 of us, 22 to 25 January 2027, £600 each. A spa day."); k = next(x['k'] for x in E(MUSTS) if re.search('spa', x['n0'], re.I)); E("([k, d]) => { __t.st.spaPick = {[k]: d}; __t.render(); }", [k, did]); m = next(x for x in E(MUSTS) if x['k'] == k); ok(m['at'] in starts and round(m['p']) == px, f"9 {town}: {m['n']} at {m['at']}, £{m['p']} ({m['s'][:70]})"); O = [o for o in overl(E) if did != 29862]; ok(not O, f"9 {town}: nothing overlaps it ({O})"); ok(not errs, f"9 {town}: no page errors ({errs[:2]})"); b.close()
        b, page, errs, E = go("Hen do for Amy in London, 9 of us, 22 to 25 January 2027, £2500 each. A spa day."); m = next(x for x in E(MUSTS) if re.search('spa', x['n0'], re.I)); ok('AIRE' not in m['n'] and m['at'] < '18:00', f"9: with plenty of budget, never moved up to a deal at 22:00 ({m['n']} {m['at']})"); b.close()
    if part('10'):  # Viator: own button, one price for that day, a play in the evening, a cruise on the water
        PX = {4: 90, 5: 75, 6: 60, 0: 95, 1: 88, 2: 88, 3: 88}
        for lab, brief, t, cur in (('pintxos', "Stag do for Tom in Bilbao, 8 of us, 26 February to 1 March 2027, £900 each. A pintxos food tour.", "Bilbao Pintxos Food Tour", 'EUR'), ('street food', "Stag do for Tom in Rome, 9 of us, 19 to 22 March 2027, £900 each. A street food tour.", "Rome Street Food Tour with Local Guide", 'EUR'), ('concert', "Hen do for Amy in Vienna, 8 of us, 5 to 8 March 2027, £900 each. A classical concert and cocktails.", "Vienna Classical Concert at Testville Hall", 'EUR'), ('stadium tour', "Hen do for Amy in London, 9 of us, 23 to 26 April 2027, £900 each. A stadium tour.", "Testville FC Stadium Tour", 'GBP'), ('cruise', "Hen do for Amy in London, 8 of us, 18 to 21 June 2027, £900 each. A river cruise.", "London Thames River Cruise", 'GBP')):
            fxr = .85 if cur == 'EUR' else 1; V = vtsrv([("84601P1", t, round(60 * fxr, 2), 900, 150), ("84699P1", "Testville Walking Tour", round(20 * fxr, 2), 900, 90)], {"84601P1": vday(PX, cur, at=['11:00', '18:30']), "84699P1": vday(20, cur)}); b, page, errs, E = goV(brief, V); page.wait_for_timeout(600); E("__t.render()"); m = next((x for x in E(MUSTS) if '84601P1' in x['url']), None); ok(bool(m), f"10 {lab}: the partner's own is the pick ({[(x['n'], x['free']) for x in E(MUSTS)]})")
            if m:
                w = round(PX[DAY(m['iso'])] * fxr); ok(abs(m['p'] - w) <= 1, f"10 {lab}: its price on {m['iso']} ({m['p']}, Viator {w})"); opn(page, E, m['k']); R = [x for x in rows(page) if '84601P1' in x[0]]; ok(R and re.search(rf'£{round(m["p"])}\b', R[0][1]), f"10 {lab}: its own button, at the same price ({R[:1]})")
            ok(not errs, f"10 {lab}: no page errors ({errs[:2]})"); b.close()
        for w in ('A West End play', 'a play', 'The opera'):
            b, page, errs, E = goV(f"Hen do for Amy in London, 10 of us, 10 to 13 September 2027, £900 each. {w} and an escape room.", vtsrv([("84602P1", "Testville the Play Theatre Tickets", 40, 900, 150)], {"84602P1": vday(40)})); m = ext(x for x in E(MUSTS) if 'escape' not in x['n0'].lower()); ok(m and (m['at'] >= '18:30' or m['at'] in ('14:30', '15:00')), f"10: {w} is in the evening ({m and (m['n'], m['at'])})"); b.close()
    if part('11'):  # nothing on top of a fixed event
        SK['comedy'] = [{"n": "Testville Laughs", "d": d, "t": "20:00", "end": "22:00", "min": 17, "max": 17} for d in ('2027-03-12', '2027-03-13', '2027-03-14')]; SK['gig'] = [{"n": "Testville Band", "d": d, "t": "18:30", "end": "21:30", "min": 17, "max": 17} for d in ('2027-03-12', '2027-03-13')]
        for town, m in (('London', 'A comedy night and a West End musical'), ('London', 'A gig, a comedy night and a ghost tour'), ('Leeds', 'A gig and a walking tour'), ('Manchester', 'Live music, a comedy night and a spa day')):
            b, page, errs, E = go(f"Hen do for Amy in {town}, 10 of us, 12 to 15 March 2027, £900 each. {m}."); page.wait_for_timeout(500); E("__t.render()"); L = E(MUSTS); ok(not overl(E), f"11 {town}, {m}: nothing overlaps ({overl(E)}; {[(x['n'], x['iso'][-2:], x['at']) for x in L]})"); ok(sum(bool(x['ev']) for x in L) >= 1, f"11 {town}: with the real events in"); ok(not errs, f"11 {town}: no page errors ({errs[:2]})"); b.close()
        SK['comedy'] = SK['gig'] = []
    if part('12'):  # Lovetovisit by what they asked for
        b, page, errs, E = go("Hen do for Amy in London, 8 of us, 18 to 20 June 2027, £900 each. A river cruise.")
        for mm, n, free, w in (('comedy night', 'The Big Testville Show', False, None), ('immersive experience', 'Jack the Ripper Walking Tour', False, 'immersive-experiences'), ('river cruise', 'Regent’s Canal towpath walk', True, 'boat-trips-and-cruises'), ('West End musical', 'Testville the Musical', False, 'musicals'), ('escape room', 'Testville Escape', False, 'escape-rooms'), ('stand-up', 'Laughs', False, None), ('ghost walk', 'Testville Ghosts', False, 'walking-tours')): r = E("([mm, n, free]) => (__t.ltvKind('a1_0', {must: true, mm, n, free, p: 20, i: 'star'}) || [])[1] || null", [mm, n, free]); ok(r == w, f"12: “{mm}” goes to {w or 'no page'} ({r})")
        b.close()
    if part('13'):  # the two smaller ones
        G = lambda i, n, la, lo: {"id": f"ChIJtest{i}xxxxxxxx", "name": n, "addr": "1 Test Street", "lat": la, "lon": lo, "type": "amusement_center", "types": ["amusement_center", "point_of_interest"]}
        b, page, errs, E = go("Stag do for Tom in Silverstone, 8 of us, 5 to 8 February 2027, £900 each. Go karting.", places={'kart': [G('k1', 'KartSim Racing Simulators', 51.508, -.128), G('k2', 'Testville Karting Track', 51.51, -.13)]}); L = E(MUSTS); ok(L and not re.search('Sim', L[0]['n'] + L[0]['s'] ), f"13: go-karting is never a simulator ({L and (L[0]['n'], L[0]['s'])})"); b.close()
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate; r = E("""() => { const q = () => __t.matchQ('Tottenham match', {name: 'Tottenham match'}); const s = __t.st; s.custWk = [{l: 'X12', y: 2027, m: 2, d: 12}]; s.date = 'X12'; const a = q(); s.date = null; s.d.day = null; const c = q(); return [a, /What day and time/.test(c)]; }"""); ok(r[0] == '' and r[1], f"13: the match's day isn't asked when the dates are exact, and is when they aren't ({r})"); b.close()
print('FAILED' if FAILS else 'all B343 checks passed'); [print(' -', f) for f in FAILS]; sys.exit(1 if FAILS else 0)
