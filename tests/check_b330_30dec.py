"""B330 (Samuel, 30 Dec, 16:16): no ready-made versions anywhere: they didn't say what they took out. Every change in Make it cheaper and Add something is named, saving changes
only that, and the price is the one shown, also once late partner prices arrive. Made-up products in a real town."""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b328_30dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
PR = [("8301P1", "Cardiff Go-Karting Grand Prix", 44, 90, list(range(7))), ("8306P1", "Cardiff Escape Room Challenge", 18, 60, list(range(7))), ("8303P1", "Cardiff Brewery Tour with Tastings", 28, 120, list(range(7))), ("8310P1", "Cardiff Private City Tour", 94, 120, list(range(7))), ("8312P1", "Cardiff Ghost Tour", 15, 90, list(range(7)))]
NOW = "JSON.stringify(__t.allItems().filter(([k]) => k !== 'stay').map(([k, x, d]) => [d, x.n0 || x.n, x.sup || '', Math.round(x.p)]).sort())"
BANNED = re.compile(r'ready[- ]made|use this version|what’s in each version|spend a bit more|\bpricier\b', re.I)
with sync_playwright() as p:
    if part('gone'):
        html = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'index.html'), encoding='utf-8').read(); ok(not re.search(r'altPick|synPick|altPlans|tierCard', html), "nothing in the app can put a ready-made version in")
    if part('sheets'):
        for w, hi, fl in ((320, -60, 0), (360, 60, 0), (390, None, 0), (390, 40, 1)):
            b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 3 nights, £500 each. Go-karting.", PR=PR, w=w); E = page.evaluate
            E("h => { const s = __t.st; s.d.hi = h == null ? null : Math.round(__t.share()) + h; s.d.lo = null; __t.render(); }", hi); page.wait_for_timeout(150)
            pill = page.locator('[data-pricecard] [data-budbar]'); pill.click(); page.wait_for_timeout(250); lab = 'no budget' if hi is None else f'£{abs(hi)} ' + ('over' if hi < 0 else 'to spare')
            for tab in ('out', 'add'):
                page.locator(f'.sheet [data-act="verTab"][data-arg="{tab}"]').click(); page.wait_for_timeout(200)
                for _ in range(30):
                    if 'Finding more' not in page.inner_text('.sheet'): break
                    page.wait_for_timeout(300)
                t = page.inner_text('.sheet'); ok(not BANNED.search(t), f"{w} wide, {lab}, {'Take out' if tab == 'out' else 'Add'}: no ready-made versions ({J(t)[:120]})")
            if fl:
                E(CLOSE); E("(() => { const s = __t.st; s.flights = 120; s.flChosen = {typed: true, p: 120}; s.flLater = false; __t.sheet('flChoice'); })()"); page.wait_for_timeout(250); ok(not BANNED.search(page.inner_text('.sheet')), "Flights added: no ready-made versions")
            ok(not errs, f"no page errors ({errs[:2]})"); b.close()
        b, page, errs = page0(p, w=360, h=800); page.evaluate("__t.ACT.timeTo(4)"); page.evaluate("__t.sheet('versions', 'less')"); page.wait_for_timeout(250); ok(not BANNED.search(page.inner_text('.sheet')), "once the list is locked: no ready-made versions"); b.close()
    if part('save'):
        b, page, errs, asked = build(p, "Stag do for Tom in Cardiff, 8 of us, May 2027, 3 nights, £600 each. Go-karting.", PR=PR); E = page.evaluate; E("(() => { const s = __t.st; s.d.hi = null; s.d.lo = null; __t.allItems().filter(([, x]) => x && x.partner && !x.must && !/City Tour/.test(x.n)).map(([k]) => k).sort().reverse().forEach(k => { const m = /^a(\\d+)_(\\d+)$/.exec(k); if (m) s.added[m[1]].splice(+m[2], 1); else s.swaps[k] = {n: 'Free afternoon', p: 0, free: true, found: true, i: 'sun'}; }); __t.render(); })()"); snap = E("JSON.stringify(__t.st)")
        for lab, steps in (("take one out", ["out"]), ("take two out", ["out", "out2"]), ("a different stay", ["stay"]), ("add one", ["add"]), ("add one, take one out and a different stay", ["add", "out", "stay"])):
            E("s => { __t.st = JSON.parse(s); __t.st.ver = null; __t.st.sheet = null; __t.render(); }", snap); before = [tuple(x) for x in json.loads(E(NOW))]; E("__t.sheet('versions', 'less')"); page.wait_for_timeout(250); names_out, names_in = [], []
            for s in steps:
                tab = 'add' if s == 'add' else 'out'; page.locator(f'.sheet [data-act="verTab"][data-arg="{tab}"]').click(); page.wait_for_timeout(300)
                for _ in range(30):
                    if 'Finding more' not in page.inner_text('.sheet'): break
                    page.wait_for_timeout(300)
                btn = page.locator('.sheet [data-act="verTog"]').nth(1 if s == 'out2' else 0) if s.startswith('out') else page.locator('.sheet [data-act="verAdd"]').first if s == 'add' else page.locator('.sheet [data-act="verSty"]').first
                if not btn.count(): ok(False, f'{lab}: (set-up) something to {s}'); continue
                nm = btn.locator('xpath=..').inner_text().split('\n')[0]; (names_out if s.startswith('out') else names_in if s == 'add' else []).append(nm); btn.click(); page.wait_for_timeout(200)
            shown = int(re.findall(r'£(\d+)\s*$', page.inner_text('.sheet [data-vertot]').split('Save')[0].strip())[0]); page.locator('.sheet [data-act="verSave"]').click(); page.wait_for_timeout(400); after = [tuple(x) for x in json.loads(E(NOW))]; price = E("Math.round(__t.share())")
            A0 = [x[1:3] for x in before]; A1 = [x[1:3] for x in after]; gone = [x for x in A0 if x not in A1]; new = [x for x in A1 if x not in A0]; near = lambda a, b: any(w[:4] in b.lower().replace('-', ' ') for w in re.findall(r'[a-z]{4,}', a.lower().replace('-', ' ')) if w != 'cardiff')
            ok(len(gone) == len(names_out) and all(any(near(n, ' '.join(g)) for g in gone) for n in names_out), f"{lab}: what it named goes, and nothing else ({names_out}: {gone})")
            ok(len(new) == len(names_in) and all(any(near(n, ' '.join(g)) for g in new) for n in names_in), f"{lab}: what it named comes in, and nothing else ({names_in}: {new})"); ok(abs(price - shown) <= 1, f"{lab}: the price is the one shown (£{shown}, £{price})"); page.wait_for_timeout(4000); p2 = E("Math.round(__t.share())"); ok(p2 == price, f"{lab}: and it stays there once late prices are in (£{p2})")
        ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
