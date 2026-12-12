"""Samuel, 12 Dec 23:09: after food, drinks or other no-fixed-price items happen, the organiser is asked for the real cost,
which replaces the estimate for everyone."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(7)"); page.wait_for_timeout(500)
    E("__t.st.added[0] = (__t.st.added[0] || []).concat([{n:'Drinks: Bar Test', s:'about 10 min by taxi', i:'sun', p:30}]); __t.render()")
    t = E("__t.todos().filter(x => /^What did .* cost\\?$/.test(x[1])).map(x => [x[1], x[3]])")
    print("   ", t[:4])
    ok(len(t) >= 1, "after the trip: 'What did … cost?' to-dos for estimated food and drink")
    k = t[0][1].split(':')[2] if t else None
    if k:
        before = E(f"__t.item('{k}').p")
        E(f"__t.st.sheet = 'realCost'; __t.st.arg = '{k}'; __t.render()"); page.wait_for_timeout(200)
        page.fill('#rcAmt', '120'); page.click('[data-act="realSave"]'); page.wait_for_timeout(200)
        it = E(f"(() => {{ const it = __t.item('{k}'); return {{p: it.p, real: it.realE, tag: __t.priceTag(it)}}; }})()")
        g = E("Math.max(1, __t.C().going)")
        print("   ", before, it, g)
        ok(it['real'] == 120 and abs(it['p'] - 120 / g) < 0.01, "the real total replaces the estimate, shared between those going")
        ok('real cost' in it['tag'], "the plan says it's the real cost")
        ok(not any(x[1].endswith(k) for x in E("__t.todos().map(x => [x[1], x[3]])")), "the to-do goes once it's added")
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(300)
    ok(not E("__t.todos().some(x => /^What did .* cost\\?$/.test(x[1]))"), "no real-cost to-dos before the trip")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
