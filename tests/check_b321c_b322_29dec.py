"""B321 part C and B322 (Samuel, 29 Dec): a partner's product must happen near the place, take the group and run in the trip's month, or on its own days once the
dates are agreed; dates can be given on What we heard; after a vote the plan is checked against the dates. Made-up places and products (Testville)."""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import new_page, sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
CORS = {"Access-Control-Allow-Origin": "*"}
T = datetime.date.today(); Y = T.year + (1 if (T.month, T.day) > (4, 20) else 0)
D0 = datetime.date(Y, 5, 1); D0 += datetime.timedelta((3 - D0.weekday()) % 7 + 7); DAYS = [D0 + datetime.timedelta(i) for i in range(4)]; I = [d.isoformat() for d in DAYS]  # Thursday to Sunday
WD = lambda i: f"{DAYS[i].strftime('%A')} {DAYS[i].day} May"
opt = lambda on, op=12, last=None, v=30: {"t": "P", "d": [[1, None, v]], "open": op, "last": last, **({"on": on} if on is not None else {})}
OPEN = {"9101P1": [1, 2], "9102P1": [2], "9103P1": [], "9104P1": [0, 1, 2, 3], "9105P1": [1, 2]}
META = {"9106P1": {"start": {"n": "Guildhall", "ll": [51.063, -1.31]}}, "9107P1": {"start": {"addr": "12 Road, Bangkok, Thailand, 10110"}}, "9108P1": {"max": 6}, "9109P1": {"max": 8}, "9110P1": {"open": 0}, "9111P1": {"open": 0, "last": f"{Y}-02-01"}}
CALLS = []
def viator(route):
    b = json.loads(route.request.post_data or "{}"); CALLS.append(b)
    if "info" in b:
        out = {}
        for c in b["info"]:
            m = META.get(c, {}); on = [I[i] for i in OPEN.get(c, [0, 1, 2, 3])]; on = [d for d in on if d in b["days"]] if b.get("days") else None
            if c in ("9110P1", "9111P1") and on is not None: on = []
            out[c] = {"type": "PER_PERSON", "max": m.get("max", 30), "cur": "GBP", "from": 30, "sched": True, "opts": [opt(on, m.get("open", 12), m.get("last"))], **({"start": m["start"]} if "start" in m else {})}
        r = {"source": "viator", "info": out}
    else: r = {"source": "viator", "dest": {"id": "1", "name": "Testville", "km": 1}, "products": []}
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
U = lambda c: f"https://www.viator.com/en-GB/tours/Testville/x/d1-{c}"
with sync_playwright() as p:
    b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    # place, group size, month
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    E("([ll]) => { const s = __t.st; s.date = null; s.d.uk = true; s.d.country = 'United Kingdom'; s.d.where = 'Bournemouth'; s.found = {...(s.found || {}), town: 'Bournemouth', place: 'Bournemouth', ll}; s.d.month = 'May'; s.d.day = null; }", [[50.72, -1.88]])
    P = lambda c: {"url": U(c), "title": "Testville thing", "from": 30}
    E("L => __t.vtTrue(L)", [P(f"91{n:02d}P1") for n in range(1, 12)])
    no = lambda c: E("p => __t.vtNo(p)", P(c)); n = E("__t.gpN()")
    ok(no("9106P1") == 'far', "a walk that starts 55 km away is somewhere else, whatever town the partner files it under"); ok(no("9107P1") == 'far', "one that meets in Bangkok isn't in the UK"); ok(no("9104P1") == '', "one nearby is fine")
    ok(no("9110P1") == 'when', "nothing on in the trip's month: left out"); ok(no("9111P1") == '' and E("p => __t.vtRuns(p).soon", P("9111P1")) is True, "dates that stop before the trip aren't out yet, so it's kept and says so"); ok('aren’t out yet' in E("p => __t.vtFitTxt(p)", P("9111P1")), "in words")
    ok(n > 8 and (no("9108P1") == 'size') and (n <= 16) == (no("9109P1") == ''), f"for {n}: up to 6 is too small; up to 8 only as two bookings ({no('9108P1')}, {no('9109P1')})"); 
    if n <= 16: ok('2 bookings, up to 8 in each' == E("p => __t.vtFitTxt(p)", P("9109P1")), "and says so")
    info = [c for c in CALLS if 'info' in c]; ok(all('days' not in c for c in info) and info[0].get('ym') == f'{Y}-05', "with no dates agreed, only the month is asked for"); ok(not any(k in json.dumps(CALLS).lower() for k in ('stag', 'hen ', '@', 'tripid')), "nothing about the group is sent")
    E("L => __t.vtTrue(L)", [{"url": U("9120P1"), "title": "Bournemouth food tour", "from": 30}, {"url": U("9121P1"), "title": "Private walking tour", "from": 30}]); q = [c for c in CALLS if '9120P1' in c.get('info', [])][0]; ok(q.get('pos') == ['9121P1'], f"where it starts is looked up only when the title doesn't name the town ({q.get('pos')})")
    # What we heard: the optional question
    E("""() => { const s = __t.st; s.screen = 'playback'; s.shared = false; s.locked = false; s.date = null; s.datesAgreed = null; s.datesFixed = false; s.preDates = false; s.seeded = false; s.d.nights = 3; s.d.month = 'May'; s.d.day = null; s.stack = []; s.sheet = null; __t.render(); }"""); page.wait_for_timeout(200)
    t = page.inner_text('[data-agreed]'); ok('Dates agreed?' in t and 'Not yet' in t, "What we heard asks, once, under When")
    os.makedirs('/tmp/shots', exist_ok=True); page.screenshot(path='/tmp/shots/ask.png')
    bx = page.eval_on_selector_all('[data-agreed] button', "L => L.map(e => { const r = e.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })"); ok(len(bx) == 2 and bx[0][1] == bx[1][1] >= 44, f"two buttons the same height ({bx})")
    page.click('[data-agreed] >> text=Not yet'); page.wait_for_timeout(150); ok('Dates not agreed yet' in page.inner_text('[data-agreed]') and E("__t.st.datesAgreed") is False, "Not yet: one quiet line, and the build isn't held up")
    page.click('[data-agreed] >> text=Add dates'); page.wait_for_timeout(200); ok('Your dates' in page.inner_text('.sheet') and page.eval_on_selector('.sheet', 'e => e.scrollWidth <= e.clientWidth + 1'), "the sheet opens and fits a small phone")
    page.screenshot(path='/tmp/shots/sheet.png'); page.click('.sheet >> text=Use these dates'); page.wait_for_timeout(150); ok(E("__t.st.sheet") == 'agreed' and not E("__t.st.date"), "with no days it asks for one and stays open")
    page.fill('#fixDate', I[0]); page.fill('#fixDep', I[3]); page.fill('#fixArrT', '11:20'); page.click('.sheet >> text=Use these dates'); page.wait_for_timeout(300)
    t = page.inner_text('#app') if page.locator('#app').count() else page.inner_text('body'); ok(E("__t.st.screen") == 'playback' and E("__t.tripIso()") == I, f"back on What we heard with the exact days ({E('__t.tripIso()')})")
    ok(f"Thu {DAYS[0].day} to Sun {DAYS[3].day} May {Y}" in t and '11:20 on Thursday' in t, "in full: the days, and when they get there"); ok(E("__t.arrH()") > 11.4, "the arrival time shapes the first day")
    page.screenshot(path='/tmp/shots/set.png'); E("() => __t.ACT.agreedNo()"); ok(not E("__t.st.date") and not E("__t.st.datesFixed"), "Not agreed yet takes them off again")
    # once dates are agreed: the exact days
    E("""([a, b]) => { const s = __t.st; __t.ACT.timeTo(1); s.locked = false; s.shared = false; s.d.nights = 3; s.d.month = 'May'; s.d.uk = true; s.d.country = 'United Kingdom'; s.d.where = 'Bournemouth'; s.found = {...(s.found || {}), town: 'Bournemouth', place: 'Bournemouth', ll: [50.72, -1.88]}; s.swaps = {}; s.affPick = {}; s.added = {}; s.dKeep = {}; }""", [I[0], I[3]])
    E("""([a, d]) => { const s = __t.st; s.screen = 'playback'; s.sheet = 'agreed'; __t.render(); document.getElementById('fixDate').value = a; document.getElementById('fixDep').value = d; __t.ACT.agreedSet(); s.planOk = true; s.spreadOnce = true; s.seeded = true; }""", [I[0], I[3]])
    E("""([L]) => { const s = __t.st; s.added = {0: [], 1: L.map(([c, t]) => __t.pItem({url: 'https://www.viator.com/en-GB/tours/Testville/x/d1-' + c, title: t, from: 30, minutes: 120})), 2: []}; __t.render(); }""", [[["9101P1", "Testville karting"], ["9102P1", "Testville brewery tour"], ["9103P1", "Testville boat party"]]])
    E("__t.dLoad()"); page.wait_for_timeout(300); days = [c for c in CALLS if c.get('days')]; ok(bool(days) and days[-1]['days'] == I, "the trip's own days are asked about")
    r = E("(() => { const x = __t.dIssues(); return {tot: x.tot, ok: x.ok, bad: x.bad.map(b => [b.it.n, b.to, b.none, !!b.sw])}; })()"); ok(r['tot'] == 3 and r['ok'] == 1 and [x[0] for x in r['bad']] == ['Testville brewery tour', 'Testville boat party'], f"three checked: one runs, two don't ({r})")
    ok(r['bad'][0][1] == 2 and r['bad'][1][2] is True, "the tour can move to Saturday; the boat party runs on none of their days")
    ok(f"Runs on {WD(1)}" in E("__t.item('a1_0').s"), "what runs says so on the plan"); E("() => { __t.st.screen = 'plan'; __t.render(); }"); page.wait_for_timeout(300); ok("2 things don’t run on your dates" in page.inner_text('[data-dcard]'), "the plan has one card about it")
    page.click('[data-dcard]'); page.wait_for_timeout(300); t = page.inner_text('body'); ok('2 things to change' in t and f'They don’t run on {DAYS[0].day} to {DAYS[3].day} May as planned' in t and 'The other one does' in t and 'Not running that day' in t and WD(1) in t and WD(2) in t, "the check says what, why and what instead")
    page.screenshot(path='/tmp/shots/dchk.png'); ok(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "nothing runs off a small phone")
    a0 = json.dumps(E("__t.st.added")); p0 = E("Math.round(__t.share())"); tot = page.inner_text('[data-dtot]'); page.locator('[data-dbad] button', has_text='Keep it').nth(1).click(); page.wait_for_timeout(200); ok(json.dumps(E("__t.st.added")) == a0, "B326.15: nothing changes until Save"); ok(page.inner_text('[data-dtot]') != tot and f'£{p0}' in tot, f"B326.15: the total shows the price now and after ({tot})")
    page.locator('[data-dbad] [data-act="dPick"]', has_text='Make the change').click(); page.wait_for_timeout(200); shown = re.findall(r'£(\d+)', page.inner_text('[data-dtot]'))[-1]; page.click('[data-act="dSave"]'); page.wait_for_timeout(500)
    ok(any(x['n'] == 'Testville brewery tour' for x in E("__t.st.added[2]")), "Move it puts it on Saturday"); ok('Testville boat party' not in json.dumps(E("__t.st.added")) and shown == str(E("Math.round(__t.share())")), "Take it out removes it, at the price shown")
    E("() => { __t.st.added[1].push(__t.pItem({url: 'https://www.viator.com/en-GB/tours/Testville/x/d1-9103P1', title: 'Testville boat party', from: 30, minutes: 120})); __t.ACT.dOpen(); }"); page.wait_for_timeout(500); page.locator('[data-dbad] button', has_text='Keep it').first.click(); page.wait_for_timeout(200); page.click('[data-act="dSave"]'); page.wait_for_timeout(300); ok(E("__t.dIssues().bad.length") == 0, "Keep it leaves it alone and stops asking")
    # chosen before the plan: our own picks move by themselves while it's being built
    E("""() => { const s = __t.st; s.dKeep = {}; s.dAutoT = Date.now(); s.shared = false; s.preDates = true; s.spreadOnce = true; s.added = {1: [['9102P1', 'Testville brewery tour'], ['9103P1', 'Testville boat party']].map(([c, t]) => __t.pItem({url: 'https://www.viator.com/en-GB/tours/Testville/x/d1-' + c, title: t, from: 30, minutes: 120})), 2: []}; __t.dAuto(); }"""); page.wait_for_timeout(500)
    a = E("__t.st.added"); ok([x['n'] for x in a.get('2', [])] == ['Testville brewery tour'] and not a.get('1'), f"dates given first: moved to a day it runs, or left out, with nothing to sort out ({json.dumps(a)[:120]})")
    # after a vote: the check comes before the dates go out
    E("""() => { const s = __t.st; s.planOk = true; s.preDates = false; s.dKeep = {}; window.__sh = 0; navigator.share = async () => { window.__sh++; }; s.added = {1: [__t.pItem({url: 'https://www.viator.com/en-GB/tours/Testville/x/d1-9102P1', title: 'Testville brewery tour', from: 30, minutes: 120})]}; __t.ACT.confirmDate(s.date); }"""); page.wait_for_timeout(600)
    ok(E("__t.st.screen") == 'dchk' and 'Save and tell the group' in page.inner_text('body') and E("window.__sh") == 0, "a settled vote opens the check, and nothing is sent yet"); page.click('text=Save and tell the group'); page.wait_for_timeout(400); ok(E("__t.st.screen") == 'hub' and E("window.__sh") == 1, "Done sends them")
    ok(not errs, f"no page errors ({errs[:3]})"); b.close()
