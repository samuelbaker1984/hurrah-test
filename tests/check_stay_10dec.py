"""10 Dec (Samuel, 19:18): the place to stay is on the plan with whether it's booked; its type (hostel to 5-star, or an
apartment) is picked from what the group said or the budget, can be changed, and cheaper or nicer types are offered; the
Booking.com link follows. Plain words for flights. Run from the repo root with the server on 8765."""
import sys, re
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
    ok("4-star hotel" in card and "Not booked yet" in card, f"a nice hotel in the brief gives a 4-star hotel, shown on the plan as not booked ({card!r})")
    ok(page.evaluate("__t.item('stay').stype") == 'h4', "the stay's type is 4-star")
    # change the type
    tap(page, '#sec-stay [data-sheet="stayType"]', wait=300)
    t = page.inner_text('.sheet')
    ok(all(x in t for x in ['Hostel', '2-star hotel', '3-star hotel', '4-star hotel', '5-star hotel', 'Apartment or villa']), "the picker lists every type, with the current one marked")
    ok("In your plan now" in t and "−£" in t and "+£" in t, "each says how much more or less it costs, with the current one marked (B326.4)")
    p0 = page.evaluate("__t.item('stay').p")
    tap(page, '.sheet [data-act="stySel"][data-arg="hostel"]', wait=200); tap(page, '.sheet [data-act="stayType"][data-arg="hostel"]', wait=500)
    it = page.evaluate("__t.item('stay')")
    ok(it['stype'] == 'hostel' and 'Hostel' in it['n'] and it['p'] < p0, f"Hostel swaps in a real hostel, cheaper ({it['n']}, £{it['p']})")
    ok("Hostel" in page.inner_text('#sec-stay'), "the plan shows it")
    tap(page, '#sec-stay [data-sheet="stayType"]', wait=300)
    tap(page, '.sheet [data-act="stySel"][data-arg="h5"]', wait=200); tap(page, '.sheet [data-act="stayType"][data-arg="h5"]', wait=500)
    it = page.evaluate("__t.item('stay')")
    ok(it['n'].startswith('A 5-star hotel in') and it['stype'] == 'h5', f"5-star with none in our list: a 5-star hotel to pick ({it['n']})")
    href = page.evaluate("__t.bookOn('stay', __t.item('stay')).href")
    q = parse_qs(urlparse(href).query)
    ok(q.get('nflt') == ['ht_id=204;class=5'] and 'Tallinn' in q.get('ss', [''])[0], f"the Booking.com link searches 5-star hotels in Tallinn ({href[:160]})")
    # cheaper and nicer types in the versions sheets
    page.evaluate("__t.sheet('versions', 'less')"); page.wait_for_timeout(400)
    t = page.inner_text('.sheet')
    ok("cheaper place to stay" in t.lower() and "−£" in t, "Make it cheaper offers cheaper places to stay")
    page.locator('.sheet [data-act="verSty"]').first.click(); page.wait_for_timeout(300); page.locator('.sheet [data-act="verSave"]').click(); page.wait_for_timeout(500)
    ok(page.evaluate("__t.item('stay').stype") == 'h4', "the nearest cheaper type is 4-star, and Swap then Save switches to it")
    page.evaluate("__t.sheet('versions', 'more')"); page.wait_for_timeout(400)
    ok("nicer place to stay" in page.inner_text('.sheet').lower(), "Add something offers nicer places to stay")
    page.evaluate("__t.st.sheet = null; __t.render()")
    # booked: the plan says so, and the type can't be changed until the booking is
    tap(page, '#sec-stay [data-sheet="pedit"]', wait=300)
    ok("Change the type of place" in page.inner_text('.sheet'), "the stay's own sheet has Change the type of place")
    tap(page, '.sheet [data-act="bkMark"]', wait=300)
    tap(page, '.sheet [data-act="bkSave"]', wait=500)
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(200)
    card = page.inner_text('#sec-stay')
    ok("Booked" in card and "Not booked" not in card and page.locator('#sec-stay [data-sheet="stayType"]').count() == 0, f"once booked, the plan says Booked and offers no type change ({card!r})")
    b.close()

    # no wish: the budget decides; a hostel brief gives a hostel; flights in plain words
    b, page, errs2 = new_page(p, 390, 844)
    build(page, "Sophie's hen, 10 of us, Prague in June, 2 nights, £250 each. Staying in a hostel is fine.")
    ok(page.evaluate("__t.item('stay').stype") == 'hostel', f"a hostel in the brief gives a hostel ({page.evaluate('__t.item(\"stay\").n')})")
    page.evaluate("__t.st.flights = 120; __t.st.flChosen = {typed:true, p:120}; __t.st.flLater = false; __t.st.noFl = false; __t.st.secOpen = {costs:true}; __t.render()"); page.wait_for_timeout(300)
    c = page.inner_text('#view')
    ok("Flights are at the price you typed" in c and "each books their own" not in c, "flights say plainly what the price is (the price card; the Costs block is on Plan and costs once locked, L1)")
    b.close()
    b, page, errs3 = new_page(p, 390, 844)
    build(page, "Jack's stag, 6 of us, Prague in June, 3 nights, £900 each, beer tour.")
    ok(page.evaluate("__t.item('stay').stype") in ('h4', 'h5'), f"with a big budget and no wish, a nicer hotel ({page.evaluate('__t.item(\"stay\").stype')})")
    ok(not errs and not errs2 and not errs3, f"no page errors {(errs + errs2 + errs3)[:2]}")
    b.close()
print("\n" + ("All passed" if not fails else f"{len(fails)} failed")); sys.exit(1 if fails else 0)
