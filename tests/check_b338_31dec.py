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
    b, page, errs = _np(p, **k); page.context.route(re.compile(r".*functions/v1/p1$"), p1); page.context.route(re.compile(r".*functions/v1/skiddle$"), sk); return b, page, errs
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
        ok(not e['ev'] and 'Manchester United home game' in e['s'] and 'our guess' in e['s'], f"2: no United game: never City's, and the plan says it's a guess ({e['s']})"); ok(round(e['p']) != 150 and e['at'] == '15:00' and DAY(e['iso']) == 5, f"2: Saturday 15:00 at our estimate ({e['iso']} {e['at']} £{e['p']})")
        ok(SEEN[-1]['team'] == 'Manchester United' and not any(k in json.dumps(SEEN) for k in ('Tom', 'budget', '"trip')), f"2: asked for the team by name, nothing about the group ({SEEN[-1]})"); b.close()
        # no dates: the right team's cheapest, never another club in the town
        b, page, errs, E = go("Stag do for Ed in Milan, 9 of us, May 2027, 3 nights, £1100 each. An AC Milan match and wine tasting."); e = evs(E)[0]; ok(round(e['p']) == 66 and not e['ev'], f"2: before the dates are set, AC Milan's own cheapest, not Inter's £40 ({e['p']}, {e['s']})")
        # the dates are agreed later: the match moves to its real day and time, and the plan says so
        E("(() => { const s = __t.st; s.custWk = [{l: 'X30', y: 2027, m: 3, d: 30}]; s.date = 'X30'; __t.render(); })()"); page.wait_for_timeout(2500); E("__t.render()"); e = evs(E)[0]; ok(e['ev'] and (e['iso'], e['at']) == ('2027-05-02', '15:00'), f"2: agreed later, it moves to the real day ({e['iso']} {e['at']} {e['n']})"); ok('is on Sunday 2 May at 15:00' in page.inner_text('body'), "2: and the plan says it moved"); b.close()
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
#MORE
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
