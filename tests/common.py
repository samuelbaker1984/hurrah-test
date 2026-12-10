"""Shared Playwright helpers for the hurrah prototype tests.

Run from the repo root: python3 -m http.server 8765 --bind 127.0.0.1 (in the background),
then python3 tests/regression.py. Uses /usr/bin/google-chrome at phone size 390x844.

All outside requests are blocked or mocked, so no test ever writes to the
feedback sheet (Google Form) or hits the map servers.
"""
import json
import re
from urllib.parse import urlparse, parse_qs

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8765/index.html"
CHROME = "/usr/bin/google-chrome"

# A few fake map results so live searches return something.
FAKE = [
    ("The Old Bell", "pub", 0.001, 0.002),
    ("Grand Hotel", "hotel", 0.002, -0.001),
    ("Riverside Kitchen", "restaurant", -0.002, 0.001),
    ("Axe Arena", "leisure", 0.003, 0.003),
    ("Cookery School", "school", -0.001, -0.003),
    ("Canal Cruises", "tourism", 0.0015, -0.002),
    ("Night Club One", "nightclub", -0.003, 0.002),
    ("Spa House", "spa", 0.0025, 0.0005),
]


def nominatim(route):
    url = route.request.url
    q = parse_qs(urlparse(url).query)
    text = (q.get("q") or [""])[0]
    lat, lon = 51.5072, -0.1276
    out = []
    if q.get("viewbox") or len(text.split()) <= 6:
        for i, (n, t, dy, dx) in enumerate(FAKE):
            out.append({
                "place_id": 1000 + i, "lat": str(lat + dy), "lon": str(lon + dx),
                "display_name": f"{n}, London, England, United Kingdom",
                "name": n, "type": t, "class": "amenity", "importance": 0.5,
                "address": {"city": "London", "country": "United Kingdom", "country_code": "gb"},
            })
    # A plain place-name lookup (no viewbox): return the town itself.
    if not q.get("viewbox"):
        out = [{
            "place_id": 1, "lat": str(lat), "lon": str(lon),
            "display_name": f"{text.title()}, England, United Kingdom",
            "name": text.title(), "type": "city", "class": "place", "importance": 0.8,
            "address": {"city": text.title(), "country": "United Kingdom", "country_code": "gb"},
        }] + out
    route.fulfill(status=200, content_type="application/json", body=json.dumps(out))


def block(route):
    route.abort()


import os
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "index.html")
HOOK = ("window.__t = { get st() { return st; }, set st(v) { st = v; }, ACT, fb, render, go, back, tabTo, "
        "homeScreen, sCur, scrName, R, SH, parse, effD, mustDef, mustClear, mustOpt, readChat, me, kBal, kAsk, kittyIn, PN, sheet, DAYS, dayItems, allItems, share, spareNow, addSearch, moreIdeas, townLL, mustOpt, aiMust, depOf, depLines, feeWhen, balOf, PAYS, saving, kIn, kPaid, total, item, settleOpen, ND, totalFirm, kitPick, C, bkState, timeOk, itTime, realG, invitePublic, memAt, INV, answeredN, pollList, N, flPart, dayItems };\n")


def serve_index(route):
    """Serve the working copy with a test-only hook that exposes the app's internals.
    The shipped file is not changed: the main script is one block, so its
    variables are otherwise out of reach."""
    html = open(REPO, encoding="utf-8").read()
    i = html.rfind("render(); fit();\n}")
    assert i > 0, "hook point not found"
    html = html[:i] + HOOK + html[i:]
    route.fulfill(status=200, content_type="text/html; charset=utf-8", body=html)


def new_page(p, w=390, h=844, storage_clear=True):
    browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                              is_mobile=True, has_touch=True)
    ctx.route(re.compile(r".*127\.0\.0\.1:8765/(index\.html)?(\?.*)?$"), serve_index)
    ctx.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), nominatim)
    ctx.route(re.compile(r".*(overpass|docs\.google\.com|google\.com/forms|open-meteo).*"), block)
    # our server functions (Google place search, AI reader): "not set up" unless a test fakes them, so the fallbacks are tested
    ctx.route(re.compile(r".*supabase\.co/functions/v1/.*"), lambda route: route.fulfill(status=503, content_type="application/json", body='{"error":"not set up","setup":true}', headers={"Access-Control-Allow-Origin": "*"}))
    page = ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append("console: " + m.text) if m.type == "error" and "net::ERR" not in m.text and "Failed to load resource" not in m.text else None)
    page.goto(BASE)
    if storage_clear:
        page.evaluate("localStorage.clear()")
        page.goto(BASE)
    page.wait_for_timeout(400)
    return browser, page, errors


def screen(page):
    return page.evaluate("__t.st.screen")


def tap(page, selector, nth=0, wait=250):
    el = page.locator(selector).nth(nth)
    el.scroll_into_view_if_needed()
    el.click()
    page.wait_for_timeout(wait)
