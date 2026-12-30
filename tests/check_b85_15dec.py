"""B85 (flights before they're added), B86 (superclub night, pool party), B87 (whole place names), B89 (for [Name]): v129 re-check, 15 Dec."""
import sys, re
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

with sync_playwright() as p:
    b, page, errs = new_page(p, 360, 800)
    E = page.evaluate
    d = E("(() => { const d = __t.parse('Hen do in Ibiza in July, 3 nights, 12 of us. Boat party, a superclub night and a pool party.'); return d.must; })()")
    ok('Superclub night' in d and 'Pool party' in d, f"B86: superclub night and pool party are must-dos ({d})")
    E("__t.st.d.mustSel = {}")
    o = E("__t.mustOpt('Pool party')")
    ok('villa' not in (o['name'] + o['desc']).lower() and 'pool' in o['desc'].lower(), f"B86: a pool party is at a beach club or hotel pool, never a villa ({o['name']} · {o['desc']})")
    for br, w in [("Hen do in Playa d'en Bossa for Gemma, August, 3 nights.", "Playa d'en Bossa"), ("Stag in Sant Antoni de Portmany in June.", "Sant Antoni de Portmany"),
                  ("Hen do in Southend-on-Sea in May.", "Southend-on-Sea"), ("Stag in Newcastle on Saturday 12 June.", "Newcastle")]:
        ok(E(f"__t.parse({br!r}).where") == w, f"B87: '{br[:40]}…' → {w} ({E(f'__t.parse({br!r}).where')})")
    for br, n in [("Hen do in Playa d'en Bossa for Gemma, August.", "Gemma"), ("Stag do in Prague for Will, May, 2 nights.", "Will"), ("Stag do in Leeds for Bill.", "Bill"), ("Budget for Friday is £100. Stag in Leeds.", None)]:
        ok(E(f"__t.parse({br!r}).name") == n, f"B89: '{br[:40]}…' → name {n} ({E(f'__t.parse({br!r}).name')})")
    # B85: before flights are added, no comparison with a budget that includes flights
    tap(page, '[data-go="brief"]'); page.fill('#notes', "Hen do in Ibiza in July, 3 nights, 10 of us, £600 each including flights. Boat party."); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count(): tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(60):
        if E("__t.st.screen") == 'plan' and page.locator('#sec-stay').count(): break
        page.wait_for_timeout(300)
    page.wait_for_timeout(600)
    E("__t.st.d.uk = false; if (!__t.st.autoFit) __t.st.autoFit = {b: __t.planBudget()}; __t.render()"); page.wait_for_timeout(300)  # the test's map stand-in answers every place as in the UK
    print("   dbg", E("[__t.st.d.incl, __t.st.d.hi, __t.st.d.uk, __t.st.d.where, !!__t.st.flights, __t.st.noFl]"))
    fl = re.sub('<[^>]+>', '', E("__t.fitLine()"))
    ok('before flights' in fl and 'fit your' not in fl and 'keep close to' not in fl, f"B85: before flights the line doesn't compare with the £600 budget ({fl[:120]})")
    ok(E("__t.budgetLine()") == 'Flights not added yet', f"B85: the budget line says flights aren't added yet ({E('__t.budgetLine()')})")
    ok(not errs, f"no console errors ({errs[:2]})")
    b.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
