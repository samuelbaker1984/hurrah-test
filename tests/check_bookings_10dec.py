"""Bookings (Samuel, 10 Dec 09:09–09:15): links, not pretend emails. The stay links to Booking.com with the dates and
group size, activities to Viator, food and drink to nothing made up; every row taps through to its item, which has
Google Maps and "Write to them" (an email the organiser sends); no made-up supplier email or phone number anywhere.
Updated 10 Dec 13:42: a partner's link where a partner takes the booking, email options (Write to them, Copy the message) where none does."""
import re
from urllib.parse import urlparse, parse_qs
from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(3)"); page.wait_for_timeout(450)   # dates agreed, ready to lock
    items = page.evaluate("__t.allItems().map(([k, it]) => [k, it.i, it.n])")
    stay = next((k for k, i, n in items if k == 'stay' or i == 'bed'), None)
    ok(stay is not None, "The plan has somewhere to stay")
    bo = page.evaluate(f"__t.bookOn('{stay}', __t.item('{stay}'))")
    u = urlparse(bo['href']) if bo else None
    q = parse_qs(u.query) if u else {}
    dd = page.evaluate("__t.tripDates()")
    ok(bo and u.netloc == 'www.booking.com' and q.get('checkin') == [dd['out']] and q.get('checkout') == [dd['back']] and q.get('group_adults') == [str(page.evaluate("__t.C().going"))],
       f"Stay: Booking.com with the dates and group size ({bo and bo['href'][:120]})")
    act = next((k for k, i, n in items if i not in ('bed', 'fork', 'moon', 'sun') and k != 'stay' and page.evaluate(f"!!__t.bookOn('{k}', __t.item('{k}'))")), None)
    if act:
        ba = page.evaluate(f"__t.bookOn('{act}', __t.item('{act}'))")
        ok('viator.com' in ba['href'], f"An activity links to Viator ({ba['href'][:90]})")
    food = next((k for k, i, n in items if i == 'fork'), None)
    if food:
        ok(page.evaluate(f"__t.bookOn('{food}', __t.item('{food}'))") is None, "Food: no booking site made up")
    w = page.evaluate(f"__t.writeTo('{stay}', __t.item('{stay}'))")
    ok(w.startswith('mailto:?subject=') and 'body=' in w, "Write to them: an email the organiser writes and sends")

    page.evaluate("__t.go('bookings')"); page.wait_for_timeout(300)
    v = page.inner_text('#view')
    page.locator('#view [data-act="bkRow"]').first.click(); page.wait_for_timeout(250)  # 27 Dec: a row opens; "See it in the plan" opens the item
    rows = page.locator('#view [data-sheet="itItem"]')
    ok(rows.count() > 0, f"Booking rows tap through to the item ({rows.count()})")
    if rows.count():
        rows.first.click(); page.wait_for_timeout(300)
        t = page.inner_text('.sheet')
        h = page.inner_html('.sheet')
        ok('See it on Booking.com' in t and 'Mark as booked' in t and 'Write to them' not in t, "The stay: the Booking.com link and Mark as booked (a partner takes the booking, so no email)")
        page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
        if food:
            page.evaluate(f"__t.sheet('itItem', '{food}')"); page.wait_for_timeout(300)  # 27 Dec: one row open at a time; open its item directly
            t = page.inner_text('.sheet')
            ok('Contact ' in t and 'Mark as booked' in t and 'Book on' not in t and 'See it on Booking.com' not in t, "Food with no partner: one Contact row, and Mark as booked; no partner link")
            page.locator('.sheet [data-act="ctOpen"]').first.click(); page.wait_for_timeout(300)
            t = page.inner_text('.sheet'); h = page.inner_html('.sheet')
            ok(('Write to them' in t and 'mailto:' in h and 'Copy the message' in t) or ('Send it' in t and 'Their phone and website' in t), "Contact: Write to them and Copy the message (Free), or we write for them (Premium, on in the test stages)")
            page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
        maps = 0
        keys = page.evaluate("[...document.querySelectorAll('#view [data-act=\"bkRow\"]')].map(e => e.dataset.arg)")
        for k in keys:
            page.evaluate(f"__t.sheet('itItem', '{k}')"); page.wait_for_timeout(250)
            if 'See it on Google Maps' in page.inner_text('.sheet'):
                maps += 1
            page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150)
        ok(maps > 0, f"Places with an address open in Google Maps ({maps} of {len(keys)})")
    html = page.content()
    ok(not re.search(r'bookings@[a-z0-9]+\.com', html) and '01273 ' not in html, "No made-up supplier email or phone number")
    ok(not errs, f"No page errors ({errs[:2]})")
    b.close()

print("\n" + ("ALL PASS" if not fails else f"{len(fails)} FAILED"))
