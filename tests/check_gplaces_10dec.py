"""10 Dec (Samuel): Google's terms let us keep a place's ID (and its position for 30 days), never its name or address.
Saved copies hold ⟦g:<id>⟧; names are filled in from our place-names function once per place per session, and
"a place on Google Maps" shows when it can't answer. Google, OpenStreetMap and the AI reader are faked (as in check_ai_7dec).
Run from the repo root with the local server on 8765: python3 tests/check_gplaces_10dec.py"""
import json, re, sys, time
src = open('tests/check_ai_7dec.py', encoding='utf-8').read()
exec(src.split("BRIEF =")[0].replace("SHOTS = \"--shots\" in sys.argv", "SHOTS = False"))
BRIEF = "Hen do for Jess, 10 of us, Bulgaria in February, 3 nights, about £500 each not including flights. Jess goes free. We want to go skiing and a strip club one night."
GNAMES = ["Kama Sutra Striptease", "Bansko Ski Hire", "Pirin Rentals", "Ski School Google"]
names_calls = []
mode = {"names": "ok"}
known = {}


def place_names(route):
    if route.request.method == "OPTIONS":
        return route.fulfill(status=200, headers=CORS, body="ok")
    ids = json.loads(route.request.post_data or "{}").get("ids", [])
    names_calls.append(ids)
    if mode["names"] == "capped":
        return route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": {}, "capped": True}))
    out = {i: {"n": known.get(i, "Somewhere " + i[-4:]), "lat": 41.84, "lon": 23.49} for i in ids}
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out}))


def wire(page):
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), osm)
    page.context.route(re.compile(r".*functions/v1/understand.*"), understand)
    page.context.route(re.compile(r".*functions/v1/places.*"), places)
    page.context.route(re.compile(r".*functions/v1/place-names.*"), place_names)


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    wire(page)
    tap(page, '[data-go="brief"]')
    page.fill("#notes", BRIEF)
    page.wait_for_timeout(300)
    tap(page, "#buildBtn", wait=1500)
    for _ in range(20):
        if page.evaluate("!!(__t.st.ai && __t.st.ai.u)"):
            break
        page.wait_for_timeout(300)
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
    page.evaluate("__t.st.signed = true; __t.st.started = true; __t.st.secOpen = Object.assign({}, __t.st.secOpen, {itin: true}); __t.st.open = {0: true, 1: true, 2: true, 3: true}; __t.render()")
    page.wait_for_timeout(300)
    view = page.inner_text("#view")
    ok("Kama Sutra Striptease" in view, "in this session the plan shows the Google place's name")
    # remember the real names by ID, so the fake place-names function gives them back
    for i, n in page.evaluate("(() => { const o = {}; const w = x => { if (!x || typeof x !== 'object') return; if (Array.isArray(x)) return x.forEach(w); const id = (x.t && x.t['hurrah:g']) || (typeof x.g === 'string' && x.g); if (id) o[id] = (x.t && x.t.name) || x.sup; for (const k in x) w(x[k]); }; w(__t.st); return Object.entries(o); })()"):
        known[i] = n
    saved = page.evaluate("Object.values(localStorage).join(' ')")
    ok(not any(n in saved for n in GNAMES), f"the copy saved on the phone has no Google names ({[n for n in GNAMES if n in saved]})")
    ok("⟦g:" in saved, "it keeps the Google place IDs")
    ok(not names_calls, "no name lookups while the names are already in hand")

    # reopen: names come back from place-names, once per place
    page.goto(page.url)
    page.wait_for_timeout(800)
    page.evaluate("__t.ACT.resumeGo && __t.ACT.resumeGo()"); page.wait_for_timeout(300)  # the prototype opens on welcome (10 Dec)
    page.evaluate("__t.st.secOpen = Object.assign({}, __t.st.secOpen, {itin: true}); __t.st.open = {0: true, 1: true, 2: true, 3: true}; __t.go('plan')")
    for _ in range(20):
        if "Kama Sutra Striptease" in page.inner_text("#view"):
            break
        page.wait_for_timeout(300)
    view = page.inner_text("#view")
    ok("Kama Sutra Striptease" in view and "⟦" not in view, "after reopening, the names are fetched and shown")
    n1 = sum(len(c) for c in names_calls)
    ok(names_calls and all(len(c) <= 25 for c in names_calls), f"names are asked for in batches ({[len(c) for c in names_calls]})")
    for _ in range(3):
        page.evaluate("__t.render()")
    page.wait_for_timeout(300)
    ok(sum(len(c) for c in names_calls) == n1, "each place is looked up once per session, not on every screen")
    href = page.evaluate("[...document.querySelectorAll('a[href*=\"google.com/maps\"]')].map(a => a.href).join(' ')")
    ok("%E2%9F%A6" not in href, "Google Maps links carry the real name, not the ID marker")
    saved2 = page.evaluate("Object.values(localStorage).join(' ')")
    ok(not any(n in saved2 for n in GNAMES), "saving again still keeps no names")

    # past 30 days: Google positions are dropped from what's saved
    page.evaluate("__t.st.gAt = Date.now() - 31 * 864e5; __t.render()")
    page.wait_for_timeout(200)
    old = page.evaluate("(() => { const s = JSON.parse(localStorage.getItem('hurrah-proto-v3')); let n = 0; const w = x => { if (!x || typeof x !== 'object') return; if (Array.isArray(x)) return x.forEach(w); const id = (x.t && x.t['hurrah:g']) || (typeof x.g === 'string' && x.g); if (id && (x.ll || x.lat != null)) n++; for (const k in x) w(x[k]); }; w(s); return n; })()")
    ok(old == 0, f"after 30 days no Google positions are saved ({old} left)")

    # when the lookup can't answer (daily limit), the row says so in plain words
    mode["names"] = "capped"
    page.goto(page.url)
    page.wait_for_timeout(800)
    page.evaluate("__t.ACT.resumeGo && __t.ACT.resumeGo()"); page.wait_for_timeout(300)  # the prototype opens on welcome (10 Dec)
    page.evaluate("__t.st.secOpen = Object.assign({}, __t.st.secOpen, {itin: true}); __t.st.open = {0: true, 1: true, 2: true, 3: true}; __t.go('plan')")
    page.wait_for_timeout(1500)
    view = page.inner_text("#view")
    ok("a place on Google Maps" in view and "⟦" not in view, "past the daily limit: \"a place on Google Maps\", never the marker")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\n" + ("All passed" if not fails else f"{len(fails)} failed"))
sys.exit(1 if fails else 0)
