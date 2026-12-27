"""Samuel, 10 Dec 08:33: flights show real prices only (Ignav, through our server function), with a Skyscanner button that
opens the same search and a price the organiser can type. No sample fares anywhere. The server function is faked here
(tests/common.py fake_flights), in its real shape."""
import json
import re

from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


html = open("index.html", encoding="utf-8").read()
ok("Sample fares for testing" not in html and "This would open the same search on Skyscanner" not in html and "const FL = [" not in html,
   "No sample fares and no pretend Skyscanner button in the page")


def reset(page):
    page.evaluate("Object.keys(__t.FLC).forEach(k => delete __t.FLC[k]); __t.st.flLow = null")


def answer(page, body):
    page.route(re.compile(r".*functions/v1/flights.*"), lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(body), headers={"Access-Control-Allow-Origin": "*"}))


with sync_playwright() as p:
    b, page, errs = new_page(p)
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.d.where = 'Majorca'; __t.st.city = 'London'; __t.st.airport = 'Any'; __t.st.flights = null; __t.st.flChosen = null; __t.st.leave = 'Morning'; __t.st.ret = 'Evening'; __t.st.direct = true; __t.st.fselPicked = false; __t.render()")
    reset(page)
    page.evaluate("__t.go('flights')")
    page.wait_for_selector('#view [data-act="fsel"]', timeout=8000)
    v = page.inner_text("#view")
    ok("Live prices, checked today at" in v, "Says the prices are live and when they were checked")
    ok("london, any airport" in v.lower() and "2 flights · cheapest first" in v.lower(), "London (any) to Palma, 2 found with morning out, evening back, direct (screens review 27 Dec: From row, 'N flights · cheapest first')")
    k = page.evaluate("__t.flKey()")
    ok(bool(re.match(r"^LON-PMI-\d{4}-\d{2}-\d{2}-\d{4}-\d{2}-\d{2}$", k or "")), f"Searches London (any) to Palma on real dates ({k})")
    url = page.evaluate("__t.skyUrl()")
    ok(bool(re.match(r"^https://www\.skyscanner\.net/transport/flights/lond/pmi/\d{6}/\d{6}/\?adultsv2=1&cabinclass=economy&rtn=1$", url)), f"Skyscanner opens the same search with the dates ({url})")
    ok(page.locator('#view a[href^="https://www.skyscanner.net/transport/flights/lond/pmi/"]').count() == 1, "The Skyscanner button links to that search")
    ok("easyJet · direct" in v and "£131" in v and "Luton" in v and "British Airways" in v, "Real-shaped rows: airline, direct, price, which London airport")
    ok("£96" not in v, "The evening Ryanair is filtered out by the times")
    btn = page.inner_text('#view [data-act="useFlight"]')
    ok("£131" in btn, f"The cheapest that fits is picked ({btn})")
    ok(page.evaluate("__t.flEst()") == 131, "The estimate is the cheapest that fits")
    page.click('#view [data-act="useFlight"]'); page.wait_for_timeout(500)
    ok(page.evaluate("__t.st.flights") == 131 and page.evaluate("__t.st.flChosen.a") == "easyJet", "Use it: £131, easyJet saved")
    ok(page.evaluate("__t.st.flChosen.at") is not None, "When the price was checked is saved with it")

    # filters that leave nothing: say so, and offer all flights
    page.evaluate("__t.st.leave = 'Afternoon'; __t.st.ret = 'Morning'; __t.st.direct = true; __t.st.fselPicked = false; __t.go('flights')"); page.wait_for_timeout(400)
    v = page.inner_text("#view")
    ok("No flights at those times" in v and "7 other flights found" in v, "No flights at those times, 7 others")
    page.click('#view [data-act="flAll"]'); page.wait_for_timeout(300)
    ok(page.locator('#view [data-act="fsel"]').count() == 7 and "£96" in page.inner_text("#view"), "Show all flights: all 7, cheapest £96")

    # a typed price
    page.fill("#flPrice", "150"); page.click('#view [data-act="flTyped"]'); page.wait_for_timeout(400)
    ok(page.evaluate("__t.st.flights") == 150 and page.evaluate("__t.st.flChosen.typed") is True, "Typed £150 is used")
    page.evaluate("__t.go('plan')"); page.wait_for_timeout(300)
    page.evaluate("__t.st.secOpen = Object.assign({}, __t.st.secOpen, {costs:true}); __t.render()"); page.wait_for_timeout(200)
    ok("the price you typed" in page.inner_text("#view").lower(), "The plan says it's the price you typed")
    page.evaluate("__t.go('flights')"); page.wait_for_timeout(300)
    ok(page.input_value("#flPrice") == "150", "The typed price is shown when you come back")
    page.fill("#flPrice", "5"); page.click('#view [data-act="flTyped"]'); page.wait_for_timeout(300)
    ok(page.evaluate("__t.st.flights") == 150, "A silly price (£5) isn't used")

    # no live prices (the key isn't set up yet): say so, Skyscanner and a typed price still work, no made-up fare
    answer(page, {"ok": False, "why": "setup"}); reset(page)
    page.evaluate("__t.st.flights = null; __t.st.flChosen = null; __t.go('flights')"); page.wait_for_timeout(800)
    v = page.inner_text("#view")
    ok("We’ll ask what you found when you come back" in v and "switched on yet" not in v and page.locator('#view [data-act="fsel"]').count() == 0, "No live prices (switched off): Skyscanner is the step (B227), lists nothing")
    ok("Live prices, checked" not in v and page.locator('#view a[href*="skyscanner.net/transport/flights/lond/pmi/"]').count() == 1, "No claim of live prices; Skyscanner still opens the search")
    ok(page.evaluate("__t.flEst()") is None, "No estimate is made up")
    page.evaluate("__t.go('plan')"); page.wait_for_timeout(300)
    ok("(estimated)" not in page.inner_text("#view"), "The plan doesn't show an estimated flight price")

    # the route isn't one we can search: say so
    page.evaluate("__t.st.d.where = 'Tbilisi'; __t.go('flights')"); page.wait_for_timeout(300)
    ok("We can’t look up flights to Tbilisi yet" in page.inner_text("#view"), "Unknown destination: says so")
    page.evaluate("__t.st.d.where = 'Magaluf'; __t.st.city = 'Sheffield'; __t.go('flights')"); page.wait_for_timeout(300)
    ok("We can’t look up flights from Sheffield yet" in page.inner_text("#view"), "Unknown home airport: says so")
    page.evaluate("__t.st.city = 'Leeds'")
    ok(page.evaluate("__t.flFrom()") == "LBA" and page.evaluate("__t.flTo().code") == "PMI", "Leeds → LBA, Magaluf → Palma")

    # no flights on those dates
    answer(page, {"ok": False, "why": "none"}); reset(page)
    page.evaluate("__t.st.city = 'London'; __t.go('flights')"); page.wait_for_timeout(800)
    ok("No flights found for these dates" in page.inner_text("#view"), "No flights on those dates: says so")

    ok(not errs, f"No page errors {errs[:3]}")
    b.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
raise SystemExit(1 if fails else 0)
