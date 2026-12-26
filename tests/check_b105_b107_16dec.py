"""B105–B107 (Samuel, Wed 16 Dec 06:43–06:45, Ibiza Town plan; "All three now"):
B105 the partner fill searches more than "hen party"/"stag do" (the AI's idea phrases, the vibe) and leaves out things that
     aren't group activities (photo shoots, drivers, transfers), best-reviewed first, so a plan with room gets a Viator activity;
B106 free and known-for extras go on full days first; the arrival day only when no full day has room;
B107 once the guest list is locked, a to-do asks for the arrival and departure times; the first and last day are checked
     against them (clashes to move or remove) and spare time gets suggestions (partner first, then known-for and free).
Reuses the Belfast set-up of check_aff_mustdo_12dec."""
import os, re, json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_aff_mustdo_12dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'check_aff_mustdo_12dec.py', 'exec'))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

QS = []
def viator(route):  # noqa: F811
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    q = (json.loads(route.request.post_data or '{}').get('q') or '').lower(); QS.append(q)
    if 'tank' in q: prods = [VT('T1', 'Tank Driving Experience near Belfast', 135.0, 4.8, 120)]
    elif q in ('hen party', 'stag do'): prods = [VT('X1', 'Professional Photo Shoot in Belfast', 90.0, 4.9, 40), VT('X2', 'Private Driver and Van Service Belfast', 200.0, 5.0, 10)]
    else: prods = [VT('B1', 'Belfast Pub Crawl with Shots', 25.0, 4.7, 900), VT('B2', 'Belfast Black Taxi Tour', 35.0, 4.5, 300), VT('B3', 'Low-rated Boat Trip', 20.0, 3.2, 50)]
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Belfast', 'url': ''}, 'total': len(prods), 'products': prods, 'tried': []}))

