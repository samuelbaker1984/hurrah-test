"""Kitty top-up: the request lists who pays what ("Owed"/"Owes" where it differs);
tapping a person shows how their amount was worked out."""
import re

import common
from common import new_page, sync_playwright, tap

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
    ok('Tap a person to see how their amount was worked out' in txt, "Intro is one plain line")
    ok(re.search(r'Owed €[\d.]+', txt) is not None, "The person who has had less shows 'Owed €…'")
    ok(' has €' not in txt and 'from the kitty than' not in txt, "No long explanations on the main sheet")
    page.screenshot(path='/tmp/topup_sheet.png')
    # tap the person who is owed
    owed_row = page.locator('[data-sheet="ktopWhy"]', has_text='Owed').first
    owed_row.click()
    page.wait_for_timeout(300)
    why = page.inner_text('.sheet')
    print(why)
    ok('top-up was worked out' in why and 'Everyone asked for this round' in why and 'is owed' in why, "Their sheet shows the sum")
    ok('less from the kitty than' in why and 'wasn’t in on' in why and 'comes off this round' in why, "Their sheet says why in plain words")
    ok('Had from the kitty' in why and 'Put in' in why, "Their sheet compares with the others")
    page.screenshot(path='/tmp/topup_why.png')
    tap(page, '.sheet [data-sheet="ktop"]', wait=300)
    ok('Ask for a top-up' in page.inner_text('.sheet'), "Back returns to the request")
    # someone paying the full amount
    page.locator('[data-sheet="ktopWhy"]').first.click()
    page.wait_for_timeout(300)
    ok('the same as most of the group' in page.inner_text('.sheet'), "A typical person's sheet says they pay the full amount")
    tap(page, '.sheet [data-sheet="ktop"]', wait=300)
    # a lower amount, so the person owed pays nothing
    page.locator('[data-act="kTopT"][data-arg="10"]').click()
    page.wait_for_timeout(300)
    ok('Nothing' in page.inner_text('.sheet'), "Someone owed more than the round pays nothing")
    page.locator('[data-sheet="ktopWhy"]', has_text='Nothing').first.click()
    page.wait_for_timeout(300)
    ok('is still owed to' in page.inner_text('.sheet'), "Their sheet says the rest is still owed to them")
    tap(page, '.sheet [data-sheet="ktop"]', wait=300)
    tap(page, '[data-act="kTopAsk"]', wait=400)
    card = page.inner_text('#view')
    # nobody has paid yet: no green "Paid", no Confirm until someone says they've paid
    ok(page.locator('#view [data-act="kTopOk"]', has_text='Paid').count() == 0, "No 'Paid' buttons straight after asking")
    ok(re.search(r'0 of \d+ paid', card) is not None and 'Not paid yet' in card, "Everyone starts as 'Not paid yet'")
    ok(page.locator('#view [data-act="kTopOk"]', has_text='Confirm').count() == 0, "No Confirm until someone says they've paid")
    ok('Not added yet' in card and page.locator('#view [data-act="kTopOk"]', has_text='added it').count() == 1, "The keeper adds their own")
    someone = page.evaluate("Object.keys(__t.st.kTop.asks).find(k => k !== __t.st.kitty.keeper && __t.st.kTop.asks[k] > 0)")
    before = page.evaluate("k => __t.kPaid(k)", someone)
    page.evaluate("k => { __t.st.kTopSaid = {...(__t.st.kTopSaid || {}), [k]: true}; __t.render(); }", someone)
    page.wait_for_timeout(200)
    card = page.inner_text('#view')
    ok('1 to confirm' in card and 'Says they’ve paid. Check, then confirm' in card, "Says they've paid: waiting for the keeper")
    ok(page.evaluate("k => __t.kPaid(k)", someone) == before, "Not counted in the kitty until confirmed")
    page.locator('#view [data-act="kTopOk"]', has_text='Confirm').first.click()
    page.wait_for_timeout(300)
    card = page.inner_text('#view')
    ok('Paid and confirmed' in card and re.search(r'1 of \d+ paid', card) is not None, "Confirmed: shows as paid")
    ok(page.evaluate("k => __t.kPaid(k)", someone) > before, "Counted in the kitty once confirmed")
    page.screenshot(path='/tmp/topup_card.png')
    # a second top-up keeps money already confirmed
    kept = page.evaluate("k => __t.kPaid(k)", someone)
    page.evaluate("__t.st.kTopT = 10; __t.ACT.kTopAsk()")
    page.wait_for_timeout(200)
    ok(abs(page.evaluate("k => __t.kPaid(k)", someone) - kept) < 0.01, "A new top-up keeps earlier confirmed payments")
    card = page.inner_text('#view')
    ok('Asked everyone for €10 this round' in card and 'wasn’t asked' in card and 'is owed more than that' in card, "Kitty card is plain")
    page.locator('#view [data-sheet="ktopWhy"]').first.click()
    page.wait_for_timeout(300)
    ok('top-up was worked out' in page.inner_text('.sheet'), "Tapping a person on the card opens their working")
    ok(not errs, f"No page errors: {errs}")
    b.close()

# A friend who is asked. In the sample the friend isn't in the kitty, so this run serves the page
# with one test-only change that puts them in it.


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
    page.evaluate("__t.st.kTopT = 20; __t.ACT.kTopAsk()"); page.wait_for_timeout(300)
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    print('   friend card:', v[v.find('Top-up:'):v.find('Top-up:') + 260].replace('\n', ' '))
    ok('asked everyone for €20 this round' in v and 'How this was worked out' in v, "Friend's request is plain, with a link to the working")
    m = page.evaluate("__t.me()")
    paid0 = page.evaluate("k => __t.kPaid(k)", m)
    page.locator('[data-act="pKTop"]').click(); page.wait_for_timeout(300)
    v2 = page.inner_text('#view')
    ok('Waiting for Sam to confirm' in v2 and page.locator('[data-act="pKTop"]').count() == 0, "Friend's 'I've paid' waits for the keeper")
    ok(page.evaluate("k => __t.kPaid(k)", m) == paid0, "Friend's payment isn't counted until confirmed")
    page.locator('[data-sheet="ktopWhy"]').first.click(); page.wait_for_timeout(300)
    w = page.inner_text('.sheet')
    print('   friend sheet:', w.replace('\n', ' ')[:400])
    ok('How your top-up was worked out' in w and ('You pay' in w), "Friend's sheet is written to them")
    page.screenshot(path='/tmp/topup_friend.png')
    ok(not errs, f"No page errors (friend): {errs}")
    br.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
