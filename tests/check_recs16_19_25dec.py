"""End to end test v177, recommendations 16 to 19 (25 Dec):
16 B117 kept (dinner on nights 1 and 2 only); later evenings are a free evening from 19:00, filled with a partner's evening event, the best within budget or else the cheapest (Samuel, 25 Dec 12:28), then a free evening thing from our list (Samuel, 12:42), and "Free evening" only when neither has one;
17 "Prague Castle" and "Edinburgh Castle" stay must-dos in the organiser's words; a casino night is an evening, with your own stake;
   "go to a whisky tasting" is "Whisky tasting";
18 a stadium tour is never treated as a match (no "What day and time is the match?");
21 accented names aren't cut ("Cefalù", "Cefalù, Sicily");
20 a partner product replaces a must-do only when it is the thing itself;
19 named places keep the organiser's words on page 2 ("Old Trafford stadium tour", "Staropramen brewery tour")."""
import sys
from common import *
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
from playwright.sync_api import sync_playwright

def build(page, brief):
    page.click('[data-go="brief"]'); page.fill('#notes', brief); page.wait_for_timeout(300)
    tap(page, '#buildBtn', wait=900)

def to_plan(page):
    for _ in range(4):
        sel = page.locator('[data-act="mustSel"]')
        if not sel.count(): break
        sel.first.click(); page.wait_for_timeout(200)
    if page.locator('[data-act="honPick"]').count(): page.locator('[data-act="honPick"]').first.click(); page.wait_for_timeout(200)
    page.click('[data-act="toPlan"]'); page.wait_for_timeout(500)
    if screen(page) == 'flights': page.locator('[data-act="flLater"], [data-act="flBuild"]').first.click(); page.wait_for_timeout(600)
    for _ in range(80):
        if screen(page) == 'plan': break
        page.wait_for_timeout(500)

