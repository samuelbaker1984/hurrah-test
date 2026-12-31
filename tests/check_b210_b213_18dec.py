"""B210, B211, B213 (Samuel, 18 Dec 14:48–14:56, Austin stag on ?v=157; "All now, tonight if ready").
B210: three shooting experiences ("Full Auto - AR15", "Pistol Introduction", "Private Shooting Experience in Austin with Seven Firearms")
went in one plan because only one had a kind word in its title. The kind now comes from Viator's own category tags first (all three carry
"Shooting Ranges", checked live 18 Dec), then the title, then the activity searched for; one of each kind per plan.
B211: the last morning outside our researched list takes a live free place near the stay, before brunch (B185 said so; built only for
"Free morning" slots). B213: a plan we just built never shows "A packed day"."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
U = 'https://www.viator.com/tours/Austin/'
HORSE, KAYAK = 11973, 12047
# titles and tags as Viator returned them for "shooting" in Austin on 18 Dec (smoke run 50321985253)
P = [
  {"code": "1001P1", "title": "Full Auto - AR15", "from": 92, "rating": 5, "reviews": 40, "minutes": 90, "url": U + "a", "tags": [21972, 21909, 21447, 21910, 11923]},
  {"code": "1001P2", "title": "Pistol Introduction", "from": 63, "rating": 5, "reviews": 31, "minutes": 60, "url": U + "b", "tags": [21447, 21909, 22083]},
  {"code": "1001P3", "title": "Private Shooting Experience in Austin with Seven Firearms", "from": 319, "rating": 4.9, "reviews": 22, "minutes": 180, "url": U + "c", "tags": [21910, 21909, 21447]},
  {"code": "1001P4", "title": "Austin Yacht Charter Experience on Lake Travis", "from": 140, "rating": 4.8, "reviews": 80, "minutes": 180, "url": U + "d", "tags": [11929, 21701, 22189]},
  {"code": "1001P5", "title": "Austin Hill Country Horse Trail Ride", "from": 85, "rating": 4.9, "reviews": 120, "minutes": 120, "url": U + "e", "tags": [HORSE]},
  {"code": "1001P6", "title": "Downtown Austin Food and History Tour", "from": 75, "rating": 4.8, "reviews": 300, "minutes": 150, "url": U + "f", "tags": [21567]},
  {"code": "1001P7", "title": "Austin Kayak Tour of Lady Bird Lake", "from": 55, "rating": 4.9, "reviews": 210, "minutes": 120, "url": U + "g", "tags": [KAYAK]},
]
def viator(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    if isinstance(body.get('meet'), list):
        return route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"meet": {}}))
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"products": P, "total": len(P), "dest": {"id": "5021", "name": "Austin", "km": 0}}))
FREE = {"park": [{"id": "gp1", "name": "Zilker Metropolitan Park", "lat": 30.2669, "lon": -97.7729, "type": "park", "types": ["park", "tourist_attraction"], "addr": "2207 Lou Neff Rd, Austin, TX 78746, USA"},
                 {"id": "gp2", "name": "Butler Park", "lat": 30.2627, "lon": -97.7516, "type": "park", "types": ["park"], "addr": "1000 Barton Springs Rd, Austin, TX 78704, USA"}],
        "beach": [{"id": "gp3", "name": "Secret Beach", "lat": 30.2577, "lon": -97.7195, "type": "beach", "types": ["beach", "natural_feature"], "addr": "Secret Beach, Austin, TX 78702, USA"}],
        "viewpoint": [{"id": "gp4", "name": "Mount Bonnell", "lat": 30.3208, "lon": -97.7734, "type": "tourist_attraction", "types": ["tourist_attraction", "park"], "addr": "3800 Mt Bonnell Rd, Austin, TX 78731, USA"}],
        "landmark": [{"id": "gp5", "name": "Texas State Capitol", "lat": 30.2747, "lon": -97.7404, "type": "tourist_attraction", "types": ["tourist_attraction", "historical_landmark"], "addr": "1100 Congress Ave., Austin, TX 78701, USA"}]}
# B337 (31 Dec): the plan now keeps a real hotel, and the map's stand-in puts Austin's hotels at London's centre, so the free places go beside them
for L in FREE.values():
    for x in L: x['lat'] += 51.5072 - 30.2672; x['lon'] += -0.1276 + 97.7431
def places(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    q = str(body.get('q', '')).lower()
    out = next((v for k, v in FREE.items() if q.startswith(k)), [])
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))
BRIEF = "Stag do for Tom in Austin, 10 of us, July, 3 nights, £900 each. A barbecue feast, go karting and a night out."
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/viator.*"), viator)
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), places)
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    ok(E("__t.actGroups('Full Auto - AR15')") == [] and E("__t.actGroups('Pistol Introduction')") == [], "before Viator's tags are known, two of the titles have no kind (why it happened)")
    ok(all(E(f"__t.TAGK[{t}]") == 'shooting' for t in (21447, 13138, 21641, 21549)) and E("__t.TAGK[22189]") == 'boat' and not E("__t.TAGK[21913]"), "Viator's shooting tags map to shooting, boat tours to boat; the broad 'Tours, Sightseeing & Cruises' to nothing")
    D = build(page, BRIEF); page.wait_for_timeout(2500)
    names = [x['n'] for d in D for x in d]
    ok(all('shooting' in E(f"__t.actGroups({t['title']!r})") for t in P[:3]), "with the tags noted, all three Austin shooting products are 'shooting'")
    ok(E("__t.sameAct('Full Auto - AR15', 'Pistol Introduction')") and E("__t.sameAct('Pistol Introduction', 'Private Shooting Experience in Austin with Seven Firearms')"), "they count as the same kind")
    ok(not E("__t.sameAct('Full Auto - AR15', 'Austin Hill Country Horse Trail Ride')"), "shooting and horse riding are different kinds")
    shoot = [n for n in names if re.search(r'AR15|Pistol|Shooting Experience', n)]
    ok(len(shoot) <= 1, f"at most one shooting experience in the plan ({shoot})")
    kinds = {}
    for n in names:
        for g in E(f"__t.actGroups({n!r})"):
            kinds.setdefault(g, []).append(n)
    rep = {g: v for g, v in kinds.items() if len(v) > 1 and g not in ('walk',)}
    ok(not rep, f"no kind twice in the plan ({rep})")
    partners = E("__t.allItems().filter(([k, it]) => it && it.partner).map(([k, it]) => it.n)")
    ok(len(partners) >= 2, f"spare budget still went on partner activities, of different kinds ({partners})")
    # B211: the last morning
    last = D[-1]
    lf = [x for x in last if x['n'] in ('Zilker Metropolitan Park', 'Butler Park', 'Mount Bonnell', 'Texas State Capitol', 'Secret Beach')]
    br = [x for x in last if re.search(r'then home', x['n'], re.I)]
    ok(lf, f"B211: the last morning has a live free place ({[x['n'] for x in last]})")
    ok(lf and br and h(lf[0]['t']) is not None and h(br[0]['t']) is not None and h(lf[0]['t']) < h(br[0]['t']), f"B211: before brunch ({lf and lf[0]['t']}, brunch {br and br[0]['t']})")
    ok(lf and lf[0]['n'] != 'Secret Beach', "B211: a park or landmark before a beach on the last morning")
    used = [x['n'] for d in D for x in d if x['n'] in ('Zilker Metropolitan Park', 'Butler Park', 'Mount Bonnell', 'Texas State Capitol', 'Secret Beach')]
    ok(len(used) == len(set(used)), f"B211: no live free place twice ({used})")
    s = E("__t.allItems().filter(([k, it]) => it && it.liveFree).map(([k, it]) => it.s)")
    ok(s and all('Free · near your stay' in x for x in s), "live free places say 'Free · near your stay'")
    # B213
    ok(E("__t.busyDays()") == [], f"B213: no packed day when the plan first shows (busy: {E('__t.busyDays()')}, loads {[round(E(f'__t.dayLoad({d})'), 1) for d in range(len(D))]})")
    E("__t.render()"); page.wait_for_timeout(300)
    ok('A packed day' not in page.inner_text('#view'), "B213: no 'A packed day' warning on the plan")
    # B213 directly: an over-full day loses its newest extras, never a must-do
    r = E("""(() => { const d = 1; const before = (__t.st.added[d] || []).length; const mk = (n, h) => ({n, sup: n, s: 'Book on Viator', p: 50, i: 'bolt', h, found: true, partner: true, bFill: true});
      __t.st.added[d] = (__t.st.added[d] || []).concat([mk('Extra one', 3), mk('Extra two', 3)]); const busy0 = __t.busyDays().includes(d);
      const musts0 = __t.dayItems(d).filter(([k, it]) => it && it.must).length; __t.overFix();
      return {busy0, busy1: __t.busyDays().includes(d), musts0, musts1: __t.dayItems(d).filter(([k, it]) => it && it.must).length, left: __t.dayItems(d).map(([k, it]) => it.n)}; })()""")
    ok(r['busy0'] and not r['busy1'], f"B213: an over-full day is fixed by taking out the newest extras ({r['left']})")
    ok(r['musts0'] == r['musts1'] and 'Extra two' not in r['left'], "B213: the newest extra goes first; must-dos stay")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
