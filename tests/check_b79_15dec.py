"""B79 (Samuel, 15 Dec 19:31: Playa d'en Bossa gave "We couldn't find places… just now"): a beach or resort area that the map data
doesn't class as a town still gets a plan around its position; if the place can't be found at all, one quiet retry and then the plan,
never the error page; no double-escaped names ("d&#39;en")."""
import sys, json
from common import new_page, sync_playwright, tap

fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

BR = "Hen do in Playa d'en Bossa, Spain, in August, 10 of us, 2 nights, £500 each including flights. Superclub night and karaoke."
BEACH = [{"lat": "38.8858", "lon": "1.4100", "class": "natural", "type": "beach", "importance": 0.42, "display_name": "Platja d'en Bossa, Sant Josep de sa Talaia, Illes Balears, España", "address": {"country_code": "es"}}]

def run(p, answer):
    b, page, errs = new_page(p, 360, 800)
    page.route("**/nominatim.openstreetmap.org/**", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(answer), headers={"Access-Control-Allow-Origin": "*"}))
    tap(page, '[data-go="brief"]'); page.fill("#notes", BR); page.wait_for_timeout(400)
    tap(page, "#buildBtn", wait=1500)
    if page.locator('[data-act="honPick"]').count(): tap(page, '[data-act="honPick"][data-arg="0"]')
    # the word reader can't place it (the AI does), so set it as the AI would
    page.evaluate("(() => { const d = __t.st.d; d.where = \"Playa d'en Bossa\"; d.country = 'Spain'; d.cityGuess = false; d.whereOk = true; d.whereNew = true; d.whereFound = null; d.uk = false; __t.render(); })()")
    page.wait_for_timeout(300)
    tap(page, '[data-act="toPlan"]', wait=600)
    if page.locator('[data-act="flLater"], [data-act="flBuild"]').count(): tap(page, '[data-act="flLater"], [data-act="flBuild"]', wait=600)
    seen_err = False; page.srchmax = 0
    for _ in range(200):
        page.srchmax = max(page.srchmax, page.evaluate("__t.st.srch || 0"))
        t = page.inner_text('#view')
        if "couldn’t find places" in t or "Build a rough plan anyway" in t: seen_err = True
        if page.evaluate("__t.st.screen") == 'plan': break
        page.wait_for_timeout(300)
    return b, page, errs, seen_err

with sync_playwright() as p:
    b, page, errs, seen = run(p, BEACH)
    ok(page.evaluate("__t.st.screen") == 'plan' and page.evaluate("__t.st.found && __t.st.found.place") == "Playa d'en Bossa", f"a beach with a position gets a plan there ({page.evaluate('__t.st.screen')}, {page.evaluate('__t.st.found && __t.st.found.place')})")
    ok(not seen, "no 'We couldn't find places' page")
    ok(page.srchmax >= 1, f"the beach's position was used: the search went on past finding the place (step {page.srchmax}; the test blocks the place data after that)")
    ok("&#39;" not in page.inner_text('#view'), "no '&#39;' in the plan")
    b.close()
    b, page, errs2, seen = run(p, [])
    ok(page.evaluate("__t.st.screen") == 'plan', f"a place the map can't find at all still gets a plan after a quiet retry ({page.evaluate('__t.st.screen')})")
    ok(not seen, "and never the error page")
    ok("&#39;" not in page.inner_text('#view') and "d'en Bossa" in page.inner_text('#view'), "the name shows as typed, without '&#39;'")
    ok(not errs and not errs2, f"no console errors ({(errs + errs2)[:2]})")
    b.close()
print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
