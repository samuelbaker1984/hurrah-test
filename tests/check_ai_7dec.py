"""7 Dec night (Samuel's wife's test): "Bulgaria skiing" picked Sofia, skiing found nothing, and a strip club wasn't found.
The principle: understand the ask properly (the AI reader), recommend where to go, break must-dos into what actually
gets booked, and find real venues (Google place search). The AI and Google server functions are faked here.
Run from the repo root with the local server on 8765: python3 tests/check_ai_7dec.py [--shots]"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []
BANSKO = (41.8383, 23.4885)
SOFIA = (42.6977, 23.3219)
calls = {"ai": 0, "places": []}

U = {
    "theme": "ski weekend",
    "where": {"asked": "Bulgaria", "level": "country", "fits": False, "note": "Sofia is the capital; the ski resorts are 1.5 to 3 hours away.",
              "suggestions": [
                  {"place": "Bansko", "region": "Blagoevgrad", "country": "Bulgaria", "why": "Bulgaria's biggest ski area, with lively après-ski", "getting_there": "Sofia airport, about 2.5 hours by transfer"},
                  {"place": "Borovets", "country": "Bulgaria", "why": "The closest resort to Sofia, cheap and cheerful", "getting_there": "Sofia airport, about 1.5 hours"},
                  {"place": "Pamporovo", "country": "Bulgaria", "why": "Gentle slopes, good for beginners", "getting_there": "Plovdiv airport, about 1.5 hours"}]},
    "musts": [
        {"asked": "skiing", "name": "Skiing", "what": "Skiing or snowboarding on the slopes each full day.",
         "parts": [{"name": "Lift pass", "per": "person_per_day", "gbp": 45, "optional": False},
                   {"name": "Ski or snowboard hire", "per": "person_per_day", "gbp": 20, "optional": False},
                   {"name": "Lessons", "per": "person_per_day", "gbp": 30, "optional": True}],
         "search": ["ski hire", "ski school"], "every_day": True, "when": "day", "plain_night_out": False, "allowed": True},
        {"asked": "a strip club", "name": "Strip club", "what": "Entry and a reserved table at a strip club.",
         "parts": [{"name": "Entry and a table", "per": "person", "gbp": 30, "optional": False}],
         "search": ["strip club"], "every_day": False, "when": "night", "plain_night_out": False, "allowed": True}],
    "ideas": [{"name": "Après-ski bar crawl", "why": "The resort's bars after the lifts close", "gbp": 25, "search": "apres ski bar"}],
    "questions": [],
}
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def understand(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    calls["ai"] += 1
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"understanding": U, "model": "fake"}))


def places(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    b = json.loads(route.request.post_data or "{}")
    q = b.get("q", "").lower()
    calls["places"].append(q)
    lat, lon = b.get("lat"), b.get("lon")
    if "strip" in q:
        out = [{"id": "g-strip-1", "name": "Kama Sutra Striptease", "address": "Bansko", "lat": lat + 0.002, "lon": lon + 0.001, "types": ["night_club"], "type": "night_club", "maps": ""}]
    elif "ski hire" in q:
        out = [{"id": "g-ski-1", "name": "Bansko Ski Hire", "address": "Bansko", "lat": lat + 0.001, "lon": lon, "types": ["store"], "type": "sporting_goods_store", "maps": ""},
               {"id": "g-ski-2", "name": "Pirin Rentals", "address": "Bansko", "lat": lat + 0.003, "lon": lon, "types": ["store"], "type": "store", "maps": ""}]
    else:
        out = [{"id": f"g-{abs(hash(q)) % 999}-{i}", "name": f"{q.split(' in ')[0].title()} Google {i + 1}", "address": "", "lat": lat + 0.002 * (i + 1), "lon": lon, "types": [], "type": "", "maps": ""} for i in range(3)]
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out, "source": "google"}))


def osm(route):
    q = parse_qs(urlparse(route.request.url).query)
    text = (q.get("q") or [""])[0].lower()
    out = []
    centre = BANSKO if "bansko" in text or q.get("viewbox") else SOFIA
    if q.get("viewbox"):
        for i in range(3):
            out.append({"place_id": 3000 + abs(hash(text)) % 500 * 10 + i, "lat": str(centre[0] + 0.003 * (i + 1)), "lon": str(centre[1] - 0.002 * i),
                        "name": f"{text.title()} Osm {i + 1}", "type": "yes", "category": "amenity", "importance": 0.4})
    else:
        name = "Bansko" if "bansko" in text else "Sofia"
        out.append({"place_id": 1, "lat": str(centre[0]), "lon": str(centre[1]), "name": name, "display_name": f"{name}, Blagoevgrad, Bulgaria",
                    "type": "town", "category": "place", "addresstype": "town", "importance": 0.7, "address": {"country_code": "bg", "town": name}})
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out))


BRIEF = "Hen do for Jess, 10 of us, Bulgaria in February, 3 nights, about £500 each not including flights. Jess goes free. We want to go skiing and a strip club one night."

with sync_playwright() as p:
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
    view = page.inner_text("#view")
    if SHOTS:
        page.screenshot(path="/tmp/ai_heard.png", full_page=True)
    ok(calls["ai"] == 1, f"the brief went to the AI reader once ({calls['ai']})")
    ok(page.evaluate("__t.st.d.where") == "Bansko", f"Bulgaria + skiing: we pick Bansko, not Sofia ({page.evaluate('__t.st.d.where')})")
    ok("Suggested: Bansko." in view and "Borovets" in view and "Pamporovo" in view, "What we heard shows our pick (Suggested: Bansko., B104), why, and the other resorts to choose from")
    ok("ski resorts are 1.5 to 3 hours away" in view, "it says why Sofia isn't the answer")
    ok("Skiing" in view and "Covers lift pass and ski or snowboard hire; lessons if you want. About £65 each a day." in view, "skiing is understood: lift pass and hire, lessons optional, about £65 a day")
    ok("Strip club" in view, "the strip club is a must-do")
    ok("Which do you mean" not in view, "no 'which do you mean?' questions for things the AI understood")
    # another resort, then back
    page.evaluate("__t.ACT.aiWherePick('Borovets')")
    ok(page.evaluate("__t.st.d.where") == "Borovets" and page.evaluate("__t.st.d.whereOk"), "tapping another resort picks it")
    page.evaluate("__t.ACT.aiWherePick('Bansko')")
    page.evaluate("__t.render()")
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
    days = page.evaluate("__t.DAYS().map((d, di) => [d[0], __t.dayItems(di).map(([k, it]) => [it.n, it.sup || '', Math.round(it.p), it.g || ''])])")
    for d in days:
        print("  ", d[0], [x[:3] for x in d[1]])
    ski = [(d[0], x) for d in days for x in d[1] if x[0] == "Skiing"]
    ok({d for d, _ in ski} == {"Saturday", "Sunday"}, f"skiing is on each full day (Saturday and Sunday): {[d for d, _ in ski]}")
    ok(all(x[1] and x[2] == 65 and x[3] for _, x in ski), f"found through Google, £65 a day ({ski[:1]})")
    ok(not any(x[0].split(':')[0] in ("Bowling", "Go-karting", "Escape room", "Axe throwing") for d in days if d[0] in ("Saturday", "Sunday") for x in d[1]), "no bowling or go-karting squeezed in on ski days")
    strip = [x for d in days for x in d[1] if "strip" in x[0].lower()]
    ok(strip and strip[0][1] == "Kama Sutra Striptease" and strip[0][3], f"the strip club is found through Google ({strip[:1]})")
    ok(any("strip club" in q for q in calls["places"]) and any("ski hire" in q for q in calls["places"]), f"Google was searched with the AI's words ({calls['places'][:4]})")
    page.evaluate("__t.st.secOpen = Object.assign({}, __t.st.secOpen, {itin: true}); __t.render()")
    ok("Google Maps" in page.inner_text("#view"), "the plan credits Google Maps for its places")
    saved = page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('hurrah-search-')).map(k => localStorage.getItem(k)).join('')")
    ok("Kama Sutra" not in saved and "Bansko Ski Hire" not in saved, "Google's places aren't kept in the saved searches (Google's rules)")
    if SHOTS:
        page.screenshot(path="/tmp/ai_plan.png", full_page=True)
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

    # fallback: the AI isn't set up -> the word rules, as before
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), osm)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", BRIEF)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=2000)
    ok(page.evaluate("__t.st.ai && __t.st.ai.off") == "setup" and page.evaluate("__t.st.d.where") == "Sofia", "with no AI, the word rules still work (Sofia, as before)")
    ok("Reading your brief" not in page.inner_text("#view"), "no 'Reading your brief' left on screen")
    ok(not errs, f"no page errors in the fallback {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
