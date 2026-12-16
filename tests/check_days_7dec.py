"""7 Dec evening (Samuel): (1) a boat party showed after the big night out on the same evening: each day is now in time
order, and anything can be moved to another day from inside the item (not on the page). (2) "Spend some of your budget"
showed cheaper versions; each direction now sticks to its agenda: spend more = ideas to add + only pricier versions;
make it cheaper = things to take out + only cheaper versions.
Run from the repo root with the local server on 8765: python3 tests/check_days_7dec.py [--shots]"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []
LIS = (38.7223, -9.1393)


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def h(route):
    q = parse_qs(urlparse(route.request.url).query)
    text = (q.get("q") or [""])[0].lower()
    out = []
    if q.get("viewbox"):
        for i in range(3):
            out.append({"place_id": 4000 + abs(hash(text)) % 500 * 10 + i, "lat": str(LIS[0] + 0.003 * (i + 1)), "lon": str(LIS[1] - 0.002 * i),
                        "name": f"{text.title()} Lisboa {i + 1}", "type": "yes", "category": "amenity", "importance": 0.4})
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out))


def build(page, notes):
    tap(page, '[data-go="brief"]')
    page.fill("#notes", notes)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=900)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"]').count():
        tap(page, '[data-act="flLater"]', wait=600)
    for _ in range(200):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(400)


DAY = "(di => __t.dayItems(di).map(([k, it]) => [k, it.n, it.i]))"
RANK = {"bed": 0, "bolt": 2, "sun": 2, "star": 2, "spark": 2, "fork": 5, "moon": 6}

with sync_playwright() as p:
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), h)
    build(page, "Stag do for Tom, 10 of us, Lisbon in June, 2 nights, about £330 each not including flights. "
                "The group pays Tom's share. Wine tasting, a boat party and a big night out.")
    days = page.evaluate(f"__t.DAYS().map((_, di) => {DAY}(di))")
    sat = days[1]
    print("  Saturday:", [x[1] for x in sat])
    icons = [x[2] for x in sat if x[0] != "brunch"]
    ok([RANK.get(i, 2) for i in icons] == sorted(RANK.get(i, 2) for i in icons), "each day runs in time order: activities, then dinner, then the night out")
    ok(sat[-1][2] == "moon", "the night out is the last thing on Saturday")
    # the stay can't move; anything else can, from inside the item
    page.evaluate("__t.sheet('pedit', 'stay')")
    page.wait_for_timeout(300)
    ok("Move to another day" not in page.inner_text(".sheet"), "the stay has no Move option")
    page.evaluate("__t.st.sheet = null; __t.render()")
    boat = next((x for x in sat if "boat" in x[1].lower()), None)
    ok(boat is not None, "the boat party is on Saturday")
    if boat:
        k = boat[0]
        page.evaluate(f"__t.sheet('pedit', {json.dumps(k)})")
        page.wait_for_timeout(300)
        txt = page.inner_text(".sheet")
        ok("Move to another day" in txt and "Now on Saturday" in txt, "the item's sheet offers Move to another day (Now on Saturday)")
        page.locator('.sheet [data-act="peView"][data-arg="move"]').click()
        page.wait_for_timeout(300)
        txt = page.inner_text(".sheet")
        ok("Friday" in txt and "Sunday" in txt and "Saturday" not in txt.split("Pick a day:")[-1], "it offers the other days only")
        ok("you arrive" in txt and "going home" in txt, "it says which day you arrive and which you go home")
        if SHOTS:
            page.screenshot(path="/tmp/days_move.png")
        share_before = page.evaluate("__t.share()")
        page.locator('.sheet [data-act="moveDay"]', has_text="Sunday").click()
        page.wait_for_timeout(400)
        days2 = page.evaluate(f"__t.DAYS().map((_, di) => {DAY}(di))")
        ok(not any("boat" in x[1].lower() for x in days2[1]) and any("boat" in x[1].lower() for x in days2[2]), "the boat party moved to Sunday")
        ok(page.evaluate("!__t.st.sheet && !!(__t.st.open || {})[2]"), "the sheet closes and Sunday opens to show it")
        ok(abs(page.evaluate("__t.share()") - share_before) < 1, "the price is unchanged by a move")
    # a slot item (the night out) moves to Friday and back again
    page.evaluate("__t.ACT.moveDay('night|0')")
    d0 = page.evaluate(f"{DAY}(0)")
    ok(d0[-1][0] == "night" and not any(x[0] == "night" for x in page.evaluate(f"{DAY}(1)")), "the night out moves to Friday, after Friday's dinner")
    page.evaluate("__t.ACT.moveDay('night|1')")
    ok(not page.evaluate("(__t.st.moved || {}).night != null") and any(x[0] == "night" for x in page.evaluate(f"{DAY}(1)")), "and back to Saturday")
    page.evaluate("__t.ACT.moveDay('night|0')")
    ok(page.evaluate("__t.allItems().filter(x => x[0] === 'night').length") == 1, "a moved item is never in the plan twice")

    # spend more: only ideas to add and pricier versions
    share0 = page.evaluate("__t.share()")
    print("  share", share0, "spare", page.evaluate("__t.spareNow()"))
    page.evaluate("__t.sheet('versions', 'more')")
    page.wait_for_timeout(400)
    txt = page.inner_text(".sheet")
    if SHOTS:
        page.screenshot(path="/tmp/days_more.png", full_page=True)
    titles = re.findall(r"^(£\d+ (?:more|cheaper)|Your plan now)$", txt, re.M)
    print("  more cards:", titles)
    ok(re.search(r"Spend (some of your budget|a bit more)", txt) is not None, "the spend-more sheet says what it's for")
    adds = page.locator('.sheet [data-act="addExtra"]').count()
    ok(adds >= 2, f"several ideas to add at the top ({adds})")
    ok(not any("cheaper" in t for t in titles), "no cheaper versions when spending more")
    ideas = page.evaluate("(__t.st.extras || []).map(x => x.n)")
    print("  ideas:", ideas)
    ok(not any("boat" in i.lower() for i in ideas), "no idea repeats a must-do (no boat hire next to the boat party)")
    ok(page.locator('.sheet [data-act="altPick"], .sheet [data-act="synPick"]').count() >= 2, "at least two pricier versions below")
    page.locator('.sheet [data-act="addExtra"]').first.click()
    page.wait_for_timeout(400)
    ok(page.evaluate("__t.st.sheet") == "versions" and page.evaluate("__t.share()") > share0, "adding keeps the sheet open, and the price goes up")
    if page.locator('.sheet [data-act="synPick"]').count():
        page.locator('.sheet [data-act="synPick"]').first.click()
        page.wait_for_timeout(300)
        ok(page.evaluate("__t.share()") > share0, "a nicer-places version can be used")
    # make it cheaper: only things to take out and cheaper versions
    share1 = page.evaluate("__t.share()")
    page.evaluate("__t.sheet('versions', 'less')")
    page.wait_for_timeout(400)
    txt = page.inner_text(".sheet")
    if SHOTS:
        page.screenshot(path="/tmp/days_less.png", full_page=True)
    titles = re.findall(r"^(£\d+ (?:more|cheaper)|Your plan now)$", txt, re.M)
    print("  less cards:", titles)
    outs = page.locator('.sheet [data-act="verRemove"]').count()
    ok(outs >= 2, f"several things to take out at the top ({outs})")
    names = [page.locator('.sheet [data-act="verRemove"]').nth(i).locator("xpath=..").inner_text().split("\n")[0] for i in range(outs)]
    print("  take out:", names)
    ok(not any("Lisboa" in n for n in names), "the take-out list names the activity, not the venue")
    ok(not any("more" in t for t in titles), "no pricier versions when making it cheaper")
    ok(page.locator('.sheet [data-act="altPick"], .sheet [data-act="synPick"]').count() >= 1, "at least one cheaper version below")
    page.locator('.sheet [data-act="verRemove"]').first.click()
    page.wait_for_timeout(400)
    ok(page.evaluate("__t.st.sheet") == "versions" and page.evaluate("__t.share()") < share1, "taking out keeps the sheet open, and the price goes down")
    # the page has one versions link; each sheet offers the other direction at the bottom
    page.evaluate("__t.st.sheet = null; __t.render()")
    ok(page.locator('#view [data-sheet="versions"]').count() <= 1, "one versions link on the plan page (item 172)")
    page.evaluate("__t.sheet('versions', 'less')")
    page.wait_for_timeout(300)
    page.locator('.sheet [data-act="verMode"]').click()
    page.wait_for_timeout(300)
    ok(re.search(r"Spend (some of your budget|a bit more)", page.inner_text(".sheet")) is not None, "the cheaper sheet switches to spending more from the bottom link")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
