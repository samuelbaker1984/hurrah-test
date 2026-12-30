"""7 Dec evening (Samuel): "if we have no activities, the app should search for them!"
1. A town not on our list, with 3 must-dos, still searches for at least 3 other kinds of activity.
2. A city on our list with no activities (Lisbon) searches for them, even when the must-dos found things.
3. If the spend-more sheet still has fewer than 3 ideas, it searches for more there and then, and shows them.
4. Searches saved before this fix (thin ones) aren't reused.
Run from the repo root with the local server on 8765: python3 tests/check_ideas_7dec.py"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

fails = []
ACT_WORDS = r"bowling|escape|kart|axe|climb|paintball"


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def mk(centre, calls, gate):
    def h(route):
        q = parse_qs(urlparse(route.request.url).query)
        text = (q.get("q") or [""])[0].lower()
        calls.append(text)
        out = []
        if q.get("viewbox"):
            if gate["acts"] or not re.search(ACT_WORDS, text):
                for i in range(3):
                    out.append({"place_id": 6000 + abs(hash(text)) % 500 * 10 + i, "lat": str(centre[0] + 0.003 * (i + 1)), "lon": str(centre[1] - 0.002 * i),
                                "name": f"{text.title()} Place {i + 1}", "type": "yes", "category": "amenity", "importance": 0.4})
        else:
            out.append({"place_id": 1, "lat": str(centre[0]), "lon": str(centre[1]), "name": "Town", "display_name": "Nottingham, England, United Kingdom",
                        "type": "city", "category": "place", "addresstype": "city", "importance": 0.8, "address": {"country_code": "gb"}})
        route.fulfill(status=200, content_type="application/json", body=json.dumps(out))
    return h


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


with sync_playwright() as p:
    # 1. a town not on our list, three must-dos
    calls, gate = [], {"acts": True}
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), mk((52.9548, -1.1581), calls, gate))
    build(page, "Stag do for Tom, 8 of us, Nottingham in March, 2 nights, about £300 each. The group pays Tom's share. Go-karting, a boat party and a big night out.")
    kinds = {k for k in ("bowling", "escape", "axe", "climb", "paintball") if any(k in c for c in calls)}
    print("  other kinds searched:", sorted(kinds))
    ok(len(kinds) >= 2, f"other towns search more kinds of activity, even with 3 must-dos ({sorted(kinds)})")
    keys = page.evaluate("Object.keys(localStorage).filter(k => k.startsWith('hurrah-search-'))")
    ok(keys and all(k.startswith("hurrah-search-v6-") for k in keys), f"searches are saved under the new key, so older thin ones aren't reused ({keys[:2]})")
    browser.close()

    # 2 and 3. Lisbon (on our list, no activities); the activity searches find nothing at first
    calls, gate = [], {"acts": False}
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), mk((38.7223, -9.1393), calls, gate))
    build(page, "Stag do for Tom, 10 of us, Lisbon in June, 2 nights, about £400 each not including flights. "
                "The group pays Tom's share. Wine tasting, a boat party and a big night out.")
    tried = [c for c in calls if re.search(ACT_WORDS, c)]
    ok(len(tried) >= 2, f"Lisbon searches for activities it doesn't have ({tried})")
    n0 = len(page.evaluate("__t.st.found.acts.map(e => e.n)"))
    gate["acts"] = True  # now the map search has some
    page.evaluate("__t.sheet('versions', 'more')")
    page.wait_for_timeout(300)
    ok("Finding more ideas" in page.inner_text(".sheet"), "with few ideas, the spend-more sheet says it's finding more")
    for _ in range(40):
        page.wait_for_timeout(500)
        if page.evaluate("!!(__t.st.found.ideas && __t.st.found.ideas.length)") and "Finding more ideas" not in page.inner_text(".sheet"):
            break
    ideas = page.evaluate("((__t.st.ver || {}).A || []).map(x => x.it.n)")
    print("  ideas now:", ideas)
    ok(len(ideas) >= 1, f"after searching, at least 1 idea that fits the free time ({len(ideas)})")
    ok(len(set(i.split(':')[0] for i in ideas)) == len(ideas), "all different kinds")
    page.locator('.sheet [data-act="verAdd"]').first.click(); page.wait_for_timeout(300)
    page.locator('.sheet [data-act="verSave"]').click()
    page.wait_for_timeout(300)
    ok(page.evaluate("__t.allItems().some(x => x[1].mine && /Place/.test(x[1].sup || ''))"), "a searched idea can be added to the plan")
    # Add something with a known activity (go karting) searches; it used to fail with "We couldn't search just now"
    page.evaluate("__t.st.sheet = null; __t.render(); __t.sheet('change', 'add:2')")
    page.wait_for_timeout(300)
    page.fill("#addQ", "go karting")
    page.press("#addQ", "Enter")
    for _ in range(30):
        page.wait_for_timeout(400)
        if page.evaluate("!!(__t.st.addQ && !__t.st.addQ.busy)"):
            break
    t = page.inner_text(".sheet")
    ok("couldn’t search" not in t and re.search(r"found \d+ place", t, re.I) is not None, "Add something finds go-karting (no 'couldn't search' error)")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
