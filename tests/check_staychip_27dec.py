"""Samuel, 27 Dec 00:41: page 1's "Where you'll stay? Add it" chip did nothing. It now opens a box; the stay typed
is shown on page 1, kept on page 2 (What we heard) and can be removed."""
import sys
from common import *
from playwright.sync_api import sync_playwright
FAILS = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: FAILS.append(m)

def run(p):
    b, page, errs = new_page(p); E = page.evaluate
    page.click('[data-go="brief"]'); page.fill('#notes', "Jane's hen, 10 of us, Dublin in January, 2 nights, £750 each. An escape room and a night out.")
    page.wait_for_timeout(500)
    page.click('#view [data-act="p1more"]'); page.wait_for_timeout(250)  # screens review (27 Dec): the stay row waits behind "Add more"
    chip = page.locator('#picked .p1r', has_text='Where you’ll stay? Add it')
    ok(chip.count() == 1, "the amber stay chip shows when the brief names no stay")
    chip.click(); page.wait_for_timeout(300)
    ok(E("__t.st.sheet") == 'editchip' and page.locator('#chipv').count() == 1, f"tapping it opens a box to type the stay ({E('__t.st.sheet')})")
    page.fill('#chipv', 'a townhouse with a hot tub'); page.locator('[data-act="chipSave"]').click(); page.wait_for_timeout(400)
    v = page.inner_text('#picked')
    ok('Stay\nA townhouse with a hot tub' in v, f"page 1 shows the stay typed ({v[:300]!r})")
    page.locator('#picked .p1r', has_text='A townhouse with a hot tub').click(); page.wait_for_timeout(300)
    ok(page.locator('#chipv').input_value() == 'A townhouse with a hot tub', "tapping it again opens it with the stay filled in")
    page.locator('[data-act="chipRemove"]').click(); page.wait_for_timeout(300)
    ok(page.locator('#picked .p1r', has_text='Where you’ll stay? Add it').count() == 1, "Remove takes it off")
    page.locator('#picked .p1r', has_text='Where you’ll stay? Add it').click(); page.wait_for_timeout(200)
    page.fill('#chipv', 'apartment'); page.locator('[data-act="chipSave"]').click(); page.wait_for_timeout(300)
    page.click("#buildBtn"); page.wait_for_timeout(2500)
    ok(E("__t.st.d.stayWant") == 'Apartment', f"the stay typed is kept on What we heard ({E('__t.st.d.stayWant')!r})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()

with sync_playwright() as p:
    run(p)
print('\nALL PASSED' if not FAILS else f'FAILED: {FAILS}')
sys.exit(1 if FAILS else 0)
