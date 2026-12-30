"""Samuel's test sheet of 22 Dec (?v=167), decisions about 14:30: A3 "Ask for it" opens the balance message; A4 the same going /
maybe / paying words on Home, Plan and Group; B nothing made up (ferret racing in Krakow became Tauron Arena); C planning a day;
D a football match priced from the named team's fixtures only; E the page 2 time box. Made-up places only (never Google's results)."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
def must(asked, name, what, search):
    return {"asked": asked, "name": name, "what": what, "parts": [{"name": name, "per": "person", "gbp": 15, "optional": False}], "search": search, "every_day": False,
            "when": "day", "plain_night_out": False, "allowed": True, "not_allowed_reason": "", "venue": ""}
UF = {"theme": "stag weekend", "where": {"asked": "Krakow", "level": "town", "fits": True, "note": "", "suggestions": []},
      "musts": [must("Go-karting", "Go-karting", "Racing karts on a track.", ["go karting Krakow"]), must("ferret racing", "Ferret racing", "Watching ferrets race.", ["ferret racing Krakow"])],
      "stay": "", "ideas": [], "questions": [], "unclear": [],
      "details": {"type": "stag", "names": ["Tom"], "people": 8, "place": "Krakow", "country": "Poland", "month": "May", "date": "", "nights": 2,
                  "budget": {"amount": 400, "per": "person", "flights": "unknown"}, "flying_from": "", "bring": [], "avoid": []}}
def places(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    q = str(body.get('q', '')).lower(); la, lo = float(body.get('lat') or 50.06), float(body.get('lon') or 19.94)
    out = []
    if 'ferret' in q or 'racing' in q: out = [{"id": "gta", "name": "Made-up Arena", "lat": la + .01, "lon": lo + .01, "type": "arena", "types": ["arena", "stadium", "event_venue"], "addr": "Made-up Street 1"}]
    if 'kart' in q: out = [{"id": "gkt", "name": "Made-up Karting", "lat": la + .02, "lon": lo, "type": "go_karting_venue", "types": ["go_karting_venue"], "addr": "Made-up Road 2"}]
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))
def build_ai(page, brief, u):
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; {('__t.aiApply(' + json.dumps(u) + ');') if u else ''} __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1200)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), places)
    # B: nothing made up
    build_ai(page, "Stag do for Tom in Krakow, 8 of us, May, 2 nights, £400 each. Go-karting and ferret racing.", UF)
    r = E("__t.allItems().filter(([k, it]) => it && it.must).map(([k, it]) => ({n: it.n, s: it.s || '', sup: it.sup || '', nf: !!it.nf, p: it.p}))")
    fr = [x for x in r if re.search(r'ferret', x['n'], re.I)]
    ok(fr and 'Made-up Arena' not in json.dumps(fr) and fr[0]['nf'] and not fr[0]['p'], f"B: ferret racing is never an unrelated arena: we say we couldn't find it, with no price ({fr})")
    gk = [x for x in r if re.search(r'kart', x['n'], re.I)]
    ok(gk and 'Made-up Karting' in json.dumps(gk), f"B: a real match still counts (go-karting at a karting track) ({gk})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
    # D: a football match priced from the named team's fixtures only, the same on page 2 and the plan
    def p1(route):
        body = json.loads(route.request.post_data or '{}'); ev = []
        if body.get('kind') == 'football':
            ev = [{'title': 'Manchester City v Everton', 'starts': '2027-03-03', 'venue': 'Made-up Stadium A', 'city': 'Manchester', 'country': 'UK', 'url': 'https://www.p1travel.com/en-GB/football/a', 'from': 75, 'hotelFrom': None, 'options': 2, 'paddock': False},
                  {'title': 'Manchester United v Everton', 'starts': '2027-03-13', 'venue': 'Made-up Stadium B', 'city': 'Manchester', 'country': 'UK', 'url': 'https://www.p1travel.com/en-GB/football/b', 'from': 167, 'hotelFrom': 410, 'options': 4, 'paddock': False}]
        route.fulfill(status=200, content_type='application/json', body=json.dumps({'source': 'p1', 'events': ev}))
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route('**/functions/v1/p1', p1)
    build(page, "Stag do for Tom in Manchester, 10 of us, March, 2 nights, £400 each. A Manchester United match and a night out.")
    it = E("(() => { const r = __t.allItems().find(([k, it]) => it && it.must && /united/i.test(it.n0 || it.n)); return r ? {p: r[1].p, s: r[1].s || ''} : null })()")
    ok(it and abs(it['p'] - 167) < 0.01, f"D: the United match is priced from United's fixture (£167), not City's (£75) ({it})")
    m = E("(__t.st.d.must || []).find(m => /united/i.test(m))")
    ok(m and E(f"__t.mustOpt({json.dumps(m)}).p") == 167, f"D: page 2 shows the same £167 ({m and E(f'__t.mustOpt({json.dumps(m)}).p')})")
    L = E("Object.values(__t.P1C || {}).flatMap(c => (c.list || []).map(e => e.title))")
    ok(L and not any('City' in t for t in L), f"D: no City games listed for a United must-do ({L})")
    b.close()
    # C: planning a day (Dubai: the waterpark moves to the arrival day, nothing adrenaline, water or driving after the boozy brunch, two big things a day at most)
    b, page, errs = new_page(p)
    E = page.evaluate
    build(page, "Stag do for Tom in Testville, 8 of us, March, 3 nights, £900 each. Boozy brunch, a waterpark, an escape room and a desert safari.")
    days = E("__t.DIDX().map(d => __t.dayItems(d).map(([k, it]) => ({n: it.n, must: !!it.must, big: __t.bigIt(k, it), t: __t.itTime(k, it) || ''})))")
    wd = [i for i, d in enumerate(days) if any(re.search('waterpark', x['n'], re.I) for x in d)]
    ok(wd == [0], f"C: the waterpark moves to the arrival day, which had room ({wd})")
    bd = [i for i, d in enumerate(days) if any(re.search('boozy brunch', x['n'], re.I) for x in d)]
    ok(bd and not any(re.search('safari|waterpark', x['n'], re.I) for x in days[bd[0]]), f"C: nothing adrenaline, water or driving on the boozy brunch day ({days[bd[0]] if bd else bd})")
    ok(all(sum(1 for x in d if x['big']) <= 2 for d in days), f"C: at most two big activities a day ({[[x['n'] for x in d if x['big']] for d in days]})")
    ok(not errs, f"no page errors {errs[:2]}")
    # C: a late landing moves or takes out our own picks; the clash list keeps the must-dos
    build(page, "Stag do for Tom in Barcelona, 8 of us, June, 2 nights, £500 each. Go-karting and a boat party.")
    before = E("__t.dayItems(0).filter(([k, it]) => __t.bigIt(k, it) && !it.must).map(([k, it]) => it.n)")
    E("(() => { __t.st.times = {arr: '19:00', dep: '', fly: true}; __t.st.edgeDone = __t.edgeAuto(); __t.sheet('edge'); })()"); page.wait_for_timeout(300)
    after = E("__t.dayItems(0).filter(([k, it]) => __t.bigIt(k, it) && !it.must).map(([k, it]) => it.n)")
    sh = E("(document.querySelector('.sheet') || document.body).innerText")
    ok(before and not after and 'moved our own picks' in sh.lower(), f"C: a 19:00 landing leaves no extras on the first day and says what moved ({before} -> {after})")
    ok(not any(n in sh.split('Clashes with your times')[-1] for n in before) if 'Clashes with your times' in sh else True, "C: the clash warning doesn't list our own picks")
    E("__t.closeSheet ? __t.closeSheet() : (__t.st.sheet = null)")
    # C: gambling is "Pay on the day, your own stake" and stays out of the budget
    o = E("__t.mustOpt('casino night')")
    ok(o and o.get('stake') and not o.get('p'), f"C: a casino night is your own stake, £0 in the budget ({o})")
    # C: a confirmed event on the last day has "Breakfast" before it, with no ", then home"
    build(page, "Stag do for Tom in Testville, 8 of us, March, 2 nights, £500 each. Go-karting and a night out.")
    k = E("(__t.allItems().find(([k, it]) => it && it.must && /kart/i.test(it.n0 || it.n)) || [])[0]")
    last = E("__t.DAYS().length - 1")
    E("(() => { const L = __t.DAYS().length - 1; __t.st.added[L] = (__t.st.added[L] || []).concat([{n: 'Testville v Madeupton', s: 'Made-up Stadium', p: 60, i: 'ball', must: true, mm: 'football match', found: true}]); __t.render(); })()"); page.wait_for_timeout(300)
    ld = E("__t.dayItems(__t.DAYS().length - 1).map(([k, it]) => ({n: it.n, t: __t.itTime(k, it) || ''}))")
    bf = [x for x in ld if x['n'] == 'Breakfast']
    ok(bf and bf[0]['t'] <= '10:00' and not any('then home' in x['n'] for x in ld), f"C: Breakfast before a last-day match, no ', then home' ({ld})")
    ok(not errs, f"no page errors {errs[:2]}")
    # A3: "Ask for it" opens the message to read, change and send
    E("__t.st.payDet = {...(__t.st.payDet || {}), SB: {name: 'Sam Test', sort: '11-22-33', acct: '12345678'}}")  # 26 Dec (D8): no money message until your own payment details are saved
    E("__t.st.balReq = false"); E("__t.ACT.reqBal()"); page.wait_for_timeout(300)
    ok(E("__t.st.sheet") == 'remindFree' and E("!!document.querySelector('[contenteditable=true]')"), f"A3: Ask for it opens the message to change and send ({E('__t.st.sheet')})")
    E("__t.st.sheet = null; __t.render()")
    # F2: a map card at the top of the Plan, with the plan's stops as pins; F1: "See it as Tom sees it" on Invite too
    build(page, "Stag do for Tom in Barcelona, 8 of us, June, 2 nights, £500 each. Go-karting and a boat party.")
    ml = page.locator('#view button[data-act="wmOpen"]', has_text='On a map')  # B326.2: beside Day by day
    ok(ml.count() == 1, "F2: the Plan opens with the weekend map link (one line since the night run, 26 Dec L1)")
    ok(ml.bounding_box()['height'] <= 48, "F2: the map link is one compact row")
    ml.click(); page.wait_for_timeout(400)
    ok(E("__t.st.screen") == 'wmap', f"F2: tapping it opens the weekend map ({E('__t.st.screen')})")
    E("__t.go('invite')"); page.wait_for_timeout(400)
    ok(page.locator('#view [data-sheet="invPrev"]').count() == 1, "F1: See it as Tom sees it on Invite")
    page.click('#view [data-sheet="invPrev"]'); page.wait_for_timeout(200); page.locator('.sheet [data-act="seeHon"]').click(); page.wait_for_timeout(400)
    ok(E("__t.st.asHon") and 'Back to your view' in page.inner_text('#view'), "F1: it opens the Plan as Tom sees it, with Back to your view")
    E("__t.ACT.seeMine && __t.ACT.seeMine()")
    # A4 (the same going words on Home, Plan, Lock and Group) is checked in check_e2e72_10dec
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