DAYJ = "JSON.stringify(__t.DAYS().map((d, i) => [d[0], __t.dayItems(i).map(([k, x]) => [__t.itTime(k, x), x.n, x.i, !!x.must])]))"
import json
with sync_playwright() as p:
    b, page, errs = new_page(p); E = page.evaluate
    P = lambda t: E("t => __t.parse(t).must", t)
    ok(P("Stag in Prague in May. We want to see Prague Castle.") == ['Prague Castle'], "17: 'Prague Castle' is a must-do")
    m = P("Hen do in Edinburgh. We want to visit Edinburgh Castle and go to a whisky tasting.")
    ok(m == ['Edinburgh Castle', 'Whisky tasting'], f"17: 'Edinburgh Castle' and 'Whisky tasting' ({m})")
    ok(P("Stag in Prague. Just Prague please.") == [], "17: the town on its own is still not a must-do")
    m = P("Stag in Manchester, we want to do the Old Trafford stadium tour")
    ok(m == ['Old Trafford stadium tour'], f"19: 'Old Trafford stadium tour' keeps its words ({m})")
    m = P("Stag in Prague, we want to do the Staropramen brewery tour and a beer bike")
    ok('Staropramen brewery tour' in m, f"19: 'Staropramen brewery tour' keeps its words ({m})")
    m = P("Stag in Prague. We want a boozy brunch and a strip club")
    ok('Strip club' in m and not any(x.startswith('A ') for x in m), f"19: ordinary must-dos are unchanged ({m})")
    d = E("JSON.stringify(__t.mustDef('Casino night').opts.map(o => [o.slot, o.desc]))")
    ok('"night"' in d and 'stake' in d, f"17: a casino night is an evening, with your own stake ({d})")
    ok(E("__t.evOf('Old Trafford stadium tour')") is None and E("__t.evOf('the United match')") is not None, "18: a stadium tour isn't a match; 'the United match' still is")
    # 21: accented names
    W = lambda t: E("t => __t.parse(t).where", t)
    ok(W("Stag in Cefalù in June, 3 nights") == 'Cefalù', f"21: 'Cefalù' isn't cut ({W('Stag in Cefalù in June, 3 nights')})")
    ok(W("Hen do in Cefalù, Sicily in June") == 'Cefalù', "21: 'Cefalù, Sicily' is Cefalù")
    ok(W("Tom's stag, Benidorm") == 'Benidorm' and W("Stag in San Antonio in Ibiza") == 'San Antonio', "21: other places read as before")
    # 20: a partner product only takes a must-do's place when it's the thing itself
    G = lambda m, t: E("([m, t]) => __t.ptGrade('quad', {must:true, n:m, mm:m, i:'star', p:60}, t, {from:40})", [m, t])
    ok(G('A West End musical', 'West End Pub and Theatre Walking Tour') == 0, "20: a pub and theatre walking tour isn't a West End musical")
    ok(G('A West End musical', 'Mamma Mia! West End musical tickets') > 0, "20: musical tickets are")
    ok(G('Prague Castle', 'Prague Old Town and Castle Walking Tour') == 0 and G('Prague Castle', 'Prague Castle entry ticket with guide') > 0, "20: Prague Castle is a castle ticket, not a walking tour")
    ok(G('Pub crawl', 'Prague pub crawl with free shots') > 0, "20: a pub crawl must-do can still be a pub crawl")
    b.close()

    b, page, errs2 = new_page(p); E = page.evaluate; errs += errs2
    build(page, "Stag do, 8 of us, Manchester in May, 2 nights, £300 each. We want to do the Old Trafford stadium tour and go karting.")
    v = page.inner_text('#view')
    ok('What day and time is the match' not in v, "18: no match question for a stadium tour")
    ok('Old Trafford stadium tour' in v, "19: page 2 shows 'Old Trafford stadium tour'")
    b.close()

    b, page, errs2 = new_page(p); E = page.evaluate; errs += errs2
    build(page, "Tom's stag, 8 of us, Lisbon in May, 3 nights, £500 each not including flights. Go karting.")
    to_plan(page)
    D = json.loads(E(DAYJ))
    ok(len(D) == 4, f"16: a 3-night trip has 4 days ({[d[0] for d in D]})")
    ok(not any(i == 'fork' and t >= '18:00' for t, n, i, mu in D[2][1]), f"16: B117 kept: no dinner on Sunday ({[(t, n) for t, n, i, mu in D[2][1]]})")
    ok(E("__t.eveDays()") == [2], "16: Sunday is the later night")
    # Samuel, 12:42: with no partner evening event, a free evening thing from our list comes first (Lisbon: the sunset viewpoint)
    ok(any(n == 'Miradouro da Senhora do Monte' and t >= '18:00' for t, n, i, mu in D[2][1]), f"16 (Samuel, 12:42): Sunday evening takes our free sunset viewpoint ({[(t, n) for t, n, i, mu in D[2][1]]})")
    E("__t.st.open = {2: true}; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok(page.locator('[data-freeeve]').count() == 0 and '0 things' not in v, "16: …so no 'Free evening' line, and never '0 things'")
    E("(() => { __t.st.added[2] = (__t.st.added[2] || []).filter(x => !x.eveEv); __t.st.localNo = ['Miradouro da Senhora do Monte']; __t.render(); })()"); page.wait_for_timeout(200)
    ok(page.locator('[data-freeeve]').count() == 1 and 'Free evening' in page.inner_text('#view'), "16: with nothing for the evening, it says 'Free evening', nothing to pay")
    L = [{'title':'Lisbon Fado Show with Dinner','url':'https://x/1','from':45,'rating':4.8,'reviews':300,'minutes':150},{'title':'Kayak tour on the Tagus','url':'https://x/3','from':40,'rating':4.8,'reviews':200,'minutes':120},{'title':'Stand-up comedy night in English','url':'https://x/4','from':18,'rating':4.7,'reviews':150,'minutes':90}]
    E("L => { __t.st.d.hi = 2000; __t.partnerFill(L); __t.render(); }", L)
    D = json.loads(E(DAYJ))
    ok(any(n == 'Lisbon Fado Show with Dinner' and t >= '19:00' for t, n, i, mu in D[2][1]), f"16 (Samuel, 11:33): with budget, the free evening takes an evening partner event ({D[2][1]})")
    ok(not any(n == 'Kayak tour on the Tagus' and t >= '18:00' for d in D for t, n, i, mu in d[1]), "16: a daytime activity never fills the evening")
    ok(page.locator('[data-freeeve]').count() == 0, "16: …and the free evening line goes")
    E("(() => { const d = __t.st.added[2] || []; __t.st.added[2] = d.filter(x => !x.eveEv); __t.st.d.hi = Math.round(__t.share() + __t.kittyPlan()) + 1; })()")
    E("L => { __t.partnerFill(L); __t.render(); }", L)
    D = json.loads(E(DAYJ))
    ok(any(n == 'Stand-up comedy night in English' and t >= '18:00' for t, n, i, mu in D[2][1]) and not any(n == 'Lisbon Fado Show with Dinner' for t, n, i, mu in D[2][1]), f"16 (Samuel, 12:28): with no budget left, the evening still gets an evening event, the cheapest ({D[2][1]})")
    E("(() => { Object.keys(__t.st.added).forEach(d => { __t.st.added[d] = (__t.st.added[d] || []).filter(x => !x.eveEv && !/comedy|fado/i.test(x.n || '')); }); })()")
    E("L => { __t.partnerFill(L.filter(x => !/comedy|fado/i.test(x.title))); __t.render(); }", L)
    ok(page.locator('[data-freeeve]').count() == 1, "16: with no evening event from a partner and nothing free on our list, it stays a free evening")
    E("(() => { __t.st.localNo = []; __t.eveFree(); __t.render(); })()"); page.wait_for_timeout(200)
    D = json.loads(E(DAYJ))
    ok(any(n == 'Miradouro da Senhora do Monte' for t, n, i, mu in D[2][1]) and page.locator('[data-freeeve]').count() == 0, "16 (Samuel, 12:42): our free evening list is tried before 'Free evening'")
    b.close()

    b, page, errs2 = new_page(p); E = page.evaluate; errs += errs2
    build(page, "Tom's stag, 8 of us, Prague in May, 2 nights, £400 each not including flights. We want to see Prague Castle and have a casino night.")
    to_plan(page)
    D = json.loads(E(DAYJ))
    flat = [x for d in D for x in d[1]]
    ok(any(n == 'Prague Castle' and mu for t, n, i, mu in flat), "17: Prague Castle is in the plan")
    cas = [t for t, n, i, mu in flat if n == 'Casino night']
    ok(cas and cas[0] >= '19:00', f"17: the casino night is in the evening ({cas})")
    b.close()
    ok(not errs, f"no page errors {errs[:3]}")
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
