"""B187 (Samuel, 17 Dec 20:32, design B): the reading screen shows the brief with the parts the reader picked up highlighted in
lime one after another, and the must-dos as tags; only words the reader used are highlighted."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)
with sync_playwright() as p:
    b, page, errs = new_page(p)
    E = page.evaluate
    E("__t.ACT.timeTo(1)"); page.wait_for_timeout(200)
    E("(() => { const t = 'Emma\u2019s hen do in Lisbon, 10 of us, June, 3 nights, about £600 each. We\u2019d love a big night out, a sunset boat trip and a cocktail class.'; __t.st.notes = t; __t.st.d = __t.parse(t); __t.st.readT0 = Date.now(); __t.st.readHL = null; __t.go('reading'); })()")
    E("__t.render()")
    t0 = page.inner_text('#view')
    ok('Step 1 of 2' in t0.title() or 'STEP 1 OF 2' in t0.upper(), "kicker: step 1 of 2")
    ok('Your brief' in t0 and 'cocktail class' in t0, "the brief is shown in a card")
    ok(page.locator('mark.rdhl').count() == 0, "nothing highlighted at the very start")
    page.wait_for_timeout(4300); E("__t.render()")
    marks = [m.inner_text() for m in page.locator('mark.rdhl').all()]
    print('  highlighted:', marks)
    for w in ['hen do', 'Lisbon', '10 of us', 'June', '3 nights', '£600 each', 'big night out', 'boat trip', 'cocktail class']:
        ok(any(w.lower() == m.lower() for m in marks), f"'{w}' highlighted")
    ok(not any(m.lower() in ('emma’s', 'sunset', 'love', 'about') for m in marks), "words the reader didn't use aren't highlighted")
    tags = [x.inner_text() for x in page.locator('.rdtag').all()]
    ok(len(tags) == 3, f"three must-dos as tags {tags}")
    t1 = page.inner_text('#view')
    ok('Interpreting your requests' in t1 and 'Next: check what we picked up' in t1, "second step and the next-step line")
    ok(page.locator('#view').evaluate("e => e.scrollHeight <= e.clientHeight + 2"), "fits a 390 x 844 screen without scrolling")
    # a group chat with no typed notes
    E("(() => { __t.st.notes = ''; __t.st.readHL = null; __t.st.readT0 = Date.now() - 9000; __t.render(); })()")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print('ALL PASSED' if not FAILS else f'{len(FAILS)} FAILED')
sys.exit(1 if FAILS else 0)
