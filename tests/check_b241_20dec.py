"""B241 (Samuel, 20 Dec, Budapest stag on version 26): a bar crawl, a strip club and our club step all after Saturday's dinner, with
"Strip club (23:00) and Then a club (23:45) are at about the same time", while Friday night had no night out. Now two or more night
must-dos on the main night are spread: a bar-type one goes on another evening (not the leaving day), and night things on the same
night never raise the same-time warning."""
import sys
sys.path.insert(0, 'tests')
from common import new_page, sync_playwright

fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)

def build(page, t):
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E(f"(() => {{ const t = {t!r}; __t.st.notes = t; __t.st.fromIdea = false; __t.st.d = __t.parse(t); __t.st.d.n = 10; __t.st.flights = 150; __t.ACT.buildPlan(); }})()")
    for _ in range(160):
        if E("__t.st.screen") == 'plan': break
        page.wait_for_timeout(250)
    page.wait_for_timeout(2500)
    return E("__t.DAYS().map((d, di) => __t.dayItems(di).map(([k, it]) => ({k, n: it.n, mm: it.mm || '', t: __t.itTime(k, it), must: !!it.must, club: !!it.clubStep})))")

def names(day): return ' | '.join(f"{x['n']}@{x['t']}" for x in day)

with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    D = build(page, "Stag do in Budapest, in February, 2 nights. We want a proper party weekend: a bar crawl and széchenyi thermal baths, plus a good dinner and a night out, and a strip club.")
    fri, sat = D[0], D[1]
    ok(any('crawl' in (x['n'] + x['mm']).lower() and x['must'] for x in fri), f"Friday has the bar crawl: {names(fri)}")
    ok(any('strip' in (x['n'] + x['mm']).lower() and x['must'] for x in sat), f"Saturday has the strip club: {names(sat)}")
    ok(any(x['club'] for x in sat) and not any(x['club'] for x in fri), "the club step stays on the main night only")
    ok(not any('crawl' in (x['n'] + x['mm']).lower() for x in sat), "the bar crawl isn't on Saturday too")
    tmin = lambda s: (int(s[:2]) + (24 if int(s[:2]) < 6 else 0)) * 60 + int(s[3:5]) if s else -1
    cr = [x for x in fri if 'crawl' in (x['n'] + x['mm']).lower()][0]; dn = [x for x in fri if x['k'] == 'tapas'][0]
    ok(tmin(cr['t']) > tmin(dn['t']), f"Friday's bar crawl ({cr['t']}) is after the first-night dinner ({dn['t']})")
    sc = [x for x in sat if 'strip' in (x['n'] + x['mm']).lower()][0]; cl = [x for x in sat if x['club']][0]; sd = [x for x in sat if x['k'] == 'dinner'][0]
    ok(tmin(sd['t']) < tmin(sc['t']) < tmin(cl['t']), f"Saturday: dinner {sd['t']}, strip club {sc['t']}, club {cl['t']}")
    ok(E("__t.DIDX().every(d => !__t.clashesOn(d).length)"), "no same-time warning on any day")
    ok('at about the same time' not in page.inner_text('body'), "the plan shows no 'at about the same time' line")
    musts = E("JSON.stringify(__t.allItems().filter(([k, x]) => x && x.must).map(([k, x]) => x.mm || x.n))")
    ok(all(w in musts.lower() for w in ['crawl', 'strip', 'thermal', 'dinner']), f"every must-do is still in the plan: {musts}")

    # 1 night: nowhere else to go, so the night keeps both, in order, with no warning
    D = build(page, "Stag do in Budapest, in February, 1 night. A bar crawl and a strip club.")
    allits = [x for d in D for x in d]
    ok(any('crawl' in (x['n'] + x['mm']).lower() for x in D[0]) and any('strip' in (x['n'] + x['mm']).lower() for x in D[0]), f"1 night: both on the one night: {names(D[0])}")
    ok(E("__t.DIDX().every(d => !__t.clashesOn(d).length)"), "1 night: no same-time warning")

    # one night must-do: nothing moves
    D = build(page, "Stag do in Krakow, in May, 2 nights, 8 of us. Go-karting and a big night out.")
    ok(not any(x['must'] and x['k'].startswith('a0') and x['n'] and 'night' in x['n'].lower() for x in D[0]), f"one night must-do stays on the main night: {names(D[0])} // {names(D[1])}")

    # 3 nights: the crawl goes on the first night, never the leaving day
    D = build(page, "Stag do in Prague, in June, 3 nights. A pub crawl, a strip club and paintball.")
    last = D[-1]
    ok(not any('crawl' in (x['n'] + x['mm']).lower() or 'strip' in (x['n'] + x['mm']).lower() for x in last), f"nothing on the leaving day: {names(last)}")
    nd = [i for i, d in enumerate(D) if any(x['k'] == 'night' for x in d)][0]
    ok(any('crawl' in (x['n'] + x['mm']).lower() for i, d in enumerate(D) if i != nd for x in d), f"the crawl is on another night: {[names(d) for d in D]}")
    ok(not errs, f"no page errors: {errs[:2]}")
    b.close()
print('ALL PASS' if not fails else f'{len(fails)} FAILED')
sys.exit(1 if fails else 0)
