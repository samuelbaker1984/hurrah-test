import re
"""Friends' web page, tidied (Samuel, 9 Dec, 11:25): the official Google Play and App Store badge images (not
green buttons), the deposit title on one line, no second "Pay Sam ..." heading inside the deposit card, no repeated
breakdown under "Your share", and one "Preview only" note."""

from common import new_page, sync_playwright, tap

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.locked = true; __t.st.gPaid = false; __t.go('guest')"); page.wait_for_timeout(400)
    v = page.inner_text('#view')
    imgs = page.evaluate("[...document.querySelectorAll('#view img')].map(i => [i.alt, i.naturalWidth, i.naturalHeight, i.getBoundingClientRect().height, i.src.slice(0, 22)])")
    names = [x[0] for x in imgs]
    ok('Get it on Google Play' in names and 'Download on the App Store' in names, f"The official badges are images: {names}")
    ok(all(x[1] == 378 and x[2] == 112 for x in imgs if x[0] in ('Get it on Google Play', 'Download on the App Store')), "...the files as supplied (378 by 112)")
    heights = page.evaluate("[...document.querySelectorAll('#view img')].map(i => i.offsetHeight)")
    ok(all(h == 44 for h in heights), f"...shown 44px high, above the stores' minimum ({heights})")
    ok(page.locator('#view .btn.lime').count() == 0, "No green store buttons")
    title = page.locator('#view .card p.t', has_text='deposit').first
    lines = page.evaluate("el => Math.round(el.getBoundingClientRect().height / parseFloat(getComputedStyle(el).lineHeight || 20))", title.element_handle())
    ok(lines == 1, f"Deposit title on one line ({title.inner_text()!r}, {lines} lines)")
    ok('Pay Sam from your banking app' not in v and v.count('How it’s worked out') == 1, "No second heading inside the deposit card")
    ok('The plan, per person' not in v and 'See the plan and breakdown' in v, "The breakdown is behind its link, not repeated on the page")
    ok('answers here aren’t saved' not in v, "One preview note (the browser frame's)")
    ok('Sample details: the buttons show what would open' in v and 'see the FAQ' in v, "The sample note says how to test with real links (11 Dec)")
    page.evaluate("__t.st.pass = false; __t.render()"); page.wait_for_timeout(200)
    v = page.inner_text('#view')
    ok(re.search(r'Pay £\d+ with Monzo', v) is not None and 'Other ways to pay: Bank transfer' in v and 'Sample details: the buttons' in v, "Free: Sam's Monzo first (v62 test), bank transfer as another way, with the sample note")
    page.locator('#view [data-act="payWay"][data-arg$="|bank"]').first.click(); page.wait_for_timeout(250)
    v = page.inner_text('#view')
    ok('Bank transfer' in v and 'Sort code' in v and 'Sample details: the buttons' in v, "Bank details: a small heading, Copy, and the sample note")
    page.screenshot(path='/tmp/webpage_9dec.png')
    ok(not errs, f"No page errors: {errs}")
    b.close()

print("\nFAILED:" if fails else "\nALL PASSED", fails if fails else "")
