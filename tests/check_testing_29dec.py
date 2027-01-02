"""The testing chat's run of the Mon 28 Dec to-do tests on v208 ("claude/Claude's run of the 28 Dec tests on v208.md"; Samuel, 29 Dec 09:14):
nine problems, each with the brief that showed it. Made-up places in the shape Google returns; the AI reader is off. Run one with its number."""
import datetime, json, re, sys
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
ONLY = set(sys.argv[1:])
def want(n): return not ONLY or n in ONLY
CORS = {"Access-Control-Allow-Origin": "*"}
def places(route):
    try: body = json.loads(route.request.post_data or "{}")
    except Exception: body = {}
    q = str(body.get('q', '')).lower(); la, lo = float(body.get('lat') or 51.5), float(body.get('lon') or -0.1); out = []
    def P(i, n, t, ts, dy=0.002): out.append({"id": i, "name": n, "lat": la + dy, "lon": lo + dy, "type": t, "types": ts, "address": "Testville"})
    if 'spa hotel' in q: P('gsh', 'Testville Manor Hotel & Spa', 'hotel', ['hotel', 'lodging', 'spa'])
    elif re.search(r'\bspa\b|massage', q): P('gsp', 'Testville Day Spa', 'spa', ['spa'])
    elif re.search(r'restaurant|dinner|food|brunch|meal|cafe', q): P('gr1', 'Test Kitchen', 'restaurant', ['restaurant'], 0.001)
    elif re.search(r'hotel|hostel|apartment|resort|lodging', q): P('ghot', 'Test Hotel', 'hotel', ['hotel', 'lodging'], 0.003)
    elif 'whisk' in q: P('gwh', 'Test Whisky Rooms', 'tourist_attraction', ['tourist_attraction'])
    elif re.search(r'\bbar\b|pub|club|night', q): P('gbar', 'Test Bar', 'bar', ['bar'], 0.001)
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))
def off(route): route.fulfill(status=503, content_type="application/json", headers=CORS, body=json.dumps({"error": "off"}))

def plan(p, brief, w=360):
    b, page, errs = new_page(p, w=w, h=800); E = page.evaluate
    page.context.route(re.compile(r".*supabase\.co/functions/v1/places.*"), places); page.context.route(re.compile(r".*supabase\.co/functions/v1/understand.*"), off)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.st.noFl = false; __t.st.flights = 0; __t.ACT.buildPlan(); }})()")
    for _ in range(160):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2500); E("__t.render()"); page.wait_for_timeout(200)
    return b, page, errs
def days(page): return page.evaluate("__t.DAYS().map((x, i) => [x[0], __t.dayItems(i).map(([k, it]) => ({k, t: __t.itTime(k, it), n: it.n, p: it.p, must: !!it.must}))])")
def find(D, rx): return [(d, x['t'], x['k'], x['n']) for d, L in D for x in L if re.search(rx, x['n'], re.I)]
def sheet(page, k, nm='pedit'):
    page.evaluate(f"__t.sheet('{nm}', '{k}')"); page.wait_for_timeout(200); t = page.inner_text('div.sheet'); page.evaluate("__t.st.sheet = null; __t.render()"); return t

