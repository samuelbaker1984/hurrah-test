"""B221–B224 (Samuel, 18 Dec 18:12, Dubai plan; pop-ups ~18:20: build now).
B221: Saturday's dinner wasn't found though Google had ten restaurants on the Palm (real answers of 18 Dec used here).
B222: nothing that needs a clear head (skydive) after a drinking event that day: before it, else another day.
B223: must-dos first in the day, extras after.
B224: the last morning takes a free thing within about 30 minutes of the stay; the AI is told the stay's area; far-off names don't stop the nearby search."""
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
U = {"theme": "stag weekend", "where": {"asked": "Dubai", "level": "town", "fits": True, "note": "", "suggestions": []},
     "musts": [must("a boozy brunch", "Boozy brunch", "A bottomless brunch with drinks included.", "brunch with drinks", 90, ["boozy brunch"]),
               must("a skydive", "Skydive", "A tandem skydive over the Palm.", "tandem skydive", 450, ["skydive"]),
               must("a waterpark", "Waterpark", "A day at a waterpark.", "waterpark entry", 75, ["waterpark"])],
     "stay": "", "ideas": [], "questions": [], "unclear": [],
     "details": {"type": "stag", "names": ["Dan"], "people": 10, "place": "Dubai", "country": "United Arab Emirates", "month": "March", "date": "", "nights": 3,
                 "budget": {"amount": 1500, "per": "person", "flights": "unknown"}, "flying_from": "", "bring": [], "avoid": []}}
# Made-up restaurants in the shape Google returns (Google results are never stored, so none are kept here)
REST = [{"id": f"gr{i}", "name": n, "address": "Palm Jumeirah, Dubai", "lat": 25.1124 + d, "lon": 55.139 + d, "type": t, "types": ts} for i, (n, t, ts, d) in enumerate([
    ("Test Rooftop Lounge", "restaurant", ["restaurant", "lounge_bar", "night_club", "bar"], 0.001),
    ("Test Fusion Kitchen", "asian_fusion_restaurant", ["asian_fusion_restaurant", "restaurant"], -0.004),
    ("Test Seafood House", "seafood_restaurant", ["seafood_restaurant", "restaurant"], 0.002),
    ("Test Grill Room", "steak_house", ["steak_house", "bar", "restaurant"], -0.002),
    ("Test Italian", "italian_restaurant", ["italian_restaurant", "restaurant"], 0.003)])]
VU = 'https://www.viator.com/tours/Dubai/'
def vp(code, title, frm, mins, tags, rating=4.8):
    return {"code": code, "title": title, "from": frm, "rating": rating, "reviews": 200, "minutes": mins, "url": VU + code, "tags": tags}
MISC = [vp("E1", "NoWayOut Escape Room Dubai", 25, 60, [20212]), vp("D1", "Desert Safari with BBQ Dinner", 60, 360, [11938])]
def viator(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if isinstance(body.get('meet'), list):
        return route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"meet": {}}))
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"products": MISC, "total": len(MISC), "dest": {"id": "828", "name": "Dubai", "km": 0}}))
FREE = []
def understand(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if 'free_for' in body:
        FREE.append(body)
        names = ["Dubai Fountain", "Al Fahidi Historical Neighbourhood", "Kite Beach"] + (["The Palm Boardwalk"] if body.get('near') else [])
        return route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"free": names}))
    route.fulfill(status=503, content_type="application/json", headers=CORS, body=json.dumps({"error": "off"}))
FAR = {"dubai fountain": ("The Dubai Fountain", ["tourist_attraction"], 0.11, 0.14), "al fahidi": ("Al Fahidi Historical Neighbourhood", ["historical_landmark", "tourist_attraction"], 0.15, 0.16),
       "kite beach": ("Kite Beach", ["beach"], 0.08, 0.09), "the palm boardwalk": ("The Palm Boardwalk", ["tourist_attraction", "scenic_spot"], 0.004, 0.003)}
