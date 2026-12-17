"""Samuel, 17 Dec 18:55 (Brighton hen: "Flights from London £500, the price you typed", which he never typed; "nothing
should be made up"): a flight price belongs to the trip it was added for and is never carried into a new brief; a UK
place is a UK trip even when the AI writes "Brighton, United Kingdom", so the plan asks how everyone's getting there and
never adds flights unless the organiser picks Fly."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'x', 'exec'))
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    # an earlier trip abroad with a typed £500 flight
    build(page, "Hen do for Jo in Lisbon, 10 of us, May, 2 nights, £600 each. A boat party.")
    E("(() => { __t.st.flStep = false; __t.st.flChosen = {typed: true, p: 500}; __t.ACT.flUse(500); })()"); page.wait_for_timeout(400)
    ok(E("__t.flAdded()") is True and E("Math.round(__t.allIn() - __t.share())") == 500, "Lisbon: the £500 typed for Lisbon counts there")
    # a new brief: Brighton, with the AI's "Brighton, United Kingdom"
    E("""(() => { const t = 'Hen do for Jo in Brighton, 10 of us, May, 2 nights, £600 each. A spa afternoon.'; __t.st.notes = t; __t.st.d = __t.parse(t); __t.st.d.where = 'Brighton, United Kingdom'; __t.st.d.country = 'United Kingdom'; __t.st.d.whereNew = true; __t.ACT.buildPlan(); })()""")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    E("__t.render()"); page.wait_for_timeout(300)
    ok(E("__t.isUK()") is True, "'Brighton, United Kingdom' is a UK trip")
    ok(E("__t.flAdded()") is False and E("__t.st.flights") in (None, 0), f"Brighton: no flight price carried over from Lisbon (flights {E('__t.st.flights')})")
    t = page.inner_text('#view')
    ok('Flights from' not in t and 'with flights' not in t.lower() and '£500' not in t, "Brighton: the plan shows no flights and no £500")
    ok(round(E("__t.allIn()")) == round(E("__t.share()")), "Brighton: each person's cost has nothing added for travel")
    # on a UK trip, a stale price never counts even if one is left in the state
    E("(() => { __t.st.flights = 500; __t.st.flFor = 'brighton'; __t.st.flPicked = false; __t.st.travel = null; })()")
    ok(E("__t.flAdded()") is False, "UK trip: flights count only when the organiser picked Fly")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
