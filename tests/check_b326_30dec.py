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
    if part('cheaper'):
        for w in (320, 360, 390):
            for brief in ("Stag do for Tom in Cardiff, 8 of us, May 2027, 3 nights, £450 each. Go-karting.", "Hen do for Jess and Amy in Cardiff, 9 of us, May 2027, 2 nights. Go-karting."):
                b, page, errs, asked = build(p, brief, PR=KART, w=w); E = page.evaluate; snap = "JSON.stringify([__t.st.swaps, __t.st.added, __t.st.removed, __t.st.stayType])"; a0, s0 = E(snap), E("__t.eachNow()")
                tot = lambda: int(re.search(r'£(\d+)$', page.inner_text('[data-vertot] .row').strip().split('\n')[-1].strip()).group(1))
                E("__t.sheet('versions', 'less')"); page.wait_for_timeout(200); ok(tot() == s0, f"3 at {w}: starts at today's price"); n = page.locator('[data-act="verTog"]').count(); run = s0; said = []
                wide = E("(() => { const s = document.querySelector('.sheet'); return s.scrollWidth <= s.clientWidth + 1 && [...s.querySelectorAll('button')].filter(e => e.offsetHeight && e.offsetHeight < 44).length === 0 })()"); ok(wide, f"3 at {w}: fits across, and every button is 44 px or more")
                for i in range(min(n, 3)):
                    r = page.locator('[data-act="verTog"]').nth(i).locator('xpath=..'); v = int(re.search(r'£(\d+)', r.inner_text()).group(1)); page.locator('[data-act="verTog"]').nth(i).click(); page.wait_for_timeout(120); run -= v; said.append(v)
                ok(abs(tot() - run) <= 2, f"3 at {w}: three taken out ({said}): {s0} → {tot()}")
                q = page.locator('[data-act="verSty"]')
                if q.count(): v = int(re.search(r'−£(\d+)', q.first.locator('xpath=ancestor::*[contains(@class,"vrow")]').inner_text()).group(1)); t1 = tot(); q.first.click(); page.wait_for_timeout(120); ok(abs(t1 - v - tot()) <= 1, f"3 at {w}: a cheaper stay takes off what it says (£{v}: {t1} → {tot()})"); page.locator('[data-act="verSty"]').first.click(); page.wait_for_timeout(120); ok(tot() == t1, f"3 at {w}: Undo puts it back")
                page.locator('[data-act="verTog"]').nth(1).click(); page.wait_for_timeout(120); ok(abs(tot() - run - said[1]) <= 2, f"3 at {w}: Undo on the second one only")
                page.locator('.sheet .thead [data-close]').click(); page.wait_for_timeout(200); page.click('[data-act="verDrop"]'); page.wait_for_timeout(250); ok(E(snap) == a0 and E("__t.eachNow()") == s0, f"3 at {w}: closed without saving, the plan is as it was")
                E("__t.sheet('versions', 'less')"); page.wait_for_timeout(150); page.locator('[data-act="verTog"]').first.click(); page.wait_for_timeout(120); t2 = tot(); page.locator('[data-act="verSave"]').click(); page.wait_for_timeout(300); ok(E("__t.eachNow()") == t2 and page.locator('.sheet').count() == 0, f"3 at {w}: saved ({s0} → {t2})")
                E("__t.sheet('versions', 'more')"); page.wait_for_timeout(200); q = page.locator('[data-act="verAdd"]')
                if q.count(): t3 = tot(); v = int(re.search(r'\+£(\d+)', page.locator('.vrow').first.inner_text()).group(1)); q.first.click(); page.wait_for_timeout(120); ok(abs(tot() - t3 - v) <= 1, f"3 at {w}: Add adds what it says (£{v})")
                E(CLOSE); page.wait_for_timeout(100); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
    if part('stay'):
        for w in (320, 360, 390):
            b, page, errs, asked = build(p, "Hen do for Jess in Cardiff, 8 of us, May 2027, 3 nights, £450 each. Go-karting.", PR=KART, w=w); E = page.evaluate; E("__t.sheet('stayType')"); page.wait_for_timeout(200); L = [r.inner_text().split('\n') for r in page.locator('.styrow').all()]; ok(len(L) == 6 and page.locator('.styrow.on').count() == 1 and 'Keep the' in page.inner_text('.sheet'), f"4 at {w}: six types, the plan's own picked ({[x[0] for x in L]})"); px = [int(re.search(r'£(\d+)', x[2] if len(x) > 2 else '').group(1)) for x in [[y for y in r if y.strip()] for r in L]]; ok(px == sorted(px), f"4 at {w}: cheapest first ({px})")
            page.locator('.styrow').first.click(); page.wait_for_timeout(150); ok('Switch to a hostel' in page.inner_text('.sheet') and page.locator('.sheet a[data-styreal]').count() == 1, f"4 at {w}: one button and one Booking.com link, for the one picked"); tot0 = int(re.findall(r'£(\d+)', page.inner_text('[data-stytot] b'))[0]); page.locator('.sheet [data-act="stayType"]').click(); page.wait_for_timeout(300); ok(E("__t.eachNow()") == tot0, f"4 at {w}: the price is the one it said (£{tot0})"); ok(not errs, f"no page errors ({errs[:2]})"); b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
