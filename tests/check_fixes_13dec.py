"""Samuel, 13 Dec part A: back from page 2 skips Reading your brief; Yes that's right keeps the page; supplier sending hidden
in the app until live; stay guide range on card and page, guide-price link at the bottom; Booking.com example weekend and
rooms; GetYourGuide in English and pounds."""
import sys
from common import new_page, sync_playwright
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.st.screen = 'brief'; __t.st.stack = []; __t.go('reading'); __t.go('playback'); __t.back()"); page.wait_for_timeout(200)
    ok(E("__t.st.screen") == 'brief', f"1: back from page 2 goes to the brief ({E('__t.st.screen')})")
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(400)
    E("__t.st.d.where = 'Prague'; __t.st.d.month = 'June'; __t.st.d.n = 13; __t.st.date = null; __t.render()")
    E("__t.st.screen = 'plan'; __t.st.open = {0:true,1:true,2:true}; __t.render()"); page.wait_for_timeout(300)
    v = page.inner_text("#view")
    import re; ok(bool(re.search(r"£\d+–£\d+ each", v)), "5: the stay card shows the guide range")
    E("__t.st.sheet = 'pedit'; __t.st.arg = 'stay'; __t.render()"); page.wait_for_timeout(300)
    sh = page.locator(".sheet").last.inner_text()
    ok("each (guide)" in sh.split('\n')[0] + sh[:300], "5: the stay's page shows the range")
    ok(sh.strip().endswith("How the guide price is worked out"), "4: the guide price link is last")
    E("__t.st.sheet = null; __t.render()")
    bo = E("__t.bookOn('stay', __t.item('stay'))")
    print("   ", bo['href'][:200], '|', bo.get('note'))
    ok('checkin=' in bo['href'] and 'group_adults=13' in bo['href'] and 'no_rooms=7' in bo['href'], "6: example weekend dates, 13 people, 7 rooms")
    wk = E("__t.exWeekend()"); ok(E(f"new Date('{wk['out']}T12:00:00').getDay()") == 5 and wk['out'][5:7] == '06', f"6: a Friday in June ({wk})")
    ok('example' in (bo.get('note') or '').lower() or 'example' in bo.get('sub', '').lower(), "6: says it's an example weekend")
    g = E("__t.gygUrl('x', {n:'Escape room'}, 'nomatch')")
    ok('getyourguide.co.uk' in g and 'currency=GBP' in g, "7: GetYourGuide in English and pounds")
    ok(E("typeof cloud === 'undefined'") and E("__t.st.pass = true, __t.premMail()"), "3: the prototype still shows sending")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\nALL PASSED" if not fails else f"\n{len(fails)} FAILED"); sys.exit(1 if fails else 0)
