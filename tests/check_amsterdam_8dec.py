"""8 Dec, Samuel's Amsterdam test (hen do), 6 changes:
1. Pick the vibe: "More vibes" only showed a message. Now it shows the other vibes (Sport or Pamper, Culture, Chilled)
   to pick, and the sheet says "For a hen do", not "For a hen".
2. Add something, "Canal tour": all 8 places said "Free". Now a place with no price shows an estimate for that kind of
   thing, marked "est.", and only a really free place (a park, a beach) says "Free". The plan uses the same figure.
3-4. Save, email and code screens say why, and what happens next.
5. Pick the dates: "Or pick your own dates" opens a calendar that marks the plan's number of nights.
6. Invite: the organiser can write their own message; ours is the default.
The AI and Google server functions are faked; Amsterdam comes from our place list.
Run from the repo root with the local server on 8765: python3 tests/check_amsterdam_8dec.py [--shots]"""
import json
import re
import sys

from common import new_page, sync_playwright, tap

SHOTS = "--shots" in sys.argv
fails = []
CORS = {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "*"}
U = {"theme": "hen do", "where": {"asked": "Amsterdam", "level": "city", "fits": True, "note": "", "suggestions": []},
     "musts": [], "ideas": [], "questions": []}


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
    lat, lon = b.get("lat"), b.get("lon")
    if "canal" in q:
        names = ["Lovers Canal Cruises", "Blue Boat Company", "Those Dam Boat Guys", "Flagship Amsterdam", "Stromma Canal Cruise", "Rederij Kooij", "Amsterdam Boat Center", "Pure Boats"]
        out = [{"id": f"g-canal-{i}", "name": n, "lat": lat + 0.001 * (i + 1), "lon": lon, "types": ["tourist_attraction", "boat_tour_agency"], "type": "tourist_attraction"} for i, n in enumerate(names)]
    elif "park" in q:
        out = [{"id": f"g-park-{i}", "name": n, "lat": lat + 0.002 * (i + 1), "lon": lon, "types": ["park"], "type": "park"} for i, n in enumerate(["Vondelpark", "Westerpark", "Oosterpark"])]
    elif "hat" in q:
        out = [{"id": f"g-hat-{i}", "name": n, "lat": lat + 0.002 * (i + 1), "lon": lon, "types": ["store"], "type": "store"} for i, n in enumerate(["Hats and Co", "The Hat Shop", "Mad Hatters"])]
    else:
        out = []
    for x in out:
        x.update({"address": "Amsterdam", "maps": ""})
    route.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"places": out, "source": "google"}))


BRIEF = "Hen do for Sophie, 10 of us, Amsterdam in October, 2 nights, about £300 each."


def build(p):
    browser, page, errs = new_page(p)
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


def sheet_text(page):
    return page.inner_text(".sheet") if page.locator(".sheet").count() else ""


def add_search(page, q, di=1):
    page.evaluate(f"__t.st.addQ = null; __t.sheet('change', 'add:{di}')")
    page.wait_for_timeout(300)
    page.fill("#addQ", q)
    tap(page, '[data-act="addGo"]', wait=300)
    for _ in range(40):
        if page.evaluate("!!(__t.st.addQ && (__t.st.addQ.res || __t.st.addQ.err))"):
            break
        page.wait_for_timeout(300)
    page.wait_for_timeout(300)
    return page.evaluate("(__t.st.addQ && __t.st.addQ.res) || []")


