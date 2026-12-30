"""7 Dec evening (Samuel): our own list first, then search only for what it's short of; never a thin plan.
Krakow's list has no activities in town, so the plan searches for a few nearby (and nothing else it
already has), keeps the results, and a second Krakow plan needs no searching at all.
Run from the repo root with the local server on 8765: python3 tests/check_gap_7dec.py"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

fails = []
calls = []
KRK = (50.0647, 19.945)


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def krakow(route):
    q = parse_qs(urlparse(route.request.url).query)
    text = (q.get("q") or [""])[0]
    calls.append(text)
    out = []
    if q.get("viewbox"):
        for i in range(3):
            out.append({"place_id": 5000 + len(calls) * 10 + i, "lat": str(KRK[0] + 0.004 * (i + 1)), "lon": str(KRK[1] - 0.003 * i),
                        "name": f"{text.title()} Krakow {i + 1}", "type": "yes", "category": "leisure", "importance": 0.4})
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
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count():
        tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    for _ in range(60):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(300)


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), krakow)
    brief = "Stag do for Tom, 10 of us, Krakow in June, 3 nights, about £400 each not including flights. The group pays Tom's share."
    build(page, brief)
    n1 = len(calls)
    print("  searches:", calls)
    ok(1 <= n1 <= 8, f"Krakow searched only for what our list is short of ({n1} searches; 16 Dec B122 adds a hostel and an apartment search when the list has none)")
    ok(not any(c in ("hotel", "bar", "cafe") for c in calls), "no searches for stays, bars or cafés, which our list already has")
    acts = page.evaluate("Object.entries(__t.st.swaps).filter(([k, x]) => x && x.found && x.i === 'bolt' && !x.must && !(__t.st.removed || {})[k]).map(([k, x]) => [x.sup, x.s])")
    print("  activities:", acts)
    ok(any("Krakow" in (a[0] or "") for a in acts), "the plan uses activities found by the search")
    kinds = [re.sub(r" Krakow \d+$", "", a[0] or "") for a in acts]
    ok(len(kinds) == len(set(kinds)), f"no activity type twice in one weekend ({kinds})")
    ok(all("taxi" not in (a[1] or "") or int(re.search(r"(\d+) min", a[1]).group(1)) <= 30 for a in acts), "activities in the plan are within about 30 minutes of the stay")
    # a second Krakow plan uses what was found before
    page.evaluate("__t.ACT.restart()")
    page.wait_for_timeout(300)
    page.goto(page.url)
    page.wait_for_timeout(400)
    build(page, brief)
    ok(len(calls) == n1, f"a second Krakow plan didn't search again ({len(calls) - n1} new searches)")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
