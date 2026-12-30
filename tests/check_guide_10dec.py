"""10 Dec (Samuel, 20:35): until live stay prices come in, every stay-type price is a guide price, with how it's worked
out, and a link to that type on Booking.com with the dates and group filled in. Run from the repo root with the server on 8765."""
import sys
from urllib.parse import urlparse, parse_qs
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

def build(page, brief):
    tap(page, '[data-go="brief"]')
    page.fill("#notes", brief)
    tap(page, "#buildBtn", wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count(): tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=1500)
    for _ in range(40):
        if page.evaluate("__t.st.screen") == 'plan' and page.locator('#sec-stay').count(): break
        page.wait_for_timeout(300)

with sync_playwright() as p:
    b, page, errs = new_page(p, 390, 844)
    build(page, "Dan's stag, 8 of us, Tallinn in May, 2 nights, about £400 each. A nice hotel please, and paintball.")
    card = page.inner_text('#sec-stay')
    ok("guide price" in card.lower() and "How it’s worked out" not in card and page.locator('#sec-stay a[data-styreal]').count() == 0 and "Change the type of place" in card, f"the stay card is simple: guide price under the price and Change the type of place only (Samuel 22:01) ({card!r})")
    # the stay's own sheet: Price, then the workings with the real-prices link
    tap(page, '#sec-stay [data-sheet="pedit"]', wait=300)
    t = page.inner_text('.sheet')
    ok("How the guide price is worked out" in t, f"the stay's sheet has the guide price workings ({t[:200]!r})")
    tap(page, '.sheet [data-sheet="stayHow"]', wait=300)
    t = page.inner_text('.sheet')
    ok("How the stay price is worked out" in t and "(guide)" in t and "× 2 nights" in t and "isn’t a live price" in t, f"the workings: rate × nights, and not a live price ({t[:220]!r})")
    ok("not the price each" in t, "it says Booking.com shows the total, not the price each")
    a = page.locator('.sheet a[data-styreal]')
    ok(a.count() == 1 and "See real 4-star hotel prices on Booking.com" in a.inner_text(), "and links to real 4-star prices on Booking.com")
    q = parse_qs(urlparse(a.get_attribute('href')).query)
    ok(q.get('nflt') == ['ht_id=204;class=4'] and 'Tallinn' in q.get('ss', [''])[0] and q.get('group_adults'), f"the link filters 4-star hotels in Tallinn for the group ({q})")
    ok(a.get_attribute('target') == '_blank' and a.get_attribute('data-bkaway') is None, "it opens Booking.com without asking 'did you book it' on return")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    # the type picker
    tap(page, '#sec-stay [data-sheet="stayType"]', wait=300)
    t = page.inner_text('.sheet')
    ok("Guide price each" in t and page.locator('.sheet [role="radio"]').count() == 6, "the picker says once that these are guide prices, over all six types (B326.4)")
    ok(page.locator('.sheet a[data-styreal]').count() == 1, "with one real-prices link, for the type picked")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # versions
    page.evaluate("__t.sheet('versions', 'less')"); page.wait_for_timeout(400)
    t = page.inner_text('.sheet')
    ok("Cheaper place to stay · guide prices".lower() in t.lower(), "cheaper places to stay are guide prices too")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # dates on the link once agreed
    page.evaluate("__t.st.date = __t.pollList()[0]; __t.render()"); page.wait_for_timeout(200)
    dd = page.evaluate("__t.tripDates()")
    if dd:
        q = parse_qs(urlparse(page.evaluate("__t.styUrl('h3')")).query)
        ok(q.get('checkin') == [dd['out']] and q.get('checkout') == [dd['back']], f"with dates agreed, the link carries them ({q.get('checkin')}, {q.get('checkout')})")
    else:
        print("SKIP dates (no date parsed)")
    page.evaluate("__t.st.date = null; __t.render()")
    # booked: no guide label
    tap(page, '#sec-stay [data-sheet="pedit"]', wait=300)
    tap(page, '.sheet [data-act="bkMark"]', wait=300)
    tap(page, '.sheet [data-act="bkSave"]', wait=500)
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    card = page.inner_text('#sec-stay')
    ok("guide price" not in card.lower(), f"once booked, no guide price ({card!r})")
    ok(not errs, f"no page errors {errs[:2]}")
    b.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
