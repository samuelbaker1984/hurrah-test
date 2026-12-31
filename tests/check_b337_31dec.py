"""B337 (Samuel, 31 Dec 2026, 09:14; "claude/Claude's re-test of v220c (31 Dec).md"): (1) the hotel nearest the centre was also where the must-do spa is, so the plan
dropped it for "Somewhere to stay" at a flat £45 a night; (2) "Cardiff Castle" was cut to "Castle". Made-up hotels in real towns."""
import json, os, re, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_b330_30dec.py')).read().split("\nwith sync_playwright() as p:")[0]; exec(src)
FAILS.clear()
g = lambda i, n, t, la, lo: {"id": f"ChIJtest{i}xxxxxxxx", "name": n, "addr": "1 Test Street", "lat": la, "lon": lo, "type": t, "types": [t, "lodging", "point_of_interest"] if t in ('hotel', 'spa') else [t]}
STAY = "(() => { const [k, x] = __t.allItems().find(([, x]) => x && x.i === 'bed') || []; return x && [x.n, x.p, x.sup || '', x.stype || '', __t.stayPP(x.stype || 'h3')]; })()"
SPA = "(() => { const s = __t.st, x = Object.values(s.swaps).concat(Object.values(s.added || {}).flat()).find(x => x && x.must && /spa/i.test(x.n0 || x.n || x.mm)); return x && (x.sup || ''); })()"
with sync_playwright() as p:
    if part('1'):
        LL = {'Marbella': (36.5101, -4.8825), 'York': (53.9590, -1.0815)}
        for town, (la, lo) in LL.items():
            BR = f"Stag do for Josh in {town}, 10 of us, June 2027, 2 nights, £700 each. A spa afternoon and golf."
            b, page, errs, asked = build(p, BR, PR=[]); E = page.evaluate; first = E(STAY)[2]  # the hotel this plan takes
            # the spa the search found is in that same hotel; then with all the hotels, only that one, and none
            for keep in ('all', 'one', 'none'):
                r = E("([n, keep]) => { const s = __t.st, F = s.found; window.__ST = window.__ST || F.stays.slice(); const e = __ST.find(x => x.n === n); const m = s.d.must.find(x => /spa/i.test(x)), q = __t.mustOpt(m).q; F.stays = keep === 'all' ? __ST.slice() : keep === 'one' ? [e] : []; F.kind = {...F.kind, [q]: [{...e, t: {...e.t, 'hurrah:kind': q}}]}; __t.applyFound(); return [" + STAY + ", " + SPA + ", F.stays.length]; }", [first, keep]); x, spa, n = r; lab = f"1: {town}, the spa is in {first}, hotels: {keep}"; print('   ', lab, r)
                ok(spa == first, f"{lab}: the case that failed ({spa})"); ok(x and x[0] != 'Somewhere to stay' and x[1] == x[4], f"{lab}: at the town's guide price for its type ({x})")
                if keep == 'one': ok(x[2] == first, f"{lab}: the spa is simply in the hotel ({x[2]})")
                if keep == 'all' and E("n => { const T = __t.styOfE ? __t.styOfE : null; const e = __ST.find(x => x.n === n); return !T || __ST.some(x => x.n !== n && T(x) === T(e)); }", first): ok(x[2] and x[2] != first, f"{lab}: another hotel of the same kind ({x[2]})")
            ok(not errs, f"1: {town}: no page errors ({errs[:2]})")
            b.close()
    if part('fit'):  # found while fixing 1: a plan over budget swapped the hotel for itself, and stayed over
        for hi in (350, 330, 300):
            b, page, errs, asked = build(p, f"Hen do for Priya in York, 8 of us, September 2027, 3 nights, £{hi} each. A ghost tour and a boat trip.", PR=[]); E = page.evaluate; px, s, rows = E("[Math.round(__t.share()), " + STAY + ", (__t.st.autoFit || {}).rows || []]"); print('   ', hi, px, s, rows)
            ok(px <= hi + 1, f"fit £{hi}: the plan starts within its budget (£{px})"); ok(not any(re.search(r'^(.+?)(?: \(.*\))? instead of \1$', r[1]) for r in rows if len(r) > 1), f"fit £{hi}: nothing is swapped for itself ({rows})"); ok(s[1] == s[4], f"fit £{hi}: the stay is at its guide price ({s})"); b.close()
    if part('2'):
        b, page, errs = new_page(p, w=360, h=800); E = page.evaluate
        for town, n, want in (('Cardiff', 'Cardiff Castle', 'Cardiff Castle'), ('Edinburgh', 'Edinburgh Castle', 'Edinburgh Castle'), ('Benidorm', 'Benidorm Quad Biking Tour', 'Quad Biking Tour'), ('Edinburgh', 'Edinburgh Castle: entry ticket', 'Edinburgh Castle')):
            r = E("([t, n]) => { const s = __t.st; s.d = {...s.d, where: t}; s.found = {place: t, town: t, stays: [], food: [], acts: [], pubs: [], night: [], cafes: []}; return __t.shortNm({n, i: 'spark', p: 10}); }", [town, n]); ok(r == want, f"2: {n} shows as {want} ({r})")
        b.close()
print('\nALL PASSED' if not FAILS else f'\n{len(FAILS)} FAILED'); sys.exit(1 if FAILS else 0)
