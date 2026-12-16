"""B127 (Samuel, 16 Dec 09:37; "Build today"): once dates are agreed, a match with no game found that weekend (or when the organiser
taps "Can't find a match that weekend?") offers replacements: a stadium tour of that club on Viator, other matches listed (Skiddle,
UK), or watching the game in a sports bar. The match stays until they pick one; nothing is swapped automatically; never before dates.
Plans are built offline; Viator and the events functions are faked."""
import os, re, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'check_b108_b114_16dec.py')).read().split('\nwith sync_playwright() as p:')[0]
exec(compile(src, 'check_b108_b114_16dec.py', 'exec'))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
QS = []
def viator(route):
    if route.request.method == 'OPTIONS':
        return route.fulfill(status=200, headers={"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}, body="ok")
    q = (json.loads(route.request.post_data or '{}').get('q') or '').lower(); QS.append(q)
    V = lambda c, t, f, r, m=90: {'code': c, 'title': t, 'from': f, 'rating': r, 'reviews': 300, 'minutes': m, 'url': f'https://www.viator.com/tours/{c}', 'image': None}
    prods = [V('S1', 'Anfield Stadium Tour and Museum', 25, 4.8), V('S2', 'Low rated Stadium Walk', 10, 3.0), V('S3', 'Liverpool Beatles Walking Tour', 15, 4.9)] if 'stadium tour' in q else []
    route.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"},
                  body=json.dumps({'source': 'viator', 'env': 'live', 'dest': {'id': '1', 'name': 'Liverpool', 'url': '', 'country': 'england', 'km': 1}, 'total': len(prods), 'products': prods, 'tried': []}))

with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.context.route(re.compile(r".*functions/v1/viator.*"), viator)
    E = page.evaluate
    D = build(page, "Stag do for Tom in Liverpool, 14 of us, October, 2 nights, £300 each. Watch the Liverpool match, paintball and a boat party")
    k = E("(__t.allItems().find(([k, it]) => /match/i.test(it.n)) || [])[0]")
    ok(bool(k), f"the match is in the plan ({k})")
    E(f"__t.sheet('pedit', '{k}')"); page.wait_for_timeout(400)
    sh = page.inner_text('.sheet')
    ok("can’t find a match" not in sh.lower() and 'no match that weekend?' not in sh.lower(), "before dates are agreed: no replacements offered")
    E("__t.st.sheet = null; __t.st.date = __t.WK()[1]; __t.render()"); page.wait_for_timeout(300)
    E(f"__t.sheet('pedit', '{k}')"); page.wait_for_timeout(1500); E("__t.render()"); page.wait_for_timeout(400)
    sh = page.inner_text('.sheet')
    ok("can’t find a match that weekend?" in sh.lower() or 'no match that weekend?' in sh.lower(), "with dates agreed, the match page offers replacements")
    if page.locator('[data-act="noMatchOpen"]').count():
        page.locator('[data-act="noMatchOpen"]').first.click(); page.wait_for_timeout(1200); E("__t.render()"); page.wait_for_timeout(400)
    sh = page.inner_text('.sheet')
    ok('Anfield Stadium Tour and Museum' in sh and 'Low rated' not in sh and 'Beatles' not in sh, f"a stadium tour of that club on Viator, 4 stars or more, nothing else ({sh[-400:]!r})")
    ok(any('liverpool stadium tour' in q for q in QS), f"searched for the club's stadium tour ({QS})")
    ok('Watch the game in a sports bar' in sh and 'stays in the plan until you pick' in sh, "a sports bar option, and the match stays until they pick")
    ok(E(f"/match/i.test(__t.item('{k}').n)"), "nothing swapped before they pick")
    page.locator('[data-act="matchAlt"][data-arg^="' + k + '|t|0"]').first.click(); page.wait_for_timeout(400)
    it = E(f"(() => {{ const it = __t.item('{k}'); return {{n: it.n, aff: !!it.aff, must: !!it.must, match: __t.isMatch(it)}}; }})()")
    ok(it['n'] == 'Anfield Stadium Tour and Museum' and it['aff'] and it['must'] and not it['match'], f"the tour takes the match's place, booked on Viator ({it})")
    E("__t.keepMusts()")
    ok(not E("__t.allItems().some(([k, it]) => /match/i.test(it.n))"), "the match isn't added back by the must-do check")
    # sports bar
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    D = build(page, "Stag do for Tom in Liverpool, 14 of us, October, 2 nights, £300 each. Watch the Liverpool match, paintball and a boat party")
    k = E("(__t.allItems().find(([k, it]) => /match/i.test(it.n)) || [])[0]")
    E(f"__t.st.date = __t.WK()[1]; __t.ACT.matchAlt('{k}|b')")
    it = E(f"(() => {{ const it = __t.item('{k}'); return {{n: it.n, t: __t.itTime('{k}', it), p: it.p}}; }})()")
    ok(it['n'] == 'Watch the game in a sports bar' and it['t'] == '15:00' and it['p'] == 0, f"the sports bar keeps the match's time, nothing to pay up front ({it})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