with sync_playwright() as p:
    if want('1'):
        for br, where in (("Stag do for Tom in Birmingham, 10 of us, 11-13 June 2027, £300 each. Active, sporty, outdoors.", 'an extra for an active group'),
                          ("Stag do for Tom in Birmingham, 10 of us, 11-13 June 2027, £300 each. Must do: parkrun and go-karting.", 'a must-do with go-karting'),
                          ("Stag do for Tom in Birmingham, 10 of us, 12 June 2027, 1 night, £200 each. Must do: parkrun.", 'a must-do on a one-nighter from Saturday'),
                          ("Stag do for Tom in Manchester, 10 of us, 11-13 June 2027, £300 each. Active, sporty, outdoors.", "Manchester's Heaton Park")):
            b, page, errs = plan(p, br); D = days(page); f = find(D, 'parkrun')
            ok(len(f) == 1 and f[0][0].startswith('Sat') and f[0][1] == '09:00', f"1: parkrun is on Saturday at 09:00, once ({where}: {f})")
            if f:
                k = f[0][2]; ok('09:00' in sheet(page, k) and 'Starts at 09:00' in sheet(page, k, 'itItem') and 'About 09:00' not in sheet(page, k, 'itItem'), "1: its page says 09:00, not about")
                others = [x for d, L in D if d == f[0][0] for x in L if x['k'] != k and re.match(r'^(09|10:0)', x['t'] or '')]; ok(not others, f"1: nothing else starts before it's over ({others})")
            if 'one-nighter' in where: v = page.inner_text('#view'); ok('Starts at 09:00' in v.replace('starts at', 'Starts at') and 'need to be there by then' in v, "1: arriving that day, the plan says they'd need to be there by 09:00")
            ok(not errs, f"1: no page errors {errs[:1]}"); b.close()
        b, page, errs = new_page(p); E = page.evaluate
        for x, d, h in (({'n': 'A market', 'note': 'Free to browse; Tuesdays and Saturdays only, about 09:00 to 18:00'}, [2, 6], None), ({'n': 'Tower tour', 'note': 'Guided climb; Mondays to Saturdays only'}, [1, 2, 3, 4, 5, 6], None), ({'n': 'Museum', 'note': 'Free entry; opens 10:00, closed Mondays'}, [0, 2, 3, 4, 5, 6], None), ({'n': 'Heaton Park parkrun', 'note': 'Free weekly 5 km timed run, 9am start; Saturdays only'}, [6], 9), ({'n': 'Riverside walk', 'note': 'Free; open daily'}, None, None)):
            r = E("x => [__t.limDays(x), __t.limStart(x)]", x); ok(r == [d, h], f"1: {x['n']}: days {d}, start {h} ({r})")
        b.close()
    if want('2'):
        b, page, errs = new_page(p); E = page.evaluate
        E("__t.ACT.timeTo(4)"); E("__t.st.noFl = true; __t.st.travel = 'train'; __t.st.times = null; __t.tabTo('home')"); page.wait_for_timeout(200)
        ok(not E("__t.isUK && __t.isUK()") if E("typeof __t.isUK") == 'function' else True, "2: a trip abroad"); ok('Your flights' not in page.inner_text('#view') and not E("__t.flShow()"), "2: by train, Home has no 'Your flights'")
        E("__t.st.noFl = false; __t.tabTo('home')"); page.wait_for_timeout(200); ok(E("__t.flShow()") and 'flights' in page.inner_text('#view').lower(), "2: flying, it's still there")
        E("__t.st.noFl = true; __t.st.times = {fly: true}; __t.render()"); ok(E("__t.flShow()"), "2: and when they say they're flying after all"); b.close()
    if want('3'):
        b, page, errs = plan(p, "Stag do for Tom in Edinburgh, 10 of us, 4-6 June 2027, £350 each. Must do: a whisky tasting. Tom doesn't drink."); E = page.evaluate
        W = 'Whisky tasting: you asked for this, though Tom doesn’t drink'; f = find(days(page), 'whisky')
        ok(len(f) == 1, f"3: the whisky tasting is kept ({f})"); ok(W in page.inner_text('#view'), "3: the plan says it breaks the promise")
        if f: ok('You asked for this, though Tom doesn’t drink' in sheet(page, f[0][2]) and 'You asked for this, though Tom doesn’t drink' in sheet(page, f[0][2], 'itItem'), "3: so does its own page")
        E("__t.tabTo('itin')"); page.wait_for_timeout(200); ok(W in page.inner_text('#view'), "3: and the Plan tab")
        E("(() => { __t.st.date = __t.WK()[1]; __t.st.locked = true; __t.tabTo('itin'); })()"); page.wait_for_timeout(200); ok(W in page.inner_text('#view'), "3: and the Plan tab once locked")
        E("__t.st.asFriend = true; __t.render()"); page.wait_for_timeout(100); ok(W not in page.inner_text('#view'), "3: friends don't see it"); b.close()
        b, page, errs = plan(p, "Stag do for Tom in Edinburgh, 10 of us, 4-6 June 2027, £350 each. Must do: a whisky tasting."); ok('you asked for this' not in page.inner_text('#view'), "3: no flag when nobody's promised anything"); b.close()
    if want('4'):
        SPAS[:] = []; ps = {}  # B334: nothing on Spabreaks' list within 45 minutes
        for bud in (150, 600):
            b, page, errs = plan(p, f"Hen do for Melanie in Camberley, 8 of us, March 2027, 2 nights, £{bud} each. Must do: a spa day."); E = page.evaluate
            x = E("(() => { const x = __t.allItems().find(([k, it]) => it && it.must && /spa/i.test(it.mm || '')); return x ? [x[0], x[1].n, x[1].p, x[1].s, __t.share()] : null; })()"); ps[bud] = x
            if bud == 600:
                ok(x and x[2] >= 80 and 'Testville Manor Hotel & Spa' in x[1] and 'Guide price' in x[3] and x[4] <= 600, f"4: with £600 each, Camberley's spa is a hotel spa at the dearer guide price ({x})")
                h = (E(f"__t.sheet('itItem', '{x[0]}')"), page.wait_for_timeout(300), page.inner_text('div.sheet'))[2]; ok('Spabreaks.com' not in h.split('Guide price')[0], "4: and no Spabreaks button when its list has nothing near")
            b.close()
        ok(ps[150] and ps[600] and ps[600][2] > ps[150][2], f"4: more budget, a better spa: £{ps[150] and ps[150][2]} at £150 each, £{ps[600] and ps[600][2]} at £600")
    if want('5'):
        b, page, errs = plan(p, "Stag do for Tom in Birmingham, 10 of us, 11-13 June 2027, £300 each. Must do: go-karting."); D = days(page)
        bad = [x for d, L in D for x in L if re.search(r'\bdinner\b', x['n'], re.I) and x['t'] and x['t'] < '17:00']; ok(not bad, f"5: no dinner in the afternoon ({bad})")
        ok(all(sum(1 for x in L if re.search('dinner', x['n'], re.I)) <= 1 for d, L in D), "5: one dinner a day"); E = page.evaluate
        for br, v in (("Stag do for Tom in Birmingham, 10 of us, June, £300 each. Active, sporty, outdoors.", 'act'), ("Hen for Amy in Leeds, 9 of us, July. Chilled, relaxed.", 'chill'), ("Stag for Tom in Leeds, 9 of us, July. Party, lively. Must do: go-karting.", 'night'), ("Stag for Tom in Leeds, 9 of us, July. We want something sporty and a steak dinner.", 'sport'), ("Hen for Amy in Leeds, 9 of us, July. Relaxed and an escape room", 'chill'), ("Stag for Tom in Leeds, 9 of us, July. Party, lively. Tom doesn't drink.", 'act')):
            o = E("b => { const o = __t.parse(b); return [o.must, o.vibe]; }", br); ok(o[1] == v and not [m for m in o[0] if re.fullmatch(r'(?i)active|sporty|outdoors|chilled|relaxed|party|lively|something sporty', m)], f"5: {br[-48:]!r}: vibe {v}, never a thing to do ({o})")
        o = E("__t.parse('Stag for Tom in Leeds, 9 of us, July. A boat party, an outdoor escape room and a spa day.').must"); ok(len(o) >= 3, f"5: real things with those words in them stay ({o})"); b.close()
    if want('6'):
        b, page, errs = plan(p, "Stag do for Tom in Majorca, 10 of us, June, 2 nights, £110 each."); E = page.evaluate
        E("(() => { __t.st.noFl = false; __t.st.travel = null; __t.st.flights = 0; __t.st.autoFit = null; __t.st.d.incl = null; __t.st.d.uk = false; __t.st.d.country = 'Spain'; __t.st.flLaterUK = false; __t.render(); })()"); page.wait_for_timeout(150); v = page.inner_text('#view'); ov = E("Math.round(__t.share())") - 110
        ok('Flights, not added' in v and ov > 0 and re.search(f'£{ov} over(?! )', v) and 'before flights' in v, f"6: £{ov} over £110 before flights is said, with flights still to add ({v[150:420]!r})")
        E("__t.st.d.hi = 900; __t.render()"); page.wait_for_timeout(100); ok('over, before' not in page.inner_text('#view'), "6: not when it's within the budget"); b.close()
    if want('7'):
        b, page, errs = new_page(p); E = page.evaluate
        old = {'2026-11-24':'Christmas Eve','2026-11-25':'Christmas Day','2026-11-26':'Boxing Day','2026-11-28':'Christmas bank holiday','2026-11-31':'New Year’s Eve','2027-0-1':'New Year’s Day','2027-2-26':'Good Friday','2027-2-29':'Easter Monday','2027-4-3':'May bank holiday','2027-4-31':'Spring bank holiday','2027-7-30':'August bank holiday','2027-11-24':'Christmas Eve','2027-11-25':'Christmas Day','2027-11-26':'Boxing Day','2027-11-27':'Christmas bank holiday','2027-11-28':'Christmas bank holiday','2027-11-31':'New Year’s Eve','2028-0-1':'New Year’s Day','2028-0-3':'New Year bank holiday'}
        r = E("ks => ks.map(k => __t.BUSY[k])", list(old)); ok(r == list(old.values()), f"7: 2026 and 2027 as before ({[(k, a, b2) for (k, a), b2 in zip(old.items(), r) if a != b2]})")
        new = {'2028-3-14':'Good Friday','2028-3-17':'Easter Monday','2028-4-1':'May bank holiday','2028-4-29':'Spring bank holiday','2028-7-28':'August bank holiday','2028-11-25':'Christmas Day','2028-11-26':'Boxing Day','2028-11-31':'New Year’s Eve','2029-0-1':'New Year’s Day','2029-2-30':'Good Friday','2030-11-25':'Christmas Day'}
        r = E("ks => ks.map(k => __t.BUSY[k])", list(new)); ok(r == list(new.values()), f"7: 2028 and later ({r})"); ok(E("[__t.BUSY['2028-5-10'], __t.BUSY['2028-11-27']]") == [None, None], "7: ordinary days stay ordinary"); b.close()
    if want('8'):
        for w in (320, 360, 390):
            b, page, errs = new_page(p, w=w, h=800); E = page.evaluate; E("__t.ACT.timeTo(3)"); E("__t.go('lock')"); page.wait_for_timeout(200); t = page.inner_text('#lockNow').replace('\n', ' ').strip()
            ok(re.search(r'\d+ going .*(?:Deposit|One payment), by \w{3} \d+ \w+ £[\d.,]+ .*Each person pays £[\d.,]+', t), f"8 ({w} wide): Lock's top card is one sum: deposit, balance, each pays (B326.16) ({t!r})")
            ok(page.locator('#lockNow').evaluate("e => e.scrollWidth <= e.clientWidth"), f"8 ({w} wide): it fits")
            if w == 360: E("__t.sheet('lockHow')"); page.wait_for_timeout(120); ok(page.locator('#lockWhat').count() == 0, "8: no extra line at the end of How it's worked out (B332.11)")
            b.close()
    if want('9'):
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate; E("__t.ACT.timeTo(4)"); E("__t.st.pass = false; __t.go('premium')"); page.wait_for_timeout(200); v = page.inner_text('#view')
        ok(v.count('£9.99') == 2 and 'Get Premium for £9.99' in v, f"9: Premium shows its price at the top and on the button ({v.count('£9.99')})"); ok('Guest list locked' not in v, "9: the title bar doesn't say 'Guest list locked'"); b.close()
print('\nALL PASSED' if not FAILS else f'FAILED: {len(FAILS)}')
