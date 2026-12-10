"""10 Dec (Samuel, 22:01 and 22:03): affiliates first. Every activity is searched with each partner, thoroughly, before we
offer to contact the supplier; a listing only counts if it is the thing asked for. With Premium, contacting a supplier
happens in the app; without it, your own email opens, with Premium offered. Run from the repo root with the server on 8765."""
import sys, re, json
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

asked = []
PUBS = [{'code': '441370P23', 'title': 'Bratislava: Pub Crawl with VIP Entry, Free Shots & Beer', 'from': 21.26, 'currency': 'GBP', 'rating': 5, 'reviews': 3, 'minutes': 180, 'url': 'https://www.viator.com/en-GB/tours/x/d5561-441370P23'},
        {'code': '242365P10', 'title': 'Sightseeing Bike Tour: Explore Bratislava on a bike!', 'from': 2.55, 'currency': 'GBP', 'rating': 5, 'reviews': 9, 'minutes': 120, 'url': 'https://www.viator.com/en-GB/tours/x/d5561-242365P10'}]
QUADS = [{'code': '117871P3', 'title': 'FUN Quad Mallorca', 'from': 75.69, 'currency': 'GBP', 'rating': 4.58, 'reviews': 36, 'minutes': 180, 'url': 'https://www.viator.com/en-GB/tours/Mallorca/FUN-Quad-Mallorca/d955-117871P3'}]
mode = {'v': 'none', 'gyg': 'off'}
gasked = []
BEERBIKES = [{'code': 'G1', 'title': 'Bratislava: Beer Bike Tour with Local Beer', 'from': 30.0, 'currency': 'GBP', 'rating': 4.7, 'reviews': 23, 'minutes': 90, 'url': 'https://www.getyourguide.co.uk/bratislava-l1/beer-bike-t1/'},
             {'code': 'G2', 'title': 'Bratislava Party Bike with Prosecco', 'from': 28.0, 'currency': 'GBP', 'rating': 4.5, 'reviews': 8, 'minutes': 90, 'url': 'https://www.getyourguide.co.uk/bratislava-l1/party-bike-t2/'}]
def fake_gyg(route):
    H = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
    if route.request.method == 'OPTIONS': return route.fulfill(status=200, headers=H, body="ok")
    try: gasked.append(json.loads(route.request.post_data or '{}'))
    except Exception: gasked.append({})
    if mode['gyg'] == 'off': return route.fulfill(status=503, content_type="application/json", headers=H, body=json.dumps({'error': 'GetYourGuide is not set up', 'notSetUp': True}))
    q = gasked[-1].get('q', '').lower()
    if mode['gyg'] == 'empty': return route.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({'source': 'getyourguide', 'total': 0, 'products': []}))
    prods = BEERBIKES if 'bike' in q or 'pedal' in q else [{'code': 'G9', 'title': 'Mallorca Quad Safari', 'from': 60.0, 'currency': 'GBP', 'rating': 4.8, 'reviews': 40, 'minutes': 120, 'url': 'https://www.getyourguide.co.uk/mallorca-l1/quad-t9/'}, {'code': 'G8', 'title': 'Mallorca: Quad Bike Tour to the Coast', 'from': 55.0, 'currency': 'GBP', 'rating': 4.6, 'reviews': 12, 'minutes': 180, 'url': 'https://www.getyourguide.co.uk/mallorca-l1/quad-t8/'}]
    route.fulfill(status=200, content_type="application/json", headers=H, body=json.dumps({'source': 'getyourguide', 'total': len(prods), 'products': prods}))
