"""Tuesday 22 Dec's builds (Samuel's decisions, 21 Dec 06:45):
B190: a brief under 10 characters isn't sent to the AI reader (the server answered 400 to old versions' one-word briefs; it now answers 200 with nothing read).
B191: a countdown once dates are agreed ("40 days to go", "1 day to go", "Today"), never before.
B218: in Las Vegas the budget fill adds a partner activity again (thrill "experiences" in the town were all read as one city tour) - checked in check_b215_b219_18dec.
B232: a full day that holds a match sends a daytime must-do to the arrival afternoon (Newcastle: paintball on Friday, the match on Saturday).
B233: a hostel only when asked for or when nothing else fits: other stays come first.
B235: Settle up says what each payment is for (kitty money left over, money back, bills), not "for bills" for all.
B236: the map script loads with the cross-origin setting, so its errors aren't hidden as "Script error"."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import new_page, sync_playwright

FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)

SRC = open(os.path.join(HERE, '..', 'index.html')).read()
ok(re.search(r"j\.crossOrigin = 'anonymous';[^\n]{0,120}leaflet", SRC) is not None, "B236: the map script is loaded with crossOrigin set")

def build(page, brief):
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {brief!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.whereNew = true; __t.ACT.buildPlan(); }})()")
    for _ in range(120):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(1500)
    return E("__t.DAYS().map((d, di) => __t.dayItems(di).map(([k, it]) => ({k, n: it.n, mm: it.mm || '', must: !!it.must, match: __t.isMatch(it)})))")

with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    reqs = []
    page.on('request', lambda r: reqs.append(r.url) if '/functions/v1/understand' in r.url else None)

    # B190: a one-word brief never reaches the AI reader
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    n0 = len(reqs)
    E("(() => { __t.st.notes = 'Prague'; __t.st.chatD = null; try { __t.aiRead && __t.aiRead(); } catch (e) {} })()"); page.wait_for_timeout(600)
    ok(len(reqs) == n0, f"B190: 'Prague' alone isn't sent to the AI reader ({len(reqs) - n0} requests)")

    # B261: Ghent hen: "a canal boat trip" keeps its words; the fancy dress night out is a must-do, only costumes go on Bring
    for t in ["Hen do for Priya in Ghent, 9 of us, September, 2 nights, £350 each. A chocolate-making workshop, a canal boat trip and a fancy dress night out.",
              "hen do for priya in ghent 9 of us september 2 nights 350 each a chocolate making workshop a canal boat trip and a fancy dress night out"]:
        r = E(f"(() => {{ const d = __t.parse({t!r}); __t.st.d = d; return {{must: d.must, names: d.must.map(m => (__t.mustOpt(m) || {{}}).name || m), bring: d.bring, notes: d.notes}}; }})()")
        ok(any('Canal boat trip' == x for x in r['names']) and not any('Boat trip or cruise' == x for x in r['names']), f"B261: 'Canal boat trip' keeps its name ({r['names']})")
        ok(any(re.search('fancy dress night', x, re.I) for x in r['must']), f"B261: the fancy dress night out is a must-do ({r['must']})")
        ok(not any(re.search('night', x, re.I) for x in (r['bring'] or []) + (r['notes'] or [])), f"B261: no night out on Bring or in the notes ({r['bring']}, {r['notes']})")
        ok(any(re.search('chocolate', x, re.I) for x in r['must']), "B261: the chocolate-making workshop is a must-do")
    ok(E("__t.parse('Stag do in Amsterdam, May, 2 nights. A canal cruise and a bike tour.').must.includes('Canal or river cruise')"), "B261: a plain canal cruise is still 'Canal or river cruise'")

    # B191: the countdown
    E("(() => { __t.st.date = null; })()")
    ok(E("__t.cdText()") == '' and E("__t.countdown()") == 'Dates to be agreed', f"B191: no countdown before dates are agreed ({E('__t.countdown()')!r})")
    E("(() => { __t.st.date = __t.WKALL()[2][0]; })()")
    n = E("__t.daysTo()")
    ok(n is not None and n > 1 and E("__t.cdText()") == f"{n} days to go", f"B191: '{n} days to go' once a weekend is agreed ({E('__t.cdText()')!r})")
    E(f"(() => {{ __t.st.nowD = (__t.st.nowD || 0) + {n - 1}; }})()")
    ok(E("__t.cdText()") == '1 day to go', f"B191: '1 day to go' the day before ({E('__t.cdText()')!r})")
    E("(() => { __t.st.nowD = (__t.st.nowD || 0) + 1; })()")
    ok(E("__t.cdText()") == 'Today', f"B191: 'Today' on the arrival day ({E('__t.cdText()')!r})")
    ok('days to go' not in (E("__t.countdown()") if E("__t.st.stage") == 'trip' else ''), "B191: no countdown on the trip itself")

    # B235: each payment says what it's for
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(400)
    rows = E("__t.PAYS().map(z => ({from: z.from, to: z.to, e: z.e, why: __t.payFor(z), how: (z.how || []).map(h => h[0])}))")
    kit = [r for r in rows if any(h.startswith('Kitty:') for h in r['how'])]
    ok(kit and all('kitty money left over' in r['why'] for r in kit), f"B235: kitty payments say 'kitty money left over' ({[(r['why'], r['how']) for r in kit]})")
    ok(all(r['why'] for r in rows), "B235: every payment says what it's for")
    E("__t.st.settle = {}; __t.go('settle')"); page.wait_for_timeout(400)
    txt = page.inner_text('#view')
    ok('kitty money left over' in txt, "B235: the Settle up screen shows what the payments are for")

    # B232: Newcastle, a match on Saturday sends paintball to the arrival afternoon
    D = build(page, "Stag do for Dan in Newcastle, 14 of us, May, 2 nights, £350 each. Paintball, a Toon match and a curry.")
    print('PLAN', [[x['n'] for x in d] for d in D])
    md = [i for i, d in enumerate(D) for x in d if x['match']]
    pb = [i for i, d in enumerate(D) for x in d if re.search('paintball', x['n'] + ' ' + x['mm'], re.I)]
    ok(md == [1], f"B232: the match stays on Saturday ({md})")
    ok(pb == [0], f"B232: paintball goes on the arrival afternoon ({pb})")
    ok(E("__t.busyDays()") == [], f"B232: no packed day ({E('__t.busyDays()')})")

    # B233: no hostel unless asked
    D = build(page, "Surprise stag for Jonno in Edinburgh, 6 of us, November, 2 nights, £2,400 in total. Whisky tasting, axe throwing and a steak dinner.")
    stay = E("(() => { const s = __t.allItems().find(([k]) => k === 'stay'); return s ? [s[1].n, s[1].sup || '', s[1].sty || ''] : null; })()")
    print('STAY', stay)
    styp = E("(() => { const s = __t.allItems().find(([k]) => k === 'stay'); const e = s && ((__t.st.found || {}).stays || []).find(x => x && (x.n === s[1].sup || x.n === s[1].n)); return e ? __t.styOfE(e) : ''; })()")
    ok(stay and styp != 'hostel' and not re.search(r'hostel|backpack', ' '.join(stay), re.I), f"B233: the stay isn't a hostel when none was asked for ({stay})")
    order = E("(() => { const F = __t.st.found || {}; return (F.stays || []).map(e => __t.styOfE(e)); })()")
    if 'hostel' in order:
        first_h = order.index('hostel')
        ok(all(x == 'hostel' for x in order[first_h:]), f"B233: hostels come last in the stay list ({order})")
    D = build(page, "Stag do for Jonno in Edinburgh, 6 of us, November, 2 nights, £300 each. We want to stay in a hostel. Whisky tasting and axe throwing.")
    stay = E("(() => { const s = __t.allItems().find(([k]) => k === 'stay'); if (!s) return null; const e = ((__t.st.found || {}).stays || []).find(x => x && (x.n === s[1].sup || x.n === s[1].n)); return [s[1].n, e ? __t.styOfE(e) : '']; })()")
    ok(stay and stay[1] == 'hostel', f"B233: a hostel when the brief asks for one ({stay})")

    ok(not errs, f"no console errors ({errs[:3]})")
    b.close()

print(f"\n{len(FAILS)} failed" if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
