"""B329 (Samuel, 30 Dec, 15:18): A to F from "claude/Claude's re-test of v218b (30 Dec).md". Made-up products and places (Testville, or made-up ones in real towns)."""
import base64, json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b328_30dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
FONT = [x for x in (os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'figtree-latin-600-normal.woff2'),) if x and os.path.exists(x)]
with sync_playwright() as p:
    if part('wine'):
        b, page, errs = page0(p, w=360, h=800); E = page.evaluate; E("__t.ACT.timeTo(1)")
        for must, t, y in (("Wine tour", "Testville Valley Wine Tour with Lunch, Tastings and River Cruise", True), ("Wine tour", "Testville Winery Visit with Brunch", True), ("Wine tasting", "Testville Vineyards: Trip and Wine Tasting with Dinner", True), ("Brewery tour", "Testville Brewery Tour with Dinner", True), ("Brewery tour", "Testville Brewery Dinner", False), ("Brewery tour", "Testville Brewery Dinner with Beer Pairing", False), ("Wine tasting", "Wine Cellar Dinner in Testville", True),
                           ("Wine tasting", "Testville Sunset Sailing with Local Wine and History", False), ("Wine tasting", "Testville: Live Fado Experience with Port Wine", False), ("Wine tasting", "Testville Port Wine Tasting", True), ("Wine tasting", "Food and Wine Tour of Testville", True), ("Wine tasting", "Tasting of Five Local Wines", True), ("Wine tour", "Testville Sunset Cruise with a Glass of Wine", False)):
            r = E("([m, t]) => __t.ptGrade('zz', {n: m, mm: m, must: true, i: 'star', p: 30, h: 2}, t, {title: t, from: 30, desc: 'Enjoy a wine tasting on board as the sun sets', tags: []})", [must, t]); ok((r > 0) == y, f"{'E' if must == 'Wine tasting' and not y else 'A'}: {must}: {t}: {'yes' if y else 'no'} ({r})")
        b.close()
        PR = [("8401P1", "Cardiff Sunset Sailing with Welsh Wine and History", 43, 120, list(range(7))), ("8402P1", "Cardiff Wine Tasting at the Cellar", 14, 90, list(range(7))), ("8403P1", "Vale Valley Wine Tour from Cardiff with Lunch", 60, 240, list(range(7)))]
        for br, want in (("wine tasting", "Wine Tasting at the Cellar|Wine Tour"), ("a wine tour", "Wine Tour|Wine Tasting")):
            b, page, errs, asked = build(p, f"Hen do for Amy in Cardiff, 8 of us, May 2027, 2 nights, £500 each. We'd love {br}.", PR=PR); m = page.evaluate("__t.allItems().filter(([, x]) => x && x.must).map(([, x]) => x.aff ? x.aff.title : '')"); ok(any(re.search(want, t) for t in m), f"A, E: a plan with {br}: the wine one is picked, not the boat ({m})"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('budget'):
        b, page, errs = page0(p, w=360, h=800); E = page.evaluate; E("(() => { __t.ACT.timeTo(1); const s = __t.st; s.signed = false; __t.go('plan'); })()"); page.wait_for_timeout(300)
        SET = "(() => { const s = __t.st; s.sheet = null; s.noFl = false; s.travel = null; s.flLaterUK = false; %s; __t.render(); })()"
        def types():
            E("__t.sheet('stayType')"); page.wait_for_timeout(200); t = page.inner_text('.sheet'); E(CLOSE); return t
        E(SET % "s.d.incl = false; s.flights = 123; s.flLater = false; s.flChosen = {typed: true, p: 123}; s.d.lo = null; s.d.hi = Math.round(__t.share()) + 50"); sp = page.locator('[data-budbar]').inner_text(); ok('£50 to spare' in sp, f"B: a £123 flight, a budget that leaves flights out: the card says £50 to spare ({sp!r})")
        D = E("__t.STYPES.map(x => [x[0], __t.stayDiff(x[0])])"); t = types(); bad = []; over = {}
        E("__t.sheet('stayType')")
        for k, d in D: E("k => __t.ACT.stySel(k)", k); page.wait_for_timeout(100); over[k] = J(page.inner_text('[data-stytot]'))  # B330.11: over or to spare is on the total, for the type picked
        E(CLOSE)
        for k, d in D:
            if (d > 50) != ('over your' in over[k]) or (d > 50 and f'£{d - 50} over' not in over[k]): bad.append((k, d, over[k]))
        n_over = sum('over your' in x for x in over.values()); cur = E("(__t.item('stay') || {}).stype || null"); want = sum(1 for k, d in D if d > 50 and k != cur); ok(n_over == want and not bad, f"B: Type of place to stay: only the types more than £50 dearer are over, by the right amount ({n_over} of {want}; {bad})")
        E(SET % "s.d.incl = true; s.flights = null; s.flChosen = null; s.d.lo = null; s.d.hi = Math.round(__t.share()) + 3")
        for a in ('more', 'less', None):
            E("a => __t.sheet('versions', a)", a); page.wait_for_timeout(300); t = page.inner_text('.sheet'); ok('over budget' not in t and 'over your' not in t and 'to spare' not in t, f"C: {a or 'the pop-up'}: a budget that includes flights, none added: no comparison ({J(t)[:160]})"); E(CLOSE); page.wait_for_timeout(100)
        E(SET % "s.d.incl = false; s.flights = 123; s.flLater = false; s.flChosen = {typed: true, p: 123}; s.d.hi = Math.round(__t.share()) + 50"); E("__t.sheet('versions', 'more')"); page.wait_for_timeout(300); t = page.inner_text('.sheet'); ov = [int(x) for x in re.findall(r'£(\d+) over budget', t)]; mx = max([d for k, d in D] + [0]); ok(all(x <= max(mx, 400) - 50 + 60 for x in ov), f"B: Spend a bit more leaves the flight out too ({ov})")
        ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('dates'):
        ok(bool(FONT), "D: the app's own font is there to measure with")
        css = f"@font-face{{font-family:'Figtree';font-weight:400 800;src:url(data:font/woff2;base64,{base64.b64encode(open(FONT[0], 'rb').read()).decode()}) format('woff2')}}" if FONT else ''
        for w in (320, 353, 360, 374, 375, 390):
            b, page, errs = page0(p, w=w, h=800); E = page.evaluate; page.add_style_tag(content=css); E("document.fonts.load(\"600 16px Figtree\")"); E("(() => { __t.ACT.timeTo(1); const s = __t.st; s.signed = false; s.preDates = true; s.date = __t.pollList()[0]; s.times = {arr: '20:00', dep: '09:00'}; s.timesGrp = {arr: true, dep: true}; __t.sheet('agreed'); })()"); page.wait_for_timeout(300)
            r = E("(() => { const f = document.querySelector('.sheet .tfield'); const pre = /^About /.test(f.textContent) ? 'About ' : ''; const bad = []; for (let q = 0; q < 96; q++) { const t = `${String(q >> 2).padStart(2, '0')}:${String((q & 3) * 15).padStart(2, '0')}`; f.textContent = pre + t; if (f.scrollWidth > f.clientWidth) bad.push(t); } return [document.fonts.check('600 16px Figtree'), pre, bad]; })()"); ok(r[0] and not r[2] and (r[1] == 'About ') == (w >= 375), f"D: at {w} wide none of the 96 times is cut off in the real font ({r})"); b.close()
    if part('small'):
        b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 2 nights, £400 each. Go-karting.", PR=KART); E = page.evaluate
        E("(() => { const s = __t.st; s.added[1] = (s.added[1] || []).concat([{n: 'Axe throwing', must: true, nf: true, p: 0, i: 'bolt'}]); s.d.hi = Math.round(__t.share() * 1.7); s.d.lo = null; __t.render(); })()"); page.wait_for_timeout(150); v = page.inner_text('[data-pricecard]'); ok('no price yet' in v and '. .' not in v and '..' not in v, f"F1: no stray full stop ({J(v)[-90:]})")
        for hi in (400, 1500):
            E("hi => { const s = __t.st; s.sheet = null; s.d.hi = Math.round(__t.share()) + hi; __t.render(); __t.sheet('spare'); }", hi); page.wait_for_timeout(200); t = page.inner_text('.sheet'); ok(t.lower().count('nicer') <= 1, f"F2: a nicer stay is suggested once at most ({J(t)[:200]})"); ok(hi < 1000 or '£1,500' in t, f"F3: £1,500, with its comma ({t[:40]!r})")
        ok(not errs, f"no page errors ({errs[:2]})"); b.close()
        G = lambda i, n, t: {"id": f"ChIJfake{i}xxxxxxxx", "name": n, "addr": "1 Test Street, Cardiff", "lat": 51.49, "lon": -3.18, "type": t, "types": [t, "point_of_interest"]}
        b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 2 nights, £300 each. Bubble football.", PR=[], places={"bubble": [G(3, "Bubble Tea Party", "tea_house"), G(1, "Testville Zorbing", "sports_activity_location")]}); E = page.evaluate
        k = E("(__t.allItems().find(([, x]) => x && x.must) || [])[0]"); ok(E("!JSON.stringify(__t.st.found).includes('Bubble Tea')"), "F4: a bubble tea shop isn't kept as an option for bubble football"); E("k => __t.sheet('pedit', k)", k); page.wait_for_timeout(400); ok('Bubble Tea' not in page.inner_text('.sheet'), "F4: and isn't on its page"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
