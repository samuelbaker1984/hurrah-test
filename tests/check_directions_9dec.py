"""8–9 Dec, from Samuel's friend: Directions on itinerary items (Google Maps on Android; Apple Maps or Google Maps
on iPhone; to the booked address when there is one) and a Local phrases card for trips abroad.
Run from the repo root with the local server on 8765: python3 tests/check_directions_9dec.py"""
import re
import sys
from urllib.parse import unquote

from common import new_page, sync_playwright, tap

fails = []


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(4)")
    page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('itin')")
    page.wait_for_timeout(300)
    keys = page.evaluate("__t.allItems().filter(([k, it]) => k !== 'stay' && it.i !== 'bed' && !it.kitty).map(([k, it, di]) => [k, it.n, di])")
    k, name, di = keys[0]
    page.evaluate(f"__t.st.os = 'android'; __t.st.itDay = {di}; __t.render()")
    tap(page, f'[data-sheet="itItem"][data-arg="{k}"]', wait=300)
    # B23 rule 3 (14 Dec): every plan item says where it is, with directions to its address or its named place
    ok(page.locator('.sheet a[href*="maps/dir/"]').count() > 0, f"a named place in the plan has directions ({name})")
    # a booked address gives directions
    tap(page, '[data-act="bkOpen"]', wait=300)
    page.fill("#bkAddr", "Carrer de Mallorca 401")
    tap(page, '[data-act="bkSave"]', wait=300)
    href = unquote(page.locator('.sheet a[href*="google.com/maps/dir/"]').first.get_attribute("href"))
    ok(page.locator('.sheet a[href*="google.com/maps/dir/"]').count() == 1 and page.locator('.sheet a[href*="maps.apple.com"]').count() == 0, "Android: one Directions link, to Google Maps")
    ok("Carrer de Mallorca 401" in href and "destination_place_id" not in href, "with a booked address, directions go to that address")
    page.evaluate("__t.st.sheet = null; __t.st.os = 'iphone'; __t.render()")
    tap(page, f'[data-sheet="itItem"][data-arg="{k}"]', wait=300)
    ok(page.locator('.sheet a[href*="maps.apple.com/?daddr="]').count() == 1 and page.locator('.sheet a[href*="google.com/maps/dir/"]').count() == 1, "iPhone: Apple Maps or Google Maps")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # phrases (the sample do is in Majorca: Spanish), from the trip on (v62 test, 9 Dec)
    ok("Local phrases" not in page.inner_text("#view"), "no Local phrases before the trip")
    page.evaluate("__t.ACT.timeTo(6)"); page.wait_for_timeout(400)
    page.evaluate("__t.tabTo('itin')"); page.wait_for_timeout(300)
    v = page.inner_text("#view")
    ok("Local phrases · Spanish" in v, "the itinerary has Local phrases for a trip abroad, on the trip")
    tap(page, '[data-act="phOpen"]', wait=300)
    t = page.inner_text(".sheet")
    ok("La cuenta, por favor" in t and "The bill, please" in t, "phrases show in English and Spanish")
    ok(page.locator('.sheet a[href*="translate.google.com/?sl=en&tl=es"]').count() == 1, "and a Google Translate button set to Spanish")
    tap(page, '[data-act="phBig"][data-arg="5"]', wait=300)
    ok("Show this to the staff" in page.inner_text(".sheet"), "tapping one shows it big")
    page.evaluate("__t.st.sheet = null; __t.render()")
    tap(page, '[data-act="phOpen"]', wait=300)
    ok("La cuenta, por favor" in page.inner_text(".sheet") and "Show this to the staff" not in page.inner_text(".sheet"), "opening the card again shows the list, not the last phrase")
    page.evaluate("__t.st.sheet = null; __t.st.phBig = null; __t.st.d.where = 'London'; __t.st.d.uk = true; __t.render()")
    page.wait_for_timeout(200)
    ok("Local phrases" not in page.inner_text("#view"), "no phrases for a UK trip")
    t = page.inner_text("body")
    ok(not re.search(r"\bundefined\b|\bNaN\b|\[object", t), "no broken text")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
