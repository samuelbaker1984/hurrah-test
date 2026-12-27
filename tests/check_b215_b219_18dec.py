"""B215–B219 (Samuel, 18 Dec 15:48–15:50, Las Vegas stag on ?v=158; pop-ups ~16:05: build all now, tonight if ready).
B215: the first-named must-do on the first full day, the rest spread evenly; gambling on Saturday afternoon; no packed day once the
partners' real lengths are in. B216: a meal must-do ("Vegas food", a steakhouse or buffet meal) takes a dinner, not a Viator food tour.
B217: the last morning outside our list takes a free thing the AI names and Google finds (Fountains of Bellagio and the like).
B219: a show must-do's Viator pick is a stage show (Viator's show tags), not a game-show studio; a steakhouse is never the bars step."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
def must(asked, name, what, part, gbp, search, when='any'):
    return {"asked": asked, "name": name, "what": what, "parts": [{"name": part, "per": "person", "gbp": gbp, "optional": False}], "search": search, "every_day": False,
            "when": when, "plain_night_out": False, "allowed": True, "not_allowed_reason": "", "venue": ""}
U = {"theme": "stag weekend", "where": {"asked": "las Vegas", "level": "town", "fits": True, "note": "", "suggestions": []},
     "musts": [must("go gambling", "Gambling", "A casino session at the tables or slots on the main resort strip.", "gambling budget", 300, ["casino"]),
               must("a good las Vegas show", "Las Vegas show", "A ticketed evening production such as a magic, music or acrobatic show.", "show ticket", 110, ["las vegas show"], 'evening'),
               must("some real las Vegas food", "Vegas food", "A group meal at a steakhouse or buffet-style restaurant in a casino resort.", "group dinner", 90, ["steakhouse"]),
               must("maybe some shooting", "Shooting", "A guided session at an indoor gun range firing a selection of pistols and rifles.", "range package", 160, ["gun range"])],
     "stay": "", "ideas": [], "questions": [], "unclear": [],
     "details": {"type": "stag", "names": ["Tom"], "people": 13, "place": "Las Vegas", "country": "United States", "month": "February", "date": "", "nights": 3,
                 "budget": {"amount": 2000, "per": "person", "flights": "unknown"}, "flying_from": "", "bring": [], "avoid": []}}
VU = 'https://www.viator.com/tours/Las-Vegas/'
def vp(code, title, frm, mins, tags, rating=4.8):
    return {"code": code, "title": title, "from": frm, "rating": rating, "reviews": 200, "minutes": mins, "url": VU + code, "tags": tags}
SHOWS = [vp("S3", "Great Big Game Show Las Vegas: Immersive Studio at Forum Shops", 34, 75, [367661, 20217, 367653, 21860, 367654, 367667, 20212], 4.97),
         vp("S1", "Mystère by Cirque du Soleil at Treasure Island Hotel & Casino", 68, 90, [11917, 21765, 22143, 367661, 11908, 12069], 4.4),
         vp("S2", "An R-Rated Magic Show at Planet Hollywood Resort and Casino", 25, 75, [21765, 11907, 11917, 11908, 21972, 11925], 4.9)]
FOOD = [vp("F1", "Las Vegas Food Tour: 9 Global Tastings on the Strip", 89, 180, [21567])]
SHOOT = [vp("G1", "Machine Gun Experience on the Strip", 150, 90, [21447, 11923])]
MISC = [vp("M1", "Exotic Car Driving Experience at Las Vegas Motor Speedway", 220, 60, [21761, 11923]),
        vp("M2", "Hoover Dam Small Group Tour from Las Vegas", 95, 300, [11938, 22083]),
        vp("M3", "Las Vegas Indoor Skydiving Experience", 110, 60, [11923, 21909])]
def viator(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if isinstance(body.get('meet'), list):
        return route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"meet": {}}))
    q = str(body.get('q', '')).lower()
    P = SHOWS if 'show' in q else FOOD if 'food' in q or 'steak' in q else SHOOT if 'shoot' in q or 'gun' in q else MISC + SHOWS[:1] + FOOD
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"products": P, "total": len(P), "dest": {"id": "684", "name": "Las Vegas", "km": 0}}))
NAMED = ["Fountains of Bellagio", "Fremont Street Experience", "Welcome to Fabulous Las Vegas Sign", "Bellagio Conservatory & Botanical Gardens", "Red Rock Canyon National Conservation Area"]
FREEUSED = []
def understand(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if 'free_for' in body:
        FREEUSED.append(body)
        return route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"free": NAMED}))
    route.fulfill(status=503, content_type="application/json", headers=CORS, body=json.dumps({"error": "off"}))
PL = {"fountains of bellagio": ("Fountains of Bellagio", "fountain", ["fountain", "tourist_attraction"], 0.004),
      "bellagio conservatory": ("Bellagio Conservatory & Botanical Gardens", "botanical_garden", ["botanical_garden", "tourist_attraction", "scenic_spot"], 0.005),
      "welcome to fabulous": ("Welcome to Fabulous Las Vegas", "tourist_attraction", ["tourist_attraction", "historical_landmark"], 0.03),
      "fremont street": ("Fremont Street Experience", "tourist_attraction", ["tourist_attraction"], 0.05),
      "red rock canyon": ("Red Rock Canyon National Conservation Area", "park", ["park", "national_park"], 0.3),
      "casino": ("Golden Nugget Las Vegas Hotel & Casino", "casino", ["casino", "resort_hotel", "lodging"], 0.01),
      "gun range": ("Strip Gun Club", "shooting_range", ["point_of_interest"], 0.008),
      "steakhouse": ("Gordon Ramsay Steak", "steak_house", ["steak_house", "bar", "restaurant"], 0.006),
      "bar": ("Delmonico Steakhouse", "steak_house", ["steak_house", "bar", "restaurant"], 0.007)}
QS = []
def places(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    q = str(body.get('q', '')).lower(); QS.append(q)
    la, lo = float(body.get('lat') or 0), float(body.get('lon') or 0)
    out = []
    for k, (n, t, ts, off) in PL.items():
        if q.startswith(k) or (k == 'bar' and q.split(' in ')[0] in ('bar', 'bars', 'pub', 'cocktail bar')):
            out.append({"id": "g" + re.sub(r'\W', '', n)[:12], "name": n, "lat": la + off, "lon": lo + off / 2, "type": t, "types": ts, "addr": n + ", Las Vegas, NV, USA"})
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))
BRIEF = "Me and 12 lads want to go on Tom's stag do to las Vegas. I reckon February. We want to go all out so about 2,000 pounds per person. We need to go gambling, get a good las Vegas show, and have some real las Vegas food and maybe some shooting."
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), viator)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), places)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/understand.*"), understand)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    ok(E("__t.mealMust('Vegas food', {name: 'Vegas food', desc: 'A group meal at a steakhouse or buffet-style restaurant'})") and not E("__t.mealMust('Food tour', {name: 'Food tour', desc: 'A walking food tour'})") and not E("__t.mealMust('Cooking class', {name: 'Cooking class', desc: 'Learn to cook a meal'})"), "B216: a meal must-do is told apart from food tours and classes")
    ok(E("__t.SHOWTAG.has(12069) && __t.SHOWTAG.has(21765) && !__t.SHOWTAG.has(20212) && !__t.SHOWTAG.has(12054)"), "B219: Viator's show tags (Cirque, Shows) count; escape rooms and Nightlife don't")
    E(f"(() => {{ const t = {BRIEF!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.aiApply({json.dumps(U)}); __t.ACT.buildPlan(); }})()")
    for _ in range(140):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2500)
    D = E("__t.DAYS().map((_, d) => __t.dayItems(d).map(([k, it]) => ({k, n: it.n, mm: it.mm || '', must: !!it.must, i: it.i, meal: !!it.meal, sup: it.sup || '', partner: !!it.partner, s: it.s || '', t: (__t.daySched ? (__t.daySched(d) || {})[k] : '') || ''})))")
    names = [[x['n'] for x in d] for d in D]
    print('PLAN', json.dumps(names))
    ok(len(D) == 4, f"Friday to Monday ({len(D)} days)")
    gd = [i for i, d in enumerate(D) for x in d if (x['mm'] == 'Gambling' or x['n'] == 'Gambling')]
    ok(gd == [1], f"B215: gambling, the first-named must-do, is on Saturday, the first full day ({gd})")
    gt = [x['t'] for x in D[1] if (x['mm'] == 'Gambling' or x['n'] == 'Gambling')]
    ok(gt and gt[0] and h(gt[0]) >= 13, f"B215: gambling in the afternoon ({gt})")
    md = {i: sum(1 for x in D[i] if x['must'] and x['i'] not in ('fork', 'moon', 'bed')) for i in (1, 2)}
    ok(abs(md[1] - md[2]) <= 1, f"B215: must-do activities spread evenly over Saturday and Sunday ({md})")
    ok(E("__t.busyDays()") == [], f"B215: no packed day ({E('__t.busyDays()')}, loads {[round(E(f'__t.dayLoad({d})'), 1) for d in range(len(D))]})")
    E("__t.render()"); page.wait_for_timeout(300)
    ok('A packed day' not in page.inner_text('#view'), "B215: no 'A packed day' warning")
    food = [x for d in D for x in d if x['mm'] == 'Vegas food']
    ok(food and all(x['meal'] and x['i'] == 'fork' for x in food), f"B216: 'Vegas food' is a dinner ({food})")
    ok(not any('Food Tour' in x['n'] or 'Food Tour' in x['sup'] for d in D for x in d), "B216: no Viator food tour in its place")
    ok(not E("__t.allItems().some(([k, it]) => it && it.meal && __t.ptEligible ? __t.ptEligible(k, it) : false)"), "B216: a meal must-do gets no partner pick")
    show = E("(() => { const f = __t.allItems().find(([k, it]) => it && it.must && /Las Vegas show/.test([it.mm, it.phm, it.n0, it.n].join(' '))); if (!f) return null; const l = [" + ",".join(json.dumps(x) for x in SHOWS) + "]; const p = __t.ptPick1(f[0], f[1], l.map(x => ({...x, g: 1}))); return p ? p.title : null; })()")
    ok(show and 'Game Show' not in show and ('Mystère' in show or 'Magic' in show), f"B219: the show must-do's Viator pick is a stage show ({show})")
    last = D[-1]
    lf = [x for x in last if x['n'] in ('Fountains of Bellagio', 'Bellagio Conservatory & Botanical Gardens', 'Welcome to Fabulous Las Vegas', 'Fremont Street Experience')]
    br = [x for x in last if re.search(r'then (?:fly )?home', x['n'], re.I)]
    ok(lf, f"B217: Monday has a free thing the AI named and Google found ({[x['n'] for x in last]}; asked: {bool(FREEUSED)})")
    ok(lf and br and h(lf[0]['t']) is not None and h(br[0]['t']) is not None and h(lf[0]['t']) < h(br[0]['t']), f"B217: before brunch ({lf and lf[0]['t']}, {br and br[0]['t']})")
    ok(FREEUSED and set(FREEUSED[0].keys()) <= {'free_for', 'country', 'near'}, f"B217: only the place (and the stay's name, B224) is sent ({FREEUSED[:1]})")
    ok(not any('Red Rock' in x['n'] for d in D for x in d), "B217: a named place too far from the stay isn't used")
    bars = [x for d in D for x in d if x['k'] == 'night' or (x['i'] == 'moon' and 'club' not in x['n'].lower())]
    ok(not any('Steakhouse' in x['s'] or 'Steak' in x['sup'] for x in bars), f"B219: the bars step isn't a steakhouse ({[x['s'] for x in bars]})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
