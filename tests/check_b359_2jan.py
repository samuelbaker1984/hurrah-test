"""B359 (testing chat, Sat 2 Jan 2027, 09:05; "claude/Affiliate scores - round by round.md", Round 2): the partner faults found on v232. One part for each point.
Products, shows and prices are made up (Testville); only towns are real."""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b343_31dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
ASK = []
def vtask(PRODS, INFO):  # Viator answers only a search that could find the product, and keeps what was asked
    def h(route):
        q = json.loads(route.request.post_data or '{}')
        if 'info' in q: r = {"source": "viator", "info": {i: INFO[i](q.get('days') or []) for i in q['info'] if i in INFO}}
        else:
            s = str(q.get('q') or '').lower(); ASK.append(s); ws = [w for w in re.findall(r'[a-z]+', s) if len(w) > 3]
            hit = [x for x in PRODS if ws and any(w[:5] in x[1].lower() for w in ws)]
            r = {"source": "viator", "dest": {"id": "1", "name": q.get('where'), "km": 1}, "products": [{"code": c, "title": t, "from": f, "rating": 4.7, "reviews": n, "minutes": m, "km": 1, "url": f"https://www.viator.com/en-GB/tours/X/x/d1-{c}"} for c, t, f, n, m in hit]}
        route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
    return h
DAYT = "d => { const S = __t.daySched(d); return __t.dayItems(d).filter(([k]) => k !== 'stay').map(([k, x]) => [S[k] || '', k, x.n, !!x.must, x.i, Math.round(x.p)]).sort(); }"
MEALS = (('Prague', 'A medieval dinner', '85901P1', 'Testville 5 Courses Medieval Dinner and Live Performances', 55, 3313, 150, ['19:45']),
         ('Edinburgh', 'A murder mystery dinner', '85902P1', 'Murder Mystery Dinner Show at Testy Hall', 60, 210, 180, ['19:00']),
         ('Paris', 'A Seine dinner cruise', '85903P1', 'Testville: Seine River Dinner Cruise with Live Music', 95, 4200, 150, ['20:30']),
         ('Seville', 'A flamenco dinner', '85904P1', 'Flamenco Show with Dinner in Testville', 70, 900, 120, ['19:30']),
         ('Lisbon', 'A fado dinner', '85905P1', 'Testville Fado Show and Traditional Dinner', 58, 1200, 150, ['20:00']),
         ('Dublin', 'A Viking feast', '85908P1', 'Testville Viking Banquet with Show', 62, 300, 150, ['18:45']),
         ('London', 'Dinner in the dark', '85906P1', 'Dining in the Dark: Testville Dinner Experience', 65, 400, 120, ['19:00']))
