"""B212 (Samuel, 18 Dec 14:48: the Austin stag's "Baseball game" was planned at Lucian-Hamilton Field, St. Edward's University's 500-seat ground,
and its description said "A Major League Baseball game"; Austin has no Major League team. "AI names it, Google confirms"): the AI reader's
venue ("team | ground | town | level | note", checked live on understand v27: Round Rock Express | Dell Diamond | Round Rock | Triple-A minor
league | "Austin has no Major League Baseball team…") is used only when Google finds a stadium by that name; page 2 shows the note; with no
venue and no team named, no ground is guessed; a named team ("Liverpool match", "Manchester United match") is searched as before."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
NOTE = "Austin has no Major League Baseball team. The Round Rock Express (Triple-A) play at Dell Diamond in Round Rock, north of Austin."
def must(asked, name, what, venue=''):
    return {"asked": asked, "name": name, "what": what, "parts": [{"name": "match ticket", "per": "person", "gbp": 25, "optional": False}], "search": [name.lower()], "every_day": False,
            "when": "any", "plain_night_out": False, "allowed": True, "not_allowed_reason": "", "venue": venue}
U = {"theme": "stag weekend", "where": {"asked": "Austin", "level": "town", "fits": True, "note": "", "suggestions": []},
     "musts": [must("a baseball game", "Baseball game", "Watching a professional baseball game from the stands.", "Round Rock Express | Dell Diamond | Round Rock | Triple-A minor league | " + NOTE),
               must("a night out", "Night out", "An evening of bars and clubs, paid for on the night.")],
     "stay": "", "ideas": [], "questions": [], "unclear": [],
     "details": {"type": "stag", "names": ["Tom"], "people": 10, "place": "Austin", "country": "United States", "month": "July", "date": "", "nights": 2,
                 "budget": {"amount": 600, "per": "person", "flights": "unknown"}, "flying_from": "", "bring": [], "avoid": []}}
GROUNDS = {"dell diamond": [{"id": "gdd", "name": "Dell Diamond", "lat": 30.5273, "lon": -97.6305, "type": "stadium", "types": ["stadium", "sports_complex", "athletic_field"], "addr": "3400 E Palm Valley Blvd, Round Rock, TX 78665, USA"}],
           "baseball": [{"id": "glh", "name": "Lucian-Hamilton Field", "lat": 30.2313, "lon": -97.7526, "type": "stadium", "types": ["stadium", "athletic_field"], "addr": "3001 S Congress Ave, Austin, TX 78704, USA"}]}
SEEN = []
def places(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    q = str(body.get('q', '')).lower(); SEEN.append(q)
    out = next((v for k, v in GROUNDS.items() if q.startswith(k) or (k == 'baseball' and 'baseball' in q)), [])
    # placed near whatever centre the test's map lookup gave the town (the mock doesn't know Austin)
    la, lo = float(body.get('lat') or 0), float(body.get('lon') or 0)
    out = [dict(x, lat=la + (0.25 if x['id'] == 'gdd' else 0.02), lon=lo + 0.05) for x in out]
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))
BRIEF = "Stag do for Tom in Austin, 10 of us, July, 2 nights, £600 each. A baseball game and a night out."
def build_ai(page, brief, u):
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; {('__t.aiApply(' + json.dumps(u) + ');') if u else ''} __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1500)
    return E("__t.allItems().filter(([k, it]) => it && it.must && /baseball/i.test(it.n0 || it.n)).map(([k, it]) => ({n: it.n, s: it.s || '', sup: it.sup || '', nf: !!it.nf}))")
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), places)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    ok(E("__t.sportMust('Baseball game')") and E("__t.sportMust('Liverpool match')") and not E("__t.sportMust('Stadium tour')") and not E("__t.sportMust('Sports bar to watch the game')") and not E("__t.sportMust('Five-a-side football')"), "match must-dos are told apart from tours, bars and playing")
    ok(E("__t.groundFits({name: 'Dell Diamond', types: ['stadium']}, 'Dell Diamond')") and not E("__t.groundFits({name: 'Lucian-Hamilton Field', types: ['stadium']}, 'Dell Diamond')") and not E("__t.groundFits({name: 'Dell Diamond Car Park', types: ['parking']}, 'Dell Diamond')"), "the ground counts only as a stadium of that name")
    r = build_ai(page, BRIEF, U)
    txt = json.dumps(r)
    ok(r and 'Dell Diamond' in txt and 'Lucian' not in txt, f"with the AI's venue confirmed by Google, the match is at Dell Diamond ({r})")
    ok(any(q.startswith('dell diamond') for q in SEEN), f"the ground was looked up by name ({[q for q in SEEN if 'dell' in q or 'baseball' in q][:3]})")
    E("__t.st.screen = 'playback'; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok(NOTE in v, "page 2 says Austin has no Major League team and names the Round Rock Express at Dell Diamond")
    ok('Major League Baseball game' not in v, "no claim of a Major League game in Austin")
    # Google doesn't confirm the ground: no guess
    GROUNDS['dell diamond'] = []
    r = build_ai(page, BRIEF.replace('10 of us', '11 of us'), U)
    ok(r and 'Lucian' not in json.dumps(r), f"unconfirmed ground: still no university field ({r})")
    # word reader only (no AI venue): a match with no team named gets no guessed ground
    r = build_ai(page, BRIEF.replace('10 of us', '12 of us'), None)
    ok(r and 'Lucian' not in json.dumps(r), f"word reader: no ground guessed for 'a baseball game' ({r})")
    # a named team is searched as before
    ok(E("(() => { __t.st.d.mustAI = {}; return __t.sportMust('Manchester United match') && __t.venueOf('Manchester United match').ground === ''; })()"), "a named team without a venue still goes to the usual search")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
