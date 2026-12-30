"""B326 (Samuel, 30 Dec, 12:00): the tidier screens, and the money fault in "Type of place to stay" and "Make it cheaper". Numbered as in the batch doc."""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b323_30dec.py')).read().split("with sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
CLOSE = "(() => { __t.st.sheet = null; __t.render() })()"
KART = [("8301P1", "Cardiff Go-Karting Grand Prix", 44, 90, list(range(7))), ("8306P1", "Cardiff Escape Room Challenge", 18, 60, list(range(7)))]
with sync_playwright() as p:
    if part('money'):
        for brief in ("Stag do for Tom in Cardiff, 8 of us, May 2027, 3 nights, £450 each. Go-karting.", "Sten do for Jonny and Chloe in Cardiff, 9 of us, May 2027, 2 nights, £450 each. Go-karting."):
            b, page, errs, asked = build(p, brief, PR=KART); E = page.evaluate; types = E("__t.STYPES.map(x => x[0])"); cur = E("(__t.allItems().find(([k]) => k === 'stay') || [])[1].stype"); now = E("Math.round(__t.share())")
            for k in types:
                if k == cur: continue
                E("k => __t.sheet('stayType')", k); page.wait_for_timeout(150); t = page.inner_text('.sheet'); said = E("k => __t.stayDiff(k)", k); shown = E("""k => { const e = document.querySelector(`.sheet [data-act="stayType"][data-arg="${k}"], .sheet [data-act="stySel"][data-arg="${k}"]`); return e ? e.innerText : ''; }""", k); snap = E("JSON.stringify(__t.st)")
                E("k => __t.ACT.stayType(k)", k); page.wait_for_timeout(250); after = E("Math.round(__t.share())"); got = E("(__t.allItems().find(([k]) => k === 'stay') || [])[1].stype")
                if got == k: ok(after - now == said and (said == 0 or f'£{abs(said)}' in shown), f"money: {k}: says {said:+d}, and the price goes {now} → {after} ({J(shown)[:110]})")
                else: print('    ', k, 'not found there: the nearest is used', got)
                E("s => { __t.st = JSON.parse(s); __t.st.sheet = null; __t.render(); }", snap); page.wait_for_timeout(100)
            ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
