"""8 Dec, Samuel's Belfast test ("Sophie's last fling", 14 people, £250 each including flights):
1. Sunday's "Brunch, then home" said "Not found yet": Belfast isn't in our place list and OpenStreetMap only matches
   names, so no cafés came back. Now: short of cafés, restaurants or bars, we ask Google (never kept in the saved search).
2. "Potato museum visit" came back from Google as a food tour and was shown as found. Now a Google result that shares
   no key word or type with the must-do is shown with "Not what you meant?". A real match (bottomless brunch at a
   restaurant) is not.
3. The Make it cheaper / Spend more sheets only talk about ready-made versions when there are some.
The AI and Google server functions and OpenStreetMap are faked here.
Run from the repo root with the local server on 8765: python3 tests/check_belfast_8dec.py [--shots]"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []
BELFAST = (54.5973, -5.9301)
calls = {"places": []}
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}

U = {
    "theme": "hen do",
    "where": {"asked": "Belfast", "level": "city", "fits": True, "note": "", "suggestions": []},
    "musts": [
        {"asked": "bottomless brunch", "name": "Bottomless brunch", "what": "A long brunch with unlimited prosecco.",
         "parts": [{"name": "Bottomless brunch", "per": "person", "gbp": 35, "optional": False}],
         "search": ["bottomless brunch"], "every_day": False, "when": "day", "plain_night_out": False, "allowed": True},
        {"asked": "a potato museum visit", "name": "Potato museum visit", "what": "A visit to a museum about potatoes.",
         "parts": [{"name": "Entry", "per": "person", "gbp": 8, "optional": False}],
         "search": ["potato museum Belfast"], "every_day": False, "when": "day", "plain_night_out": False, "allowed": True}],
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
    if "bottomless brunch" in q:
        out = [{"id": "g-river", "name": "The River Rooms", "lat": lat + 0.002, "lon": lon + 0.001, "types": ["restaurant", "bar"], "type": "restaurant"}]
    elif "potato museum" in q:
        out = [{"id": "g-taste", "name": "Taste & Tour: Belfast Food Tour, Drinks Tours & Private Tours", "lat": lat + 0.001, "lon": lon, "types": ["tour_agency", "travel_agency"], "type": "tour_agency"}]
    elif q.startswith("brunch"):
        out = [{"id": f"g-brunch-{i}", "name": n, "lat": lat + 0.001 * (i + 1), "lon": lon + 0.001, "types": ["cafe", "restaurant"], "type": t}
               for i, (n, t) in enumerate([("Established Coffee", "cafe"), ("Babel Rooftop Brunch", "restaurant"), ("Maggie May's", "cafe")])]
    else:
        out = [{"id": f"g-{abs(hash(q)) % 999}-{i}", "name": f"{q.split(' in ')[0].title()} Google {i + 1}", "lat": lat + 0.002 * (i + 1), "lon": lon, "types": [], "type": ""} for i in range(3)]
    for x in out:
        x.update({"address": "Belfast", "maps": ""})
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out, "source": "google"}))


def osm(route):
    q = parse_qs(urlparse(route.request.url).query)
    text = (q.get("q") or [""])[0].lower()
    out = []
    if q.get("viewbox"):
        # OpenStreetMap name search: hotels, restaurants and bars, but no café with "cafe" in its name
        names = {"hotel": ["Grand Central Hotel", "Hotel Europa"], "guest house": [], "restaurant": ["Made In Belfast", "OX Belfast", "Muddlers Club"],
                 "pub": ["The Crown Liquor Saloon"], "bar": ["The Harp Bar", "The Dirty Onion"], "nightclub": ["Thompsons Garage"], "cafe": []}.get(text, [])
        typ = {"hotel": ("tourism", "hotel"), "restaurant": ("amenity", "restaurant"), "pub": ("amenity", "pub"), "bar": ("amenity", "bar"), "nightclub": ("amenity", "nightclub")}.get(text, ("amenity", "yes"))
        for i, n in enumerate(names):
            out.append({"place_id": 5000 + abs(hash(n)) % 900, "osm_id": 5000 + abs(hash(n)) % 900, "lat": str(BELFAST[0] + 0.002 * (i + 1)), "lon": str(BELFAST[1] - 0.001 * i),
                        "name": n, "type": typ[1], "category": typ[0], "importance": 0.4})
    else:
        out.append({"place_id": 1, "lat": str(BELFAST[0]), "lon": str(BELFAST[1]), "name": "Belfast", "display_name": "Belfast, Northern Ireland, United Kingdom",
                    "type": "city", "category": "place", "addresstype": "city", "importance": 0.7, "address": {"country_code": "gb", "city": "Belfast"}})
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out))


BRIEF = "Hen do for Sophie, 14 of us, Belfast in October, 2 nights, about £250 each including flights. We want a bottomless brunch and a potato museum visit."


def build(p):
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), osm)
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    page.context.route(re.compile(r".*functions/v1/places.*"), places)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", BRIEF)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    for _ in range(20):
        if page.evaluate("!!(__t.st.ai && __t.st.ai.u)"):
            break
        page.wait_for_timeout(300)
    page.evaluate("__t.render()")
    page.wait_for_timeout(300)
    if page.locator('[data-act="honPick"]').count():
        tap(page, '[data-act="honPick"][data-arg="0"]')
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="travelPick"][data-arg="train"]').count():  # UK trips ask how everyone's getting there first (v74 test 383)
        tap(page, '[data-act="travelPick"][data-arg="train"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count():
        tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(120):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(400)
    return browser, page, errs


def items(page):
    return page.evaluate("__t.DAYS().flatMap((d, di) => __t.dayItems(di).map(([k, it]) => ({day: d[0], k, n: it.n, sup: it.sup || '', ph: !!it.ph, loose: !!it.loose, must: !!it.must})))")


with sync_playwright() as p:
    browser, page, errs = build(p)
    its = items(page)
    for x in its:
        print("  ", x["day"], x["k"], x["n"], "|", x["sup"], "| ph" if x["ph"] else "", "| loose" if x["loose"] else "")
    brunch = [x for x in its if x["k"] == "brunch"]
    ok(brunch and not brunch[0]["ph"] and brunch[0]["sup"] in ("Established Coffee", "Babel Rooftop Brunch", "Maggie May's"),
       f"Sunday's brunch is a café found through Google, not 'Not found yet' and not a restaurant ({brunch[:1]})")
    ok(any(q.startswith("brunch") for q in calls["places"]), f"Google was asked for brunch near the stay ({[q for q in calls['places'] if 'brunch' in q][:3]})")
    potato = [x for x in its if "potato" in x["n"].lower()]
    ok(potato and not potato[0]["loose"], f"B80 (15 Dec): no 'Not what you meant?' flag; our pick is assumed and changed with Find another thing to do ({potato[:1]})")
    bb = [x for x in its if "bottomless" in x["n"].lower()]
    ok(bb and bb[0]["sup"] == "The River Rooms" and not bb[0]["loose"], f"bottomless brunch at The River Rooms (a restaurant) is a real match, not flagged ({bb[:1]})")
    page.evaluate("__t.st.secOpen = Object.assign({}, __t.st.secOpen, {itin: true}); __t.render()")
    page.wait_for_timeout(200)
    for i in range(page.locator('[data-act="day"][aria-expanded="false"]').count()):
        tap(page, '[data-act="day"][aria-expanded="false"]')
    pk = [x["k"] for x in its if "potato" in x["n"].lower()]
    row = page.locator(f'#view [data-sheet="pedit"][data-arg="{pk[0]}"]') if pk else None
    # current position (B9.3, item 526, 15 Dec): a must-do the brief asked for and page 2 confirmed is never asked about again on the plan
    ok(row is not None and row.count() and "Not what you meant?" not in row.inner_text(), f"the potato museum's row doesn't ask again ({row.inner_text()[:90] if row is not None and row.count() else None!r})")
    bk = [x["k"] for x in its if "bottomless" in x["n"].lower()]
    row = page.locator(f'#view [data-sheet="pedit"][data-arg="{bk[0]}"]') if bk else None
    ok(row is not None and row.count() and "Not what you meant?" not in row.inner_text(), "the bottomless brunch row doesn't")
    saved = page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('hurrah-search-')).map(k => localStorage.getItem(k)).join('')")
    ok("Established Coffee" not in saved and "River Rooms" not in saved, "Google's places aren't kept in the saved search (Google's rules)")
    if SHOTS:
        page.screenshot(path="/tmp/belfast_plan.png", full_page=True)

    # the versions sheets: version wording only with versions to show
    for mode in ("less", "more"):
        html = page.evaluate(f"(() => {{ __t.st.arg = '{mode}'; return __t.SH.versions(); }})()")
        has_cards = ("Use this version" in html) or ("Use version" in html)
        talk = ("ready-made version" in html.lower()) or ("Each one costs" in html) or ("No cheaper versions" in html) or ("No pricier versions" in html)
        ok(talk == has_cards, f"'{mode}' sheet: talks about ready-made versions only when it shows some (cards: {has_cards}, version wording: {talk})")
        ok("See pricier versions" not in html and "See cheaper versions" not in html, f"'{mode}' sheet: the switch doesn't promise versions")
    # take away every other place, so there are no versions to show
    page.evaluate("(() => { const F = __t.st.found; const used = new Set(__t.allItems().map(([, x]) => x.sup).filter(Boolean)); ['stays','food','cafes','pubs','night','acts'].forEach(k => { F[k] = (F[k] || []).filter(e => used.has(e.n)); }); })()")
    html = page.evaluate("(() => { __t.st.arg = 'less'; return __t.SH.versions(); })()")
    ok("ready-made" not in html.lower() and "No cheaper versions" not in html and "Each one costs" not in html,
       "with no cheaper versions, the sheet says nothing about versions")
    ok('data-act="verTog"' in html or "Nothing to take out" in html, "it just offers what to take out")
    if SHOTS:
        page.evaluate("__t.st.arg = 'less'; __t.sheet('versions', 'less')")
        page.wait_for_timeout(400)
        page.screenshot(path="/tmp/belfast_cheaper.png")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()


print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
