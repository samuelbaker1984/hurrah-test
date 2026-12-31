"""B338 (Samuel, 31 Dec 2026, 09:51; "claude/Affiliate and event tests - 10 per partner (31 Dec).md"): partners and events. One part for each of the ten points.
Fixtures, shows and prices are made up (opponents are "Testville ..."); only the clubs' names are real."""
import json, os, re, sys, datetime
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b330_30dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
DAY = lambda iso: datetime.date.fromisoformat(iso).weekday()
def fx(home, away, d, t, city, px, hotel=None, venue='Testville Ground', **k): return {"title": f"{home} vs {away}", "home": home, "away": away, "team": k.pop('team', home), "starts": d, "time": t, "days": "", "race": None, "venue": venue, "city": city, "country": "", "url": "https://www.p1travel.com/en-GB/football/" + re.sub(r'\W+', '-', f"{home} {away}".lower()), "from": px, "hotelFrom": hotel, "hotelUrl": None, "options": 1, "paddock": False, **k}
FIX = [fx('Arsenal', 'Testville Rovers', '2027-01-23', '17:30', 'London', 184), fx('Tottenham Hotspur', 'Testville Town', '2027-01-23', '12:30', 'London', 60),
       fx('Liverpool', 'Testville Rovers', '2027-05-30', '16:00', 'Liverpool', 164), fx('Everton', 'Testville Town', '2027-05-29', '15:00', 'Liverpool', 40), fx('West Ham United', 'Testville Town', '2027-05-01', '12:30', 'London', 66),
       fx('Manchester City', 'Testville United', '2027-02-20', '17:30', 'Manchester', 150), fx('Napoli', 'Testville Calcio', '2027-01-16', '20:45', 'Naples', 25), fx('RCD Espanyol', 'Testville CF', '2027-05-16', '15:00', 'Barcelona', 58),
       fx('Sevilla', 'Testville CF', '2027-04-11', '15:00', 'Sevilla', 75), fx('AC Milan', 'Testville Calcio', '2027-05-02', '15:00', 'Milan', 66), fx('Inter Milan', 'Testville Calcio', '2027-05-01', '18:00', 'Milan', 40), fx('Sporting CP', 'Testville CF', '2027-04-11', '15:00', 'Lisbon', 119)]
RUG = [fx('Ireland', 'Testland', '2027-02-05', '20:10', 'Dublin', None, 379, team='Ireland Rugby Union'), fx('Italy', 'Testland', '2027-02-13', '15:10', 'Rome', 75, team='Italy Rugby Union')]
F1 = [{**fx('', '', '2027-08-01', '15:00', 'Budapest', 150), "title": "Hungarian GP 2027 - Sunday", "days": "Sunday", "race": "2027-08-01"}, {**fx('', '', '2027-07-30', '15:00', 'Budapest', 188), "title": "Hungarian GP 2027 - Fri/Sat/Sun", "days": "Fri/Sat/Sun", "race": "2027-08-01", "url": "https://www.p1travel.com/en-GB/f1/three"}]
N = lambda t: re.sub(r'[^a-z0-9]+', ' ', __import__('unicodedata').normalize('NFD', t or '').encode('ascii', 'ignore').decode().lower()).strip()
SEEN = []
def p1(route):  # answers as our server's p1 function does (supabase/tests/p1.test.mjs checks the real one)
    q = json.loads(route.request.post_data or '{}'); SEEN.append(q); C = [N(c) for c in q.get('cities', [])]; L = {'football': FIX, 'rugby': RUG, 'f1': F1}.get(q.get('kind'), []); team = N(q.get('team'))
    out = [e for e in L if (N(e['team']) == team if team else any(c and (c in N(e['city']) or N(e['city']) in c) for c in C)) and q['from'] <= (e['race'] or e['starts']) <= q['to']]
    route.fulfill(status=200, content_type='application/json', headers=CORS, body=json.dumps({"source": "p1", "v": 2, "events": out}))