with sync_playwright() as p:
    browser, page, errs = build(p)
    wait_partners(page)
    E = page.evaluate
    # B105
    for _ in range(40):
        if E("Object.values(__t.ALTC).some(c => !c.busy)"): break
        page.wait_for_timeout(250)
    L = E("(Object.values(__t.ALTC).find(c => !c.busy) || {list: []}).list.map(x => x.title)")
    ok(len(set(QS) - {'tank driving', 'tank driving experience'}) >= 2, f"the partner search uses more than one phrase ({sorted(set(QS))[:6]})")
    ok(not any(re.search(r'photo|driver', t, re.I) for t in L), f"no photo shoots or drivers ({L})")
    ok(L[:1] == ['Belfast Pub Crawl with Shots'] and 'Low-rated Boat Trip' not in L, f"best-reviewed group activity first, under 4 stars left out ({L})")
    added = E("__t.st.partnerAdded || []")
    sh0 = E("Math.round(__t.share())"); bud = E("__t.planBudget()")
    ok((len(added) >= 1 or (bud and sh0 > bud * 1.1)) and not any(re.search(r'photo|driver', t, re.I) for t in added), f"a plan with room gets a Viator group activity, unless it's more than 10% over budget (B118, B124) ({added}, £{sh0} of £{bud})")
    # B124 (16 Dec): this Belfast plan is more than 10% over its £250 budget, so the newest partner pick comes out first
    dr = E("__t.st.partnerDropped || []"); inplan = E("__t.allItems().filter(([k, it]) => it.partner).flatMap(([k, it]) => [it.n, it.aff && it.aff.title].filter(Boolean))")  # a pub crawl can be the night out's pick (nightEv)
    ok(all(t in inplan or t in dr for t in added), f"each pick is in the plan, or taken out first because the plan is over 10% above budget ({inplan}, {dr})")
    # B106
    loc = E("__t.DAYS().flatMap((d, di) => (__t.st.added[di] || []).filter(x => /Free|Known for/.test([].concat(x.s || []).join(' '))).map(x => ({di, n: x.n, h: x.h || x.dur || null})))")
    # B114 (16 Dec): the arrival day may take a free or known-for extra of 2 hours or less (e.g. the Ulster Museum, 1.5 hours, added by the 17 Dec research)
    hrs = {x['n']: E(f"(() => {{ const e = Object.values(__t.st.added || {{}}).flat().find(y => y.n === {x['n']!r}); return e ? (e.h || e.hrs || __t.actDur && __t.actDur(e) || null) : null; }})()") for x in loc if x['di'] == 0}
    ok(all(x['di'] != 0 or (hrs.get(x['n']) or 9) <= 2 for x in loc) or E("__t.DAYS().length") < 2, f"no free or known-for extra on the arrival day unless it's 2 hours or less ({loc}, {hrs})")
    # B107
    E("__t.st.locked = true; __t.st.timesSeen = false; __t.st.times = null; __t.render()")
    td = E("__t.todos().map(x => x[1])")
    ok('Add your arrival and departure times' in td, f"a to-do asks for the times once the guest list is locked ({td[:4]})")
    E("__t.st.sheet = 'times'; __t.render()"); page.wait_for_timeout(300)
    sh = page.inner_text('.sheet')
    ok('Arrival and departure times' in sh and page.locator('#tArr').count() and page.locator('#tDep').count(), "the times sheet opens with both times")
    page.fill('#tArr', '17:00'); page.dispatch_event('#tArr', 'change'); page.fill('#tDep', '11:00'); page.dispatch_event('#tDep', 'change')  # 26 Dec (test sheet 16): time boxes are wheels now
    tap(page, '[data-act="timesSave"]', wait=500)
    sh = page.inner_text('.sheet')
    ok('Your first and last day' in sh and 'Ready from' in sh, f"saving opens the first and last day check ({sh[:80]!r})")
    cl = E("__t.edgeClash().map(c => [c.day, c.it.n, c.t])")
    ok(len(cl) >= 1 and 'clashes with your times' in sh.lower(), f"things before arrival or after departure are flagged ({cl})")
    ok(page.locator('.sheet [data-act="moveDay"], .sheet [data-act="removeItem"]').count() >= 1, "each clash can be moved or removed")
    ok(E("__t.arrH()") == 17.5 and E("__t.leaveH()") == 10.0, f"travelling another way: ready 30 minutes after arriving, leave 1 hour before ({E('__t.arrH()')}, {E('__t.leaveH()')})")
    E("__t.st.times = {arr: '08:00', dep: '21:00', fly: true}; __t.st.sheet = 'edge'; __t.render()"); page.wait_for_timeout(300)
    ok(E("__t.arrH()") == 9.5 and E("__t.leaveH()") == 18.5, "flying: 1.5 hours after landing, 2.5 hours before take-off (B13.1)")
    rm = E("__t.edgeRoom().map(r => [r.d, r.kind, r.n])")
    sh = page.inner_text('.sheet')
    ok(len(rm) >= 1 and 'time to add something' in sh.lower(), f"spare time on the first or last day gets suggestions ({rm})")
    last = E("__t.DAYS().length - 1")
    ok(not any(r[0] == last and re.search(r'crawl|pub|bar|tasting|cocktail', r[2], re.I) for r in rm), "nothing alcoholic suggested for the last day")
    n0 = E("(__t.st.added[" + str(rm[0][0] if rm else 0) + "] || []).length")
    if rm:
        tap(page, '[data-act="edgeAdd"][data-arg="0"]', wait=400)
        ok(E("(__t.st.added[" + str(rm[0][0]) + "] || []).length") == n0 + 1, "Add puts it in the plan on that day")
    tap(page, '[data-act="edgeDone"]', wait=300)
    ok('Check your first and last day' not in E("__t.todos().map(x => x[1])") and 'Add your arrival and departure times' not in E("__t.todos().map(x => x[1])"), "the to-do goes once they've looked")
    ok(not errs, f"no page errors ({errs[:2]})")
    browser.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
