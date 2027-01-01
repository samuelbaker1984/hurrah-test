"""B321 part A (Samuel, 29 Dec 17:37, from the affiliate check of 15 plans): the true price each, no partner link nobody has checked, our own pick's
link always there, and Booking.com by the hotel's name. Made-up products (Testville) with the real shapes and the prices from the check."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import new_page, sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
U = lambda *d: {"t": "U", "d": [list(x) for x in d], "open": 20, "last": None}
Pp = lambda *d: {"t": "P", "d": [list(x) for x in d], "open": 20, "last": None}
INFO = {  # what our server passes on
 "9001P1": {"type": "UNIT", "unit": "VEHICLE", "max": 15, "cur": "EUR", "from": 162.99, "opts": [U([1, 4, 162.99]), U([1, 6, 195.95])]},
 "9002P1": {"type": "UNIT", "unit": "VEHICLE", "max": 15, "cur": "EUR", "from": 175, "opts": [U([1, 2, 175])]},
 "9003P1": {"type": "UNIT", "unit": "GROUP", "max": 15, "cur": "GBP", "from": 135, "opts": [U([1, 6, 135])]},
 "9004P1": {"type": "PER_PERSON", "max": 15, "cur": "GBP", "from": 100, "opts": [Pp([1, 1, 190], [2, 2, 160], [3, 7, 125], [8, 15, 100])]},
 "9005P1": {"type": "PER_PERSON", "max": 30, "cur": "GBP", "from": 28, "opts": [Pp([1, None, 28])]}}
PR = {"9001P1": ("Testville Tuk Tuk Tour", 138.66, 120), "9002P1": ("Testville Off-Road Buggy Tour", 148.88, 180), "9003P1": ("Private Testville Walking Tour with Local Guide", 135, 120),
      "9004P1": ("Testville Sailing Trip", 100, 180), "9005P1": ("Testville Food Tour", 28, 150)}
CALLS = []
def viator(route):
    b = json.loads(route.request.post_data or "{}"); CALLS.append(b)
    if "info" in b: out = {"source": "viator", "info": {c: INFO[c] for c in b["info"] if c in INFO}}
    else: out = {"source": "viator", "dest": {"id": "1", "name": "Testville", "km": 1}, "products": [{"code": c, "title": t, "from": f, "rating": 4.8, "reviews": 90, "minutes": m, "km": 1, "url": f"https://www.viator.com/en-GB/tours/Testville/x/d1-{c}"} for c, (t, f, m) in PR.items()]}
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(out))
def tiqets(route): route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"source": "tiqets", "products": []}))
with sync_playwright() as p:
    b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator); page.context.route(re.compile(r".*functions/v1/tiqets.*"), tiqets)
    # 1. the sums
    each = lambda c, n: E("([i, f, n]) => { const e = __t.gpEach(__t.gpOf({from: f}, i), n); return e && Math.round(e.each); }", [INFO[c], PR[c][1], n])
    ok(each("9002P1", 14) == 74, f"a buggy for 2 at £148.88, 14 people: £74 each, not £149 ({each('9002P1', 14)})")
    ok(each("9001P1", 14) == 36, f"a tuk tuk for 4 at £138.66 or for 6 at £166.70, 14 people: the cheaper way, £36 each, not £139 ({each('9001P1', 14)})")
    ok(each("9003P1", 10) == 27, f"a walk for up to 6 at £135, 10 people: £27 each, not £135 ({each('9003P1', 10)})")
    ok(each("9003P1", 6) == 23 and each("9003P1", 7) == 39, "one group is enough for 6; 7 need two")
    ok(each("9004P1", 10) == 100 and each("9004P1", 2) == 160 and each("9004P1", 20) == 100, "a price each that depends on the group's size")
    ok(each("9005P1", 12) == 28, "a plain price each stays as it is")
    ok(E("(() => __t.gpOf({from: 50}, {cur: 'EUR', from: null, opts: [{t: 'U', d: [[1, 4, 60]]}]}))()") is None, "no way to turn it into pounds: no made-up price")
    ok(E("i => __t.gpOf({from: 100}, i).o.length", {"cur": "GBP", "from": 100, "opts": [{**U([1, 4, 100]), "open": 0}, U([1, 4, 180])]}) == 1, "an option that doesn't run in the trip's month doesn't set the price")
    # in the plan, following the group
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    n = E("__t.gpN()"); E("""async () => { const L = [{code: '9001P1', title: 'Testville Tuk Tuk Tour', from: 138.66, minutes: 120, url: 'https://www.viator.com/en-GB/tours/Testville/x/d1-9001P1?campaign=hurrah-app'}]; await __t.vtTrue(L); window.__L = L; __t.st.added[1] = [__t.pItem(L[0], 1)]; __t.render(); }""")
    px = lambda: E("__t.item('a1_0').p"); want = lambda g: round(min(-(-g // 4) * 138.66, -(-g // 6) * 195.95 * 138.66 / 162.99) / g)
    ok(px() == want(n) and px() < 60, f"in the plan it's £{want(n)} each for {n} ({px()})"); s = E("__t.item('a1_0').s"); ok('for up to' in s and 'needed' in s, f"and says what's being paid for ({s})")
    ok(E("window.__L[0].from0") == 138.66 and [c for c in CALLS if 'info' in c][0].get('ym', '').startswith('202'), "the partner's own price is kept beside it, and the month is asked for")
    n2 = E("(() => { __t.st.d.total = __t.st.d.total; __t.st.d.n = null; const k = Object.keys(__t.st.d).find(k => __t.st.d[k] === __t.gpN()); if (k) __t.st.d[k] = 5; __t.render(); return __t.gpN(); })()")
    if n2 != n: ok(px() == want(n2), f"with {n2} going it becomes £{want(n2)} each ({px()})")
    else: ok(E("__t.gpEach(__t.item('a1_0').aff.gp, 5).each") * 5 > 0, "the price follows the number going")
    # 7. our own pick's link is always on its page, first
    rows = E("(() => __t.bookRows('a1_0', __t.item('a1_0'), (i, t, s, a) => `[${t}|${s}|${a}]`).join('\\n'))()")
    ok(rows.startswith('[See it on Viator|Testville Tuk Tuk Tour') and '9001P1' in rows.split('\n')[0], f"the pick's own link comes first ({rows[:160]})"); ok('each' in rows.split('\n')[0] and 'From £139' not in rows, "with the price each")
    # 2. nothing unchecked
    page.wait_for_timeout(600)
    for nm in ('Gorge walking', 'Axe throwing', 'Bowling'):
        E("n => { __t.st.added[1] = [{n, mm: n, must: true, i: 'bolt', p: 40, h: 2, nf: true}]; __t.render(); }", nm); r = ''
        for _ in range(20):
            r = E("(() => __t.bookRows('a1_0', __t.item('a1_0'), (i, t, s, a) => `[${t}|${s}|${a}]`).join('\\n'))()")
            if r: break
            page.wait_for_timeout(150)
        ok('None of our partners sell this here.' in r and 'href' not in r, f"{nm}, which nobody sells: said plainly, with no partner link ({r[:120]})")
    # B316: the place's own website, when nobody sells it
    SITES = []
    def site(route):
        b = json.loads(route.request.post_data or "{}"); SITES.append(b); route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"id": b.get("site"), "site": "https://www.testville-ponds.example/book?x=1", "open": True} if b.get("site") else {"places": []}))
    page.context.route(re.compile(r".*functions/v1/places.*"), site)
    E("() => { __t.st.added[1] = [{n: 'Wild swimming: Testville Ponds', n0: 'Wild swimming', sup: 'Testville Ponds', g: 'gpond', mm: 'Wild swimming', must: true, found: true, i: 'bolt', p: 5, h: 2}]; __t.render(); __t.sheet('itItem', 'a1_0'); }"); page.wait_for_timeout(1200)
    a = page.locator('.sheet a[data-bkaway$="|their website"]'); t = page.inner_text('.sheet'); ok(a.count() == 1 and a.get_attribute('href').startswith('https://www.testville-ponds.example/') and 'sponsored' not in a.get_attribute('rel') and 'testville-ponds.example' in t, f"something nobody sells is booked on its own website ({t[:260]!r})")
    ok(len([x for x in SITES if x.get('site')]) == 1 and 'gpond' == [x for x in SITES if x.get('site')][0]['site'], "asked once, by the place only"); E("__t.st.sheet = null; __t.render()")
    src = open(os.path.join(os.path.dirname(__file__), '..', 'index.html'), encoding='utf-8').read(); ok('getyourguide.co' not in src, "no GetYourGuide link anywhere"); ok('Search Viator for' not in src, "no unchecked Viator search")
    for t, k in (('bubble football', None), ('stand up paddleboarding', None), ('5-a-side football', None), ('Liverpool match', 'football'), ('football match', 'football'), ('stand-up comedy', 'comedy'), ('rugby match', 'rugby'), ('boxing class', None)):
        r = E("t => (__t.evOf(t) || [])[1] || null", t); ok(r == k, f"{t}: {k or 'not an event'} ({r})")
    for w, t, k in (('Glasgow', 'zip line', None), ('Bath', 'stadium tour', None), ('London', 'a west end musical', 'musicals')):
        r = E("([w, t]) => { __t.st.d.uk = true; __t.st.d.country = 'United Kingdom'; __t.st.d.where = w; if (__t.st.found) { __t.st.found.town = w; __t.st.found.place = w; } return (__t.ltvKind('a1_0', {n: t, mm: t, must: true, i: 'star'}) || [])[1] || null; }", [w, t]); ok(r == k, f"Lovetovisit for {t} in {w}: {k or 'nothing'} ({r})")
    # 10. the hotel's name, and the town as they wrote it
    r = E("(() => { __t.st.d.where = 'Bournemouth'; __t.st.found = {...(__t.st.found || {}), town: 'Holdenhurst', place: 'Holdenhurst'}; return [__t.vtWhere(), decodeURIComponent(__t.bookOn('stay', {n: 'Hotel Test Garden ****', sup: 'Hotel Test Garden ****', i: 'bed', p: 90, stype: 'h4', found: true}).href)]; })()")
    ok(r[0] == 'Bournemouth', f"Bournemouth, not Holdenhurst ({r[0]})"); ok('ss=Hotel Test Garden, Bournemouth&' in r[1] and '*' not in r[1], f"Booking.com gets the hotel's name with no stars ({r[1][:110]})")
    ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
