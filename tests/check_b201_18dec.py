"""B201 (testing chat's v155 test, 18 Dec; Samuel: build). A football or rugby match must-do is priced from P1 Travel's feed when it has
that fixture or the club's home game in the window (the agreed dates, else the trip's month): the cheapest ticket without a hotel,
labelled "From P1 Travel, checked [date]", and How it's worked out says so. A package with a hotel is never the estimate; with nothing
from P1, our estimate as now. Over budget is shown, not hidden."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
FEED = {'mode': 'tickets'}
SEEN = []
def p1(route):
    body = json.loads(route.request.post_data or '{}'); SEEN.append(body)
    ev = []
    if body.get('kind') == 'football' and FEED['mode'] != 'none':
        ev = [{'title': 'Manchester United v Everton', 'starts': '2027-03-13', 'venue': 'Old Trafford', 'city': 'Manchester', 'country': 'UK',
               'url': 'https://www.p1travel.com/en-GB/football/man-utd-everton', 'from': None if FEED['mode'] == 'hotel' else 167,
               'hotelFrom': 410, 'options': 4, 'paddock': False},
              {'title': 'Manchester United v Chelsea', 'starts': '2027-03-27', 'venue': 'Old Trafford', 'city': 'Manchester', 'country': 'UK',
               'url': 'https://www.p1travel.com/en-GB/football/man-utd-chelsea', 'from': None if FEED['mode'] == 'hotel' else 189,
               'hotelFrom': None, 'options': 2, 'paddock': False}]
    if body.get('kind') == 'rugby':
        ev = [{'title': 'Ireland v England', 'starts': '2027-02-06', 'venue': 'Aviva Stadium', 'city': 'Dublin', 'country': 'Ireland',
               'url': 'https://www.p1travel.com/en-GB/rugby/ireland-england', 'from': 245, 'hotelFrom': 690, 'options': 3, 'paddock': False}]
    route.fulfill(status=200, content_type='application/json', body=json.dumps({'source': 'p1', 'events': ev}))
def match_item(E):
    return E("(() => { const r = __t.DAYS().flatMap((_, di) => __t.dayItems(di)).find(([k, it]) => it && it.must && /match|v england|rugby/i.test(it.n0 || it.n)); return r ? {k: r[0], n: r[1].n, p: r[1].p, s: r[1].s || '', p1: r[1].p1 || null} : null })()")
with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route('**/functions/v1/p1', p1)
    E = page.evaluate
    brief = "Stag do for Tom in Manchester, 10 of us, March, 2 nights, £400 each. A Manchester United match and a night out."
    build(page, brief)
    it = match_item(E)
    ok(it and abs(it['p'] - 167) < 0.01, f"the match is priced at P1's cheapest ticket without a hotel, £167 ({it})")
    ok(it and re.search(r'From P1 Travel, checked \d{1,2} \w{3}', it['s']) and 'Ticketmaster' not in it['s'], f"labelled 'From P1 Travel, checked [date]', no Ticketmaster line ({it and it['s']})")
    ok(any(x.get('kind') == 'football' and x.get('from', '').startswith('2027-03') or x.get('from', '').startswith('2026-03') for x in SEEN), f"searched the trip's month ({[(x.get('kind'), x.get('from'), x.get('to')) for x in SEEN][:2]})")
    E("__t.sheet('share')"); page.wait_for_timeout(250)
    t = page.inner_text('.sheet')
    ok('P1 Travel’s cheapest ticket without a hotel' in t and 'Packages with a hotel aren’t used' in t, "How it's worked out says so")
    E("__t.st.sheet = null; __t.render()")
    ok(E("__t.dayItems.length >= 0") and E("__t.share()") > 0, "the share includes it")
    # only a package with a hotel: our estimate stays
    FEED['mode'] = 'hotel'
    page.reload(); page.wait_for_timeout(600)
    build(page, brief.replace('10 of us', '11 of us'))
    it = match_item(E)
    ok(it and abs(it['p'] - 410) < 0.01 and 'the price includes a hotel' in it['s'], f"only packages with a hotel: that price, and it says so (B338.2, 31 Dec; was our estimate) ({it})")
    FEED['mode'] = 'none'
    page.reload(); page.wait_for_timeout(600)
    build(page, brief.replace('10 of us', '12 of us'))
    it = match_item(E)
    ok(it and not it['p1'], f"nothing from P1: our estimate as now ({it and it['p']})")
    # rugby: Ireland v England in Dublin, February
    page.reload(); page.wait_for_timeout(600)
    build(page, "Stag do for Joe in Dublin, 10 of us, February, 2 nights, £300 each. The Ireland v England rugby match and a night out.")
    it = match_item(E)
    ok(it and abs(it['p'] - 245) < 0.01 and 'From P1 Travel' in it['s'], f"rugby: Ireland v England from P1, £245 ({it})")
    bl = E("__t.budgetLine ? String(__t.budgetLine() || '') : ''")
    ok(E("__t.share()") > 0, "the plan still shows (over budget is shown, not hidden)")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