with sync_playwright() as p:
    if part('1'):
        for town, want, c, t, f, n, m, at in MEALS:
            ASK.clear(); decoy = ("85999P1", f"{town} Food Walking Tour with Dinner Tastings", 40, 5000, 180)
            b, page, errs, E = goV(f"Stag do for Tom in {town}, 10 of us, 9 to 12 April 2027, £700 each. {want} and go-karting.", vtask([(c, t, f, n, m), decoy], {c: vday(f, at=at), '85999P1': vday(40, at=['17:00'])})); page.wait_for_timeout(900); E("__t.render()")
            L = E(MUSTS); x = next((x for x in L if c in (x['url'] or '')), None); ds = [E(DAYT, d) for d in range(4)]
            ok(x and x['at'] in at and round(x['p']) == f, f"1 {town}, {want}: the partner's own, at a time it sells ({x and (x['n'], x['k'], x['at'], x['p'])}; asked {sorted(set(ASK))[:5]}; {[(y['n'], y['s'][:60]) for y in L][:3]})")
            if x:
                day = ds[x['d']]; ok(sum(1 for y in day if y[1].split('_')[0].rstrip('0123456789') in ('dinner', 'tapas') or re.search('dinner', y[2], re.I)) == 1, f"1 {town}: it's that day's only dinner ({day})"); ok(not overl(E), f"1 {town}: nothing runs into it ({overl(E)})")
                opn(page, E, x['k']); R = rows(page); ok(R and c in R[0][0], f"1 {town}: and its button ({R[:1]})")
            ok(not errs, f"1 {town}: no page errors ({errs[:2]})"); b.close()
        for want in ('A steak dinner', 'Curry night', 'A big group dinner', 'Seafood dinner', 'A nice dinner by the river'):
            ASK.clear(); b, page, errs, E = goV(f"Stag do for Tom in Prague, 10 of us, 9 to 12 April 2027, £700 each. {want} and go-karting.", vtask([("85907P1", "Testville Steak, Curry, Seafood and Group Dinner Show", 55, 900, 120)], {"85907P1": vday(55)})); page.wait_for_timeout(500)
            ok(not any('85907' in (x['url'] or '') for x in E(MUSTS)), f"1: {want} is still a restaurant ({[(x['n'], x['k'], x['s'][:40]) for x in E(MUSTS)]})"); b.close()
    if part('2'):
        SPA = "__t.allItems().filter(([, x]) => x.must && /spa/i.test(x.mm || x.n)).map(([k, x]) => ({k, n: x.n, p: Math.round(x.p), s: x.s, deal: x.spaDeal}))[0]"
        for town, n, deal, a, z, said in (('Newcastle', 9, 30820, 16.5, 20.5, 'The deal runs 16:30 to 20:30'), ('Bath', 8, 28927, 17, 20, 'The deal runs 17:00 to 20:00'), ('Leeds', 8, 28622, 16, 20, 'The deal runs 16:00 to 20:00')):
            b, page, errs, E = goV(f"Hen do for Amy in {town}, {n} of us, 19 to 22 February 2027, £320 each. A spa day.", vtsrv([], {})); page.wait_for_timeout(400); E("__t.st.spaPick = {}; __t.render()"); x = E(SPA); m = next(y for y in E(MUSTS) if re.search('spa', y['n'], re.I)); h = m['at'] and int(m['at'][:2]) + int(m['at'][3:]) / 60
            ok(x['deal'] == deal and h and a <= h and h < z and said in x['s'], f"2 {town}: inside the deal's own hours ({m['at']}, {x})"); ok(not overl(E), f"2 {town}: nothing runs into it ({overl(E)})"); ok(not errs, f"2 {town}: no page errors ({errs[:2]})"); b.close()
        b, page, errs, E = goV("Hen do for Amy in Edinburgh, 8 of us, 19 to 22 February 2027, £320 each. A spa day.", vtsrv([], {})); x = E(SPA); t = opn(page, E, x['k']); ok(x['deal'] != 30001 and 'PURE' not in t and x['p'] >= 50, f"2 Edinburgh, 8 people: no deal for two, in the plan or on its page ({x})"); b.close()
        b, page, errs, E = goV("Hen do for Amy in Edinburgh, 2 of us, 19 to 22 February 2027, £320 each. A spa day.", vtsrv([], {})); x = E(SPA); t = opn(page, E, x['k']); ok('PURE' in t, f"2 Edinburgh, 2 people: the deal for two is offered ({x})"); b.close()
    if part('3'):
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
        for e, px, w in (({"min": 15, "max": 25}, 25, '£15 to £25 depending on the ticket, plus a booking fee'), ({"min": 22, "max": 22}, 22, '£22, plus a booking fee'), ({"min": 10, "max": 135}, 20, 'from £10, and some tickets cost more, plus a booking fee'), ({"min": None, "max": None}, 0, '')): r = E("e => __t.skPx(e)", e); ok(r['p'] == px and r['t'] == w, f"3: {e} counts £{px} ({r})")
        b.close(); SK['club'] = [{"n": "Testville Warehouse Party", "d": "2027-02-06", "t": "22:00", "end": "03:00", "min": 15, "max": 25}]
        b, page, errs, E = go("Stag do for Tom in Liverpool, 9 of us, 5 to 8 February 2027, £500 each. A club night and go-karting."); m = next(x for x in E(MUSTS) if x['ev']); t = opn(page, E, m['k']); ok(round(m['p']) == 25 and 'plus a booking fee' in m['s'], f"3: the plan counts the highest and says the fee ({m['p']}, {m['s']})"); ok('counts £25' in t and '10% to 12%' in t, "3: and its page says why, and about how much the fee is"); ok(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "3: nothing wider than the screen"); b.close(); SK['club'] = []
    if part('4'):
        for lab, prods in (('sold', [("85921P1", "Testville Street Art Tour: Blackbeard to Testy", 14, 2321, 90)]), ('none', [])):
            b, page, errs, E = goV("Stag do for Tom in Bristol, 9 of us, 29 to 31 January 2027, £450 each. A street art tour and go-karting.", vtask(prods, {"85921P1": vday(14, at=['11:00'])})); page.wait_for_timeout(900); E("__t.render()"); m = next(x for x in E(MUSTS) if re.search('street art', x['n0'] + x['n'], re.I))
            if lab == 'sold':
                ok('85921P1' in m['url'] and round(m['p']) == 14, f"4: the tour they can book is in the plan ({m['n']}, £{m['p']})"); t = opn(page, E, m['k']); R = rows(page); ok(R and '85921P1' in R[0][0] and 'or for free' in t.lower() and 'Street art walk' in t, f"4: with its button, and the free walk as the alternative ({R[:1]})")
                page.locator('.sheet [data-act="freeTake"]').click(); page.wait_for_timeout(500); x = next(x for x in E(MUSTS) if re.search('street art', x['n'], re.I)); ok(x['free'] and not x['url'] and round(x['p']) == 0, f"4: one tap puts the free walk in ({x['n']}, £{x['p']})")
                t = opn(page, E, x['k']); ok('or with a guide' in t.lower(), "4: and the guided one stays one tap away"); page.locator('.sheet [data-act="freeUndo"]').click(); page.wait_for_timeout(700); x = next(x for x in E(MUSTS) if re.search('street art', x['n'], re.I)); ok('85921P1' in x['url'] and round(x['p']) == 14, f"4: and comes back ({x['n']})")
            else: ok(m['free'] and m['n'] == 'Street art walk' and round(m['p']) == 0, f"4: no partner has one: the free walk is in the plan ({m['n']})")
            ok(not errs, f"4 {lab}: no page errors ({errs[:2]})"); b.close()
        b, page, errs, E = goV("Stag do for Tom in Bristol, 9 of us, 29 to 31 January 2027, £450 each. A street art walk and go-karting.", vtask([("85921P1", "Testville Street Art Tour", 14, 2321, 90)], {"85921P1": vday(14)})); page.wait_for_timeout(700); m = next(x for x in E(MUSTS) if re.search('street art', x['n0'] + x['n'], re.I)); ok(m['free'], f"4: asked for a walk, the free walk stays ({m['n']})"); b.close()
        # a sight we only list "from outside": its ticket first, the outside as the free alternative, and only ever one of the two
        for br, pr, want in (("Jeronimos Monastery tour and cocktails.", 1, 'tkt'), ("Jeronimos Monastery and cocktails.", 1, 'tkt'), ("Jeronimos Monastery and cocktails.", 0, 'free'), ("Jeronimos Monastery from outside and cocktails.", 1, 'free')):
            b, page, errs, E = goV("Hen do for Amy in Lisbon, 8 of us, 15 to 18 January 2027, £700 each. " + br, vtask([("85922P1", "Jeronimos Monastery Entry Ticket", 18, 900, 60)] if pr else [], {"85922P1": vday(18)})); page.wait_for_timeout(1200); E("__t.render()"); L = [x for x in E(MUSTS) if re.search('monast', x['n0'] + x['n'], re.I)]
            ok(len(L) == 1 and (('85922P1' in L[0]['url']) if want == 'tkt' else (L[0]['free'] and not L[0]['url'])), f"4: {br[:32]} ({'on sale' if pr else 'not sold'}): {[(x['n'], x['p']) for x in L]}"); b.close()
    if part('6'):
        b, page, errs, E = goV("Hen do for Amy in Lisbon, 8 of us, 15 to 18 January 2027, £700 each. Jeronimos Monastery and cocktails.", vtsrv([("85931P1", "Jeronimos Monastery Entry Ticket", 12, 1, 60), ("85932P1", "Jeronimos Monastery Entry Ticket and Guided Tour", 32, 2400, 90)], {"85931P1": vday(12), "85932P1": vday(32)})); page.wait_for_timeout(700); m = next(x for x in E(MUSTS) if x['url']); ok('85932P1' in m['url'], f"6: the well-reviewed one before one with a single review ({m['n']} £{m['p']})"); b.close()
        b, page, errs, E = goV("Hen do for Amy in Lisbon, 8 of us, 15 to 18 January 2027, £700 each. Jeronimos Monastery and cocktails.", vtsrv([("85931P1", "Jeronimos Monastery Entry Ticket", 12, 1, 60)], {"85931P1": vday(12)})); page.wait_for_timeout(700); ok(any('85931P1' in (x['url'] or '') for x in E(MUSTS)), "6: when it's the only one, it's still offered"); b.close()
        b, page, errs = new_page(p, w=360, h=800); t = page.evaluate("__t.evTxt({src: 'p1', kind: 'football', d: '2027-02-07', t: '14:00', min: 116})"); ok('can still move unless the ticket page says “Date confirmed”' in t, f"6: a match's day ({t})"); b.close()
print("\nAll passed" if not FAILS else f"\n{len(FAILS)} failed"); raise SystemExit(1 if FAILS else 0)
