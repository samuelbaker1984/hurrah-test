"""7 Dec evening (Samuel): "Search does something too quick to notice, then I'm back on the same page."
The phone keyboard showed a Search key that did nothing. Now the keyboard key searches, the keyboard closes,
and results arrive under a clear "Found N places" heading, without repeating the nearby list.
Run from the repo root with the local server on 8765: python3 tests/check_enter_7dec.py"""
import json
import re
import sys
from urllib.parse import urlparse, parse_qs

from common import new_page, sync_playwright, tap

fails = []
calls = []
NOT = (52.9548, -1.1581)


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        fails.append(m)


def h(route):
    q = parse_qs(urlparse(route.request.url).query)
    text = (q.get("q") or [""])[0].lower()
    calls.append(text)
    out = []
    if q.get("viewbox"):
        if "bowling" in text:
            out.append({"place_id": 8999, "lat": str(NOT[0] + 0.001), "lon": str(NOT[1]), "name": "Nottingham Proprietary Bowling Green",
                        "type": "bowling_green", "category": "leisure", "importance": 0.5})
        for i in range(3):
            out.append({"place_id": 9000 + len(calls) * 10 + i, "lat": str(NOT[0] + 0.003 * (i + 1)), "lon": str(NOT[1] - 0.002 * i),
                        "name": f"{text.title()} Nottingham {i + 1}", "type": "yes", "category": "amenity", "importance": 0.4})
    else:
        out.append({"place_id": 1, "lat": str(NOT[0]), "lon": str(NOT[1]), "name": "Nottingham", "display_name": "Nottingham, England, United Kingdom",
                    "type": "city", "category": "place", "addresstype": "city", "importance": 0.8, "address": {"country_code": "gb"}})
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
    for _ in range(200):
        if page.locator('[data-act="save"]').count():
            break
        page.wait_for_timeout(400)


def wait_done(page, key):
    for _ in range(40):
        page.wait_for_timeout(400)
        if page.evaluate(f"!!(__t.st.{key} && !__t.st.{key}.busy)"):
            return


with sync_playwright() as p:
    browser, page, errs = new_page(p)
    page.context.route(re.compile(r".*nominatim\.openstreetmap\.org.*"), h)
    build(page, "Stag do for Tom, 8 of us, Nottingham in March, 2 nights, about £300 each. Go-karting.")
    # 1. change a place: type, then the keyboard's Search key
    page.evaluate("__t.sheet('pedit', 'quad')")
    page.wait_for_timeout(500)
    if not page.locator("#psQ").count():
        page.locator(".sheet button", has_text=re.compile("Find another (place|thing to do|event)")).first.click()  # item 497 (13 Dec): activities say "Find another thing to do"
        page.wait_for_timeout(400)
        if not page.locator("#psQ").count() and page.locator(".sheet button", has_text="Search by name").count():  # B149 (16 Dec): Change opens tabs; "Search by name" opens the search
            page.locator(".sheet button", has_text="Search by name").first.click(); page.wait_for_timeout(300)
        if not page.locator("#psQ").count() and page.locator(".sheet button", has_text="Search places by name").count():
            page.locator(".sheet button", has_text="Search places by name").first.click(); page.wait_for_timeout(300)
    n0 = len(calls)
    page.fill("#psQ", "indoor karting")
    page.press("#psQ", "Enter")
    wait_done(page, "ps")
    ok(len(calls) > n0 and "karting" in " ".join(calls[n0:]), f"the keyboard's Search key searches online ({calls[n0:]})")
    txt = page.inner_text(".sheet")
    ok(re.search(r"Found \d+ places? for “indoor karting”", txt, re.I) is not None, "results come under a clear 'Found N places' heading")
    ok(page.evaluate("document.activeElement && document.activeElement.id") != "psQ", "the keyboard closes so the results can be seen")
    res = page.evaluate("__t.st.ps.res.map(x => x.sup || x.n)")
    near = page.evaluate("(__t.st.sugs || []).map(x => x.sup || x.n)")
    ok(not set(res) & set(near), "the nearby list doesn't repeat the results")
    page.locator('.sheet [data-act="pickPs"]').first.click()
    page.wait_for_timeout(400)
    ok("Nottingham" in (page.evaluate("__t.st.swaps.quad.sup") or ""), "tapping a result puts it in the plan")
    # 2. add something: same key
    page.evaluate("__t.sheet('change', 'add:1')")
    page.wait_for_timeout(500)
    n1 = len(calls)
    page.fill("#addQ", "mini golf")
    page.press("#addQ", "Enter")
    wait_done(page, "addQ")
    ok(len(calls) > n1, f"the keyboard's Search key searches when adding something ({calls[n1:]})")
    ok(re.search(r"Found \d+ places?", page.inner_text(".sheet"), re.I) is not None, "added-thing results come under a 'Found' heading")
    # 3. the on-screen button still works
    k2 = page.evaluate("['aft', 'free', 'quad'].find(k => __t.item(k) && !(__t.st.removed || {})[k]) || __t.allItems().find(([k, it]) => it && ['bolt', 'star', 'spark'].includes(it.i))[0]")  # rec 29 (25 Dec): with the kitty counted, fitting the budget can take the afternoon out
    page.evaluate(f"__t.sheet('pedit', {k2!r})")
    page.wait_for_timeout(500)
    if not page.locator("#psQ").count():
        page.locator(".sheet button", has_text=re.compile("Find another (place|thing to do|event)")).first.click()  # item 497 (13 Dec): activities say "Find another thing to do"
        page.wait_for_timeout(400)
        if not page.locator("#psQ").count() and page.locator(".sheet button", has_text="Search by name").count():  # B149 (16 Dec): Change opens tabs; "Search by name" opens the search
            page.locator(".sheet button", has_text="Search by name").first.click(); page.wait_for_timeout(300)
        if not page.locator("#psQ").count() and page.locator(".sheet button", has_text="Search places by name").count():
            page.locator(".sheet button", has_text="Search places by name").first.click(); page.wait_for_timeout(300)
    n2 = len(calls)
    page.fill("#psQ", "escape room")
    page.locator('.sheet [data-act="psGo"]').click()
    wait_done(page, "ps")
    ok(len(calls) > n2 and "found" in page.inner_text(".sheet").lower(), "the Search button still searches")
    n3 = len(calls)
    page.fill("#psQ", "bowling")
    page.press("#psQ", "Enter")
    wait_done(page, "ps")
    names = page.evaluate("__t.st.ps.res.map(x => x.sup || x.n)")
    ok(len(calls) > n3 and names and not any("Green" in n for n in names), f"a lawn bowls green isn't offered as bowling ({names})")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
