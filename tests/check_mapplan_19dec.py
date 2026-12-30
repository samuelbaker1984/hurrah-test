"""Samuel, 19 Dec 10:28: "On my Hamburg plan (guest list not locked), the Plan tab has no 'See the weekend on a map' link."
Before the list is locked the Plan tab is the draft plan, so the map link is there too, above the days; it opens the weekend map
(all days) and Back returns to the plan. The locked Plan tab and the trip Home keep theirs."""
import os, sys, re, json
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
    page.context.route(re.compile(r".*cdnjs.cloudflare.com/ajax/libs/leaflet/.*"), lambda r: r.fulfill(status=404, body=''))
    page.context.route(re.compile(r".*tile.openstreetmap.org/.*"), lambda r: r.fulfill(status=404, body=''))
    build(page, "Stag do for Tom in Krakow, 10 of us, May, 2 nights, £300 each. Go karting and a big night out.")
    v = page.inner_text('#view')
    ok('On a map' in v, "the first plan view has the map link beside Day by day (B326.2)")
    E("__t.st.started = true; __t.st.locked = false; __t.st.screen = 'home'; __t.render()"); page.wait_for_timeout(300)
    page.click('.tabbar [data-tab="itin"]'); page.wait_for_timeout(400)
    ok(E("__t.st.screen") == 'plan' and not E("__t.st.locked"), f"Plan tab before the list is locked is the draft plan ({E('__t.st.screen')})")
    ok(page.locator('#view [data-act="wmOpen"]').count() == 1, "the draft Plan tab has 'See the weekend on a map'")
    top = E("(()=>{const e=document.querySelector('#view [data-act=wmOpen]');return e?e.getBoundingClientRect().top:-1})()")
    ok(0 < top < 745, f"the link shows without scrolling far (top {round(top)} px)")
    page.click('#view [data-act="wmOpen"]'); page.wait_for_timeout(800)
    ok(E("__t.st.screen") == 'wmap' and E("__t.st.wmDay") is None, "it opens the weekend map on every day")
    page.click('#view [data-back]') if page.locator('#view [data-back]').count() else E("__t.ACT.back && __t.ACT.back()")
    page.wait_for_timeout(400)
    ok(E("__t.st.screen") == 'plan', f"Back returns to the plan ({E('__t.st.screen')})")
    E("__t.st.locked = true; __t.st.screen = 'itin'; __t.render()"); page.wait_for_timeout(300)
    ok(page.locator('#view [data-act="wmOpen"]').count() == 1, "the locked Plan tab still has one map link")
    ok(not errs, f"no page errors {errs[:2]}")
b_ok = not FAILS
print('ALL PASS' if b_ok else f'{len(FAILS)} FAIL')
sys.exit(0 if b_ok else 1)