def places(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    q = str(body.get('q', '')).lower(); la, lo = float(body.get('lat') or 0), float(body.get('lon') or 0)
    out = []
    for k, (n, ts, a, b2) in FAR.items():
        if q.startswith(k): out.append({"id": "g" + re.sub(r'\W', '', n)[:12], "name": n, "lat": la + a, "lon": lo + b2, "type": ts[0], "types": ts, "address": n + ", Dubai"})
    if re.search(r'restaurant|dinner|food|steak|brunch|meal|eat|curry|tapas|cafe', q):
        out = [{**r, "lat": la + (r['lat'] - 25.1124), "lon": lo + (r['lon'] - 55.139)} for r in REST]
    if re.search(r'hotel|hostel|apartment|resort', q): out = [{"id": "ghot", "name": "Test Palm Hotel", "lat": la + 0.003, "lon": lo + 0.002, "type": "hotel", "types": ["hotel", "lodging"], "address": "Palm Jumeirah, Dubai"}]
    if re.search(r'skydiv', q): out = [{"id": "gsky", "name": "Skydive Dubai", "lat": la + 0.01, "lon": lo + 0.01, "type": "sports_activity_location", "types": ["sports_activity_location"], "address": "Dubai"}]
    if re.search(r'waterpark|water park', q): out = [{"id": "gjb", "name": "Jungle Bay Waterpark", "lat": la + 0.002, "lon": lo, "type": "water_park", "types": ["water_park", "amusement_park"], "address": "Palm Jumeirah"}]
    if re.search(r'\bpark\b', q) and not out: out = [{"id": "gpk", "name": "Zabeel Park", "lat": la + 0.2, "lon": lo + 0.2, "type": "park", "types": ["park"], "address": "Dubai"}]
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))
BRIEF = "Stag do for Dan in Dubai, 10 of us, March, 3 nights, £1,500 each. A boozy brunch, a skydive and a waterpark."
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), viator)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), places)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/understand.*"), understand)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {BRIEF!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.aiApply({json.dumps(U)}); __t.ACT.buildPlan(); }})()")
    for _ in range(140):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2500)
    D = E("__t.DAYS().map((_, d) => __t.dayItems(d).map(([k, it]) => ({k, n: it.n, mm: it.mm || it.phm || '', must: !!it.must, i: it.i, nf: !!it.nf, s: it.s || '', t: (__t.daySched(d) || {})[k] || ''})))")
    print('PLAN', json.dumps([[(x['n'], x['t'], x['nf']) for x in d] for d in D]))
    din = [x for d in D for x in d if x['i'] == 'fork' and re.search(r'dinner', x['k'] + ' ' + x['n'], re.I)]
    ok(din and not any(x['nf'] for x in din), f"B221: every dinner has a restaurant ({[(x['k'], x['n'], x['nf']) for x in din]})")
    def day_of(mm): return [i for i, d in enumerate(D) for x in d if x['mm'] == mm]
    def tm(mm): return [h(x['t']) for d in D for x in d if x['mm'] == mm and x['t']]
    sd, bd = day_of('Skydive'), day_of('Boozy brunch')
    ok(sd and bd and (sd[0] != bd[0] or (tm('Skydive') and tm('Boozy brunch') and tm('Skydive')[0] < tm('Boozy brunch')[0])), f"B222: the skydive isn't after the boozy brunch on the same day (skydive {sd} {tm('Skydive')}, brunch {bd} {tm('Boozy brunch')})")
    ok(E("__t.clearHead({n: 'Skydive Dubai', mm: 'Skydive'})") and E("__t.clearHead({n: 'Go-karting'})") and not E("__t.clearHead({n: 'Escape room'})"), "B222: skydiving and karting need a clear head; an escape room doesn't")
    bad = []
    for d in D:
        ts = sorted([(h(x['t']), x['must'], x['n']) for x in d if x['t'] and h(x['t']) is not None and x['i'] not in ('fork', 'moon', 'bed')], key=lambda y: y[0])
        seen_extra = False
        for t, m, n in ts:
            if not m: seen_extra = True
            elif seen_extra and not re.search(r'boozy|bar|crawl|tasting', n, re.I): bad.append(n)
    ok(not bad, f"B223: must-dos come before our extras in each day ({bad})")
    # B222 directly: put the skydive on the boozy brunch's day, after it, then the check moves it
    r = E("""(() => { const f = n => __t.allItems().find(([k, it]) => it && (it.mm || it.phm) === n); const sk = f('Skydive'), br = f('Boozy brunch'); if (!sk || !br) return 'missing'; if (sk[2] !== br[2]) __t.moveTo(sk[0], br[2]); const s2 = f('Skydive'); const before = s2[2]; __t.soberFix(); const s3 = f('Skydive'); const S = __t.daySched(s3[2]) || {}; const B = __t.daySched(br[2]) || {}; return {brunchDay: br[2], before, after: s3[2], skT: S[s3[0]], brT: B[br[0]]}; })()""")
    ok(isinstance(r, dict) and (r['after'] != r['brunchDay'] or (h(r['skT']) is not None and h(r['brT']) is not None and h(r['skT']) < h(r['brT']))), f"B222: a skydive put after the boozy brunch moves to another day ({r})")
    # B221 directly: a dinner at the same place as a must-do takes the next restaurant
    r2 = E("""(() => { const F = __t.st.found; const it = {n: 'Dinner', i: 'fork', sup: (F.food[0] || {}).n}; const v = __t.slotAlt('dinner', it, F, new Set([it.sup])); return v ? [v.sup, v.n, !!v.ph] : null; })()""")
    ok(r2 and r2[0] and r2[0] != REST[0]['name'] and r2[1] == 'Dinner' and not r2[2], f"B221: a dinner that repeats a must-do's restaurant takes the next one ({r2})")
    last = D[-1]
    free = [x for x in last if x['i'] not in ('fork',) and not re.search(r'then (?:fly )?home', x['n'], re.I)]
    ok(free, f"B224: Monday has a free thing before brunch ({[x['n'] for x in last]})")
    ok(FREE and FREE[0].get('near'), f"B224: the free-things read is told the stay's area ({FREE[:1]})")
    ok(not any(x['n'] in ('The Dubai Fountain', 'Al Fahidi Historical Neighbourhood') for d in D for x in d), "B224: far-off sights (over 30 minutes) aren't used")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