# the whole way through: a brief, dates given on What we heard, the plan, then straight to Invite
from common import tap, screen
KART = [("9301P1", "Testville Go-Karting Grand Prix", 35, [2]), ("9302P1", "Cardiff Axe Throwing Session", 25, [1, 2]), ("9303P1", "Cardiff Brewery Tour with Tastings", 28, [1]), ("9304P1", "Cardiff Bay Boat Trip", 20, [0, 1, 2, 3]), ("9305P1", "Cardiff Food Tour", 45, [])]
ASK = []
def viator2(route):
    b = json.loads(route.request.post_data or "{}"); ASK.append(b)
    if "info" in b: r = {"source": "viator", "info": {c: {"type": "PER_PERSON", "max": 20, "cur": "GBP", "from": 30, "sched": True, "opts": [opt([I[i] for i in on if I[i] in b["days"]] if b.get("days") else None, 9, None, f)], "start": {"n": "x", "ll": [51.48, -3.18]}} for c, _, f, on in KART if c in b["info"]}}
    else: r = {"source": "viator", "dest": {"id": "1", "name": "Cardiff", "km": 1}, "products": [{"code": c, "title": x, "from": f, "rating": 4.8, "reviews": 200, "minutes": 90, "km": 1, "url": f"https://www.viator.com/en-GB/tours/Cardiff/x/d1-{c}"} for c, x, f, _ in KART]}
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps(r))
with sync_playwright() as p:
    b, page, errs = new_page(p, w=360, h=800); E = page.evaluate; page.context.route(re.compile(r".*functions/v1/viator.*"), viator2)
    page.click('[data-go="brief"]'); page.fill('#notes', f"Stag do for Tom in Cardiff, 8 of us, May {Y}, 3 nights, £500 each. Go-karting and axe throwing."); page.wait_for_timeout(300); tap(page, '#buildBtn', wait=900)
    for _ in range(60):
        if screen(page) == 'playback': break
        page.wait_for_timeout(250)
    for sel in ('[data-act="whereOk"]', '[data-act="budNone"]'):
        if page.locator(sel).count(): page.locator(sel).first.click(); page.wait_for_timeout(250)
    page.locator('[data-agreed] button', has_text='Add them').click(); page.wait_for_timeout(200); page.fill('#fixDate', I[0]); page.fill('#fixDep', I[3]); page.click('.sheet >> text=Use these dates'); page.wait_for_timeout(300)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(600)
    if page.locator('.sheet [data-act="travelPick"]').count(): page.locator('.sheet [data-act="travelPick"]', has_text='Train').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) == 'plan': break
        page.wait_for_timeout(400)
    page.wait_for_timeout(2500)
    L = E("__t.dList().map(([k, it, d]) => [it.aff.title, d, it.s || ''])"); on = {x: o for _, x, _, o in KART}; print('  ', L)
    ok(screen(page) == 'plan' and len(L) >= 2 and any('Karting' in x[0] for x in L), "the plan is built with real partner activities, the go-karting must-do among them")
    ok(all(x[1] in on[x[0]] for x in L), "every one of them is on a day it runs"); ok(all('Runs on' in x[2] for x in L), "and says so"); ok(not page.locator('[data-dcard]').count(), "nothing left to sort out")
    ok(all(c.get('days') == I for c in ASK if 'info' in c), "the exact days were used from the start"); ok(E("__t.tripIso()") == I, "the dates survive the build")
    E("__t.ACT.save()"); page.wait_for_timeout(300); E("__t.ACT.signin()"); page.wait_for_timeout(600); ok(screen(page) == 'invite', f"after the plan, straight to Invite: the dates aren't asked for twice ({screen(page)})")
    ok(not errs, f"no page errors ({errs[:3]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
