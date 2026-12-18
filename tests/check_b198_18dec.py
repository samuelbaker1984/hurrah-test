"""B198 (testing chat's v155 test, 18 Dec; Samuel: build). "Grand Prix" and other event words are never read as a place; the place after
"in" wins over a near match; Formula 1 circuit towns come from F1CAL; club and place names keep their capitals ("Manchester United match")."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'b108', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    P = lambda t: E("t => { const d = __t.parse(t); return {where: d.where, uk: !!d.uk, typo: d.typo || null, must: d.must} }", t)
    for t in ["Stag do for Ben in Silverstone, 8 of us, July, 2 nights, £600 each. Watch the British Grand Prix.",
              "Stag do in Silverstone for the Grand Prix, July, 2 nights."]:
        d = P(t)
        ok(d['where'] == 'Silverstone' and d['uk'] and not d['typo'], f"Silverstone, in the UK, no 'did you mean' ({d})")
        ok(any(re.search(r'grand prix|formula 1', m, re.I) for m in d['must']), "the Grand Prix is a must-do")
    d = P("Stag do for Tom in Monza, 8 of us, September, 2 nights. Watch the Italian Grand Prix.")
    ok(d['where'] == 'Monza' and not d['typo'], f"Monza stays Monza ({d['where']})")
    ok(P("Stag do in Prauge for Tom, May, 2 nights.")['where'] == 'Prague', "a typo after 'in' is still put right (Prauge → Prague)")
    ok(P("Stag do for Tom, Budapets in June, 2 nights.")['where'] == 'Budapest', "a typo with no 'in' is still put right (Budapets → Budapest)")
    d = P("Stag do for Tom in Manchester, 10 of us, March, 2 nights, £400 each. A Manchester United match and a night out.")
    ok('Manchester United match' in d['must'], f"'Manchester United match' keeps its capitals ({d['must']})")
    ok(any(m == 'Go-karting' for m in P("Stag do in Leeds, 8 of us, May, 2 nights. Go karting and a night out.")['must']), "ordinary must-dos unchanged")
    build(page, "Stag do for Ben in Silverstone, 8 of us, July, 2 nights, £600 each. Watch the British Grand Prix.")
    ok(E("__t.st.d.where") == 'Silverstone', "the plan is in Silverstone")
    ok(not re.search(r'Granada', page.inner_text('#view')), "nothing says Granada")
    build(page, "Stag do for Tom in Manchester, 10 of us, March, 2 nights, £400 each. A Manchester United match and a night out.")
    names = E("__t.DAYS().flatMap((_, di) => __t.dayItems(di)).map(([, it]) => it && it.n).filter(Boolean)")
    ok(any('Manchester United' in n for n in names), f"the plan's row keeps the capitals ({[n for n in names if 'anchester' in n]})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
