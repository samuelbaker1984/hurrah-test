"""Kitty top-up: each amount says how it was worked out, and anyone different says why."""
from common import new_page, sync_playwright, screen, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(6)")          # stage 7: on the trip
    page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('kitty')")
    page.wait_for_timeout(300)
    tap(page, '[data-sheet="ktop"]', wait=300)
    page.locator('[data-act="kTopT"][data-arg="20"]').click()
    page.wait_for_timeout(300)
    txt = page.inner_text('.sheet')
    print(txt)
    ok('rounded up to the nearest euro' in txt, "Intro says amounts are rounded up")
    ok('so each needs' in txt and 'to reach €20' in txt, "Shared row shows the working")
    ok('wasn’t in on' in txt and 'so has more left' in txt, "The person with more says why")
    page.screenshot(path='/tmp/topup_sheet.png')
    # a lower level, so someone already has enough
    page.locator('[data-act="kTopT"][data-arg="10"]').click()
    page.wait_for_timeout(200)
    t10 = page.inner_text('.sheet')
    ok('Nothing' in t10 and 'already more than €10' in t10, "Nothing-to-pay row says why")
    page.screenshot(path='/tmp/topup_sheet10.png')
    # vary: €40 everyone needs something
    page.locator('[data-act="kTopT"][data-arg="40"]').click()
    page.wait_for_timeout(200)
    ok('Nothing' not in page.inner_text('.sheet'), "At €40 everyone is asked")
    page.locator('[data-act="kTopT"][data-arg="10"]').click()
    page.wait_for_timeout(200)
    tap(page, '[data-act="kTopAsk"]', wait=400)
    card = page.inner_text('#view')
    ok('already had €10 or more, so wasn’t asked' in card, "Kitty card says who wasn't asked and why")
    ok(not errs, f"No page errors: {errs}")
    b.close()

# A friend who is asked sees the working. In the sample the friend isn't in the kitty, so this run
# serves the page with one test-only change that puts them in it.
import re
import common


def serve_in_kitty(route):
    html = open(common.REPO, encoding="utf-8").read()
    html = html.replace("return st.stage === 'after' || !r ? [] : [r.lee, r.matt];", "return [];")
    i = html.rfind("render(); fit();\n}")
    route.fulfill(status=200, content_type="text/html; charset=utf-8", body=html[:i] + common.HOOK + html[i:])


with sync_playwright() as p:
    br = p.chromium.launch(executable_path=common.CHROME, args=["--no-sandbox"])
    ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    ctx.route(re.compile(r".*127\.0\.0\.1:8765/(index\.html)?(\?.*)?$"), serve_in_kitty)
    ctx.route(re.compile(r".*(overpass|docs\.google\.com|nominatim).*"), common.block)
    page = ctx.new_page(); errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(common.BASE); page.evaluate("localStorage.clear()"); page.goto(common.BASE); page.wait_for_timeout(400)
    page.evaluate("__t.ACT.pTimeTo(4)"); page.wait_for_timeout(300)
    page.evaluate("(() => { const m = __t.me(); __t.st.kTop = {T: 20, asks: {[m]: __t.kAsk(m, 20)}, bals: {[m]: __t.kBal(m)}}; __t.st.kTopPaid = {}; })()")
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    ok('You had €' in v and 'Everyone is being topped up to €20' in v and 'rounded up to' in v, "Friend's request shows the working")
    page.screenshot(path='/tmp/topup_friend.png')
    ok(not errs, f"No page errors (friend): {errs}")
    br.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