def fake_viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    try: asked.append(json.loads(route.request.post_data or '{}'))
    except Exception: asked.append({})
    prods = QUADS if (mode['v'] == 'some' and asked[-1].get('q', '').lower() == 'atv tour') else PUBS
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '955', 'name': 'Mallorca', 'url': ''}, 'total': len(prods), 'products': prods, 'tried': []}))

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), fake_viator)
    page.context.route(re.compile(r".*functions/v1/getyourguide.*"), fake_gyg)
    # which things are searched with partners
    e = lambda n, i, mm=None: page.evaluate(f"__t.ptEligible('x', {json.dumps({'n': n, 'i': i, 'p': 30, 'mm': mm})})")
    ok(e('Beer bike', 'moon', 'Beer bike') is True, "a beer bike in the evening is still searched with partners (the case Samuel hit)")
    ok(e('Quad biking', 'bolt') is True and e('Paintball', 'bolt', 'Paintball') is True, "activities are searched")
    ok(e('Dinner', 'fork') is False and e('Tapas night', 'fork') is False and e('Beach club', 'sun') is False, "meals and the beach club are not")
    ok(e('Wine tasting', 'fork', 'Wine tasting') is True, "a tasting is, even when it's food or drink")
    ok(e('Strip club', 'moon', 'Strip club') is False, "a strip club never goes to a partner")
    qs = page.evaluate("__t.ptQs('x', {n:'Beer bike', i:'moon', p:30})")
    ok(qs[:3] == ['Beer bike', 'party bike', 'pedal pub'], f"a beer bike is searched under its other names too ({qs})")
    f = lambda t: page.evaluate(f"__t.ptFits('x', {{n:'Beer bike', i:'moon', p:30}}, {json.dumps(t)})")
    ok(not f('Bratislava: Pub Crawl with VIP Entry, Free Shots & Beer') and not f('Sightseeing Bike Tour: Explore Bratislava on a bike!') and f('Beer Bike Bratislava') and f('Riga Party Bike'), "only a real beer bike counts: not a pub crawl or a sightseeing bike tour")
    ok(page.evaluate("__t.ptFits('x', {n:'Sushi workshop', i:'bolt', p:30}, 'Sushi making workshop in Tokyo')") and not page.evaluate("__t.ptFits('x', {n:'Sushi workshop', i:'bolt', p:30}, 'Tokyo food tour')"), "an activity we have no list for must be named in the listing")

    # the example plan: quad biking. Viator has only pub crawls -> every name tried, then contact them directly
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.pass = false; __t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()")
    for _ in range(40):
        if page.evaluate("__t.ptNone('quad', __t.item('quad'))"): break
        page.wait_for_timeout(250)
    qsent = [a.get('q') for a in asked]
    ok(qsent[:3] == ['Quad biking', 'quad bike', 'atv tour'], f"quad biking was searched under every name before giving up ({qsent})")
    ok(all(a.get('n') == 20 for a in asked), "each search looks through 20 listings")
    ok(page.evaluate("__t.ptNone('quad', __t.item('quad'))") is True, "none counted (pub crawls aren't quad biking)")
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=600)
    t = page.inner_text('.sheet')
    ok('Book on Viator' not in t and 'Contact' in t, f"so the sheet offers to contact the supplier ({t[:300]!r})")
    page.evaluate("__t.ACT.ctOpen('quad')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok("We looked on Viator for Quad biking, quad bike and atv tour in Majorca, and none of our booking partners has it." in t, f"it says what it searched ({t[:400]!r})")
    # free: your own email, with Premium offered
    ok('Write to them' in t and 'Let the app ask them for you' in t and 'Send it' not in t, "without Premium: Write to them (your email) and Let the app ask them for you")
    # Premium: in the app
    page.evaluate("__t.st.pass = true; __t.render()"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok('Write to them' not in t and 'Copy the message' not in t and 'Send it' in t and 'notification' in t, f"with Premium: no email app; we send it and you get a notification ({t[:400]!r})")
    tap(page, '.sheet [data-act="askOne"]', wait=400)
    t = page.inner_text('.sheet')
    ok(page.evaluate("__t.bkState('quad', __t.item('quad'))") == 'waiting' and 'Waiting for their reply' in t, "Send it asks them from the app; the sheet shows it's waiting for their reply")
    page.evaluate("__t.st.sheet = null; __t.st.pass = false; __t.render()")
    b.close()

    # Viator does have it under another name -> Book on Viator, not contact
    asked.clear(); mode['v'] = 'some'
    b, page, errs2 = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), fake_viator)
    page.context.route(re.compile(r".*functions/v1/getyourguide.*"), fake_gyg)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()")
    for _ in range(40):
        if len(asked) >= 3: break
        page.wait_for_timeout(250)
    page.wait_for_timeout(500)
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=800)
    t = page.inner_text('.sheet')
    ok('Book on Viator' in t and '1 option in Majorca' in t and 'Contact' not in t, f"found under 'atv tour': Book on Viator with the real quad tour ({t[:300]!r})")
    b.close()

    # GetYourGuide live: it's searched too, and the partner with more options leads
    asked.clear(); gasked.clear(); mode['v'] = 'some'; mode['gyg'] = 'on'
    b, page, errs3 = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), fake_viator)
    page.context.route(re.compile(r".*functions/v1/getyourguide.*"), fake_gyg)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.pass = false; __t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()")
    for _ in range(40):
        if page.evaluate("(__t.VTC[__t.vtKey('quad', __t.item('quad'))] || {}).done"): break
        page.wait_for_timeout(250)
    ok(bool(gasked) and gasked[0].get('q') == 'Quad biking' and gasked[0].get('n') == 20, f"GetYourGuide is searched too ({gasked[:1]})")
    order = page.evaluate("__t.ptOrder(__t.VTC[__t.vtKey('quad', __t.item('quad'))]).map(P => P.id)")
    ok(order == ['gyg', 'viator'], f"GetYourGuide has 2 quad tours, Viator 1: GetYourGuide comes first ({order})")
    tap(page, '#view [data-sheet="pedit"][data-arg="quad"]', wait=600)
    t = page.inner_text('.sheet')
    ok(t.find('Book on GetYourGuide') > -1 and t.find('Book on Viator') > t.find('Book on GetYourGuide') and '2 options in Majorca, from £55' in t, f"Book it lists GetYourGuide (2 options, from £55), then Viator ({t[:400]!r})")
    ok(page.evaluate("__t.bookOn('quad', __t.item('quad')).via") == 'GetYourGuide', "the plan's booking link is GetYourGuide's")
    b.close()

    # both live, neither has it: then (and only then) the supplier, naming both
    asked.clear(); gasked.clear(); mode['v'] = 'none'; mode['gyg'] = 'empty'
    b, page, errs4 = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), fake_viator)
    page.context.route(re.compile(r".*functions/v1/getyourguide.*"), fake_gyg)
    page.evaluate("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.pass = false; __t.go('plan'); __t.st.open = Object.fromEntries(__t.DAYS().map((d, i) => [i, true])); __t.render()")
    for _ in range(40):
        if page.evaluate("__t.ptNone('quad', __t.item('quad'))"): break
        page.wait_for_timeout(250)
    ok(len(gasked) >= 3 and len(asked) >= 3, f"both partners were searched under every name ({len(asked)} Viator, {len(gasked)} GetYourGuide)")
    page.evaluate("__t.sheet('pedit', 'quad'); __t.ACT.ctOpen('quad')"); page.wait_for_timeout(300)
    t = page.inner_text('.sheet')
    ok("We looked on Viator and GetYourGuide for" in t and "none of our booking partners has it" in t, f"only then: contact the supplier, saying both were searched ({t[:300]!r})")
    errs3 += errs4
    b.close()
    ok(not errs and not errs2 and not errs3, f"no page errors {(errs + errs2 + errs3)[:2]}")
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
