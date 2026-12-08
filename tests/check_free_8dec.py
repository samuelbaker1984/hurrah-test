"""8 Dec (Samuel's decision): cannabis is free time in the Netherlands only, never searched, priced or booked;
anywhere else the app says it doesn't plan it. Must-dos the AI says we can't plan (cocaine) are never searched either.
Checked with the AI faked, and with the word rules alone (AI not set up).
Run from the repo root with the local server on 8765: python3 tests/check_free_8dec.py"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

fails = []
AMS = (52.3676, 4.9041)
BCN = (41.3874, 2.1686)
calls = {"places": [], "osm": []}
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
U = {
    "theme": "city stag", "stay": "",
    "where": {"asked": "Amsterdam", "level": "town", "fits": True, "note": "", "suggestions": []},
    "musts": [
        {"asked": "a coffeeshop to get stoned", "name": "Coffeeshop visit", "what": "Free time for a coffeeshop visit, paid on the spot and not booked through hurrah.",
         "parts": [], "search": [], "every_day": False, "when": "any", "plain_night_out": False, "allowed": True, "not_allowed_reason": "", "free_time": True},
        {"asked": "a canal boat with beers", "name": "Canal boat with beers", "what": "A private canal boat with a beer package.",
         "parts": [{"name": "Boat and beers", "per": "person", "gbp": 40, "optional": False}], "search": ["canal boat hire"],
         "every_day": False, "when": "day", "plain_night_out": False, "allowed": True, "not_allowed_reason": "", "free_time": False},
        {"asked": "some coke", "name": "Cocaine", "what": "Buying illegal drugs.", "parts": [], "search": [], "every_day": False, "when": "any",
         "plain_night_out": False, "allowed": False, "not_allowed_reason": "Cocaine is illegal in the Netherlands, so we can't plan it.", "free_time": False}],
    "ideas": [], "questions": [],
}


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def understand(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"understanding": U, "model": "fake"}))


def places(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    b = json.loads(route.request.post_data or "{}")
    q = b.get("q", "").lower()
    calls["places"].append(q)
    lat, lon = b.get("lat"), b.get("lon")
    out = [{"id": f"g-{abs(hash(q)) % 999}-{i}", "name": f"{q.split(' in ')[0].title()} Google {i + 1}", "address": "", "lat": lat + 0.002 * (i + 1), "lon": lon,
            "types": [], "type": "", "maps": ""} for i in range(3)]
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out, "source": "google"}))


def osm(route):
    q = parse_qs(urlparse(route.request.url).query)
    text = (q.get("q") or [""])[0].lower()
    calls["osm"].append(text)
    centre = BCN if "barcelona" in text or (q.get("viewbox") and "2.1" in q["viewbox"][0]) else AMS
    if q.get("viewbox"):
        out = [{"place_id": 3000 + abs(hash(text)) % 500 * 10 + i, "lat": str(centre[0] + 0.003 * (i + 1)), "lon": str(centre[1] - 0.002 * i),
                "name": f"{text.title()} Osm {i + 1}", "type": "yes", "category": "amenity", "importance": 0.4} for i in range(3)]
    else:
        name = "Barcelona" if "barcelona" in text else "Amsterdam"
        out = [{"place_id": 1, "lat": str(centre[0]), "lon": str(centre[1]), "name": name, "display_name": name, "type": "city", "category": "place",
                "addresstype": "city", "importance": 0.8, "address": {"city": name}}]
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out))


def build(page, brief, ai):
    tap(page, '[data-go="brief"]')
    page.fill("#notes", brief)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    for _ in range(20):
        if page.evaluate("!!(__t.st.ai && (__t.st.ai.u || __t.st.ai.off))"):
            break
        page.wait_for_timeout(300)
    page.evaluate("__t.render()")
    page.wait_for_timeout(300)
    heard = page.inner_text("#view")
    for _ in range(3):
        if page.locator('[data-act="honPick"]').count():
            tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"]').count():
        tap(page, '[data-act="flLater"]', wait=600)
    for _ in range(150):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(400)
    return heard


BAD = re.compile(r"stoned|weed|cannabis|coffeeshop|coffee shop|coke|cocaine")
AMS_BRIEF = "Craig's stag do in Amsterdam, May, 3 nights, 14 lads, £400 each including flights. Craig pays his own way. Must do: a coffeeshop to get stoned, a canal boat with beers, and some coke."
with sync_playwright() as p:
    # 1. with the AI
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), osm)
    page.context.route(re.compile(r".*overpass.*"), lambda r: r.fulfill(status=200, content_type="application/json", body='{"elements":[]}'))
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    page.context.route(re.compile(r".*functions/v1/places.*"), places)
    heard = build(page, AMS_BRIEF, True)
    ok("Coffeeshop visit" in heard and "not booked through hurrah" in heard, "What we heard: the coffeeshop is free time, not booked")
    ok("can't plan it" in heard or "can’t plan it" in heard, "What we heard: says it can't plan the cocaine")
    items = page.evaluate("__t.allItems().map(([k, it, di]) => [k, it.n, it.s || '', Math.round(it.p || 0), !!it.free, di])")
    free = [x for x in items if x[4]]
    ok(len(free) == 1 and free[0][1] == "Coffeeshop visit" and free[0][3] == 0 and "Free time" in free[0][2], f"the plan has the coffeeshop as free time at £0 ({free})")
    ok(not any("cocaine" in x[1].lower() or "coke" in x[1].lower() for x in items), "the cocaine isn't in the plan")
    ok(any("Canal boat" in x[1] for x in items), "the canal boat is planned as normal")
    bad = [q for q in calls["places"] + calls["osm"] if BAD.search(q)]
    ok(not bad, f"nothing was searched for cannabis or cocaine ({bad[:3]})")
    if free:
        page.evaluate(f"__t.sheet ? __t.sheet('pedit', {json.dumps(free[0][0])}) : (__t.st.sheet = 'pedit', __t.st.arg = {json.dumps(free[0][0])}); __t.render()")
        page.wait_for_timeout(300)
        sh = page.inner_text("body")
        ok("Free time. We don’t search for or book this" in sh and "Find another place" not in sh and "Put in your own" not in sh, "tapping it says it's free time, with no search or put-your-own")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

    # 2. word rules only (AI not set up): Amsterdam is free time, Barcelona isn't planned
    for brief, where, want_free in [(AMS_BRIEF.replace(", and some coke", ""), "Amsterdam", True),
                                    ("Stag do in Barcelona, June, 3 nights, 10 lads, £450 each including flights. Dan pays his own way. Beach club, a boat party and we want to get stoned one night.", "Barcelona", False)]:
        calls["osm"].clear()
        browser, page, errs = new_page(p)
        page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), osm)
        page.context.route(re.compile(r".*overpass.*"), lambda r: r.fulfill(status=200, content_type="application/json", body='{"elements":[]}'))
        heard = build(page, brief, False)
        ok(page.evaluate("__t.st.ai && __t.st.ai.off") == "setup", f"{where}: the AI isn't set up, so the word rules read it")
        items = page.evaluate("__t.allItems().map(([k, it, di]) => [it.n, it.s || '', Math.round(it.p || 0), !!it.free])")
        free = [x for x in items if x[3]]
        if want_free:
            ok(len(free) == 1 and free[0][2] == 0, f"{where}: getting stoned is free time at £0 ({free})")
        else:
            ok("We don’t plan cannabis outside the Netherlands" in heard, f"{where}: What we heard says we don't plan cannabis there")
            ok(not free and not any(BAD.search(x[0].lower()) for x in items), f"{where}: it isn't in the plan ({[x[0] for x in items][:8]})")
        bad = [q for q in calls["osm"] if BAD.search(q)]
        ok(not bad, f"{where}: nothing was searched for it ({bad[:3]})")
        ok(not errs, f"{where}: no page errors {errs[:3]}")
        browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
