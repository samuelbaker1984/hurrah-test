"""7 Dec evening (Samuel): a lawn bowls green is not bowling. And a plain "big night out" is always "on the night", never "Not found" or "Price to come".
Only a night out with a specific ask (a strip club, a cocktail bar table...) is searched for as its own thing.
Run from the repo root with the local server on 8765: python3 tests/check_night_7dec.py"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

fails = []
NOT = (52.9548, -1.1581)


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def mk(no_clubs, empty):
    def handler(route):
        q = parse_qs(urlparse(route.request.url).query)
        text = (q.get("q") or [""])[0].lower()
        out = []
        if q.get("viewbox") and not (no_clubs and "club" in text) and not (empty and re.search(r"club|bar|pub|night", text)):
            if "bowling" in text:
                out.append({"place_id": 6999, "lat": str(NOT[0] + 0.001), "lon": str(NOT[1]), "name": "Nottingham Proprietary Bowling Green",
                            "type": "bowling_green", "category": "leisure", "importance": 0.5})
            for i in range(3):
                out.append({"place_id": 7000 + hash(text) % 1000 * 10 + i, "lat": str(NOT[0] + 0.003 * (i + 1)), "lon": str(NOT[1] - 0.002 * i),
                            "name": f"{text.title()} Nottingham {i + 1}", "type": "yes", "category": "amenity", "importance": 0.4})
        elif not q.get("viewbox"):
            out.append({"place_id": 1, "lat": str(NOT[0]), "lon": str(NOT[1]), "name": "Nottingham", "display_name": "Nottingham, England, United Kingdom",
                        "type": "city", "category": "place", "addresstype": "city", "importance": 0.8, "address": {"country_code": "gb"}})
        route.fulfill(status=200, content_type="application/json", body=json.dumps(out))
    return handler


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
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count():
        tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(200):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(400)


GET = "(() => { const all = Object.values(__t.st.swaps).concat(Object.values(__t.st.added || {}).flat()); const m = all.find(x => x && x.must && /night out/i.test(x.n)); return m ? {n:m.n, s:m.s, nf:!!m.nf, ph:!!m.ph, kitty:!!m.kitty} : null; })()"

with sync_playwright() as p:
    for label, no_clubs, empty in [("no clubs found", True, False), ("no bars, pubs or clubs found", True, True)]:
        browser, page, errs = new_page(p)
        page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), mk(no_clubs, empty))
        build(page, "Stag do for Tom, 8 of us, Nottingham in March, 2 nights, about £300 each. Go-karting and a big night out on the Saturday.")
        m = page.evaluate(GET)
        print(f"  [{label}]", m)
        ok(m is not None, f"[{label}] the big night out is in the plan")
        if m:
            ok(not m["nf"] and not m["ph"], f"[{label}] it never says Not found")
            ok(m["kitty"], f"[{label}] it's paid on the night")
        greens = page.evaluate("JSON.stringify(__t.st.found || {}).includes('Bowling Green')")
        ok(not greens, f"[{label}] a lawn bowls green is never offered as bowling")
        body = page.inner_text("#app")
        ok("Price to come" not in body or "night out" not in body.split("Price to come")[0][-120:].lower(), f"[{label}] no 'Price to come' on the night out")
        ok(not errs, f"[{label}] no page errors {errs[:3]}")
        browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
