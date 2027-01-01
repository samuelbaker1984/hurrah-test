"""P1 Travel's named packages on event must-dos (Samuel, 17 Dec 21:54 "Build"; feed live 21:45): real fixtures with date,
venue and price each, only in the trip's town, P1's en-GB page through our Partnerize link with the placement's adref,
hotel packages explained, over-budget labelled and never added to the plan."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
from playwright.sync_api import sync_playwright
FAILS = []; BODIES = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
EV = lambda t, d, v, c, u, f, h: {'title': t, 'starts': d, 'when': '', 'venue': v, 'city': c, 'country': 'UK', 'url': 'https://www.p1travel.com/en-GB/' + u, 'from': f, 'hotelFrom': h, 'options': 3, 'paddock': False}
def p1(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    b = json.loads(route.request.post_data or '{}'); BODIES.append(b)
    if b.get('kind') == 'rugby':
        ev = [EV('Ireland vs England', '2027-02-05', 'Aviva Stadium', 'Dublin', 'rugby/six-nations/ireland-vs-england', None, 836)]
    else:
        ev = [EV('Manchester United vs Everton', '2027-03-13', 'Old Trafford', 'Manchester', 'football/premier-league/manchester-united-vs-everton', 167, 231),
              EV('Manchester City vs Manchester United', '2027-03-20', 'Etihad Stadium', 'Manchester', 'football/premier-league/manchester-city-vs-manchester-united', 440, 483),
              EV('Sunderland vs Manchester United', '2027-03-03', 'Stadium of Light', 'Sunderland', 'football/premier-league/sunderland-vs-manchester-united', 90, None)]
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps({'source': 'p1', 'events': ev}))
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/p1\b.*"), p1)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E("(() => { const t = 'Stag do for Dan in Manchester, 10 of us, March, 2 nights, £300 each. Watch the Manchester United match and go karting.'; __t.st.notes = t; __t.st.d = __t.parse(t); })()")
    IT = "{n:'Manchester United match', n0:'Manchester United match', mm:'Manchester United match', must:true}"
    E(f"__t.p1Sec('quad', {IT})"); page.wait_for_timeout(800)
    h = E(f"__t.p1Sec('quad', {IT})")
    ok(BODIES and BODIES[0].get('kind') == 'football' and 'manchester united' in BODIES[0].get('q', '').lower() and BODIES[0].get('from', '').endswith('-03-01') and BODIES[0].get('to', '').endswith('-03-31'), f"searches P1 for the club in the trip's month ({BODIES[:1]})")
    ok(not any(k in json.dumps(BODIES) for k in ['Dan', 'stag', '10 of us']), "nothing about the person or the group is sent")
    ok('Manchester United v Everton' in h and 'Sat 13 Mar' in h and 'Old Trafford' in h and 'Tickets from £167 each, with a hotel from £231 each' in h, "a real fixture with date, venue and price each")
    ok('Sunderland' not in h, "an away game in another town isn't shown")
    hrefs = re.findall(r'href="([^"]+)"', h)
    ok(hrefs and all(x.startswith('https://p1travel.prf.hn/click/camref:1011l6zbtK/adref:football-mustdo/destination:https%3A%2F%2Fwww.p1travel.com%2Fen-GB%2F') for x in hrefs), f"every link: our camref, the football-mustdo adref and P1's en-GB page ({len(hrefs)})")
    ok('manchester-united-vs-everton' in h, "the button opens that match's own page")
    ok('More than your budget each' in h and h.count('More than your budget each') == 1, "the £440 derby is labelled over the £300 budget")
    ok('The price on P1 Travel is the one you pay' in h and 'Official packages' not in h and 'We haven’t checked these for your dates' in h and 'See football on P1 Travel' in E(f"__t.evGen('quad', {IT}, (i, t) => t).join('|')"), "price note; P1's page for the sport is under Look for more (B353.2)")
    ok(h.count('rel="sponsored noopener"') == len(hrefs), "every P1 link is marked sponsored, so the commission line goes under it")
    # rugby, hotel-only package
    E("(() => { const t = 'Stag do for Jim in Dublin, 8 of us, February, 2 nights, £900 each. Ireland v England rugby.'; __t.st.notes = t; __t.st.d = __t.parse(t); })()")
    IT2 = "{n:'Rugby match', n0:'Rugby match', mm:'Ireland v England rugby', must:true}"
    E(f"__t.p1Sec('quad', {IT2})"); page.wait_for_timeout(800); h2 = E(f"__t.p1Sec('quad', {IT2})")
    ok('Tickets with a hotel from £836 each' in h2 and 'you won’t need a separate stay' in h2, "a package that includes the hotel says so plainly")
    ok('adref:rugby-mustdo' in h2, "rugby has its own adref")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