with sync_playwright() as p:
    browser, page, errs = build(p)
    ok(page.evaluate("__t.st.d.type") == "hen", "the brief is a hen do")

    # 1. vibes
    page.evaluate("__t.sheet('vibe')")
    page.wait_for_timeout(300)
    t = sheet_text(page)
    ok("for a hen do in amsterdam" in t.lower() and "for a hen in" not in t.lower(), f"the vibe sheet says 'For a hen do in Amsterdam' ({t[:160]!r})")
    ok(page.locator('[data-act="vibeMore"]').count() == 1 and page.locator("[data-toast*='More vibes']").count() == 0, "More vibes is a button that opens the list, not a message")
    tap(page, '[data-act="vibeMore"]', wait=300)
    more = page.locator('#vibeMore [data-act="vibe"]')
    labels = [more.nth(i).get_attribute("aria-label") for i in range(more.count())]
    ok(labels == ["Sport", "Culture", "Chilled"], f"for a hen do, More vibes offers Sport, Culture and Chilled ({labels})")
    tap(page, '#vibeMore [data-arg="culture"]', wait=300)
    ok(page.evaluate("__t.st.d.vibe") == "culture", "Culture can be picked")
    page.evaluate("__t.sheet('vibe')")
    page.wait_for_timeout(300)
    ok(page.locator('#vibeMore [data-arg="culture"]').count() == 1, "with Culture picked, the sheet opens with More vibes showing")
    if SHOTS:
        page.screenshot(path="/tmp/ams_vibes.png")
    page.evaluate("__t.st.sheet = null; __t.render()")

    # 2. prices in Add something
    page.evaluate("__t.st.flex = 2")
    res = add_search(page, "Canal tour")
    t = sheet_text(page)
    ok(len(res) == 8, f"8 canal tour places found ({len(res)})")
    rows = page.locator('.sheet [data-act="addPick"] .price')
    prices = [rows.nth(i).inner_text().strip() for i in range(rows.count())]
    ok(prices and all(x == "£20 est." for x in prices), f"every canal tour shows an estimate, marked est. ({prices[:3]})")
    ok("Free" not in " ".join(prices), "none says Free")
    ok("Prices marked est." in t, "the sheet says what est. means")
    if SHOTS:
        page.screenshot(path="/tmp/ams_canal.png")
    tap(page, '[data-act="addPick"][data-arg="0"]', wait=400)
    its = page.evaluate("__t.allItems().map(([k, it]) => ({k, n: it.n, p: it.p, kitty: !!it.kitty, nf: !!it.nf, free: !!it.free, own: !!it.own}))")
    canal = [x for x in its if "Lovers Canal Cruises" in x["n"]]
    ok(canal and canal[0]["p"] == 20, f"in the plan the canal tour costs the same £20 it showed ({canal[:1]})")
    zero = [x for x in its if x["p"] == 0 and not x["kitty"] and not x["nf"] and not x["free"] and not x["own"]]
    ok(not zero, f"nothing in the plan is priced at £0 unless it's really free ({zero[:3]})")
    page.evaluate("__t.st.secOpen = Object.assign({}, __t.st.secOpen, {itin: true}); __t.st.sheet = null; __t.render()")
    page.wait_for_timeout(200)
    for i in range(page.locator('[data-act="day"][aria-expanded="false"]').count()):
        tap(page, '[data-act="day"][aria-expanded="false"]')
    row = page.locator(f'#view [data-sheet="pedit"][data-arg="{canal[0]["k"]}"]') if canal else None
    ok(row is not None and row.count() and "£20" in row.inner_text(), "the plan row shows the same £20")
    free_rows = [page.locator('#view [data-sheet="pedit"]').nth(i).inner_text() for i in range(page.locator('#view [data-sheet="pedit"]').count())]
    free_rows = [r.replace("\n", " ") for r in free_rows if re.search(r"\bFree\b", r) and "Free day" not in r and "Free morning" not in r and "Beach" not in r and "Free · our pick" not in r and "Our pick" not in r and "near your stay" not in r and "Free · near your stay" not in r]  # B23 (15 Dec): free things we add are really free; B185/B238: a free afternoon named from the live search near the stay
    ok(not free_rows, f"no plan row says Free unless it is ({free_rows[:2]})")

    res = add_search(page, "hat shopping")
    rows = page.locator('.sheet [data-act="addPick"] .price')
    prices = [rows.nth(i).inner_text().strip() for i in range(rows.count())]
    ok(prices and all(x == "£25 est." for x in prices), f"something we don't recognise gets a general estimate ({prices[:3]})")
    res = add_search(page, "picnic in the park")
    rows = page.locator('.sheet [data-act="addPick"] .price')
    prices = [rows.nth(i).inner_text().strip() for i in range(rows.count())]
    ok(prices and all(x == "Free" for x in prices), f"a picnic in a park is really free, so it says Free ({prices[:3]})")
    page.evaluate("__t.st.sheet = null; __t.st.addQ = null; __t.st.flex = 1; __t.render()")

    # 3-4. save, email and code
    tap(page, '[data-act="save"]', wait=400)
    t = sheet_text(page)
    ok(t.startswith("Save your hen do"), f"the save sheet says 'Save your hen do' ({t[:40]!r})")
    ok("Create a free account to keep your plan and invite your group." in t and "no password to remember" in t, "it says why to sign in")
    ok("Next, you pick the dates and invite your group." in t, "and what happens next")
    if SHOTS:
        page.screenshot(path="/tmp/ams_save.png")
    tap(page, '[data-act="emailMode"]', wait=300)
    t = sheet_text(page)
    ok("We’ll email you a 6-digit code to check it’s you. No password needed." in t, "the email step says why")
    page.fill("#email", "Sam@Example.com ")
    tap(page, "#emailGo", wait=400)
    t = sheet_text(page)
    ok("Enter the 6-digit code we sent to sam@example.com" in t, f"the code step names the email ({t[:120]!r})")
    ok("Your hen do is then saved to your account, and next you pick the dates and invite your group." in t, "and says what happens next")
    if SHOTS:
        page.screenshot(path="/tmp/ams_code.png")
    page.fill("#code", "12345")
    ok(not page.is_enabled("#codeGo"), "Sign in waits for 6 digits")
    page.fill("#code", "123456")
    ok(page.is_enabled("#codeGo"), "6 digits enable it")
    tap(page, "#codeGo", wait=500)
    if page.evaluate("__t.st.screen") == 'datesQ':  # B174 (17 Dec): "Do you have dates agreed?" first; No goes to the vote
        page.evaluate("__t.ACT.datesNo()"); page.wait_for_timeout(300)
    ok(page.evaluate("__t.st.signed") and page.evaluate("__t.st.screen") == "poll", "signed in and on Pick the dates")

    # 5. own dates
    nd = page.evaluate("__t.DAYS().length")
    ok(page.locator('[data-act="calOpen"]').count() == 1, "Pick the dates offers 'Or pick your own dates'")
    tap(page, '[data-act="calOpen"]', wait=300)
    ok(page.locator("#cal").count() == 1, "the calendar opens")
    tap(page, '#cal [data-act="calDay"][data-arg="2027|9|14"]', wait=300)
    marked = page.locator('#cal [data-act="calDay"][aria-pressed="true"]').count()
    ok(marked == nd, f"tapping Thu 14 Oct marks the plan's {nd} days ({marked})")
    if SHOTS:
        page.screenshot(path="/tmp/ams_cal.png", full_page=True)
    tap(page, '#cal [data-act="calAdd"]', wait=400)
    poll = page.evaluate("__t.st.poll")
    ok("14–16 October" in poll, f"the dates are added and ticked ({poll})")
    view = page.inner_text("#view")
    ok("Thu 14 – Sat 16 October" in view, "they show in the list")
    opts = page.evaluate("Array.from(document.querySelectorAll('[data-act=pollTog]')).map(b => b.dataset.arg)")
    ok(opts.index("14–16 October") > 0 and opts.index("14–16 October") < len(opts), f"the list is in date order ({opts})")

    # 6. invite
    page.evaluate("__t.st.poll = ['14–16 October']; __t.ACT.sendPoll()")
    page.wait_for_timeout(400)
    tap(page, '[data-sheet="invMsgS"]', wait=300)  # 10 Dec: the message is behind Change the message
    default = page.input_value("#invMsg")
    ok("hurrahapp.com/j/" in default and "is happening" in default, f"the invite starts with our message ({default[:80]!r})")
    ok(not page.is_visible("#invReset"), "no 'Use our message' until you change it")
    page.fill("#invMsg", "Girls! Sophie's hen is booked for Amsterdam. Say if you're in")
    page.wait_for_timeout(200)
    ok(page.is_visible("#invReset"), "'Use our message' shows once you change it")
    page.evaluate("__t.st.sheet = null; __t.render()"); page.wait_for_timeout(150); tap(page, '[data-act="share"]', wait=400)
    sent = page.evaluate("__t.st.sharedText")
    ok(sent.startswith("Girls! Sophie's hen is booked") and "hurrahapp.com/j/" in sent, f"your message is shared, with the link added ({sent!r})")
    page.evaluate("__t.st.sheet = null; __t.go('invite')")
    page.wait_for_timeout(300)
    if not page.locator("#invMsg").count():
        tap(page, '[data-sheet="invMsgS"]', wait=300)
    ok(page.input_value("#invMsg").startswith("Girls!"), "your message is kept")
    if SHOTS:
        page.screenshot(path="/tmp/ams_invite.png", full_page=True)
    tap(page, "#invReset", wait=300)
    ok(page.input_value("#invMsg") == default, "'Use our message' puts ours back")
    ok(not errs, f"no page errors {errs[:3]}")
    browser.close()

print("\nAll passed" if not fails else f"\n{len(fails)} failed")
sys.exit(1 if fails else 0)