SK = {'comedy': [], 'gig': [], 'club': []}
def sk(route):
    q = json.loads(route.request.post_data or '{}'); L = [{"cur": "GBP", "src": "skiddle", "town": "", "v": "Testville Hall", "code": {'comedy': 'COMEDY', 'gig': 'LIVE', 'club': 'CLUB'}.get(q['kind'], ''), "url": f"https://www.skiddle.com/whats-on/t/{i}/?sktag=16062", **e} for i, e in enumerate(SK.get(q['kind'], []))]
    route.fulfill(status=200, content_type='application/json', headers=CORS, body=json.dumps({"list": [e for e in L if q['from'] <= e['d'] <= q['to']]}))
import common; _np = new_page
def new_page(p, **k):
    b, page, errs = _np(p, **k); page.context.route(re.compile(r".*functions/v1/p1$"), lambda r: p1(r)); page.context.route(re.compile(r".*functions/v1/skiddle$"), sk); return b, page, errs
EV = "(() => __t.DAYS().map((d, i) => { const S = __t.daySched(i); return __t.dayItems(i).map(([k, x]) => ({k, d: i, iso: __t.dIso(i), n: x.n, n0: x.n0 || x.n, at: S[k] || '', p: x.p, s: x.s || '', must: !!x.must, ev: x.ev || null, i: x.i, h: __t.actDur(x)})); }).flat())()"
MIN = lambda t: int(t[:2]) * 60 + int(t[3:5]) + (1440 if t[:2] < '06' else 0)
def go(brief, **k): b, page, errs, asked = build(p, brief, PR=k.pop('PR', []), **k); return b, page, errs, page.evaluate
def evs(E): return [x for x in E(EV) if x['must'] and (x['ev'] or re.search(r'match|rugby|grand prix|comedy|gig|music', x['n0'], re.I))]
def around(lab, L, e):  # nothing else is on while it's on, or in the half hour before
    if not e.get('ev'): return
    a = MIN(e['at']); z = a + 105; hit = [(x['n'], x['at']) for x in L if x['d'] == e['d'] and x['k'] != e['k'] and x['i'] != 'bed' and x['at'] and x['h'] and a - 30 < MIN(x['at']) + (75 if x['i'] == 'fork' else x['h'] * 60) and MIN(x['at']) < z]; ok(not hit, f"{lab}: the day fits around it ({hit})")
