"""B168 (Samuel, 16 Dec 21:54): the building screen stays up until the whole first build is done (search, partner
fill, budget fill and trim, spread, last checks), with a "Using your budget" step; then the plan shows once and doesn't
change by itself. B169: page 2 never fills "Flying from" unless the brief or chat names it."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
SNAP = "JSON.stringify([__t.allItems().map(([k, it]) => [k, it.n, it.p]), Math.round(__t.share())])"
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    for brief in ["Stag do for Tom in Krakow, 10 of us, May, 2 nights, £600 each. Go karting and a big night out.",
                  "Hen do for Amy in Lisbon, 10 of us, June, 3 nights, £700 each. A boat party and a cocktail class."]:
        E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
        E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
        seen = []
        for _ in range(160):
            sc = E("__t.st.screen"); seen.append(sc)
            if sc == 'plan': break
            if sc == 'searching' and 'Using your budget' not in seen[0:1]:
                t = page.inner_text('#view') if page.locator('#view').count() else ''
                if 'Using your budget' in t: seen.insert(0, 'Using your budget')
            page.wait_for_timeout(200)
        ok(seen and seen[-1] == 'plan' and E("__t.st.spreadOnce") is True, f"{brief[:30]}: the plan shows with the first build already finished (spreadOnce {E('__t.st.spreadOnce')})")
        ok('Using your budget' in seen, f"{brief[:30]}: the building screen has a 'Using your budget' step")
        a = E(SNAP); page.wait_for_timeout(4000); E("__t.render()"); page.wait_for_timeout(300); c = E(SNAP)
        ok(a == c, f"{brief[:30]}: the plan's items and cost don't change after it shows ({'same' if a == c else 'changed'})")
    # B169
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    for brief, said in [("Hen do in Munich, 10 of us, February, 2 nights, £800 each with flights. Beer hall and a spa.", False),
                        ("Stag do in Prague, 12 of us, flying from Manchester, May, 2 nights. Go karting.", True)]:
        E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.d = __t.parse(t); __t.aiApply({{details: {{flying_from: 'Birmingham'}}}}); }})()")
        got = E("__t.st.d.from || ''")
        if said: ok('Manchester' in got, f"B169: a named airport is kept ({got})")
        else: ok(got == '', f"B169: no airport in the brief, so the AI's Birmingham isn't taken ({got!r})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
