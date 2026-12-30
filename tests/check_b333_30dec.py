"""B333 (Samuel, 30 Dec, 22:38): the seven left from the testing chat's re-test of v220b ("claude/Claude's re-test of v220b (30 Dec).md"), by the same numbers. Made-up products and places in real towns."""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b330_30dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
g = lambda i, n, t, la, lo: {"id": f"ChIJtest{i}xxxxxxxx", "name": n, "addr": "1 Test Street", "lat": la, "lon": lo, "type": t, "types": [t, "point_of_interest"]}
OWN = "__t.allItems().filter(([k, x]) => x && k !== 'stay' && !x.must && !x.mine && !x.own && !x.kitty && x.p > 0 && x.i !== 'fork').map(([k, x, d]) => [x.n, x.p, x.i, d])"
MUST = "__t.allItems().filter(([, x]) => x && x.must).map(([, x]) => x.n)"
INV = "(() => { const s = __t.st; s.signed = true; s.started = true; s.pollSaved = true; s.honMode = 'none'; s.honSees = 'plan'; s.poll = __t.pollList(); __t.go('invite'); })()"
SURF = {"surf": [g(1, "Testbay Surf School", "sports_school", 51.95, -0.60)]}
with sync_playwright() as p:
    if part('1'):  # our own paid picks come out whatever their icon
        QB = [("8601P1", "Benidorm Quad Biking Tour", 55, 120, list(range(7)))]
        for hi, when in ((420, 'after'), (400, 'after'), (380, 'after'), (420, 'before'), (520, 'after')):
            b, page, errs, asked = build(p, f"Hen do for Katie in Benidorm, 13 of us, May 2027, 3 nights, £{hi if when == 'after' else 420} each including flights from Manchester. Quad biking and a drag show.", PR=QB, travel='Fly'); E = page.evaluate; own0 = E(OWN); m0 = E(MUST)
            if when == 'before': E("(() => { const s = __t.st; s.flights = 118; s.flPicked = true; s.flFor = null; __t.ACT.buildPlan && 0; })()")
            E("f => { __t.go('flights'); __t.ACT.flUse(f); __t.st.sheet = null; __t.go('plan'); }", 118); page.wait_for_timeout(500); a, bud = E("[Math.round(__t.share()), __t.planBudget()]"); own = E(OWN); ok(a <= bud or not own, f"1: Benidorm £{hi}, {when}: within budget, or none of our own paid picks left (£{a} of £{bud}; {own0} → {own})"); ok(E(MUST) == m0, "1: must-dos stay"); b.close()
        b, page, errs, asked = build(p, "Hen do for Priya in York, 8 of us, September 2027, 3 nights, £350 each. Afternoon tea, a ghost tour and a surf lesson.", PR=[], places=SURF); E = page.evaluate
        MIN = "(() => { const s = __t.st; s.added = {...s.added, 1: (s.added[1] || []).concat([{n: 'York Minster and tower climb', s: 'Book ahead', p: 24, i: 'star', found: true, h: 2}])}; })()"
        ok(E("Math.round(__t.share())") <= 350, "1: York starts within budget"); E(MIN); E("(() => { const s = __t.st; s.d.hi = Math.round(__t.share()) - 9; s.fillT = Date.now(); __t.go('plan'); })()"); page.wait_for_timeout(400); a, bud = E("[Math.round(__t.share()), __t.planBudget()]"); ok(not any('Minster' in x[0] for x in E(OWN)) and a <= bud, f"1: York £9 over: York Minster comes out (£{a} of £{bud})"); b.close()
        for n, hi in ((3, 350), (2, 250)):
            b, page, errs, asked = build(p, f"Hen do for Priya in York, 8 of us, September 2027, {n} nights, £{hi} each. Afternoon tea, a ghost tour and a surf lesson.", PR=[], places=SURF); E = page.evaluate; E(MIN); E("__t.st.fillT = 0"); E(INV); page.wait_for_timeout(300); t = V(page); m = re.search(r'min by car each way, and about £(\d+) each', t); s0 = E("Math.round(__t.share())"); ok(m, f"7: Go there for the day says what it costs ({re.findall('The nearest.{0,120}', t)[:1]})")
            px = E("(() => { const k = __t.allItems().find(([, x]) => x && x.nf); return k && k[0]; })()"); E("(() => { window.__mn = __t.allItems().filter(([, x]) => x && /Minster/.test(x.n)).length; })()"); page.click('[data-act="nfFar"]'); page.wait_for_timeout(400); far = E("(() => { const x = __t.allItems().find(([, x]) => x && x.far); return [x[2], x[1].p, Math.round(__t.ppOf(x[1].p))]; })()"); ok(m and int(m.group(1)) == far[2], f"7: and that's what it adds to each share ({m and m.group(1)}, {far})")
            a, bud = E("[Math.round(__t.share()), __t.planBudget()]"); own = E(OWN); ok((a <= bud or not own) and not any(x[3] == far[0] for x in own), f"1: York, {n} nights, day trip added: nothing of ours is paid for on that day, and over budget nothing of ours is left (£{a} of £{bud}; {own})"); E("__t.go('plan')"); page.wait_for_timeout(300); E("(() => { __t.st.open = __t.DAYS().map(() => true); __t.render(); })()"); ok('packed day' not in V(page).lower() or n == 2, "1: and no packed day"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('2'):
        for BR, w in (("Stag do for Josh in Marbella, 10 of us, June 2027, 3 nights, £700 each. Bottomless brunch, golf and a boat party.", 'runch'), ("Hen do for Katie in Benidorm, 13 of us, May 2027, 3 nights, £600 each. Quad biking and a drag show.", 'uad')):
            b, page, errs, asked = build(p, BR, PR=[], travel='Fly'); E = page.evaluate; E("(() => { const s = __t.st; s.shared = true; s.signed = true; s.poll = __t.pollList(); s.gStep = 0; s.gIsHon = null; __t.go('guest'); })()"); page.wait_for_timeout(300); D = E("__t.invitePublic().doing"); v = V(page); mu = E(MUST); ok(', '.join(D) in v, f"2: the preview's Doing is the invite's own list ({D}; {re.findall('Doing.{0,120}', v)[:1]})"); ok(any(w in x for x in D[:len(mu)]) and 'Night out' not in D[:len(mu)], f"2: every must-do is first ({D})"); b.close()
    if part('3'):
        for asked_ in (False, True):
            for hon in ('stag', 'hen'):
                b, page, errs, E = fresh(p, 4); E("([a, h]) => { const s = __t.st; s.d.type = h; s.stage = 'plan'; s.balReq = false; s.times = null; s.oneP = false; s.depAsked = a; s.dep = {}; __t.go('todo'); }", [asked_, hon]); page.wait_for_timeout(200); T = E("[...document.querySelectorAll('[data-todo] .t')].map(e => e.innerText)"); a = [i for i, t in enumerate(T) if 'travel' in t.lower()]; c = [i for i, t in enumerate(T) if 'balance' in t.lower()]; ok(a and c and a[0] < c[0], f"3: deposit message {'sent' if asked_ else 'not sent'}: travel times before the balance ({T})"); b.close()
    if part('4'):
        for w, h in ((320, 640), (360, 740), (390, 844)):
            b, page, errs = page0(p, w=w, h=h); E = page.evaluate; E("__t.ACT.timeTo(2)"); page.wait_for_timeout(200)
            for nm in ('Tom', 'Bartholomew', 'Jonny and Chloe', 'Bartholomew and Christopher'):
                E("n => { const s = __t.st; s.d.n = 8; s.d.name = n; s.d.where = 'Marbella'; s.date = __t.pollList()[0]; __t.go('hub'); }", nm); page.wait_for_timeout(250); z = E("[[...document.querySelectorAll('.hrow')].find(e => /Your plan/.test(e.textContent)).getBoundingClientRect().bottom, document.querySelector('.tabbar').getBoundingClientRect().top, !!document.querySelector('[data-flrow], .hrow')]"); (ok(z[0] <= z[1], f"4: {w} {nm}: abroad, Your plan is above the tabs ({z})") if w > 320 else None)
                for scr in ('hub', 'group'):
                    E("s => __t.go(s)", scr); page.wait_for_timeout(150); cut = E("[...document.querySelectorAll('#view span')].filter(e => !e.children.length && e.scrollWidth > e.clientWidth + 1 && e.clientWidth && getComputedStyle(e).textOverflow === 'ellipsis').map(e => e.textContent)"); ok(not cut and E("document.documentElement.scrollWidth") <= w, f"4: {w} {nm}: no name is cut on {scr} ({cut})")
            b.close(); b, page, errs = page0(p, w=w, h=h); E = page.evaluate; E("__t.ACT.timeTo(4)"); page.wait_for_timeout(200)
            for nm in ('Bartholomew', 'Bartholomew and Christopher'):
                for pays in (True, False):
                    E("([n, q]) => { const s = __t.st; s.d.name = n; s.honPays = q; s.gSeg = 'in'; __t.go('group'); }", [nm, pays]); page.wait_for_timeout(200); cut = E("[...document.querySelectorAll('[data-paytable] .t')].filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent)"); ok(not cut and 'Bartholomew' in V(page) and E("document.documentElement.scrollWidth") <= w, f"4: {w} {nm}{' pays' if pays else ''}: whole in the payments table ({cut})")
            ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('5'):
        b, page, errs, E = fresh(p, 4, 320); ids = E("__t.ppl().map(x => x[0]).filter(i => !['SB', 'TS', 'T2'].includes(i))")
        for lab, L, want in (("two can't, one hasn't answered", ['no', 'no', None], 'Everyone else · 3'), ("three can't", ['no', 'no', 'no'], 'Not going · 3'), ("a maybe and no answer", ['maybe', None, None], 'No answer · 3')):
            r = E("([ids, L]) => { const d = document.createElement('div'); d.className = 'pad'; d.innerHTML = __t.payGroup(L.map((a, n) => [ids[n], 'x', a === 'no' ? 'cant' : a === 'maybe' ? 'maybe' : 'noans'])); document.getElementById('view').prepend(d); const o = [...d.querySelectorAll('.seg button')].map(e => [e.innerText, e.scrollWidth <= e.clientWidth + 1 ? e.getBoundingClientRect().height : 99]); d.remove(); return o; }", [ids, L]); ok(any(x[0] == want for x in r), f"5: {lab}: {want} ({r})"); ok(all(x[1] < 50 for x in r), "5: on one line at 320")
        b.close()
    if part('6'):
        b, page, errs, E = fresh(p, 3, 360); r = E("['Sightseeing: Cardiff International White Water', 'Sightseeing: York Minster', 'Museum: Testville Railway Museum', 'Boat trip to Benidorm Island', 'Walking tour: self-guided'].map(n => __t.shortNm({n, i: 'star', p: 10}))"); ok(r == ['White water centre', 'York Minster', 'Testville Railway Museum', 'Boat trip to Benidorm Island', 'Walking tour'] or r[:3] == ['White water centre', 'York Minster', 'Testville Railway Museum'], f"6: named, never just Sightseeing ({r})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