with sync_playwright() as p:
    if part('1'):
        for brief, n, d, t, px in (
            ("Stag do for Tom in London, 10 of us, 22 to 25 January 2027, £900 each. An Arsenal match and a pub crawl.", 'Arsenal v Testville Rovers', '2027-01-23', '17:30', 184),
            ("Stag do for Tom in Liverpool, 12 of us, 28 to 31 May 2027, £900 each. The Liverpool match and go-karting.", 'Liverpool v Testville Rovers', '2027-05-30', '16:00', 164),
            ("Stag do for Ed in London, 9 of us, 30 April to 3 May 2027, £900 each. A West Ham match and a curry.", 'West Ham United v Testville Town', '2027-05-01', '12:30', 66),
            ("Stag do for Ed in Naples, 9 of us, 15 to 18 January 2027, £1100 each. A Napoli match and a pizza class.", 'Napoli v Testville Calcio', '2027-01-16', '20:45', 25),
            ("Stag do for Ed in Barcelona, 9 of us, 14 to 17 May 2027, £1100 each. A football match and a boat trip.", 'RCD Espanyol v Testville CF', '2027-05-16', '15:00', 58),
            ("Stag do for Ed in Seville, 9 of us, 9 to 12 April 2027, £1100 each. A Sevilla match and flamenco.", 'Sevilla v Testville CF', '2027-04-11', '15:00', 75),
            ("Stag do for Ed in Milan, 9 of us, 30 April to 3 May 2027, £1100 each. An AC Milan match and wine tasting.", 'AC Milan v Testville Calcio', '2027-05-02', '15:00', 66),
            ("Stag do for Ed in Lisbon, 9 of us, 9 to 12 April 2027, £1100 each. A Sporting CP match and surfing.", 'Sporting CP v Testville CF', '2027-04-11', '15:00', 119),
            ("Stag do for Ed in Rome, 9 of us, 12 to 15 February 2027, £1100 each. Italy rugby match and a food tour.", 'Italy v Testland', '2027-02-13', '15:10', 75),
            ("Stag do for Ed in Dublin, 9 of us, 5 to 8 February 2027, £1300 each. Ireland rugby match and a distillery tour.", 'Ireland v Testland', '2027-02-05', '20:10', 379),
            ("Stag do for Ed in Budapest, 9 of us, 30 July to 2 August 2027, £1300 each. The Hungarian Grand Prix and a bath party.", 'Hungarian Grand Prix', '2027-08-01', '15:00', 150)):
            lab = '1: ' + n; b, page, errs, E = go(brief); L = E(EV); e = next((x for x in L if x['ev']), None) or next(iter(evs(E)), None); ok(bool(e and e['n'] == n), f"{lab}: the real event is in the plan ({e and e['n']})")
            if e: ok((e['iso'], e['at'], round(e['p'])) == (d, t, px), f"{lab}: its own day, time and price ({e['iso']} {e['at']} £{e['p']})"); ok(e['s'].count('P1 Travel') == 1 and ('may still move' in e['s']) == (' v ' in n and 'Testland' not in n), f"{lab}: {e['s']}"); around(lab, L, e)
            if n == 'Ireland v Testland': ok('includes a hotel' in e['s'], f"{lab}: says the price includes a hotel")
            if 'Grand Prix' in n: ok('£188 for all three days' in e['s'], f"{lab}: the three-day price too")
            ok(not errs, f"{lab}: no page errors ({errs[:2]})"); b.close()
    if part('2'):
        b, page, errs, E = go("Stag do for Tom in Manchester, 10 of us, 19 to 22 February 2027, £900 each. A Manchester United match and a pub crawl."); e = evs(E)[0]
        ok(not e['ev'] and 'Manchester United home game' in e['s'] and 'Our guess: 15:00' in e['s'], f"2: no United game: never City's, and the plan says it's a guess ({e['s']})"); ok(round(e['p']) != 150 and e['at'] == '15:00' and DAY(e['iso']) == 5, f"2: Saturday 15:00 at our estimate ({e['iso']} {e['at']} £{e['p']})")
        ok(SEEN[-1]['team'] == 'Manchester United' and not any(k in json.dumps(SEEN) for k in ('Tom', 'budget', '"trip')), f"2: asked for the team by name, nothing about the group ({SEEN[-1]})"); b.close()
        # no dates: the right team's cheapest, never another club in the town
        b, page, errs, E = go("Stag do for Ed in Milan, 9 of us, May 2027, 3 nights, £1100 each. An AC Milan match and wine tasting."); e = evs(E)[0]; ok(round(e['p']) == 66 and not e['ev'], f"2: before the dates are set, AC Milan's own cheapest, not Inter's £40 ({e['p']}, {e['s']})")
        # the dates are agreed later: the match moves to its real day and time, and the plan says so
        E("(() => { const s = __t.st; s.custWk = [{l: 'X30', y: 2027, m: 3, d: 30}]; s.date = 'X30'; __t.render(); })()"); page.wait_for_timeout(2500); E("__t.render()"); e = evs(E)[0]; ok(e['ev'] and (e['iso'], e['at']) == ('2027-05-02', '15:00'), f"2: agreed later, it moves to the real day ({e['iso']} {e['at']} {e['n']})"); ok('is on Sunday 2 May at 15:00' in page.inner_text('body'), "2: and the plan says it moved"); b.close()
    if part('lost'):  # P1's answer never arrives while the plan is built: the plan is there, says it's a guess, and the real game goes in once P1 answers
        LOST = [True]; _p1 = p1; p1 = lambda route: route.abort() if LOST[0] else _p1(route)
        b, page, errs, E = go("Stag do for Tom in London, 10 of us, 22 to 25 January 2027, £900 each. An Arsenal match and a pub crawl."); e = evs(E)[0]; ok(not e['ev'] and 'Our guess: 15:00' in e['s'], f"lost: no answer from P1: a guess, said plainly ({e['s']})"); LOST[0] = False; E("(() => { const n = Date.now; Date.now = () => n() + 40000; __t.render(); })()"); page.wait_for_timeout(1500); E("__t.render()"); e = evs(E)[0]; ok(e['ev'] and (e['iso'], e['at']) == ('2027-01-23', '17:30'), f"lost: asked again, and the real game goes in ({e['n']} {e['iso']} {e['at']})"); ok(not errs, f"lost: no page errors ({errs[:2]})"); b.close(); p1 = _p1
    if part('3'):
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
        for t in "Man Utd match|Bournemouth match|Sunderland match|Southampton match|Napoli match|Roma match|Lazio match|Bayern Munich match|Atletico Madrid match|Sevilla match|Feyenoord match|Sporting CP match|Paris Saint-Germain match|PSG match|Spurs match|Real Betis match|Anderlecht match|Gent match|Club Brugge match|AC Milan match|Inter match|Man City match|watch Fulham|Man Utd|Real Sociedad|Villarreal football match|Leeds match|Celtic match|Rangers game|see Juventus|AC Monza match|Málaga match|Real Mallorca match|Borussia Mönchengladbach match|Everton v Testville".split('|'): r = E("t => (__t.evOf(t) || [])[1] || ''", t); ok(r == 'football', f"3: {t} is football ({r})")
        for t in "escape game in Liverpool|a boat trip in Barcelona|pizza in Napoli|a night out in Bournemouth|Crystal Palace park walk|bubble football|Barcelona beach club|tour of the Real Madrid stadium|a nice meal|murder mystery game in Southampton|Liverpool go-karting|sporting clays|Gaelic match|Irish dancing": r = E("t => (__t.evOf(t) || [])[1] || ''", t) ; ok(r != 'football', f"3: {t} isn't a football match ({r})")
        r = E("t => (__t.evOf(t) || [])[1]", "watch the match, Ireland v England rugby"); ok(r == 'rugby', f"3: rugby stays rugby ({r})")
        for a, w in (('Manchester United match', 'Manchester United'), ('Man City match', 'Manchester City'), ('Inter Milan match', 'Inter Milan'), ('AC Milan match', 'AC Milan'), ('Roma match', 'AS Roma'), ('Lazio match', 'Lazio Roma'), ('Seville match', 'Sevilla'), ('a football match in Barcelona', None), ('Barcelona match', 'FC Barcelona')): r = E("t => (__t.clubOf(t) || {}).n || null", a); ok(r == w, f"3: {a} means {w} ({r})")
        b.close()
    if part('4'):
        SK['comedy'] = [{"n": "Testville Late Laughs", "d": "2027-02-19", "t": "19:00", "min": 12}, {"n": "Testville SOLD OUT Comedy", "d": "2027-02-20", "t": "20:00", "min": 12}, {"n": "The Big Testville Comedy Night", "d": "2027-02-20", "t": "19:30", "min": 14}, {"n": "Monday Laughs", "d": "2027-02-22", "t": "20:00", "min": 9}]
        SK['gig'] = [{"n": "Testville Comedians Live", "d": "2027-02-20", "t": "20:00", "min": 10}, {"n": "The Testville Tribute Band", "d": "2027-02-19", "t": "20:30", "min": 15}, {"n": "Testville Sunday Session", "d": "2027-02-21", "t": "19:00", "min": 11}]
        SK['club'] = [{"n": "Testville Warehouse Party", "d": "2027-02-20", "t": "23:00", "min": 13}]
        b, page, errs, E = go("Hen do for Amy in Manchester, 10 of us, 19 to 22 February 2027, £600 each. A comedy night and a club night."); L = E(EV); e = next((x for x in L if x['ev']), None); ok(e and (e['iso'], e['at'], round(e['p'])) == ('2027-02-20', '19:30', 14), f"4: the comedy night is a real show on its own day and time, never the sold-out one ({e and (e['n'], e['iso'], e['at'], e['p'])})"); around('4', L, e)
        E("k => { __t.st.arg = k; __t.sheet('pedit', k); }", e['k']); page.wait_for_timeout(900); t = J(page.inner_text('.sheet')); ok('SOLD OUT' not in t and 'Monday Laughs' not in t, "4: no sold-out show, and none on the evening they've gone home"); i, j = t.find('Late Laughs'), t.find('Big Testville', t.find('On those dates')); ok(0 < i < j, "4: in date order")
        page.locator('.sheet [data-act="evSkPick"]').first.click(); page.wait_for_timeout(600); x = next(x for x in E(EV) if x['ev']); ok((x['iso'], x['at'], x['n']) == ('2027-02-19', '19:00', 'Testville Late Laughs'), f"4: Add to plan moves the day and the time ({x['n']} {x['iso']} {x['at']})")
        c = next((x for x in E(EV) if x['must'] and re.search('superclub', x['n0'], re.I)), None); E("k => { __t.st.arg = k; __t.sheet('pedit', k); }", c['k']); page.wait_for_timeout(1200); t = J(page.inner_text('.sheet')); ok('Testville Warehouse Party' in t, "4: club nights too"); page.locator('.sheet [data-act="evSkPick"]').first.click(); page.wait_for_timeout(600); x = next(x for x in E(EV) if x['ev'] and 'Warehouse' in x['n']); ok((x['iso'], x['at'], round(x['p'])) == ('2027-02-20', '23:00', 13), f"4: and it goes on its own night ({x['iso']} {x['at']} £{x['p']})"); ok(not errs, f"4: no page errors ({errs[:2]})"); b.close()
        b, page, errs, E = go("Hen do for Amy in Glasgow, 10 of us, 19 to 22 February 2027, £600 each. Live music and a cocktail class."); L = E(EV); e = next((x for x in L if x['ev']), None); ok(e and e['n'] in ('The Testville Tribute Band', 'Testville Sunday Session'), f"4: a comedy night is never the live music ({e and e['n']})"); E("k => { __t.st.arg = k; __t.sheet('pedit', k); }", e['k']); page.wait_for_timeout(900); ok('Comedians' not in page.inner_text('.sheet'), "4: nor in its list"); b.close()
    if part('5'):
        PR = [("83901P1", "Sinatra the Testville Musical Tickets", 40, 120, [5]), ("83902P1", "Testville War Rooms Ticket", 30, 90, [5]), ("83903P1", "Testville Zoo Ticket", 20, 90, [5])]
        b, page, errs, E = go("Stag do for Tom in London, 10 of us, 22 to 25 January 2027, £900 each. An Arsenal match and a pub crawl.", PR=PR); e = next(x for x in E(EV) if x['ev']); E("k => { __t.st.arg = k; __t.sheet('pedit', k); }", e['k']); page.wait_for_timeout(1200); t = J(page.inner_text('.sheet')); ok(not re.search('Sinatra|War Rooms|Zoo', t), "5: only tickets for that event"); ok('couldn’t find a game' not in t and 'In your plan' in t and '17:30' in t, f"5: the listed game, with its time, and never “couldn’t find” beside it"); ok(page.locator('.sheet a[href*="p1travel.prf.hn"]').count() >= 1 and not re.search('Tom|stag', ' '.join(page.eval_on_selector_all('.sheet a[href*="p1travel"]', 'L => L.map(a => a.href)')), re.I), "5: P1's link says nothing about the group"); b.close()
        FIX.append(fx('Arsenal', 'Testville Town', '2027-01-24', '14:00', 'London', 210)); b, page, errs, E = go("Stag do for Tom in London, 10 of us, 22 to 25 January 2027, £900 each. An Arsenal match and a pub crawl.", PR=PR); e = next(x for x in E(EV) if x['ev']); E("k => { __t.st.arg = k; __t.sheet('pedit', k); }", e['k']); page.wait_for_timeout(1200); page.locator('.sheet [data-act="p1Pick"]').first.click(); page.wait_for_timeout(700); x = next(x for x in E(EV) if x['ev']); ok((x['n'], x['iso'], x['at'], round(x['p'])) == ('Arsenal v Testville Town', '2027-01-24', '14:00', 210), f"5: Add to plan on P1's rows ({x['n']} {x['iso']} {x['at']} £{x['p']})"); ok(not errs, f"5: no page errors ({errs[:2]})"); b.close(); FIX.pop()
    G = lambda i, n, t, la, lo, ty=None: {"id": f"ChIJtest{i}xxxxxxxx", "name": n, "addr": "1 Test Street", "lat": la, "lon": lo, "type": t, "types": (ty or [t]) + ["point_of_interest"]}
    MUST = "__t.DAYS().map((d, i) => { const S = __t.daySched(i); return __t.dayItems(i).filter(([k, x]) => x.must || x.partner).map(([k, x]) => ({k, d: i, iso: __t.dIso(i), n: x.n, at: S[k] || '', p: x.p, s: x.s || '', sup: x.sup || '', url: x.aff ? x.aff.url : '', t: x.aff ? x.aff.title : '', must: !!x.must})); }).flat()"
    def open_(page, E, k): E("k => { __t.st.arg = k; __t.sheet('pedit', k); }", k); page.wait_for_timeout(1500); return J(page.inner_text('.sheet'))
    if part('6'):
        PX = {4: 156.48, 5: 163.53, 6: 50.59, 0: 60.0}
        def vday(route):
            q = json.loads(route.request.post_data or '{}'); C = "83951P200"
            if 'info' in q:
                ds = q.get('days') or []; opts = [{"t": "P", "d": [[1, None, 118.83]], "open": 14, "last": "2027-12-19", "on": [d for d in ds if DAY(d) in (4, 5)], "pd": {d: [[1, None, PX[DAY(d)]]] for d in ds if DAY(d) in (4, 5)}}, {"t": "P", "d": [[1, None, 50.59]], "open": 2, "last": "2027-12-19", "on": [d for d in ds if DAY(d) in (6, 0)], "pd": {d: [[1, None, PX[DAY(d)]]] for d in ds if DAY(d) in (6, 0)}}]
                r = {"source": "viator", "info": {C: {"type": "PER_PERSON", "max": 15, "cur": "GBP", "from": 43.53, "sched": True, "opts": opts}} if C in q['info'] else {}}
            else: r = {"source": "viator", "dest": {"id": "1", "name": "London", "km": 1}, "products": [{"code": C, "title": "Testville Bear The Musical Tickets", "from": 43.53, "rating": 4.8, "reviews": 200, "minutes": 150, "km": 1, "url": f"https://www.viator.com/en-GB/tours/London/x/d1-{C}"}]}
            route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
        _via = via; via = lambda PR, asked: vday
        b, page, errs, E = go("Hen do for Amy in London, 10 of us, 18 to 21 June 2027, £900 each. A West End musical and cocktails.", PR=None); via = _via; m = next((x for x in E(MUST) if 'Musical' in x['t']), None); ok(bool(m), f"6: the musical is in the plan ({m and m['t']})")
        if m: ok(round(m['p']) == round(PX[DAY(m['iso'])]), f"6: at its price on the day it's planned ({m['iso']}: £{m['p']}, Viator's calendar £{PX[DAY(m['iso'])]}, not £51)"); t = open_(page, E, m['k']); ok(f"£{round(PX[DAY(m['iso'])])}" in t, f"6: and on its page"); E("([k, to]) => { __t.st.sheet = null; __t.moveTo(k, to); __t.render(); }", [m['k'], (m['d'] + 1) % 4]); x = next(x for x in E(MUST) if 'Musical' in x['t']); ok(round(x['p']) == round(PX[DAY(x['iso'])]), f"6: moved to another day, that day's price ({x['iso']}: £{x['p']})")
        ok(not errs, f"6: no page errors ({errs[:2]})"); b.close()
    if part('7'):
        b, page, errs, E = go("Hen do for Amy in Birmingham, 8 of us, 7 to 10 May 2027, £700 each. A spa day and a cocktail class.", places={'spa': [G('s1', 'Other Business Hair', 'spa', 51.5, -0.12)]}); s = next(x for x in E(MUST) if re.search('spa', x['n'], re.I) and x['must'])
        for d, a, z in ((30632, '16:00', '20:00'), (23098, None, None)):
            E("([k, d]) => { __t.st.spaPick = {[k]: d}; __t.render(); }", [s['k'], d]); x = next(x for x in E(MUST) if x['k'] == s['k']); L = E(EV)
            if a: ok(x['at'] == a and 'evening' in x['s'], f"7: a twilight deal (4pm to 8pm) starts at {x['at']} ({x['s'][:60]})"); din = [y for y in L if y['d'] == x['d'] and y['i'] == 'fork' and y['at'] > '12:30']; ok(all(MIN(y['at']) >= MIN(z) for y in din), f"7: dinner is after it ({[(y['n'], y['at']) for y in din]})")
            else: ok('09:00' <= x['at'] <= '15:00', f"7: an all-day deal keeps a daytime slot ({x['at']})")
        r = E("Object.fromEntries([33036, 21240, 26171].map(d => [d, __t.spaHrs({spaDeal: d})]))"); ok(r['33036'][1] == 13 and r['21240'][1] <= 13 and r['26171'][0] >= 17, f"7: Salus and Thorpe Park in the morning, Kimpton in the evening ({r})")
        def site(route):
            q = json.loads(route.request.post_data or '{}'); body = {"site": {"ChIJtestown1xxxxxxxx": "https://www.leamarston.example"}.get(q.get('site'), "https://other-business.example")} if q.get('site') else {"places": [G('x1', 'Somewhere Else House', 'hotel', 52.5, -1.7), G('own1', 'Lea Marston Hotel', 'hotel', 52.5, -1.7)]}; route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(body))
        page.context.route(re.compile(r".*functions/v1/places.*"), site); t = open_(page, E, s['k']); page.wait_for_timeout(800); h = page.eval_on_selector_all('.sheet a', "L => L.filter(a => /own website/i.test(a.innerText)).map(a => a.href)"); ok(all('leamarston' in x for x in h) and len(h) == 1, f"7: “their own website” is the spa's own ({h})"); ok(not errs, f"7: no page errors ({errs[:2]})"); b.close()
    if part('8'):
        TQ = {'on': [], 'px': {}, 'at': {}, 'max': 6, 'next': None}
        def tq(route):
            q = json.loads(route.request.post_data or '{}')
            if 'info' in q: r = {"source": "tiqets", "info": {i: {**TQ, 'on': [d for d in q['days'] if TQ['on'] and DAY(d) in TQ['on']], 'px': {d: 31 + DAY(d) for d in q['days'] if TQ['on'] and DAY(d) in TQ['on']}} for i in q['info']}}
            else: r = {"source": "tiqets", "products": [{"title": "Testville Palace: Entry Ticket", "from": 21, "rating": 4.7, "reviews": 900, "minutes": 90, "url": "https://www.tiqets.com/en/testville-c1/tickets-for-testville-palace-p990001/?partner=x"}]}
            route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
        for lab, on in (('not on sale yet', []), ('on sale', [5, 6])):
            TQ['on'] = on
            b, page, errs, asked = build(p, "Stag do for Ed in Barcelona, 9 of us, 9 to 12 April 2027, £900 each. Testville Palace and tapas.", PR=[]); page.context.route(re.compile(r".*functions/v1/tiqets.*"), tq); E = page.evaluate
            E("() => { Object.keys(__t.VTC || {}).forEach(k => delete __t.VTC[k]); __t.st.affPick = {}; }"); k = next(x['k'] for x in E(MUST) if 'Palace' in x['n']); t = open_(page, E, k); page.wait_for_timeout(1500); t = J(page.inner_text('.sheet'))
            m = next(x for x in E(MUST) if 'Palace' in x['n']); t = open_(page, E, m['k'])
            if not on: ok('aren’t out yet' in t and 'aren’t out yet' in m['s'], f"8: {lab}: the app says so ({m['s']})")
            else: ok('aren’t out yet' not in t and DAY(m['iso']) in on and round(m['p']) == 31 + DAY(m['iso']), f"8: {lab}: at that day's price ({m['iso']} £{m['p']})"); ok('2 bookings, up to 6 in each' in t, f"8: a ticket for 6 and a group of 9: 2 bookings"); 
            ok(not errs, f"8: {lab}: no page errors ({errs[:2]})"); b.close()
    if part('9'):
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate; E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
        for must, bad, good in (('Ghost walk', 'Haunted House Escape Room in Testville', 'The Original Testville Ghost Tour'), ('Wine tasting', 'Pizza Making Class with Wine Tasting', 'Testville Wine Tasting with a Sommelier'), ('Beer tour', 'Testville Beer Tour: Self-Guided Walk on your Phone', 'Testville Beer Tour with Tastings'), ('Walking tour', 'Testville Walking Tour in Spanish', 'Testville Historic Walking Tour'), ('Eiffel Tower', 'Eiffel Tower Photo Shoot with a Photographer', 'Eiffel Tower: Summit Entry Ticket'), ('Walking tour', 'Recorrido a pie por Testville', 'Testville Walking Tour in English or Spanish')):
            r = E("([m, a, c]) => { const it = {n: m, mm: m, must: true, i: 'star', p: 30}; return [a, c].map(t => __t.ptGrade('quad', it, t, {title: t, from: 25, url: 'https://www.viator.com/x'})); }", [must, bad, good]); ok(r[0] == 0, f"9: {must}: never “{bad}”"); ok(r[1] > 0, f"9: {must}: “{good}” still counts")
        r = E("(() => { const it = {n: 'Pizza making class', mm: 'Pizza making class', must: true, i: 'star', p: 30}; return __t.ptGrade('quad', it, 'Pizza Making Class with Wine', {title: 'x', from: 25, url: 'https://www.viator.com/x'}); })()"); ok(r > 0, "9: a pizza class asked for is still a pizza class"); b.close()
        B = (51.5, -0.12); PL = {'theme park': [G('t2', 'Sandy Waterpark', 'water_park', *B, ['water_park', 'amusement_park']), G('t3', 'Coral Arcade', 'amusement_center', *B), G('t4', 'Jungle Play Park', 'amusement_center', *B), G('t1', 'Testville Pleasure Beach', 'amusement_park', *B)], 'climb': [G('c1', 'The Testville Climbing Centre', 'sports_activity_location', *B)], 'paintball': [G('p1', 'Testville Paintball - Storage and Deliveries', 'paintball_center', 53.8, -1.55), G('p2', 'Testville Paintball', 'paintball_center', 53.8, -1.55)]}
        for town, must, want in (('Blackpool', 'A theme park', 'Testville Pleasure Beach'), ('London', 'Indoor climbing', 'The Testville Climbing Centre'), ('Leeds', 'Paintball', 'Testville Paintball')):
            b, page, errs, E = go(f"Stag do for Tom in {town}, 10 of us, 16 to 19 April 2027, £600 each. {must} and a curry.", places=PL); m = [x for x in E(MUST) if x['must']]; x = next((x for x in m if re.search(must.split()[-1], x['n'], re.I)), None); ok(x and x['sup'] == want, f"9: {town}: {must} is {want} ({x and (x['n'], x['sup'], x['s'])})"); b.close()
    if part('10'):
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate; E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
        for n, yes in (('Adventure golf', False), ('Crazy golf', False), ('Indoor climbing', False), ('Escape room', True), ('West End show', True), ('Open top bus tour', True)): r = E("n => { __t.st.d.where = 'London'; __t.st.d.uk = true; __t.st.found = null; const K = __t.ltvKind('quad', {n, mm: n, must: true, i: 'star', p: 30}); return K && K[1]; }", n); ok(bool(r) == yes, f"10: {n} in London: {'a page with some there' if yes else 'no page with nothing nearby'} ({r})")
        b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
