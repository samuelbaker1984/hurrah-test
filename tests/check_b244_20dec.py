"""B244 (Samuel, 20 Dec, Cefalu plan: Saturday's cooking class was in Palermo, 56 km away, and "Open Saturday in Google Maps" gave a
12 h 47 min walk): a partner product whose main Viator destination is more than about 30 km from the town is left out, unless its title
starts from or names the town; a day's Google Maps link asks for driving when any leg is over about 2 km. Made-up product data."""
import sys
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

P = lambda t, pd, km: {"code": t[:6], "title": t, "from": 60, "rating": 4.8, "reviews": 100, "minutes": 180, "url": "https://www.viator.com/en-GB/tours/x/d1-" + t[:4], "pdest": pd, "km": km}
with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E("(() => { const st = __t.st; st.d = __t.parse('Hen do in Cefalù in August, 2 nights'); st.found = {town: 'Cefalù'}; })()")
    j = {"dest": {"id": "26110", "name": "Cefalù", "km": 1}, "products": [P("Authentic Sicilian Cooking Class in Palermo", "Palermo", 56), P("Pasta class at a local home", "Cefalù", 1), P("Monreale day trip from Cefalù", "Palermo", 56), P("Boat trip along the coast", None, None)]}
    out = E("j => (__t.vtSafe(j).products || []).map(x => x.title)", j)
    ok("Authentic Sicilian Cooking Class in Palermo" not in out, f"the Palermo class (56 km) is left out ({out})")
    ok("Pasta class at a local home" in out and "Boat trip along the coast" in out, "nearby products, and ones with no distance, stay")
    ok("Monreale day trip from Cefalù" in out, "a trip that starts from the town stays")

    # Google Maps day links: walking when every leg is short, driving when one is long
    t = "Stag do in Krakow, in May, 2 nights, 8 of us. Go-karting and a big night out."
    E(f"(() => {{ const t = {t!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.ACT.buildPlan(); }})()")
    for _ in range(160):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2000)
    u = E("__t.DIDX().map(d => __t.wmapDayUrl(d)).filter(Boolean)")
    ok(u and all('travelmode=' in x or '/search/' in x for x in u), f"day links built ({len(u)})")
    walk_ok = E("""(() => { const R = []; __t.DIDX().forEach(d => { const P = __t.wmapPins(d); const L = P.pins.slice(0, 9); if (!L.length || !P.stay) return; const pts = [P.stay.ll].concat(L.map(x => x.ll)); let far = false; for (let i = 1; i < pts.length; i++) { const a = pts[i-1], b = pts[i]; const r = Math.PI/180, x = (b[1]-a[1])*r*Math.cos((a[0]+b[0])/2*r), y = (b[0]-a[0])*r; if (Math.sqrt(x*x+y*y)*6371 > 2) far = true; } R.push([far, __t.wmapDayUrl(d)]); }); return R; })()""")
    ok(all(('travelmode=driving' in u2) == far for far, u2 in walk_ok if 'travelmode=' in u2), f"driving exactly when a leg is over 2 km ({[(f, u2[-20:]) for f, u2 in walk_ok]})")
    # move one stop 56 km away: that day drives
    d1 = E("(() => { for (const d of __t.DIDX()) { const P = __t.wmapPins(d); if (P.pins.length && P.stay) return d; } return -1; })()")
    if d1 >= 0:
        E(f"(() => {{ const P = __t.wmapPins({d1}); const k = P.pins[0].k; const it = __t.st.swaps[k] || null; if (it) it.ll = [P.stay.ll[0] + 0.5, P.stay.ll[1]]; else {{ const m = /^a(\\d+)_(\\d+)$/.exec(k); if (m) __t.st.added[+m[1]][+m[2]].ll = [P.stay.ll[0] + 0.5, P.stay.ll[1]]; }} }})()")
        u3 = E(f"__t.wmapDayUrl({d1})")
        ok('travelmode=driving' in u3, f"a stop 56 km away: driving ({u3[-30:]})")
    ok(not errs, f"no page errors: {errs[:2]}")
    b.close()
print('ALL PASS' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
