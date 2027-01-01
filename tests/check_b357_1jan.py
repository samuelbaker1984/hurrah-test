"""B357 (Samuel, 1 Jan 2027, 22:28): the prototype's part. Logging out still logs out at once here, and only marks someone as logged out
once it has happened when the app's own log-out takes its time. B354.7: Try again on flight prices says when it still can't get them.
The app's part (Stay logged in, no signal) is in the app's tests/e2e_stuck.py."""
import json
import re

from common import new_page, sync_playwright

fails = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


with sync_playwright() as p:
    b, page, errs = new_page(p)
    S = {"body": {"ok": False, "why": "down"}, "n": 0, "abort": False}

    def flights(r):
        S["n"] += 1
        if S["abort"]:
            return r.abort("internetdisconnected")
        r.fulfill(status=200, content_type="application/json", body=json.dumps(S["body"]), headers={"Access-Control-Allow-Origin": "*"})
    page.route(re.compile(r".*functions/v1/flights.*"), flights)
    page.evaluate("__t.ACT.timeTo(2)"); page.wait_for_timeout(400)
    page.evaluate("__t.st.d.where = 'Majorca'; __t.st.city = 'London'; __t.st.citySet = true; __t.st.airport = 'Any'; __t.st.flights = null; __t.st.flChosen = null; __t.render()")
    page.evaluate("Object.keys(__t.FLC).forEach(k => delete __t.FLC[k]); __t.go('flights')"); page.wait_for_timeout(700)
    v = lambda: page.inner_text("#view").replace("’", "'")
    still = lambda: page.locator("[data-flstill]").inner_text().replace("’", "'") if page.locator("[data-flstill]").count() else ""
    ok("Live prices aren't available just now" in v() and not still(), "First try: says there are no live prices, and nothing about trying again")
    for name, ab in (("our server fails at once", False), ("no signal", True)):
        S["abort"] = ab; n = S["n"]
        page.locator('#view [data-act="flRetry"]').click(); page.wait_for_timeout(250); mid = v()
        page.wait_for_timeout(900); a = still()
        ok("Checking today's prices" in mid and S["n"] == n + 1, f"{name}: Try again shows it's trying")
        ok("still can't get them" in a and re.search(r"\d\d:\d\d", a), f"{name}: then says it still can't get them ({a!r})")
        ok(page.locator('#view [data-act="flRetry"]').count() == 1, f"{name}: and Try again is still there")
        first = a
        page.wait_for_timeout(1100); page.locator('#view [data-act="flRetry"]').click(); page.wait_for_timeout(1100)
        ok(still() and still() != first, f"{name}: a second try shows it happened too")
    for w in (320, 360, 390):
        page.set_viewport_size({"width": w, "height": 740}); page.wait_for_timeout(200)
        ok(page.evaluate("(() => { const e = document.querySelector('[data-flstill]'), r = e.getBoundingClientRect(); return r.right <= innerWidth && e.scrollWidth <= e.clientWidth + 1; })()"), f"The message fits at {w} wide")
    S.update(abort=False, body={"ok": False, "why": "none"}); page.locator('#view [data-act="flRetry"]').click(); page.wait_for_timeout(1100)
    ok("No flights found for these dates" in v() and not still(), "An answer with no flights says that instead")

    # log out
    page.evaluate("__t.st.signed = true; __t.sheet('logoutQ')"); page.wait_for_timeout(300); page.locator('.sheet [data-act="signOut"]').click(); page.wait_for_timeout(300)
    ok(page.evaluate("!__t.st.signed && __t.st.screen === 'start'"), "Log out logs out at once in the prototype")
    src = open("index.html", encoding="utf-8").read()
    ok("ACT.signOut = (...a) => { st.signed = false;" not in src, "Nobody is marked as logged out on the first tap")
    ok(not errs, f"No page errors {errs[:3]}")
    b.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
raise SystemExit(1 if fails else 0)
