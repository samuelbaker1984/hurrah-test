"""B339 (Samuel, 31 Dec 2026, 11:38): Try another, at Booking. (1) Ask went to a different place from the one tapped, and in a plan with places found on the map it asked one from
the Majorca sample; (2) the difference in the list wasn't the one in the pop-up. Taps Ask on every row for food, activities and the stay, in the example and in a plan with
found places (made up). The pop-up must name that row's place and show the same difference; confirming puts that place in the plan."""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b330_30dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
ROWS = "[...document.querySelectorAll('[data-altrow]')].map(r => ({name: r.querySelector('.t').innerText.trim(), d: +(r.querySelector('[data-altd]') || {dataset: {}}).dataset.altd, tx: r.innerText.replace(/\\u00a0/g, ' '), map: (r.querySelector('a') || {}).href || ''}))"
MONEY = lambda t: (lambda m: int(m[2].replace(',', '')) * (-1 if m[1] == '−' else 1) if m else None)(re.search(r'Difference\s*([+−]?)£([\d,]+)', t))
def walk(page, E, errs, lab, keys, found=False, start=None):
    for k, want in keys:
        if start: start()
        E("k => { __t.go('bookings'); __t.go('alt', k); }", k); page.wait_for_timeout(150); rows = E(ROWS); cur = E("k => { const x = __t.item(k); return [x.n, x.sup || '', x.p]; }", k); ok(len(rows) >= want, f"{lab}, {cur[0]}: {len(rows)} to choose from ({[r['name'] for r in rows]})"); ok(len({r['name'] for r in rows}) == len(rows), f"{lab}, {cur[0]}: each row says which place it is")
        for i, r in enumerate(rows):
            E("k => { __t.st.sheet = null; __t.go('alt', k); }", k); page.wait_for_timeout(80); page.locator('[data-altrow]').nth(i).locator('[data-act="askAlt"]').click(); page.wait_for_timeout(150); t = J(page.inner_text('.sheet')) if E("__t.st.sheet") == 'impact' else ''
            ok(f"Ask {r['name']} instead of " in t, f"{lab}, {cur[0]}: Ask beside {r['name']} asks {r['name']} ({t[37:110]})"); m = MONEY(t.replace(' | ', ' ')); ok(m == r['d'], f"{lab}, {r['name']}: the list and the pop-up say the same ({r['d']}, {m})"); ok(('Same price' in r['tx']) if m == 0 else f"{'+' if m > 0 else '−'}£{abs(m)} each" in r['tx'], f"{lab}, {r['name']}: and it's what the row shows ({r['tx']!r})"); page.click('.sheet [data-act="impactNo"]'); page.wait_for_timeout(80)
            ok(E("k => { const x = __t.item(k); return [x.n, x.sup || '', x.p]; }", k) == cur, f"{lab}, {cur[0]}: Cancel changes nothing")
            if found: ok('google.com/maps' in r['map'] and re.sub(r'\W+', '%', r['name'].split()[0]) in r['map'], f"{lab}, {r['name']}: its own map link")
        if not rows: continue
        b0 = E("Math.round(__t.share())"); r = rows[-1]; page.locator('[data-altrow]').last.locator('[data-act="askAlt"]').click() if E("__t.st.screen") == 'alt' else None; page.wait_for_timeout(150); page.click('.sheet [data-act="impactGo"]'); page.wait_for_timeout(200); x = E("k => { const x = __t.item(k); return x.sup || x.n; }", k); ok(x == r['name'] and E("Math.round(__t.share())") - b0 == r['d'], f"{lab}: confirming puts {r['name']} in the plan, and everyone's share moves by {r['d']} ({x})"); ok(E("__t.st.screen") == 'bookings', f"{lab}: back at Bookings"); ok(not errs, f"{lab}, {cur[0]}: no page errors ({[str(e)[:80] for e in errs[:2]]})")
KEYS = "(() => { const L = __t.allItems().filter(([k, x]) => x && !x.evWait && (x.i === 'bed' || x.i === 'fork' || x.i === 'bolt' || x.i === 'sun' || (x.i === 'star' && x.sup))); return L.map(([k, x]) => [k, x.i]); })()"
g = lambda i, n, t, la, lo: {"id": f"ChIJtest{i}xxxxxxxx", "name": n, "addr": "1 Test Street, Leeds", "lat": la, "lon": lo, "type": t, "types": [t, "point_of_interest"]}
PL = {'hotel': [g(f'h{i}', n, 'hotel', 53.797 + i / 900, -1.541) for i, n in enumerate(('Testville House Hotel', 'The Made Up Inn Hotel', 'Pretend Plaza Hotel', 'Sample Court Hotel'))], 'restaurant': [g(f'r{i}', n, 'restaurant', 53.797 - i / 900, -1.543) for i, n in enumerate(('Testville Kitchen', 'The Pretend Grill', 'Made Up Trattoria', 'Sample Street Diner', 'Placeholder Tapas'))], 'kart': [g(f'k{i}', n, 'go_karting_venue', 53.79, -1.55 + i / 900) for i, n in enumerate(('Testville Karting', 'Pretend Raceway Karting', 'Made Up Karts Karting'))]}
with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate; page.set_default_timeout(4000)
    start = lambda: (E("() => { __t.ACT.example(); __t.ACT.exStage('Booking'); __t.go('bookings'); }"), page.wait_for_timeout(200), errs.clear())
    start(); ks = E(KEYS); print('  ', ks)
    for ic in ('fork', 'bed', 'sun', 'bolt'): ok(any(i == ic for _, i in ks), f"example: there's one of each kind ({ic})")
    walk(page, E, errs, 'example', [(k, 1) for k, _ in ks], start=start); b.close()
    b, page, errs, asked = build(p, "Stag do for Josh in Leeds, 10 of us, 11 to 13 June 2027, £700 each. Go-karting and a night out.", PR=[], places=PL); E = page.evaluate; page.set_default_timeout(4000)
    E("() => { const s = __t.st; s.signed = true; s.shared = true; s.locked = true; s.lockedGoing = ['SB', ...__t.ppl().map(p => p[0]).filter(i => i !== 'SB')].slice(0, 10); s.stage = 'booking'; __t.render(); }"); page.wait_for_timeout(200); errs.clear(); ks = E(KEYS); print('  ', ks, E("__t.st.found.food.map(e => e.n).slice(0, 8)"))
    ok({'fork', 'bed'} <= {i for _, i in ks}, "found places: food and a stay in the plan"); sample = E("Object.values(__t.CATS || {}).flat().map(x => x[0])") if E("!!__t.CATS") else ['Paella class', 'Seafood dinner', 'Catalina Tapas House', 'Villa Sa Roca', 'Boat party', 'Quad biking', 'Padel doubles', 'Beach club']
    for k, i in ks: E("k => __t.go('alt', k)", k); page.wait_for_timeout(120); n = [r['name'] for r in E(ROWS)]; ok(not set(n) & set(sample), f"found places: nothing from the Majorca sample ({n})")
    walk(page, E, errs, 'found', [(k, 1 if i in ('fork', 'bed') else 0) for k, i in ks], True); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
