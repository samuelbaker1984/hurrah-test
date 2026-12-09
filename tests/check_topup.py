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
    v = page.inner_text('#view')
    ok(re.search(r'Spent from the kitty\s+\d+ spends · €\d+', v) is not None and 'Taxis to the old town' not in v, "Spends are folded away by default")
    ok(-1 < v.find('Who’s in') < v.find('says they’ve put in €') < v.find('Spent from the kitty'), "Who's in (with the person to confirm) comes before the spends")
    tap(page, '[data-act="kSpToggle"]', wait=300)
    ok('Taxis to the old town' in page.inner_text('#view'), "Tapping opens the spends")
    tap(page, '[data-act="kSpToggle"]', wait=300)
    ok('Taxis to the old town' not in page.inner_text('#view'), "Tapping again folds them")
    page.evaluate("__t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    td = page.inner_text('#view')
    ok(re.search(r'Confirm \w+’s kitty money', td) is not None and 'The kitty is running low' in td, "Home to-dos: someone's kitty money to confirm, and a low kitty")
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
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
    # the prototype has two friends mark theirs as paid, 4 s and 9 s after asking
    page.wait_for_timeout(4400)
    card = page.inner_text('#view')
    toast = page.inner_text('.toast') if page.locator('.toast').count() else ''
    print('   toast:', toast)
    ok(' as paid. Check it’s arrived, then confirm.' in toast, "A friend marks theirs as paid, with a message to the keeper")
    ok(page.evaluate("k => !!(__t.st.kTopSaid || {})[k]", someone), "It's the first friend asked")
    ok('1 to confirm' in card and 'Says they’ve paid. Check, then confirm' in card, "Says they've paid: waiting for the keeper")
    ok(page.evaluate("k => __t.kPaid(k)", someone) == before, "Not counted in the kitty until confirmed")
    page.screenshot(path='/tmp/topup_said.png')
    page.evaluate("__t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    td = page.inner_text('#view')
    ok(f"Confirm {page.evaluate('k => __t.PN(k)', someone)}’s top-up" in td, "Home to-dos: confirm the friend's top-up")
    ok('Add your top-up to the kitty' in td and 'running low' not in td, "Home to-dos: add your own top-up; no 'running low' while a top-up is open")
    page.locator(f'#view [data-act="kTopOk"][data-arg="{someone}"]').click(); page.wait_for_timeout(300)
    ok('in the kitty' in (page.inner_text('.toast') if page.locator('.toast').count() else '') and f'data-arg="{someone}"' not in page.inner_html('#view'), "Confirming from Home works and the to-do goes")
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    card = page.inner_text('#view')
    ok('Paid and confirmed' in card and re.search(r'1 of \d+ paid', card) is not None, "Confirmed: shows as paid")
    ok(page.evaluate("k => __t.kPaid(k)", someone) > before, "Counted in the kitty once confirmed")
    page.wait_for_timeout(5200)
    card = page.inner_text('#view')
    ok('1 to confirm' in card and card.count('Paid and confirmed') == 1, "A second friend marks theirs as paid; the first stays confirmed")
    page.locator('#view [data-act="kTopOk"]', has_text='Confirm').first.click(); page.wait_for_timeout(300)
    ok(page.inner_text('#view').count('Paid and confirmed') == 2, "Confirm on the card works too")
    page.locator('#view [data-act="kTopOk"]', has_text='added it').click()
    page.wait_for_timeout(300)
    card = page.inner_text('#view')
    ok(card.count('Paid and confirmed') == 3 and 'Not added yet' not in card, "The keeper adds their own")
    page.wait_for_timeout(5000)
    ok(page.evaluate("Object.keys(__t.st.kTopSaid || {}).length + Object.keys(__t.st.kTopPaid || {}).length") == 3, "Only two friends are simulated")
    page.screenshot(path='/tmp/topup_card.png')
    page.evaluate("__t.st.okOllie = false; __t.st.kitty.keeper = 'RK'; __t.st.screen = 'todo'; __t.render()"); page.wait_for_timeout(200)
    td = page.inner_text('#view')
    ok('kitty' not in td.lower() and 'top-up' not in td, "Someone else holds the kitty: no kitty to-dos for the organiser")
    page.evaluate("__t.st.kitty.keeper = 'SB'; __t.render()"); page.wait_for_timeout(200)
    ok(re.search(r'Confirm \w+’s kitty money', page.inner_text('#view')) is not None, "The organiser holds it again: the to-dos come back")
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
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
    ok(re.search(r'\d+ spends · €\d+', v) is not None and 'Taxis to the old town' not in v, "Friend: spends folded away by default")
    page.evaluate("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    ok('Top up the kitty: €' in page.inner_text('#view'), "Friend's Home asks them to top up")
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    m = page.evaluate("__t.me()")
    paid0 = page.evaluate("k => __t.kPaid(k)", m)
    # Premium (on by default in the prototype): pay from your banking app first, no "I've paid" (9 Dec)
    v = page.inner_text('#view')
    ok(re.search(r'Pay £[\d.]+ from your banking app', v) is not None and 'Pay Sam below, or in cash' in v and page.locator('[data-act="pKTop"]').count() == 0, "Friend (Premium): top-up from your banking app, no 'I've paid'")
    page.locator('#view [data-act="pbbOpen"]').click(); page.wait_for_timeout(300)
    page.locator('.sheet [data-act="pbbBank"][data-arg="Monzo"]').click(); page.wait_for_timeout(2000)
    ok('ticked off for you' in page.inner_text('.sheet') and page.evaluate("k => (__t.st.kTopPaid || {})[k] > 0", m), "Friend (Premium): paid from the banking app and ticked off")
    ok(page.evaluate("k => __t.kPaid(k)", m) > paid0, "Paid from the banking app: counts straight away")
    # Free: bank transfer, then "I've paid", which waits for the keeper
    page.evaluate("() => { __t.st.pass = false; __t.st.kTopPaid = {}; __t.st.byBank = {}; __t.st.sheet = null; __t.render(); }"); page.wait_for_timeout(300)
    ok('Sort code' in page.inner_text('#view'), "Friend (Free): Sam's bank details for the top-up")
    page.locator('[data-act="pKTop"]').click(); page.wait_for_timeout(300)
    v2 = page.inner_text('#view')
    ok('Waiting for Sam to confirm' in v2 and page.locator('[data-act="pKTop"]').count() == 0, "Friend's 'I've paid' waits for the keeper")
    ok(page.evaluate("k => __t.kPaid(k)", m) == paid0, "Friend's payment isn't counted until confirmed")
    page.evaluate("__t.st.screen = 'phome'; __t.render()"); page.wait_for_timeout(200)
    ok('Top-up sent' in page.inner_text('#view'), "Friend's Home shows it's waiting for Sam")
    page.evaluate("__t.tabTo('kitty')"); page.wait_for_timeout(300)
    page.locator('[data-sheet="ktopWhy"]').first.click(); page.wait_for_timeout(300)
    w = page.inner_text('.sheet')
    print('   friend sheet:', w.replace('\n', ' ')[:400])
    ok('How your top-up was worked out' in w and ('You pay' in w), "Friend's sheet is written to them")
    page.screenshot(path='/tmp/topup_friend.png')
    ok(not errs, f"No page errors (friend): {errs}")
    br.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
